"""Comparação do enlace LEO × GEO nas elevações de 30°, 45° e 60° (Tabela 5 e Figura 7).

Uso, na raiz do repositório:
    python -m src.comparacao_elevacoes
    python -m src.comparacao_elevacoes --elevacoes 30 45 60 75
    python -m src.comparacao_elevacoes --sem-figuras
"""

import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from . import enlace, orbita  # noqa: E402
from .config import (  # noqa: E402
    ALTITUDES_M,
    DESCIDA,
    MU_TERRA_M3_S2,
    RAIO_TERRA_M,
    SUBIDA,
    VELOCIDADE_LUZ_M_S,
)
from .main import PASTA_FIGURAS, PASTA_RESULTADOS, RAIZ, _formatar  # noqa: E402

ELEVACOES_COMPARADAS = (30, 45, 60)
COR_LEO, COR_GEO, COR_GRADE = "#0068a0", "#a04419", "#d8dee6"


def angulo_central(h, elev_graus):
    """Ângulo no centro da Terra entre a estação e o satélite visto com elevação elev_graus."""
    e = np.radians(elev_graus)
    return np.arccos(RAIO_TERRA_M * np.cos(e) / (RAIO_TERRA_M + h)) - e


def velocidade_angular(h):
    """Velocidade angular de uma órbita circular (Terra sem rotação), em rad/s."""
    return np.sqrt(MU_TERRA_M3_S2 / (RAIO_TERRA_M + h) ** 3)


def doppler_na_elevacao(h, elev_graus, frequencia_hz):
    """|Δf| no instante em que o satélite cruza elev_graus numa passagem pelo zênite.

    Usa dd/dt = R·r·sen(θ)·ω / d, com θ o ângulo central e d a distância.
    """
    r = RAIO_TERRA_M + h
    theta = angulo_central(h, elev_graus)
    d = enlace.orcamento(h, elev_graus)["distancia"]
    taxa = RAIO_TERRA_M * r * np.sin(theta) * velocidade_angular(h) / d
    return frequencia_hz / VELOCIDADE_LUZ_M_S * taxa


def duracao_acima_de(h, elev_min_graus):
    """Tempo, em s, em que um satélite em passagem pelo zênite fica com elevação ≥ elev_min_graus."""
    return 2 * angulo_central(h, elev_min_graus) / velocidade_angular(h)


def resultados_elevacao(orbita_nome, elev_graus):
    """Grandezas da Tabela 5 para uma órbita numa elevação."""
    h = ALTITUDES_M[orbita_nome]
    r = enlace.orcamento(h, elev_graus)
    estacionario = orbita_nome == "GEO"
    return {
        **r,
        "atraso_fim_a_fim": 2 * orbita.atraso(r["distancia"]),
        "doppler_sub": 0.0 if estacionario else doppler_na_elevacao(h, elev_graus, SUBIDA.frequencia_hz),
        "doppler_desc": 0.0 if estacionario else doppler_na_elevacao(h, elev_graus, DESCIDA.frequencia_hz),
        "duracao_acima": np.nan if estacionario else duracao_acima_de(h, elev_graus),
    }


# (grandeza, unidade, chave, divisor, casas decimais, mostrar ±)
LINHAS_TABELA = (
    ("Distância estação–satélite", "km", "distancia", 1e3, 0, False),
    ("Atraso estação → satélite → estação", "ms", "atraso_fim_a_fim", 1e-3, 2, False),
    ("Perda de espaço livre na subida", "dB", "perda_sub", 1, 2, False),
    ("Perda de espaço livre na descida", "dB", "perda_desc", 1, 2, False),
    ("SNR total", "dB", "snr_total", 1, 2, False),
    ("Capacidade de Shannon total", "Mbit/s", "cap_total", 1e6, 1, False),
    ("Desvio Doppler na elevação, subida", "kHz", "doppler_sub", 1e3, 1, True),
    ("Desvio Doppler na elevação, descida", "kHz", "doppler_desc", 1e3, 1, True),
    ("Passagem com elevação ≥ E", "min", "duracao_acima", 60, 1, False),
)


def tabela_elevacoes(elevacoes=ELEVACOES_COMPARADAS):
    """Retorna (cabeçalho, linhas formatadas) com uma coluna por órbita e elevação."""
    colunas = [(o, e) for o in ALTITUDES_M for e in elevacoes]
    res = {c: resultados_elevacao(*c) for c in colunas}
    cabecalho = ["Grandeza", "Unidade", *(f"{o} {e:g}°" for o, e in colunas)]
    linhas = []
    for texto, unidade, chave, divisor, casas, sinal in LINHAS_TABELA:
        valores = []
        for c in colunas:
            v = float(res[c][chave]) / divisor
            txt = _formatar(v, casas)
            if sinal and v > 0:
                txt = "±" + txt
            elif sinal:
                txt = "0"
            valores.append(txt)
        linhas.append([texto, unidade, *valores])
    return cabecalho, linhas


