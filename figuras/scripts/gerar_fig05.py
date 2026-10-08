#!/usr/bin/env python3
"""
Gera a Figura 5 (HuBERT x AV-HuBERT) em formato vetorial (PDF).

Substitui o PNG rasterizado anterior (1875x1518 px), que perdia nitidez ao
ser ampliado na página. A saída em PDF é vetorial: o texto e os traços
permanecem nítidos em qualquer escala de impressão.

Uso:
    python figuras/scripts/gerar_fig05.py

Saída:
    figuras/fig05_avhubert.pdf
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
from matplotlib.lines import Line2D

# --------------------------------------------------------------------------
# Fonte: Liberation Sans é metricamente compatível com Arial, usada no corpo
# do texto. O PDF embute a fonte, de modo que a figura não depende do sistema.
# --------------------------------------------------------------------------
plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Liberation Sans", "Arial", "DejaVu Sans"]
plt.rcParams["pdf.fonttype"] = 42  # TrueType embutida, não Type 3

# Paleta -------------------------------------------------------------------
AZUL = ("#cfe2f3", "#3d85c6")
VERDE = ("#d9ead3", "#6aa84f")
AMARELO = ("#fff2cc", "#bf9000")
LARANJA = ("#fce5cd", "#e69138")
ROXO = ("#e6d7f2", "#8e7cc3")

# 1 unidade de dado = 1 ponto tipográfico, o que torna os tamanhos de fonte
# abaixo diretamente comparáveis às dimensões das caixas.
W, H = 1875.0, 1518.0  # sistema de coordenadas herdado da figura original
LW = 2.6               # espessura das bordas
FS = 27                # corpo do texto nas caixas
FS_TIT = 46            # títulos dos painéis
FS_LAB = 25            # rótulos soltos sobre as setas

fig = plt.figure(figsize=(W / 72.0, H / 72.0))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(H, 0)      # y invertido: origem no canto superior esquerdo
ax.axis("off")
ax.set_aspect("equal")


def caixa(cx, cy, w, h, texto, cor, redonda=True):
    """Desenha uma caixa centrada em (cx, cy) com o texto dentro."""
    face, edge = cor
    estilo = f"round,pad=0,rounding_size={min(w, h) * 0.45:.1f}" if redonda else "square,pad=0"
    ax.add_patch(
        FancyBboxPatch(
            (cx - w / 2, cy - h / 2), w, h,
            boxstyle=estilo,
            facecolor=face, edgecolor=edge, linewidth=LW,
            mutation_aspect=1, zorder=2,
        )
    )
    ax.text(cx, cy, texto, ha="center", va="center",
            fontsize=FS, color="#1a1a1a", zorder=3, linespacing=1.35)


def seta(pontos, ponta=True):
    """Liga uma sequência de pontos com segmentos ortogonais."""
    xs = [p[0] for p in pontos]
    ys = [p[1] for p in pontos]
    ax.add_line(Line2D(xs, ys, color="#1a1a1a", linewidth=LW,
                       solid_capstyle="round", zorder=1))
    if ponta:
        (x0, y0), (x1, y1) = pontos[-2], pontos[-1]
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                    arrowprops=dict(arrowstyle="-|>", color="#1a1a1a",
                                    linewidth=LW, mutation_scale=30),
                    zorder=1)


def rotulo(x, y, texto, ha="center"):
    ax.text(x, y, texto, ha=ha, va="center", fontsize=FS_LAB,
            color="#1a1a1a", zorder=3, linespacing=1.35)


# Moldura externa ----------------------------------------------------------
ax.add_patch(Rectangle((8, 8), W - 16, H - 16, fill=False,
                       edgecolor="#444444", linewidth=2.0, zorder=0))

# ==========================================================================
# (a) HuBERT -- somente áudio
# ==========================================================================
ax.text(W / 2, 88, "(a) HuBERT (Audio-Only SSL)", ha="center", va="center",
        fontsize=FS_TIT, fontweight="bold", color="#1a1a1a")

caixa(312, 325, 150, 90, "Audio Input\n(Waveform)", AZUL, redonda=False)
caixa(535, 325, 198, 86, "Audio Feature\nExtractor (CNN)", AZUL)
caixa(805, 325, 160, 86, "Transformer\nEncoder", AMARELO)
caixa(1105, 220, 120, 78, "Masking", AMARELO)
caixa(1325, 393, 162, 90, "Prediction\nHead", AMARELO)
caixa(1605, 393, 205, 90, "Predicted Units", ROXO, redonda=False)
caixa(805, 602, 160, 86, "K-Means\nClustering", AMARELO)
caixa(1105, 602, 202, 86, "Target Discrete\nUnits (Labels)", AMARELO)

seta([(387, 325), (432, 325)])
seta([(634, 325), (725, 325)])
seta([(885, 325), (966, 325), (966, 220), (1045, 220)])
seta([(1165, 220), (1325, 220), (1325, 348)])
seta([(1406, 393), (1502, 393)])
seta([(805, 368), (805, 559)])
seta([(885, 602), (1014, 602)])
seta([(1206, 602), (1325, 602), (1325, 438)])

rotulo(718, 460, "Features from\nprevious iterations\nor MFCCs")
rotulo(1413, 546, "Loss Calculation", ha="left")

# ==========================================================================
# (b) AV-HuBERT -- áudio + vídeo
# ==========================================================================
ax.text(W / 2, 793, "(b) AV-HuBERT (Audio-Visual SSL)", ha="center",
        va="center", fontsize=FS_TIT, fontweight="bold", color="#1a1a1a")

caixa(134, 932, 160, 108, "Audio Input\n(Waveform)", AZUL, redonda=False)
caixa(425, 932, 162, 98, "Audio FE\n(CNN)", AZUL)
caixa(134, 1374, 160, 108, "Video Input\n(Lip region)", VERDE, redonda=False)
caixa(425, 1374, 162, 98, "Video FE\n(ResNet)", VERDE)
caixa(700, 1133, 262, 94, "Fusion\n(e.g. Merge/Concat)", LARANJA)
caixa(968, 1133, 192, 94, "Transformer\nEncoder", AMARELO)
caixa(1245, 930, 205, 94, "Masking &\nModality Dropout", LARANJA)
caixa(1510, 1117, 158, 94, "Prediction\nHead", AMARELO)
caixa(1727, 1117, 198, 94, "Predicted Units", ROXO, redonda=False)
caixa(968, 1370, 155, 98, "K-Means\nClustering", AMARELO)
caixa(1258, 1370, 268, 98, "Target Discrete Units\n(From Clustering)", AMARELO)

seta([(214, 932), (344, 932)])
seta([(214, 1374), (344, 1374)])
# as duas modalidades descem/sobem até a altura da fusão
seta([(506, 932), (548, 932), (548, 1133)], ponta=False)
seta([(506, 1374), (548, 1374), (548, 1133)], ponta=False)
seta([(548, 1133), (569, 1133)])
seta([(831, 1133), (870, 1133)])
seta([(1064, 1133), (1108, 1133), (1108, 930), (1140, 930)])
seta([(1348, 930), (1410, 930), (1410, 1117), (1429, 1117)])
seta([(1591, 1117), (1626, 1117)])
seta([(968, 1180), (968, 1319)])
seta([(1046, 1370), (1122, 1370)])
seta([(1392, 1370), (1410, 1370), (1410, 1117)], ponta=False)

rotulo(1438, 1270, "Loss Calculation", ha="left")

# --------------------------------------------------------------------------
destino = Path(__file__).resolve().parents[1] / "fig05_avhubert.pdf"
fig.savefig(destino, format="pdf")
print(f"Figura vetorial gravada em: {destino}")
