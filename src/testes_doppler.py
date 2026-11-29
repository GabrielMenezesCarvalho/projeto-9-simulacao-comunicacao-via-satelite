"""Testes do módulo Doppler contra os valores de conferência do projeto."""

import numpy as np

from .config import ALTITUDES_M, DESCIDA, SUBIDA
from .doppler import duracao_passagem, passagem
from .orbita import distancia

H_LEO = ALTITUDES_M["LEO"]


def test_duracao_passagem_leo():
    dur_min = duracao_passagem(H_LEO) / 60
    assert abs(dur_min - 7.9) < 0.1, dur_min


def test_elevacao_nas_bordas_e_90_no_zenite():
    tempo, elev, _, _ = passagem(H_LEO, DESCIDA.frequencia_hz)
    assert abs(elev[0] - 10) < 1e-3
    assert abs(elev[-1] - 10) < 1e-3
    assert elev[len(elev) // 2] > 89.999


def test_doppler_zero_no_zenite():
    tempo, _, _, desvio = passagem(H_LEO, DESCIDA.frequencia_hz)
    assert abs(desvio[len(desvio) // 2]) < 1e-6


def test_pico_doppler_descida_12ghz():
    _, _, _, desvio = passagem(H_LEO, DESCIDA.frequencia_hz)
    pico_khz = np.max(np.abs(desvio)) / 1_000
    assert 270 <= pico_khz <= 280, pico_khz


def test_sinal_aproximacao_positivo_afastamento_negativo():
    tempo, _, _, desvio = passagem(H_LEO, DESCIDA.frequencia_hz)
    assert desvio[tempo < -1e-9].mean() > 0
    assert desvio[tempo > 1e-9].mean() < 0


def test_distancia_consistente_com_orbita():
    tempo, elev, dist, _ = passagem(H_LEO, DESCIDA.frequencia_hz)
    assert np.allclose(dist, distancia(H_LEO, elev), rtol=1e-6)


def test_doppler_proporcional_a_frequencia():
    _, _, _, desvio_sub = passagem(H_LEO, SUBIDA.frequencia_hz)
    _, _, _, desvio_desc = passagem(H_LEO, DESCIDA.frequencia_hz)
    razao = np.max(np.abs(desvio_sub)) / np.max(np.abs(desvio_desc))
    assert abs(razao - SUBIDA.frequencia_hz / DESCIDA.frequencia_hz) < 1e-9


if __name__ == "__main__":
    for nome, funcao in list(globals().items()):
        if nome.startswith("test_") and callable(funcao):
            funcao()
            print(f"OK  {nome}")