"""Orçamento de enlace: potência recebida, SNR e capacidade de Shannon.

Cobre a subida, a descida e o enlace completo (estação → satélite transparente
→ estação). Potência transmitida em W, potência recebida em dBW, ganhos em dBi,
perdas e SNR em dB, temperatura em K, banda em Hz e capacidade em bit/s.
"""

from pathlib import Path

import numpy as np

from .config import (
    ALTITUDES_M,
    BOLTZMANN_J_K,
    DESCIDA,
    ELEVACAO_MAX_GRAUS,
    ELEVACAO_MIN_GRAUS,
    ELEVACAO_REFERENCIA_GRAUS,
    SUBIDA,
)
from .graficos import pasta_da_elevacao
from .orbita import distancia
from .propagacao import perda_espaco_livre


def potencia_recebida(pt_w, gt, gr, perda, outras):
    """Potência recebida em dBW: Pr = Pt + Gt + Gr - L - Lo."""
    pt_dbw = 10 * np.log10(pt_w)
    return pt_dbw + gt + gr - perda - outras


def potencia_ruido(t_ruido, banda):
    """Potência de ruído térmico em dBW: 10 log10(kTB)."""
    return 10 * np.log10(BOLTZMANN_J_K * t_ruido * banda)


def snr(pr, t_ruido, banda):
    """Relação sinal/ruído em dB: SNR = Pr - 10 log10(kTB)."""
    return pr - potencia_ruido(t_ruido, banda)


def snr_total(sub_db, desc_db):
    """SNR do enlace completo em dB: 1/SNRtot = 1/SNRsub + 1/SNRdesc (linear)."""
    sub = 10 ** (np.asarray(sub_db) / 10)
    desc = 10 ** (np.asarray(desc_db) / 10)
    return 10 * np.log10(1 / (1 / sub + 1 / desc))


def capacidade(snr_db, banda):
    """Capacidade máxima de Shannon em bit/s: C = B log2(1 + SNR)."""
    return banda * np.log2(1 + 10 ** (np.asarray(snr_db) / 10))


def orcamento_trecho(d, parametros):
    """Retorna perda (dB), potência recebida (dBW) e SNR (dB) de um trecho."""
    perda = perda_espaco_livre(d, parametros.frequencia_hz)
    pr = potencia_recebida(
        parametros.potencia_w,
        parametros.ganho_tx_dbi,
        parametros.ganho_rx_dbi,
        perda,
        parametros.outras_perdas_db,
    )
    return perda, pr, snr(pr, parametros.temperatura_ruido_k, parametros.banda_hz)


def orcamento(h, elev_graus, subida=SUBIDA, descida=DESCIDA):
    """Calcula o enlace completo, com a mesma elevação nas duas estações.

    Entradas: h em metros (altitude) e elev_graus em graus (escalar ou array).
    Retorna um dicionário com os resultados de subida, descida e total.
    """
    d = distancia(h, elev_graus)
    perda_sub, pr_sub, snr_sub = orcamento_trecho(d, subida)
    perda_desc, pr_desc, snr_desc = orcamento_trecho(d, descida)
    snr_tot = snr_total(snr_sub, snr_desc)
    return {
        "distancia": d,
        "perda_sub": perda_sub,
        "perda_desc": perda_desc,
        "pr_sub": pr_sub,
        "pr_desc": pr_desc,
        "snr_sub": snr_sub,
        "snr_desc": snr_desc,
        "snr_total": snr_tot,
        "cap_sub": capacidade(snr_sub, subida.banda_hz),
        "cap_desc": capacidade(snr_desc, descida.banda_hz),
        "cap_total": capacidade(snr_tot, min(subida.banda_hz, descida.banda_hz)),
    }


def imprimir_tabela(elev_graus=ELEVACAO_REFERENCIA_GRAUS):
    """Imprime a tabela LEO × GEO do orçamento de enlace para uma elevação."""
    linhas = (
        ("Distância (km)", "distancia", 1e3, 0),
        ("Perda na subida (dB)", "perda_sub", 1, 2),
        ("Perda na descida (dB)", "perda_desc", 1, 2),
        ("Potência recebida na subida (dBW)", "pr_sub", 1, 2),
        ("Potência recebida na descida (dBW)", "pr_desc", 1, 2),
        ("SNR na subida (dB)", "snr_sub", 1, 2),
        ("SNR na descida (dB)", "snr_desc", 1, 2),
        ("SNR total (dB)", "snr_total", 1, 2),
        ("Capacidade na subida (Mbit/s)", "cap_sub", 1e6, 1),
        ("Capacidade na descida (Mbit/s)", "cap_desc", 1e6, 1),
        ("Capacidade total (Mbit/s)", "cap_total", 1e6, 1),
    )
    resultados = [orcamento(h, elev_graus) for h in ALTITUDES_M.values()]
    print(f"\nElevação de {elev_graus}°")
    print(f"{'Grandeza':<36}" + "".join(f"{orbita:>10}" for orbita in ALTITUDES_M))
    for texto, chave, divisor, casas in linhas:
        valores = "".join(f"{r[chave] / divisor:>10.{casas}f}" for r in resultados)
        print(f"{texto:<36}{valores.replace('.', ',')}")


