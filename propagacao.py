"""
propagacao.py - Perda de espaço livre e efeito da frequência (Pessoa 2)

Unidades: metros, Hz, segundos, watts e dB.
"""
import os

import numpy as np
import matplotlib.pyplot as plt

C = 299_792_458.0  # velocidade da luz (m/s)

# Usa a distância da Pessoa 1 se orbita.py já existir; senão, usa a mesma fórmula aqui.
try:
    from orbita import distancia
except ImportError:
    R_TERRA = 6371e3

    def distancia(h, elev_graus):
        """Distância estação–satélite (m) para altitude h (m) e elevação (graus)."""
        E = np.radians(elev_graus)
        return np.sqrt((R_TERRA + h) ** 2 - (R_TERRA * np.cos(E)) ** 2) - R_TERRA * np.sin(E)

H_LEO = 550e3
H_GEO = 35_786e3


def perda_espaco_livre(d, f):
    """Perda de espaço livre (dB). d em metros, f em Hz. Aceita arrays."""
    d = np.asarray(d, dtype=float)
    f = np.asarray(f, dtype=float)
    return 20 * np.log10(4 * np.pi * d * f / C)


def grafico_perda_frequencia(elev_graus=30, pasta="figuras"):
    """Perda × frequência (1 a 30 GHz) para LEO e GEO. Salva PNG e devolve o caminho."""
    f = np.linspace(1e9, 30e9, 300)
    d_leo = distancia(H_LEO, elev_graus)
    d_geo = distancia(H_GEO, elev_graus)

    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.plot(f / 1e9, perda_espaco_livre(d_leo, f), label=f"LEO (550 km, d = {d_leo/1e3:.0f} km)")
    ax.plot(f / 1e9, perda_espaco_livre(d_geo, f), label=f"GEO (35 786 km, d = {d_geo/1e3:.0f} km)")
    for fx, nome in [(12e9, "descida 12 GHz"), (14e9, "subida 14 GHz")]:
        ax.axvline(fx / 1e9, color="gray", ls="--", lw=0.8)
        ax.text(fx / 1e9 + 0.2, ax.get_ylim()[0] + 2, nome, rotation=90, fontsize=8, color="gray")

    ax.set_title(f"Perda de espaço livre × frequência (elevação {elev_graus}°)")
    ax.set_xlabel("Frequência (GHz)")
    ax.set_ylabel("Perda de espaço livre (dB)")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()

    os.makedirs(pasta, exist_ok=True)
    caminho = os.path.join(pasta, "perda_frequencia.png")
    fig.savefig(caminho, dpi=150)
    plt.close(fig)
    return caminho


if __name__ == "__main__":
    # Conferência com a tabela do projeto (E = 30°)
    esperado = {("LEO", 14e9): 175.31, ("LEO", 12e9): 173.97,
                ("GEO", 14e9): 207.10, ("GEO", 12e9): 205.77}
    alturas = {"LEO": H_LEO, "GEO": H_GEO}
    for (orb, f), ref in esperado.items():
        L = perda_espaco_livre(distancia(alturas[orb], 30), f)
        ok = "OK" if abs(L - ref) < 0.01 else "ERRO"
        print(f"{orb} {f/1e9:.0f} GHz: {L:.2f} dB (esperado {ref}) {ok}")

    d = distancia(H_LEO, 30)
    print(f"Dobrar a frequência soma {perda_espaco_livre(d, 24e9) - perda_espaco_livre(d, 12e9):.2f} dB")
    print(f"GEO - LEO a 12 GHz: {perda_espaco_livre(distancia(H_GEO, 30), 12e9) - perda_espaco_livre(d, 12e9):.2f} dB")
    print("Figura salva em", grafico_perda_frequencia())
