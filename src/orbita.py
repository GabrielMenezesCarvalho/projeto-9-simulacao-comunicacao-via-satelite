"""Geometria e atraso de propagação do enlace entre estação e satélite."""

from pathlib import Path

import numpy as np
from numpy.typing import ArrayLike

from .graficos import pasta_da_elevacao
from .config import (
    ALTITUDES_M,
    ELEVACAO_MAX_GRAUS,
    ELEVACAO_MIN_GRAUS,
    ELEVACAO_REFERENCIA_GRAUS,
    RAIO_TERRA_M,
    VELOCIDADE_LUZ_M_S,
)


def distancia(h: ArrayLike, elev_graus: ArrayLike):
    """Calcula a distância em metros para altitude em metros e elevação em graus.

    Aceita escalares ou arrays com formatos compatíveis. Para a linha de visada
    acima do horizonte, a elevação vai de 0° (horizonte) a 90° (zênite).
    """
    raio_orbital = RAIO_TERRA_M + np.asarray(h, dtype=float)
    elevacao = np.deg2rad(elev_graus)
    return (
        np.sqrt(raio_orbital**2 - (RAIO_TERRA_M * np.cos(elevacao)) ** 2)
        - RAIO_TERRA_M * np.sin(elevacao)
    )


def atraso(d: ArrayLike):
    """Calcula o atraso em segundos de um trecho com distância em metros."""
    return np.asarray(d, dtype=float) / VELOCIDADE_LUZ_M_S


def gerar_figuras(
    destino: str | Path, elev_graus: float = ELEVACAO_REFERENCIA_GRAUS
) -> None:
    """Salva os gráficos de distância e atraso por trecho em arquivos PNG."""
    import matplotlib.pyplot as plt

    destino = pasta_da_elevacao(destino, elev_graus)

    elevacao_min = min(ELEVACAO_MIN_GRAUS, elev_graus)
    elevacoes = np.linspace(elevacao_min, ELEVACAO_MAX_GRAUS, 321)
    elevacoes = np.union1d(elevacoes, elev_graus)
    distancias = {orbita: distancia(h, elevacoes) for orbita, h in ALTITUDES_M.items()}
    estilos = {"LEO": ("#0068a0", "-"), "GEO": ("#a04419", "--")}

    graficos = (
        (
            "distancia_vs_elevacao.png",
            "Distância estação–satélite em função da elevação",
            "Distância (km, escala logarítmica)",
            {orbita: d / 1_000 for orbita, d in distancias.items()},
            [500, 1_000, 2_000, 5_000, 10_000, 20_000, 50_000],
        ),
        (
            "atraso_vs_elevacao.png",
            "Atraso de propagação por trecho em função da elevação",
            "Atraso (ms, escala logarítmica)",
            {orbita: atraso(d) * 1_000 for orbita, d in distancias.items()},
            [1, 2, 5, 10, 20, 50, 100, 200],
        ),
    )

    for arquivo, titulo, rotulo_y, series, marcas_y in graficos:
        fig, ax = plt.subplots(figsize=(8.2, 4.5), layout="constrained")
        ax.set_title(titulo, loc="left", pad=12, fontweight="bold")
        ax.set_xlabel("Elevação acima do horizonte (°)")
        ax.set_ylabel(rotulo_y)
        ax.set_xlim(elevacao_min, ELEVACAO_MAX_GRAUS)
        ax.set_xticks(range(ELEVACAO_MIN_GRAUS, ELEVACAO_MAX_GRAUS + 1, 10))
        ax.set_yscale("log")
        ax.set_ylim(marcas_y[0], marcas_y[-1])
        ax.set_yticks(marcas_y, [f"{valor:,}".replace(",", ".") for valor in marcas_y])
        ax.tick_params(axis="y", which="minor", length=0)
        ax.grid(axis="y", color="#d8dee6")
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
        ax.axvline(
            elev_graus, color="#6b7280", linewidth=1, linestyle=":",
            label=f"Referência: {elev_graus:g}°",
        )

        for orbita, valores in series.items():
            cor, estilo = estilos[orbita]
            altitude_km = f"{ALTITUDES_M[orbita] // 1_000:,}".replace(",", ".")
            ax.plot(
                elevacoes,
                valores,
                estilo,
                color=cor,
                linewidth=2.3,
                label=f"{orbita} ({altitude_km} km)",
            )
            valor_ref = np.interp(elev_graus, elevacoes, valores)
            ax.scatter(elev_graus, valor_ref, color=cor, s=22, zorder=3)

        ax.legend(loc="center right", facecolor="white", edgecolor="none", framealpha=0.95)
        fig.savefig(destino / arquivo, dpi=180, facecolor="white")
        plt.close(fig)


if __name__ == "__main__":
    gerar_figuras(Path(__file__).resolve().parents[1] / "figuras")
