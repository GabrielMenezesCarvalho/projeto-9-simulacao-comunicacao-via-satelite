# Projeto 9 — Simulação de comunicação via satélite

**Disciplina:** Princípios de Telecomunicações
**Tema:** comparação entre satélites de órbita baixa (LEO) e geoestacionários (GEO) num enlace estação terrestre → satélite → estação terrestre.

## Resumo

Este projeto simula em Python um enlace de comunicação entre duas estações terrestres que se comunicam por meio de um satélite transparente. Para um satélite LEO a 550 km e um satélite GEO a 35.786 km de altitude, calculamos a distância, o atraso de propagação, a perda de espaço livre, a potência recebida, a relação sinal/ruído (SNR), a capacidade de Shannon e o efeito Doppler. Os resultados mostram que o GEO tem atraso cerca de 39 vezes maior e perda de espaço livre cerca de 32 dB maior que o LEO. Em contrapartida, o LEO impõe desvios Doppler de até ±275 kHz e fica visível por apenas cerca de 8 minutos a cada passagem. A perda de espaço livre cresce 6 dB cada vez que a frequência dobra, independentemente da órbita.

## 1. Objetivo e perguntas do experimento

Simular o enlace abaixo e comparar as órbitas LEO e GEO:

```
ESTAÇÃO TERRESTRE  ──subida (14 GHz)──▶  SATÉLITE  ──descida (12 GHz)──▶  ESTAÇÃO TERRESTRE
```

1. Qual órbita apresenta maior atraso?
2. Qual órbita apresenta maior perda de espaço livre?
3. Como a frequência influencia a perda?

## 2. Conceitos

- **Satélite GEO (geoestacionário):** órbita a 35.786 km sobre o equador, com período igual ao da rotação da Terra. Fica parado em relação à estação, então a antena não precisa rastreá-lo e não há Doppler, mas a distância gera grande atraso e grande perda.
- **Satélite LEO (órbita baixa):** órbita entre cerca de 500 e 2.000 km. Fica perto da Terra, o que reduz atraso e perda, mas se move rápido em relação à estação: cada satélite fica visível só por alguns minutos, e uma cobertura contínua exige constelações com muitos satélites.
- **Internet via satélite:** acesso à internet em que o satélite faz a ligação entre o usuário e uma estação conectada à rede terrestre. Serviços GEO tradicionais sofrem com o atraso alto; constelações LEO, como a Starlink, chegam a latências próximas às das redes terrestres.
- **Redes não terrestres (NTN):** integração de satélites e plataformas aéreas às redes móveis terrestres, padronizada pelo 3GPP a partir do 5G (Release 17). O objetivo é levar cobertura a regiões remotas, oceanos e aeronaves. Para isso, os terminais precisam tolerar o atraso (no GEO) e compensar o Doppler (no LEO).

## 3. Metodologia

### Modelo

- Órbitas circulares, Terra esférica de raio 6.371 km e sem rotação.
- Satélite transparente (*bent-pipe*): apenas amplifica e retransmite o sinal.
- Propagação em espaço livre, sem atmosfera, chuva ou refração.
- As duas estações veem o satélite com a mesma elevação, variada de 10° a 90°. A referência é 30°.
- LEO e GEO usam os mesmos parâmetros de enlace, para que a diferença entre as órbitas venha só da distância.

### Parâmetros do enlace

| Parâmetro | Subida | Descida |
|---|---|---|
| Frequência | 14 GHz | 12 GHz |
| Potência transmitida | 50 W | 20 W |
| Ganho da antena transmissora | 45 dBi | 30 dBi |
| Ganho da antena receptora | 30 dBi | 35 dBi |
| Temperatura de ruído | 500 K | 150 K |
| Largura de banda | 36 MHz | 36 MHz |
| Outras perdas | 2 dB | 2 dB |

### Equações

| Grandeza | Equação |
|---|---|
| Distância estação–satélite | $d = \sqrt{(R+h)^2 - (R\cos E)^2} - R\sin E$ |
| Atraso por trecho | $\tau = d / c$ |
| Perda de espaço livre | $L = 20\log_{10}(4\pi d f / c)$ |
| Potência recebida | $P_r = P_t + G_t + G_r - L - L_o$ (dB) |
| SNR por trecho | $SNR = P_r - 10\log_{10}(kTB)$ |
| SNR do enlace completo | $1/SNR = 1/SNR_{sub} + 1/SNR_{desc}$ (linear) |
| Capacidade de Shannon | $C = B\log_2(1 + SNR)$ |
| Desvio Doppler | $\Delta f = -(f/c)\,\mathrm{d}d/\mathrm{d}t$ |

