"""Padrão visual comum a todas as figuras do projeto."""

from pathlib import Path

CORES = {"LEO": "#0068a0", "GEO": "#a04419"}
COR_SUBIDA = "#0068a0"
COR_DESCIDA = "#2e7d32"
COR_REFERENCIA = "#6b7280"
COR_GRADE = "#d8dee6"
TAMANHO = (8.2, 4.5)
DPI = 180


def novo_grafico(titulo, rotulo_x, rotulo_y):
    """Cria figura e eixo com título, rótulos, grade e bordas no padrão do projeto."""
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=TAMANHO, layout="constrained")
    ax.set_title(titulo, loc="left", pad=12, fontweight="bold")
    ax.set_xlabel(rotulo_x)
    ax.set_ylabel(rotulo_y)
    ax.grid(axis="y", color=COR_GRADE)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    return fig, ax


def pasta_da_elevacao(destino, elev_graus):
    """Pasta das figuras de uma elevação, para não sobrescrever as outras."""
    pasta = Path(destino) / f"{float(elev_graus):g}graus"
    pasta.mkdir(parents=True, exist_ok=True)
    return pasta


def salvar(fig, destino, arquivo):
    """Salva a figura em PNG dentro de destino e fecha a figura."""
    import matplotlib.pyplot as plt

    destino = Path(destino)
    destino.mkdir(parents=True, exist_ok=True)
    caminho = destino / arquivo
    fig.savefig(caminho, dpi=DPI, facecolor="white")
    plt.close(fig)
    return caminho
