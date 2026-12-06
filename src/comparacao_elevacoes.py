"""Comparação do enlace LEO × GEO nas elevações de 30°, 60° e 90° (Tabela 5 e Figura 7).

Uso, na raiz do repositório:
    python -m src.comparacao_elevacoes
    python -m src.comparacao_elevacoes --elevacoes 30 45 60 90
    python -m src.comparacao_elevacoes --sem-figuras
"""

import argparse
import csv
from pathlib import Path

import numpy as np

from . import doppler, enlace, orbita
from .config import ALTITUDES_M, DESCIDA, SUBIDA
from .graficos import COR_GRADE, CORES, TAMANHO, salvar
from .main import PASTA_FIGURAS, PASTA_RESULTADOS, RAIZ, _formatar

ELEVACOES_COMPARADAS = (30, 60, 90)


def doppler_na_elevacao(h, elev_graus, frequencia_hz):
    """|Δf| no instante em que o satélite cruza elev_graus numa passagem pelo zênite.

    A passagem simulada por doppler.passagem começa e termina exatamente na
    elevação mínima pedida, que é onde o desvio é máximo.
    """
    desvio = doppler.passagem(h, frequencia_hz, elev_graus)[3]
    return float(np.max(np.abs(desvio)))


def duracao_acima_de(h, elev_min_graus):
    """Tempo, em s, com elevação ≥ elev_min_graus numa passagem pelo zênite (0 em 90°)."""
    return max(float(doppler.duracao_passagem(h, elev_min_graus)), 0.0)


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


def _texto_celula(valor, casas, sinal):
    if not np.isnan(valor) and round(valor, casas) == 0:
        return "0"
    return ("±" if sinal else "") + _formatar(valor, casas)


def tabela_elevacoes(elevacoes=ELEVACOES_COMPARADAS):
    """Retorna (cabeçalho, linhas formatadas) com uma coluna por órbita e elevação."""
    colunas = [(o, e) for o in ALTITUDES_M for e in elevacoes]
    res = {c: resultados_elevacao(*c) for c in colunas}
    cabecalho = ["Grandeza", "Unidade", *(f"{o} {e:g}°" for o, e in colunas)]
    linhas = [
        [texto, unidade, *(_texto_celula(float(res[c][chave]) / divisor, casas, sinal) for c in colunas)]
        for texto, unidade, chave, divisor, casas, sinal in LINHAS_TABELA
    ]
    return cabecalho, linhas


def _sufixo(elevacoes):
    return "_".join(f"{e:g}" for e in elevacoes)


def imprimir_tabela(cabecalho, linhas):
    print("\nComparação LEO × GEO entre elevações")
    print(f"{cabecalho[0]:<40}{cabecalho[1]:>8}" + "".join(f"{c:>11}" for c in cabecalho[2:]))
    print("-" * (48 + 11 * (len(cabecalho) - 2)))
    for texto, unidade, *valores in linhas:
        print(f"{texto:<40}{unidade:>8}" + "".join(f"{v:>11}" for v in valores))


def salvar_csv(cabecalho, linhas, elevacoes, destino=PASTA_RESULTADOS):
    destino = Path(destino)
    destino.mkdir(parents=True, exist_ok=True)
    caminho = destino / f"tabela_elevacoes_{_sufixo(elevacoes)}graus.csv"
    with open(caminho, "w", newline="", encoding="utf-8-sig") as arquivo:
        escritor = csv.writer(arquivo, delimiter=";")
        escritor.writerow(cabecalho)
        escritor.writerows(linhas)
    return caminho


def titulo_figura(elevacoes):
    rotulos = [f"{e:g}°" for e in elevacoes]
    if len(rotulos) == 1:
        return f"Comparação na elevação de {rotulos[0]}"
    return f"Comparação entre as elevações de {', '.join(rotulos[:-1])} e {rotulos[-1]}"


