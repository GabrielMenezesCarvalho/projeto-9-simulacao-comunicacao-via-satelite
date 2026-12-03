"""Ponto de entrada: tabela LEO × GEO, respostas do experimento e todas as figuras.

Uso, na raiz do repositório:
    python -m src.main                 # elevação de referência (30°)
    python -m src.main --elevacao 45
    python -m src.main --elevacao 60
    python -m src.main --sem-figuras
"""

import argparse
import csv
from pathlib import Path

import numpy as np

from . import doppler, enlace, orbita, propagacao
from .config import ALTITUDES_M, DESCIDA, ELEVACAO_REFERENCIA_GRAUS, SUBIDA

RAIZ = Path(__file__).resolve().parents[1]
PASTA_FIGURAS = RAIZ / "figuras"
PASTA_RESULTADOS = RAIZ / "resultados"


def resultados_orbita(h, elev_graus):
    """Reúne em um dicionário todas as grandezas de uma órbita numa elevação."""
    r = enlace.orcamento(h, elev_graus)
    atraso_trecho = orbita.atraso(r["distancia"])
    # GEO é estacionário em relação à estação: sem Doppler e visibilidade contínua
    estacionario = h == ALTITUDES_M["GEO"]
    if estacionario:
        doppler_sub = doppler_desc = 0.0
        duracao = np.nan
    else:
        doppler_sub = np.max(np.abs(doppler.passagem(h, SUBIDA.frequencia_hz)[3]))
        doppler_desc = np.max(np.abs(doppler.passagem(h, DESCIDA.frequencia_hz)[3]))
        duracao = doppler.duracao_passagem(h)
    return {
        **r,
        "atraso_trecho": atraso_trecho,
        "atraso_fim_a_fim": 2 * atraso_trecho,
        "atraso_ida_volta": 4 * atraso_trecho,
        "doppler_sub": doppler_sub,
        "doppler_desc": doppler_desc,
        "duracao_passagem": duracao,
    }


# (grandeza, unidade, chave, divisor, casas decimais)
LINHAS_TABELA = (
    ("Distância estação–satélite", "km", "distancia", 1e3, 0),
    ("Atraso por trecho", "ms", "atraso_trecho", 1e-3, 2),
    ("Atraso estação → satélite → estação", "ms", "atraso_fim_a_fim", 1e-3, 2),
    ("Atraso de ida e volta (RTT)", "ms", "atraso_ida_volta", 1e-3, 2),
    ("Perda de espaço livre na subida", "dB", "perda_sub", 1, 2),
    ("Perda de espaço livre na descida", "dB", "perda_desc", 1, 2),
    ("Potência recebida na subida", "dBW", "pr_sub", 1, 2),
    ("Potência recebida na descida", "dBW", "pr_desc", 1, 2),
    ("SNR na subida", "dB", "snr_sub", 1, 2),
    ("SNR na descida", "dB", "snr_desc", 1, 2),
    ("SNR total", "dB", "snr_total", 1, 2),
    ("Capacidade de Shannon total", "Mbit/s", "cap_total", 1e6, 1),
    ("Desvio Doppler máximo na subida", "kHz", "doppler_sub", 1e3, 1),
    ("Desvio Doppler máximo na descida", "kHz", "doppler_desc", 1e3, 1),
    ("Duração da passagem (elev. ≥ 10°)", "min", "duracao_passagem", 60, 1),
)


def tabela_comparativa(elev_graus=ELEVACAO_REFERENCIA_GRAUS):
    """Retorna linhas (grandeza, unidade, valor LEO, valor GEO) já convertidas."""
    res = {o: resultados_orbita(h, elev_graus) for o, h in ALTITUDES_M.items()}
    return [
        (texto, unidade, casas, *(float(res[o][chave]) / divisor for o in ALTITUDES_M))
        for texto, unidade, chave, divisor, casas in LINHAS_TABELA
    ]


def _formatar(valor, casas):
    if np.isnan(valor):
        return "contínua"
    return f"{valor:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def imprimir_tabela(linhas, elev_graus):
    print(f"\nComparação LEO × GEO (elevação de {elev_graus:g}° nas duas estações)")
    print(f"{'Grandeza':<44}{'Unidade':>8}" + "".join(f"{o:>12}" for o in ALTITUDES_M))
    print("-" * (52 + 12 * len(ALTITUDES_M)))
    for texto, unidade, casas, *valores in linhas:
        print(
            f"{texto:<44}{unidade:>8}"
            + "".join(f"{_formatar(v, casas):>12}" for v in valores)
        )


