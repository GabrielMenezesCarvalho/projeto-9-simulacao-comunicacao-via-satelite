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
    resultados_elevacao,
    tabela_elevacoes,
)
from .config import ALTITUDES_M, DESCIDA, ELEVACAO_MIN_GRAUS, SUBIDA

LEO = ALTITUDES_M["LEO"]


def teste_valores_da_tabela_5():
    """Os valores de 45° publicados no artigo (Tabelas 4 e 5)."""
    leo, geo = resultados_elevacao("LEO", 45), resultados_elevacao("GEO", 45)
    assert round(leo["atraso_fim_a_fim"] * 1e3, 2) == 5.00
    assert round(geo["atraso_fim_a_fim"] * 1e3, 2) == 249.58
    assert round(leo["snr_total"], 2) == 35.04
    assert round(geo["snr_total"], 2) == 1.07
    assert round(leo["cap_total"] / 1e6, 1) == 419.0
    assert round(leo["doppler_sub"] / 1e3, 1) == 230.7
    assert round(leo["duracao_acima"] / 60, 1) == 2.3


def teste_consistencia_com_doppler_py_em_10_graus():
    """Na elevação mínima, o Doppler e a duração devem coincidir com os do doppler.py."""
    for f in (SUBIDA.frequencia_hz, DESCIDA.frequencia_hz):
        maximo = np.max(np.abs(doppler.passagem(LEO, f)[3]))
        assert np.isclose(doppler_na_elevacao(LEO, ELEVACAO_MIN_GRAUS, f), maximo, rtol=5e-3)
    assert np.isclose(duracao_acima_de(LEO, ELEVACAO_MIN_GRAUS), doppler.duracao_passagem(LEO), rtol=1e-3)


def teste_doppler_nulo_no_zenite_e_decrescente():
    d = [doppler_na_elevacao(LEO, e, SUBIDA.frequencia_hz) for e in (10, 30, 45, 60, 90)]
    assert all(a > b for a, b in zip(d, d[1:]))
    assert abs(d[-1]) < 1e-6


def teste_ganho_com_elevacao_maior_no_leo():
    ganho = {o: resultados_elevacao(o, 60)["snr_total"] - resultados_elevacao(o, 30)["snr_total"]
             for o in ALTITUDES_M}
    assert round(ganho["LEO"], 2) == 3.99
    assert round(ganho["GEO"], 2) == 0.48


def teste_tabela_tem_uma_coluna_por_orbita_e_elevacao():
    cabecalho, linhas = tabela_elevacoes((30, 45, 60))
    assert cabecalho[2:] == ["LEO 30°", "LEO 45°", "LEO 60°", "GEO 30°", "GEO 45°", "GEO 60°"]
    assert all(len(linha) == len(cabecalho) for linha in linhas)


if __name__ == "__main__":
    testes = [f for nome, f in sorted(globals().items()) if nome.startswith("teste_")]
    for teste in testes:
        teste()
        print(f"ok  {teste.__name__}")
    print(f"\n{len(testes)} testes passaram.")