def imprimir_tabela(cabecalho, linhas):
    print("\nComparação LEO × GEO entre elevações")
    print(f"{cabecalho[0]:<40}{cabecalho[1]:>8}" + "".join(f"{c:>11}" for c in cabecalho[2:]))
    print("-" * (48 + 11 * (len(cabecalho) - 2)))
    for texto, unidade, *valores in linhas:
        print(f"{texto:<40}{unidade:>8}" + "".join(f"{v:>11}" for v in valores))


def salvar_csv(cabecalho, linhas, elevacoes, destino=PASTA_RESULTADOS):
    destino = Path(destino)
    destino.mkdir(parents=True, exist_ok=True)
    sufixo = "_".join(f"{e:g}" for e in elevacoes)
    caminho = destino / f"tabela_elevacoes_{sufixo}graus.csv"
    with open(caminho, "w", newline="", encoding="utf-8-sig") as arquivo:
        escritor = csv.writer(arquivo, delimiter=";")
        escritor.writerow(cabecalho)
        escritor.writerows(linhas)
    return caminho


def gerar_figura(elevacoes=ELEVACOES_COMPARADAS, destino=PASTA_FIGURAS):
    """Figura 7: (a) capacidade de Shannon por elevação; (b) duração da passagem LEO acima dela."""
    cap = {o: [enlace.orcamento(ALTITUDES_M[o], e)["cap_total"] / 1e6 for e in elevacoes] for o in ALTITUDES_M}
    dur = [duracao_acima_de(ALTITUDES_M["LEO"], e) / 60 for e in elevacoes]

    plt.rcParams.update({"font.size": 11, "font.family": "DejaVu Sans"})
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(8.2, 4.5), dpi=180, gridspec_kw={"width_ratios": [1.35, 1]})
    x, w = np.arange(len(elevacoes)), 0.36
    topo_cap = 1.15 * max(max(v) for v in cap.values())
    for desloc, nome, cor in ((-w / 2, "LEO", COR_LEO), (w / 2, "GEO", COR_GEO)):
        barras = a1.bar(x + desloc, cap[nome], w, color=cor, label=nome, zorder=3)
        for b, v in zip(barras, cap[nome]):
            a1.text(b.get_x() + b.get_width() / 2, v + topo_cap * 0.015, _formatar(v, 1),
                    ha="center", va="bottom", fontsize=9.5)
    a1.set_xticks(x, [f"{e:g}°" for e in elevacoes])
    a1.set(ylabel="Capacidade máxima (Mbit/s)", xlabel="Elevação", ylim=(0, topo_cap))
    a1.legend(frameon=False, loc="upper left", ncol=2)
    a1.set_title("(a) Capacidade de Shannon", loc="left", fontsize=11)

    barras = a2.bar(x, dur, 0.55, color=COR_LEO, zorder=3)
    for b, v in zip(barras, dur):
        a2.text(b.get_x() + b.get_width() / 2, v + max(dur) * 0.02, _formatar(v, 1),
                ha="center", va="bottom", fontsize=9.5)
    a2.set_xticks(x, [f"≥ {e:g}°" for e in elevacoes])
    a2.set(ylabel="Duração (min)", xlabel="Elevação mínima", ylim=(0, 1.2 * max(dur)))
    a2.set_title("(b) Passagem LEO acima da elevação", loc="left", fontsize=11)

    for a in (a1, a2):
        a.grid(axis="y", color=COR_GRADE, zorder=0)
        a.spines[["top", "right"]].set_visible(False)
    rotulo = ", ".join(f"{e:g}°" for e in elevacoes[:-1]) + f" e {elevacoes[-1]:g}°"
    fig.suptitle(f"Comparação entre as elevações de {rotulo}", x=0.01, ha="left", fontweight="bold", fontsize=13)
    fig.tight_layout()

    destino = Path(destino)
    destino.mkdir(parents=True, exist_ok=True)
    caminho = destino / "comparacao_elevacoes.png"
    fig.savefig(caminho)
    plt.close(fig)
    return caminho


def main(argumentos=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--elevacoes", type=float, nargs="+", default=list(ELEVACOES_COMPARADAS),
                        help="elevações a comparar, em graus (padrão: 30 45 60)")
    parser.add_argument("--sem-figuras", action="store_true", help="não gera o PNG")
    args = parser.parse_args(argumentos)
    if not all(0 < e <= 90 for e in args.elevacoes):
        parser.error("as elevações devem estar entre 0 e 90 graus")
    elevacoes = sorted(args.elevacoes)

    cabecalho, linhas = tabela_elevacoes(elevacoes)
    imprimir_tabela(cabecalho, linhas)
    print(f"\nTabela salva em {salvar_csv(cabecalho, linhas, elevacoes).relative_to(RAIZ)}")
    if not args.sem_figuras:
        print(f"Figura salva em {gerar_figura(elevacoes).relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
