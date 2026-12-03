"""
propagacao.py - Perda de espaço livre e efeito da frequência (Pessoa 2)

Unidades: metros, Hz, segundos, watts e dB.
"""
from pathlib import Path

import numpy as np

from .config import (
    ALTITUDES_M,
    DESCIDA,
    ELEVACAO_REFERENCIA_GRAUS,
    SUBIDA,
    VELOCIDADE_LUZ_M_S,
)
from .graficos import CORES, COR_REFERENCIA, novo_grafico, pasta_da_elevacao, salvar
from .orbita import distancia


def perda_espaco_livre(d, f):
    """Perda de espaço livre (dB). d em metros, f em Hz. Aceita arrays."""
    d = np.asarray(d, dtype=float)
    f = np.asarray(f, dtype=float)
    return 20 * np.log10(4 * np.pi * d * f / VELOCIDADE_LUZ_M_S)


def grafico_perda_frequencia(elev_graus=ELEVACAO_REFERENCIA_GRAUS, pasta="figuras"):
    """Perda × frequência (1 a 30 GHz) para LEO e GEO. Salva PNG e devolve o caminho."""
    f = np.linspace(1e9, 30e9, 300)

    fig, ax = novo_grafico(
        f"Perda de espaço livre em função da frequência (elevação {elev_graus:g}°)",
        "Frequência (GHz)",
        "Perda de espaço livre (dB)",
    )
    for orbita, h in ALTITUDES_M.items():
        d = distancia(h, elev_graus)
        altitude_km = f"{h // 1_000:,}".replace(",", ".")
        distancia_km = f"{d / 1e3:,.0f}".replace(",", ".")
        ax.plot(
            f / 1e9, perda_espaco_livre(d, f), color=CORES[orbita], linewidth=2.3,
            label=f"{orbita} ({altitude_km} km, d = {distancia_km} km)",
        )
    ax.set_xlim(0, 30)
    y_texto = ax.get_ylim()[0] + 2
    for fx, nome in [(DESCIDA.frequencia_hz, "descida"), (SUBIDA.frequencia_hz, "subida")]:
        ax.axvline(fx / 1e9, color=COR_REFERENCIA, linewidth=1, linestyle=":")
        ax.text(
            fx / 1e9 + 0.2, y_texto, f"{nome} {fx / 1e9:.0f} GHz",
            rotation=90, fontsize=8, color=COR_REFERENCIA,
        )
    ax.legend(loc="lower right", frameon=False)
    return salvar(fig, pasta_da_elevacao(pasta, elev_graus), "perda_frequencia.png")


def gerar_figuras(destino, elev_graus=ELEVACAO_REFERENCIA_GRAUS):
    """Salva o gráfico de perda × frequência na elevação de referência."""
    grafico_perda_frequencia(elev_graus, pasta=destino)


if __name__ == "__main__":
    # Conferência com a tabela do projeto (E = 30°)
    esperado = {("LEO", 14e9): 175.31, ("LEO", 12e9): 173.97,
                ("GEO", 14e9): 207.10, ("GEO", 12e9): 205.77}
    for (orb, f), ref in esperado.items():
        L = perda_espaco_livre(distancia(ALTITUDES_M[orb], 30), f)
        ok = "OK" if abs(L - ref) < 0.01 else "ERRO"
        print(f"{orb} {f/1e9:.0f} GHz: {L:.2f} dB (esperado {ref}) {ok}")

    d = distancia(ALTITUDES_M["LEO"], 30)
    d_geo = distancia(ALTITUDES_M["GEO"], 30)
    print(f"Dobrar a frequência soma {perda_espaco_livre(d, 24e9) - perda_espaco_livre(d, 12e9):.2f} dB")
    print(f"GEO - LEO a 12 GHz: {perda_espaco_livre(d_geo, 12e9) - perda_espaco_livre(d, 12e9):.2f} dB")
    print("Figura salva em", grafico_perda_frequencia(pasta=Path(__file__).resolve().parents[1] / "figuras"))
