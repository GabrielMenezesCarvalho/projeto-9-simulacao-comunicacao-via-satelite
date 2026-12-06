"""Testes do módulo de comparação entre elevações.

Uso, na raiz do repositório:
    python -m src.testes_comparacao
    (ou: python -m pytest src/testes_comparacao.py)
"""

import numpy as np

from . import doppler
from .comparacao_elevacoes import (
    doppler_na_elevacao,
    duracao_acima_de,
    nome_figura,
    resultados_elevacao,
    tabela_elevacoes,
    titulo_figura,
)
from .config import ALTITUDES_M, ELEVACAO_MIN_GRAUS, SUBIDA

LEO = ALTITUDES_M["LEO"]


def teste_valores_da_tabela_5():
    """Valores publicados no artigo (Tabela 5) para 30°, 60° e 90°."""
    esperado = {
        # elevação: (atraso LEO ms, atraso GEO ms, SNR LEO dB, SNR GEO dB, cap LEO Mbit/s, Doppler subida kHz, passagem min)
        30: (6.62, 257.57, 32.59, 0.80, 389.8, 282.5, 3.8),
        60: (4.18, 243.63, 36.59, 1.28, 437.5, 163.1, 1.4),
        90: (3.67, 238.74, 37.72, 1.46, 451.1, 0.0, 0.0),
    }
    for e, (at_l, at_g, snr_l, snr_g, cap_l, dop, dur) in esperado.items():
        leo, geo = resultados_elevacao("LEO", e), resultados_elevacao("GEO", e)
        assert round(leo["atraso_fim_a_fim"] * 1e3, 2) == at_l
        assert round(geo["atraso_fim_a_fim"] * 1e3, 2) == at_g
        assert round(leo["snr_total"], 2) == snr_l
        assert round(geo["snr_total"], 2) == snr_g
        assert round(leo["cap_total"] / 1e6, 1) == cap_l
        assert round(leo["doppler_sub"] / 1e3, 1) == dop
        assert round(leo["duracao_acima"] / 60, 1) == dur


def teste_consistencia_com_a_passagem_completa():
    """Doppler e duração em 30° e 60° conferem com a passagem completa (elevação ≥ 10°)."""
    tempo, elevacao, _, desvio = doppler.passagem(LEO, SUBIDA.frequencia_hz, ELEVACAO_MIN_GRAUS, 20001)
    for e in (30, 60):
        i = np.argmin(np.abs(elevacao[: len(elevacao) // 2] - e))  # lado da aproximação
        assert np.isclose(doppler_na_elevacao(LEO, e, SUBIDA.frequencia_hz), abs(desvio[i]), rtol=2e-3)
        acima = tempo[elevacao >= e]
        assert np.isclose(duracao_acima_de(LEO, e), acima[-1] - acima[0], rtol=2e-3)


def teste_doppler_decresce_e_e_nulo_no_zenite():
    d = [doppler_na_elevacao(LEO, e, SUBIDA.frequencia_hz) for e in (10, 30, 60, 90)]
    assert all(a > b for a, b in zip(d, d[1:]))
    assert abs(d[-1]) < 1e-6
    assert duracao_acima_de(LEO, 90) < 1e-6


def teste_ganho_com_elevacao_maior_no_leo():
    ganho = {o: resultados_elevacao(o, 90)["snr_total"] - resultados_elevacao(o, 30)["snr_total"]
             for o in ALTITUDES_M}
    assert round(ganho["LEO"], 2) == 5.13
    assert round(ganho["GEO"], 2) == 0.66


def teste_tabela_tem_uma_coluna_por_orbita_e_elevacao():
    cabecalho, linhas = tabela_elevacoes((30, 60, 90))
    assert cabecalho[2:] == ["LEO 30°", "LEO 60°", "LEO 90°", "GEO 30°", "GEO 60°", "GEO 90°"]
    assert all(len(linha) == len(cabecalho) for linha in linhas)


def teste_titulo_da_figura():
    assert titulo_figura((30,)) == "Comparação na elevação de 30°"
    assert titulo_figura((30, 60, 90)) == "Comparação entre as elevações de 30°, 60° e 90°"


def teste_nome_da_figura_nao_sobrescreve_a_padrao():
    assert nome_figura((30, 60, 90)) == "comparacao_elevacoes.png"
    assert nome_figura((30, 45, 60, 90)) == "comparacao_elevacoes_30_45_60_90graus.png"


if __name__ == "__main__":
    testes = [f for nome, f in sorted(globals().items()) if nome.startswith("teste_")]
    for teste in testes:
        teste()
        print(f"ok  {teste.__name__}")
    print(f"\n{len(testes)} testes passaram.")