def nome_figura(elevacoes):
    if tuple(elevacoes) == ELEVACOES_COMPARADAS:
        return "comparacao_elevacoes.png"
    return f"comparacao_elevacoes_{_sufixo(elevacoes)}graus.png"


def gerar_figura(elevacoes=ELEVACOES_COMPARADAS, destino=PASTA_FIGURAS):
    """Figura 7: (a) capacidade de Shannon por elevação; (b) duração da passagem LEO acima dela."""
    import matplotlib.pyplot as plt

    cap = {o: [enlace.orcamento(ALTITUDES_M[o], e)["cap_total"] / 1e6 for e in elevacoes] for o in ALTITUDES_M}
    dur = [duracao_acima_de(ALTITUDES_M["LEO"], e) / 60 for e in elevacoes]

    fig, (a1, a2) = plt.subplots(1, 2, figsize=TAMANHO, layout="constrained",
                                 gridspec_kw={"width_ratios": [1.35, 1]})
    x, w = np.arange(len(elevacoes)), 0.36
    topo_cap = 1.15 * max(max(v) for v in cap.values())
    for desloc, nome in ((-w / 2, "LEO"), (w / 2, "GEO")):
        barras = a1.bar(x + desloc, cap[nome], w, color=CORES[nome], label=nome, zorder=3)
        for b, v in zip(barras, cap[nome]):
            a1.text(b.get_x() + b.get_width() / 2, v + topo_cap * 0.015, _formatar(v, 1),
                    ha="center", va="bottom", fontsize=9)
    a1.set_xticks(x, [f"{e:g}°" for e in elevacoes])
    a1.set(ylabel="Capacidade máxima (Mbit/s)", xlabel="Elevação", ylim=(0, topo_cap))
    a1.legend(frameon=False, loc="upper left", ncol=2)
    a1.set_title("(a) Capacidade de Shannon", loc="left", fontsize="medium")

    topo_dur = 1.2 * max(max(dur), 0.1)
    barras = a2.bar(x, dur, 0.55, color=CORES["LEO"], zorder=3)
    for b, v in zip(barras, dur):
        rotulo = _formatar(v, 1) if round(v, 1) > 0 else "0\n(só no zênite)"
        a2.text(b.get_x() + b.get_width() / 2, v + topo_dur * 0.02, rotulo,
                ha="center", va="bottom", fontsize=9)
    a2.set_xticks(x, [f"≥ {e:g}°" for e in elevacoes])
    a2.set(ylabel="Duração (min)", xlabel="Elevação mínima", ylim=(0, topo_dur))
    a2.set_title("(b) Passagem LEO acima da elevação", loc="left", fontsize="medium")

    for a in (a1, a2):
        a.grid(axis="y", color=COR_GRADE)
        a.set_axisbelow(True)
        a.spines[["top", "right"]].set_visible(False)
    fig.suptitle(titulo_figura(elevacoes), x=0.01, ha="left", fontweight="bold")
    return salvar(fig, destino, nome_figura(elevacoes))


def main(argumentos=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--elevacoes", type=float, nargs="+", default=list(ELEVACOES_COMPARADAS),
                        help="elevações a comparar, em graus (padrão: 30 60 90)")
    parser.add_argument("--sem-figuras", action="store_true", help="não gera o PNG")
    args = parser.parse_args(argumentos)
    if not all(0 < e <= 90 for e in args.elevacoes):
        parser.error("as elevações devem estar entre 0 e 90 graus")
    elevacoes = tuple(sorted(int(e) if float(e).is_integer() else e for e in args.elevacoes))

    cabecalho, linhas = tabela_elevacoes(elevacoes)
    imprimir_tabela(cabecalho, linhas)
    print(f"\nTabela salva em {salvar_csv(cabecalho, linhas, elevacoes).relative_to(RAIZ)}")
    if not args.sem_figuras:
        print(f"Figura salva em {gerar_figura(elevacoes).relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