def imprimir_resumo(elev_graus=ELEVACAO_REFERENCIA_GRAUS):
    """Imprime os números derivados que são citados no texto do artigo."""
    leo, geo = (orcamento(ALTITUDES_M[o], elev_graus) for o in ("LEO", "GEO"))
    print(f"\nNúmeros citados no artigo (elevação de {elev_graus}° onde se aplica)")
    for nome, p in (("subida", SUBIDA), ("descida", DESCIDA)):
        eirp = 10 * np.log10(p.potencia_w) + p.ganho_tx_dbi
        ruido = potencia_ruido(p.temperatura_ruido_k, p.banda_hz)
        print(f"  {nome}: EIRP {eirp:.2f} dBW, ruído kTB {ruido:.2f} dBW")
    print(f"  SNR subida - SNR descida: {leo['snr_sub'] - leo['snr_desc']:.2f} dB")
    print(f"  SNR descida - SNR total: {leo['snr_desc'] - leo['snr_total']:.2f} dB")
    diferenca = leo["snr_total"] - geo["snr_total"]
    print(f"  SNR total LEO - GEO: {diferenca:.2f} dB ({10 ** (diferenca / 10):.0f} vezes)")
    print(f"  Capacidade LEO / GEO: {leo['cap_total'] / geo['cap_total']:.1f} vezes")
    for orbita, h in ALTITUDES_M.items():
        baixo, alto = (
            orcamento(h, e)["snr_total"] for e in (ELEVACAO_MIN_GRAUS, ELEVACAO_MAX_GRAUS)
        )
        print(f"  {orbita}: SNR total a 90° - a 10°: {alto - baixo:.2f} dB")


def gerar_figuras(destino, elev_graus=ELEVACAO_REFERENCIA_GRAUS):
    """Salva SNR, potência recebida e capacidade × elevação em arquivos PNG."""
    import matplotlib.pyplot as plt

    destino = pasta_da_elevacao(destino, elev_graus)

    elevacao_min = min(ELEVACAO_MIN_GRAUS, elev_graus)
    elevacoes = np.linspace(elevacao_min, ELEVACAO_MAX_GRAUS, 321)
    elevacoes = np.union1d(elevacoes, elev_graus)
    resultados = {o: orcamento(h, elevacoes) for o, h in ALTITUDES_M.items()}
    cores = {"LEO": "#0068a0", "GEO": "#a04419"}

    # Cada curva: (sufixo da legenda, chave do orçamento, traço)
    graficos = (
        (
            "snr_vs_elevacao.png",
            "SNR em função da elevação",
            "SNR (dB)",
            1,
            (
                (" – subida", "snr_sub", "--"),
                (" – descida", "snr_desc", ":"),
                (" – total", "snr_total", "-"),
            ),
        ),
        (
            "potencia_vs_elevacao.png",
            "Potência recebida em função da elevação",
            "Potência recebida (dBW)",
            1,
            ((" – subida", "pr_sub", "--"), (" – descida", "pr_desc", ":")),
        ),
        (
            "capacidade_vs_elevacao.png",
            "Capacidade de Shannon do enlace completo em função da elevação",
            "Capacidade máxima (Mbit/s)",
            1e6,
            (("", "cap_total", "-"),),
        ),
    )

    for arquivo, titulo, rotulo_y, divisor, curvas in graficos:
        fig, ax = plt.subplots(figsize=(8.2, 4.5), layout="constrained")
        ax.set_title(titulo, loc="left", pad=12, fontweight="bold")
        ax.set_xlabel("Elevação acima do horizonte (°)")
        ax.set_ylabel(rotulo_y)
        ax.set_xlim(elevacao_min, ELEVACAO_MAX_GRAUS)
        ax.set_xticks(range(ELEVACAO_MIN_GRAUS, ELEVACAO_MAX_GRAUS + 1, 10))
        ax.grid(axis="y", color="#d8dee6")
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
        ax.axvline(
            elev_graus, color="#6b7280", linewidth=1, linestyle=":",
            label=f"Referência: {elev_graus:g}°",
        )

        for orbita, r in resultados.items():
            for sufixo, chave, traco in curvas:
                valores = r[chave] / divisor
                ax.plot(
                    elevacoes, valores, traco, color=cores[orbita], linewidth=2.3,
                    label=orbita + sufixo,
                )
                valor_ref = np.interp(elev_graus, elevacoes, valores)
                ax.scatter(elev_graus, valor_ref, color=cores[orbita], s=22, zorder=3)

        if divisor != 1:  # capacidade: escala a partir de zero
            ax.set_ylim(bottom=0)
        ax.legend(loc="center right", facecolor="white", edgecolor="none",
                  framealpha=0.95, ncol=2, handlelength=3)
        fig.savefig(destino / arquivo, dpi=180, facecolor="white")
        plt.close(fig)


if __name__ == "__main__":
    for elevacao in (10, 30, 45, 60, 90):
        imprimir_tabela(elevacao)
    imprimir_resumo()
    gerar_figuras(Path(__file__).resolve().parents[1] / "figuras")
