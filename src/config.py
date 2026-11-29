"""Constantes e parâmetros didáticos compartilhados pela simulação."""

from dataclasses import dataclass

RAIO_TERRA_M = 6_371_000
VELOCIDADE_LUZ_M_S = 299_792_458
BOLTZMANN_J_K = 1.380649e-23
MU_TERRA_M3_S2 = 3.986e14

ALTITUDES_M = {
    "LEO": 550_000,
    "GEO": 35_786_000,
}

ELEVACAO_MIN_GRAUS = 10
ELEVACAO_MAX_GRAUS = 90
ELEVACAO_REFERENCIA_GRAUS = 30


@dataclass(frozen=True)
class ParametrosTrecho:
    frequencia_hz: float
    potencia_w: float
    ganho_tx_dbi: float
    ganho_rx_dbi: float
    temperatura_ruido_k: float
    banda_hz: float
    outras_perdas_db: float


SUBIDA = ParametrosTrecho(
    frequencia_hz=14e9,
    potencia_w=50,
    ganho_tx_dbi=45,
    ganho_rx_dbi=30,
    temperatura_ruido_k=500,
    banda_hz=36e6,
    outras_perdas_db=2,
)

DESCIDA = ParametrosTrecho(
    frequencia_hz=12e9,
    potencia_w=20,
    ganho_tx_dbi=30,
    ganho_rx_dbi=35,
    temperatura_ruido_k=150,
    banda_hz=36e6,
    outras_perdas_db=2,
)
