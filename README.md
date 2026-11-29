# projeto-9-simulacao-comunicacao-via-satelite
Simulação em Python de um enlace entre duas estações terrestres via satélite, com comparação entre órbitas LEO e GEO.


## Módulo Doppler (efeito Doppler numa passagem LEO)

Este módulo calcula o desvio Doppler de um enlace entre uma estação terrestre e um satélite LEO a 550 km de altitude, durante uma passagem por cima da estação. Ele usa as constantes e a geometria definidas em `src/config.py` e `src/orbita.py`

### Hipóteses

- Órbita circular.
- Terra esférica, sem rotação.
- Satélite transparente (apenas repete o sinal).
- Elevação mínima de 10°, com passagem simétrica em torno do zênite (t = 0).

### Estrutura

| Arquivo | Conteúdo |
|---|---|
| `src/doppler.py` | Funções de cálculo da passagem e geração do gráfico |
| `src/testes_doppler.py` | Testes contra os valores de conferência do projeto |
| `figuras/doppler_vs_tempo.png` | Gráfico de Doppler × tempo, gerado pelo código |

### Funções principais

- `passagem(h, f)`: retorna quatro arrays (tempo em s, elevação em graus, distância em m e desvio Doppler em Hz). `h` é a altitude em metros e `f` a frequência em Hz. O desvio é positivo quando o satélite se aproxima da estação.
- `duracao_passagem(h)`: duração da passagem acima da elevação mínima, em segundos.
- `gerar_figuras(destino)`: salva o gráfico de Doppler × tempo para subida e descida, com a elevação em linha pontilhada.

### Como executar

Na raiz do repositório, com o ambiente virtual ativo:

```bash
pip install numpy scipy matplotlib
python -m src.testes_doppler
python -m src.doppler
```

O primeiro comando roda os testes. O segundo gera a figura em `figuras/`.

### Limitações

- Não modela o GEO: sem movimento relativo à estação, o desvio é zero por definição.
- Não inclui rotação da Terra, atmosfera nem refração.
- A compensação de frequência não é implementada; o módulo apenas quantifica o desvio que o receptor precisa corrigir.