def salvar_csv(linhas, elev_graus, destino=PASTA_RESULTADOS):
    """Salva a tabela em CSV (separador ';' e vírgula decimal, para Excel em pt-BR)."""
    destino = Path(destino)
    destino.mkdir(parents=True, exist_ok=True)
    caminho = destino / f"tabela_leo_geo_{elev_graus:g}graus.csv"
    with open(caminho, "w", newline="", encoding="utf-8-sig") as arquivo:
        escritor = csv.writer(arquivo, delimiter=";")
        escritor.writerow(["Grandeza", "Unidade", *ALTITUDES_M])
        for texto, unidade, casas, *valores in linhas:
            escritor.writerow([texto, unidade, *(_formatar(v, casas) for v in valores)])
    return caminho


def imprimir_respostas(elev_graus):
    """Responde às perguntas do experimento com os números da simulação."""
    leo, geo = (resultados_orbita(ALTITUDES_M[o], elev_graus) for o in ("LEO", "GEO"))
    d_leo = leo["distancia"]
    dobro = propagacao.perda_espaco_livre(d_leo, 2 * DESCIDA.frequencia_hz) - leo["perda_desc"]
    f_1, f_30 = 1e9, 30e9
    faixa = propagacao.perda_espaco_livre(d_leo, f_30) - propagacao.perda_espaco_livre(d_leo, f_1)

    print("\nRespostas do experimento")
    print(
        f"1. Maior atraso: GEO. Estação → satélite → estação leva "
        f"{geo['atraso_fim_a_fim'] * 1e3:.1f} ms no GEO contra "
        f"{leo['atraso_fim_a_fim'] * 1e3:.1f} ms no LEO "
        f"({geo['atraso_fim_a_fim'] / leo['atraso_fim_a_fim']:.0f} vezes maior)."
    )
    print(
        f"2. Maior perda de espaço livre: GEO. Na descida a {DESCIDA.frequencia_hz / 1e9:.0f} GHz "
        f"são {geo['perda_desc']:.2f} dB contra {leo['perda_desc']:.2f} dB "
        f"(+{geo['perda_desc'] - leo['perda_desc']:.2f} dB = 20·log10(d_GEO/d_LEO))."
    )
    print(
        f"3. A perda cresce com 20·log10(f): dobrar a frequência soma {dobro:.2f} dB, "
        f"e ir de 1 para 30 GHz soma {faixa:.2f} dB, igual para LEO e GEO."
    )
    print(
        f"   Consequência: SNR total {leo['snr_total']:.2f} dB (LEO) × "
        f"{geo['snr_total']:.2f} dB (GEO); em troca, o LEO tem Doppler de até "
        f"±{leo['doppler_desc'] / 1e3:.0f} kHz e passagens de "
        f"{leo['duracao_passagem'] / 60:.1f} min."
    )


def gerar_todas_figuras(destino=PASTA_FIGURAS, elev_graus=ELEVACAO_REFERENCIA_GRAUS):
    for modulo in (orbita, propagacao, enlace, doppler):
        modulo.gerar_figuras(destino, elev_graus)
    pasta = Path(destino) / f"{float(elev_graus):g}graus"
    return sorted(pasta.glob("*.png"))


def main(argumentos=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--elevacao", type=float, default=ELEVACAO_REFERENCIA_GRAUS,
                        help="elevação de referência da tabela e dos gráficos (maior que 0 e até 90°)")
    parser.add_argument("--sem-figuras", action="store_true", help="não gera os PNG")
    args = parser.parse_args(argumentos)
    if not 0 < args.elevacao <= 90:
        parser.error("a elevação deve estar entre 0 e 90 graus")

    linhas = tabela_comparativa(args.elevacao)
    imprimir_tabela(linhas, args.elevacao)
    imprimir_respostas(args.elevacao)
    print(f"\nTabela salva em {salvar_csv(linhas, args.elevacao).relative_to(RAIZ)}")

    if not args.sem_figuras:
        figuras = gerar_todas_figuras(elev_graus=args.elevacao)
        print(f"{len(figuras)} figuras salvas em {figuras[0].parent.relative_to(RAIZ)}:")
        for figura in figuras:
            print(f"  {figura.name}")


if __name__ == "__main__":
    main()