Aqui $R$ é o raio da Terra, $h$ a altitude do satélite e $E$ a elevação.

### Ferramentas

Python 3 com NumPy, para os cálculos vetorizados, e Matplotlib, para as figuras. O código é modular: cada grandeza física fica num arquivo próprio, e o `main.py` integra os resultados.

## 4. Resultados

### Comparação LEO × GEO (elevação de 30°)

| Grandeza | LEO (550 km) | GEO (35.786 km) |
|---|---|---|
| Distância estação–satélite | 993 km | 38.609 km |
| Atraso por trecho | 3,31 ms | 128,79 ms |
| Atraso estação → satélite → estação | 6,62 ms | 257,57 ms |
| Atraso de ida e volta (RTT) | 13,25 ms | 515,14 ms |
| Perda na subida (14 GHz) | 175,31 dB | 207,10 dB |
| Perda na descida (12 GHz) | 173,97 dB | 205,77 dB |
| Potência recebida na descida | −97,96 dBW | −129,75 dBW |
| SNR total | 32,59 dB | 0,80 dB |
| Capacidade de Shannon total | 389,8 Mbit/s | 41,0 Mbit/s |
| Doppler máximo na descida | ±275,4 kHz | 0 |
| Duração da passagem (elevação ≥ 10°) | 7,9 min | contínua |

### Efeito da elevação

| Elevação | Atraso fim a fim LEO | Atraso fim a fim GEO | SNR total LEO | SNR total GEO |
|---|---|---|---|---|
| 10° | 12,11 ms | 270,73 ms | 27,35 dB | 0,36 dB |
| 30° | 6,62 ms | 257,57 ms | 32,59 dB | 0,80 dB |
| 60° | 4,18 ms | 243,63 ms | 36,59 dB | 1,28 dB |
| 90° | 3,67 ms | 238,74 ms | 37,72 dB | 1,46 dB |

No LEO, a distância varia muito com a elevação (de 550 a 1.815 km), e por isso o SNR melhora cerca de 10 dB entre o horizonte e o zênite. No GEO, a variação é pequena (cerca de 1 dB), porque a distância muda apenas 13%.

### Comparação entre 30°, 60° e 90°

| Grandeza | LEO 30° | LEO 60° | LEO 90° | GEO 30° | GEO 60° | GEO 90° |
|---|---|---|---|---|---|---|
| SNR total | 32,59 dB | 36,59 dB | 37,72 dB | 0,80 dB | 1,28 dB | 1,46 dB |
| Capacidade de Shannon | 389,8 Mbit/s | 437,5 Mbit/s | 451,1 Mbit/s | 41,0 Mbit/s | 44,2 Mbit/s | 45,4 Mbit/s |
| Doppler na elevação, subida | ±282,5 kHz | ±163,1 kHz | 0 | 0 | 0 | 0 |
| Passagem com elevação ≥ E | 3,8 min | 1,4 min | 0 (só no zênite) | contínua | contínua | contínua |

Subir de 30° para 90° melhora o SNR do LEO em 5,13 dB, contra 0,66 dB no GEO. Em troca, a parte útil da passagem LEO encolhe: 3,8 min acima de 30°, 1,4 min acima de 60°, e 90° só é atingido no instante do zênite. A tabela completa fica em `resultados/tabela_elevacoes_30_60_90graus.csv`.

![Comparação entre elevações](figuras/comparacao_elevacoes.png)

### Figuras

As figuras abaixo são as de 30°. As de 60° e 90° ficam em `figuras/60graus/` e `figuras/90graus/`, com os mesmos nomes. Cada execução grava na pasta da elevação escolhida e não apaga as outras.

| | |
|---|---|
| ![Distância × elevação](figuras/30graus/distancia_vs_elevacao.png) | ![Atraso × elevação](figuras/30graus/atraso_vs_elevacao.png) |
| ![Perda × frequência](figuras/30graus/perda_frequencia.png) | ![Potência recebida × elevação](figuras/30graus/potencia_vs_elevacao.png) |
| ![SNR × elevação](figuras/30graus/snr_vs_elevacao.png) | ![Capacidade × elevação](figuras/30graus/capacidade_vs_elevacao.png) |
| ![Doppler × tempo](figuras/30graus/doppler_vs_tempo.png) | |

