"""Efeito Doppler numa passagem LEO por cima da estação terrestre.

Hipóteses do projeto: órbita circular, Terra esférica sem rotação e satélite
transparente. A passagem é simétrica em torno do zênite (t = 0).
"""

from pathlib import Path

import numpy as np

from .graficos import pasta_da_elevacao
from .config import (
    ALTITUDES_M,
    DESCIDA,
    ELEVACAO_MIN_GRAUS,
    ELEVACAO_REFERENCIA_GRAUS,
    MU_TERRA_M3_S2,
    RAIO_TERRA_M,
    SUBIDA,
    VELOCIDADE_LUZ_M_S,
)


def _velocidade_angular(r):
    """Velocidade angular do satélite em rad/s, ω = √(μ/r³)."""
    return np.sqrt(MU_TERRA_M3_S2 / r**3)


def meia_passagem(h, elev_min_graus=ELEVACAO_MIN_GRAUS):
    """Tempo, em segundos, entre o zênite e o ponto de elevação mínima."""
    r = RAIO_TERRA_M + h
    e_min = np.deg2rad(elev_min_graus)
    angulo_central = np.arccos(RAIO_TERRA_M * np.cos(e_min) / r) - e_min
    return angulo_central / _velocidade_angular(r)


def duracao_passagem(h, elev_min_graus=ELEVACAO_MIN_GRAUS):
    """Duração total da passagem acima da elevação mínima, em segundos."""
    return 2 * meia_passagem(h, elev_min_graus)


def passagem(h, f, elev_min_graus=ELEVACAO_MIN_GRAUS, n_pontos=2001):
    """Simula uma passagem LEO e retorna tempo, elevação, distância e desvio Doppler.

    Entradas: h em metros (altitude) e f em Hz (frequência).
    Saídas (arrays):
        tempo     : segundos, zero no zênite
        elevacao  : graus
        distancia : metros
        desvio    : Hz; positivo quando o satélite se aproxima da estação
    """
    r = RAIO_TERRA_M + h
    omega = _velocidade_angular(r)
    t_meia = meia_passagem(h, elev_min_graus)

    tempo = np.linspace(-t_meia, t_meia, n_pontos)
    theta = omega * tempo  # ângulo central entre o satélite e o zênite

    distancia = np.sqrt(RAIO_TERRA_M**2 + r**2 - 2 * RAIO_TERRA_M * r * np.cos(theta))
    # clip evita NaN por erro de arredondamento no zênite (valor levemente > 1)
    seno_elev = np.clip((r * np.cos(theta) - RAIO_TERRA_M) / distancia, -1.0, 1.0)
    elevacao = np.rad2deg(np.arcsin(seno_elev))

    # dd/dt = R·r·ω·sen(θ) / d  (derivada analítica da distância)
    dd_dt = RAIO_TERRA_M * r * omega * np.sin(theta) / distancia
    desvio = -(f / VELOCIDADE_LUZ_M_S) * dd_dt

    return tempo, elevacao, distancia, desvio


def gerar_figuras(destino, elev_graus=ELEVACAO_REFERENCIA_GRAUS):
    """Salva o gráfico de Doppler × tempo, marcando a elevação escolhida."""
    import matplotlib.pyplot as plt

    destino = pasta_da_elevacao(destino, elev_graus)
    h = ALTITUDES_M["LEO"]
    elevacao_min = min(ELEVACAO_MIN_GRAUS, elev_graus)

    fig, ax = plt.subplots(figsize=(8.2, 4.5), layout="constrained")
    ax_elev = ax.twinx()

    for rotulo, parametros, cor in (
        ("Subida (14 GHz)", SUBIDA, "#0068a0"),
        ("Descida (12 GHz)", DESCIDA, "#2e7d32"),
    ):
        tempo, elevacao, _, desvio = passagem(h, parametros.frequencia_hz, elevacao_min)
        ax.plot(tempo / 60, desvio / 1_000, color=cor, linewidth=2.3, label=rotulo)

    ax_elev.plot(
        tempo / 60, elevacao, color="#6b7280", linestyle=":", linewidth=1.6,
        label="Elevação (°)",
    )

    ax.axhline(0, color="#111827", linewidth=0.8)
    instante_ref = meia_passagem(h, elev_graus) / 60
    ax.axvline(
        -instante_ref, color="#6b7280", linewidth=1, linestyle="--",
        label=f"Referência: {elev_graus:g}°",
    )
    if instante_ref > 0:
        ax.axvline(instante_ref, color="#6b7280", linewidth=1, linestyle="--")
    ax.set_title(
        "Desvio Doppler durante uma passagem LEO (550 km)",
        loc="left", pad=12, fontweight="bold",
    )
    ax.set_xlabel("Tempo desde a passagem pelo zênite (min)")
    ax.set_ylabel("Desvio Doppler (kHz)")
    ax_elev.set_ylabel("Elevação (°)")
    ax_elev.set_ylim(0, 90)
    ax.grid(axis="y", color="#d8dee6")
    ax.set_axisbelow(True)
    ax.spines[["top"]].set_visible(False)
    ax_elev.spines[["top"]].set_visible(False)

    linhas = [
        linha for linha in ax.get_lines() + ax_elev.get_lines()
        if not linha.get_label().startswith("_")
    ]
    ax.legend(
        linhas, [linha.get_label() for linha in linhas],
        loc="upper right", frameon=False,
    )
    fig.savefig(destino / "doppler_vs_tempo.png", dpi=180, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    gerar_figuras(Path(__file__).resolve().parents[1] / "figuras")