## 5. Respostas e conclusões

1. **Maior atraso: GEO.** Um sinal leva 257,6 ms de uma estação à outra via GEO, contra 6,6 ms via LEO, cerca de 39 vezes mais. Aplicações interativas, como chamadas de voz, jogos e o controle de congestionamento do TCP, sentem esse atraso; o LEO fica próximo das redes terrestres.
2. **Maior perda de espaço livre: GEO.** A perda é 31,8 dB maior, o que corresponde a $20\log_{10}(d_{GEO}/d_{LEO})$, ou seja, o sinal chega cerca de 1.500 vezes mais fraco. Com os mesmos equipamentos, o SNR total cai de 32,6 dB (LEO) para 0,8 dB (GEO), e a capacidade cai cerca de 9,5 vezes. Por isso, sistemas GEO reais usam antenas maiores e mais potência.
3. **Efeito da frequência:** a perda cresce com $20\log_{10} f$. Dobrar a frequência soma 6,02 dB, e ir de 1 para 30 GHz soma 29,5 dB, igualmente para LEO e GEO. Frequências mais altas oferecem mais banda, mas exigem antenas mais diretivas para compensar a perda.

Em resumo, o LEO vence em atraso, perda e capacidade, mas cobra seu preço na mobilidade: Doppler de centenas de kHz que o receptor precisa compensar, passagens de poucos minutos e a necessidade de constelações grandes. O GEO oferece cobertura contínua e fixa com um único satélite, ao custo de alto atraso e de um orçamento de enlace mais apertado. As duas órbitas se complementam na integração entre redes terrestres e não terrestres.

### Limitações

Não foram modelados a rotação da Terra, a atenuação atmosférica e por chuva, a refração nem a compensação de Doppler, que foi apenas quantificada. A passagem LEO simulada passa pelo zênite da estação.

## 6. Como executar

Na raiz do repositório:

```bash
pip install -r requirements.txt
python -m src.main                 # tabela LEO × GEO a 30°, respostas, CSV e figuras
python -m src.main --elevacao 60   # mesma análise a 60°
python -m src.main --elevacao 90   # mesma análise a 90°
python -m src.comparacao_elevacoes # 30°, 60° e 90° lado a lado (Tabela 5 e Figura 7 do artigo)
python -m src.testes_comparacao    # testes da comparação entre elevações
```

Cada módulo também roda sozinho (`python -m src.orbita`, `src.propagacao`, `src.enlace` ou `src.doppler`), gerando apenas as próprias figuras.

### Site de visualização

Na raiz do repositório, com as figuras já geradas:

```bash
python web/servir.py
```

O terminal mostra o link de acesso, `http://127.0.0.1:8765/web/index.html`. Os modos 30°, 60° e 90° mostram os resultados e as figuras daquela elevação. **Comparar** coloca as três lado a lado. **Elevação** calcula qualquer ângulo de 10° a 90°. Encerre o servidor com Ctrl+C.

## 7. Estrutura do repositório

| Arquivo | Conteúdo |
|---|---|
| `src/config.py` | Constantes físicas, altitudes e parâmetros do enlace |
| `src/orbita.py` | Distância e atraso × elevação |
| `src/propagacao.py` | Perda de espaço livre × frequência |
| `src/enlace.py` | Potência recebida, SNR e capacidade |
| `src/doppler.py` | Elevação e Doppler × tempo numa passagem LEO |
| `src/testes_doppler.py` | Testes do módulo Doppler |
| `src/comparacao_elevacoes.py` | Comparação LEO × GEO entre 30°, 60° e 90° (Tabela 5 e Figura 7 do artigo) |
| `src/testes_comparacao.py` | Testes da comparação entre elevações |
| `src/main.py` | Integração, tabela LEO × GEO e geração das figuras |
| `src/graficos.py` | Padrão visual das figuras |
| `web/` | Site para ver 30°, 60° e 90°, comparar os três e variar a elevação de 10° a 90° |
| `figuras/` | Figuras por elevação (`30graus/`, `60graus/`, `90graus/`) e `comparacao_elevacoes.png` |
| `resultados/` | Tabelas LEO × GEO em CSV, por elevação e na comparação entre elevações |
| `artigo/` | Artigo científico |
