#!/usr/bin/env python3
"""
Gera as figuras de dados dos Capítulos 5 e 6 da dissertação.

Uso:
    python figuras/scripts/gerar_graficos.py

Saída: figuras/fig12_*.pdf ... fig16_*.pdf (vetorial) e .png (300 dpi).

Fontes dos dados
----------------
- Survey: notas/dados/survey_respostas.csv (exportação do Google Forms,
  80 respostas coletadas entre 22 e 27/07/2026).
- Métricas objetivas: medição controlada de 01/08/2026, em
  av2av/_relatorio_dissertacao/asr_bleu_results.json e syncnet_run.log.
  Transcritas abaixo como constantes por serem poucos valores; a
  procedência de cada uma está anotada.
"""

import csv
import os
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter

# Números em português: separador decimal por vírgula nos eixos.
VIRGULA = FuncFormatter(lambda v, _: f"{v:g}".replace(".", ","))

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CSV = os.path.join(RAIZ, "notas", "dados", "survey_respostas.csv")
SAIDA = os.path.join(RAIZ, "figuras")

plt.rcParams.update({
    "font.size": 9,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.dpi": 300,
    "savefig.bbox": "tight",
})

CINZA = "#666666"
VERMELHO = "#c0392b"
AZUL = "#2c5f8a"

# --- métricas objetivas (01/08/2026) -----------------------------------
ASR_BLEU = {"Vídeo 1": 49.40, "Vídeo 2": 21.36, "Vídeo 3": 7.12, "Vídeo 4": 19.73}
LSE_D = {"base": [10.371, 7.935, 8.477, 7.654], "ajust": [10.148, 7.705, 8.346, 8.005]}
LSE_C = {"base": [3.803, 6.643, 5.193, 6.506], "ajust": [3.999, 6.948, 5.602, 6.178]}
# Vídeos 1 e 3 têm áudio bit a bit idêntico entre as condições (md5 das
# faixas extraídas); a diferença medida neles é ruído do renderizador.
IDENTICOS = [0, 2]

# --- configuração de treinamento ---------------------------------------
LR_PICO, WARMUP, HORIZONTE, PARADA = 1e-4, 3000, 50000, 113

DIMS = ["Naturalidade da voz", "Preservação de tom e emoção",
        "Clareza da pronúncia", "Sincronia"]


def salvar(fig, nome, tight=True):
    kw = {"bbox_inches": "tight"} if tight else {}
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(SAIDA, f"{nome}.{ext}"), **kw)
    plt.close(fig)
    print(f"  gerado: {nome}.pdf / .png")


def ler_survey():
    with open(CSV, encoding="utf-8") as f:
        linhas = list(csv.reader(f))
    return linhas[1:]


def notas(dados, bloco, dim):
    """Notas de um vídeo (bloco 0..3) numa dimensão (0..3)."""
    c = 3 + bloco * 4 + dim
    return [int(r[c]) for r in dados if r[c].strip().isdigit()]


# =======================================================================
def fig_curva_lr():
    """Escalonamento da taxa de aprendizado e ponto de encerramento."""
    x = np.linspace(0, HORIZONTE, 4000)
    y = np.where(x <= WARMUP, LR_PICO * x / WARMUP,
                 LR_PICO * (HORIZONTE - x) / (HORIZONTE - WARMUP))

    fig, ax = plt.subplots(figsize=(6.8, 3.8))
    fig.subplots_adjust(top=0.92, bottom=0.30)
    ax.plot(x, y, color=AZUL, lw=1.6)
    ax.axvline(PARADA, color=VERMELHO, ls="--", lw=1.2)
    ax.annotate("fim do treinamento:\n113 atualizações",
                xy=(PARADA, LR_PICO * 0.04), xytext=(5200, LR_PICO * 0.24),
                color=VERMELHO, fontsize=8,
                arrowprops=dict(arrowstyle="->", color=VERMELHO, lw=1,
                                connectionstyle="arc3,rad=-0.25"))

    ax.set_xlabel("atualizações de gradiente")
    ax.set_ylabel("taxa de aprendizado ($\\times 10^{-4}$)")
    ax.set_xlim(0, HORIZONTE)
    ax.set_ylim(0, LR_PICO * 1.12)
    ax.set_xticks([0, 10000, 20000, 30000, 40000, 50000])
    ax.set_xticklabels(["0", "10.000", "20.000", "30.000", "40.000", "50.000"])
    ax.set_yticks([0, 0.25e-4, 0.5e-4, 0.75e-4, 1.0e-4])
    ax.set_yticklabels(["0", "0,25", "0,50", "0,75", "1,00"])
    ax.set_title("Escalonamento da taxa de aprendizado e ponto de encerramento",
                 fontsize=10)

    ins = ax.inset_axes([0.42, 0.30, 0.44, 0.44], zorder=5)
    ins.set_facecolor("white")
    ins.patch.set_alpha(1.0)
    for lado in ("top", "right"):
        ins.spines[lado].set_visible(True)
        ins.spines[lado].set_color("#bbbbbb")
    xi = np.linspace(0, WARMUP, 500)
    ins.plot(xi, LR_PICO * xi / WARMUP, color=AZUL, lw=1.4)
    ins.axvline(PARADA, color=VERMELHO, ls="--", lw=1.2)
    ins.fill_between([0, PARADA], 0, LR_PICO, color=VERMELHO, alpha=0.12)
    ins.set_xlim(0, WARMUP)
    ins.set_ylim(0, LR_PICO)
    ins.set_xticks([0, 1000, 2000, 3000])
    ins.set_xticklabels(["0", "1.000", "2.000", "3.000"], fontsize=6)
    ins.set_yticks([0, LR_PICO])
    ins.set_yticklabels(["0", "1,00"], fontsize=6)
    ins.set_title("ampliação: fase de aquecimento", fontsize=7)
    ins.annotate("113", xy=(PARADA, LR_PICO * 0.5), xytext=(520, LR_PICO * 0.62),
                 color=VERMELHO, fontsize=6.5,
                 arrowprops=dict(arrowstyle="->", color=VERMELHO, lw=0.7))

    fig.text(0.5, 0.03,
             "O treinamento encerrou-se dentro dos primeiros 4% da fase de "
             "aquecimento;\na taxa de aprendizado nunca atingiu o valor de pico "
             "configurado.",
             ha="center", va="bottom", fontsize=7.5, color="#444444")
    salvar(fig, "fig12_curva_lr", tight=False)


# =======================================================================
def fig_efeito_vs_ruido():
    """Efeito medido contra o piso de ruído do renderizador."""
    fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.3))
    fig.subplots_adjust(top=0.76, bottom=0.30, wspace=0.85)
    for ax, (nome, d) in zip(axes, [("LSE-D", LSE_D), ("LSE-C", LSE_C)]):
        efeito = abs(np.mean(d["base"]) - np.mean(d["ajust"]))
        ruidos = [(f"ruído medido\n(vídeo {i+1}, áudio idêntico)",
                   abs(d["base"][i] - d["ajust"][i])) for i in IDENTICOS]
        ruidos.sort(key=lambda t: t[1])

        rot = ["diferença média\nentre condições"] + [r[0] for r in ruidos]
        val = [efeito] + [r[1] for r in ruidos]
        cor = [CINZA, VERMELHO, VERMELHO]

        y = np.arange(len(val))[::-1]
        ax.axvspan(min(v for _, v in ruidos), max(v for _, v in ruidos),
                   color=VERMELHO, alpha=0.10, zorder=0)
        ax.barh(y, val, color=cor, height=0.5, zorder=2)
        for yi, v in zip(y, val):
            ax.text(v + max(val) * 0.04, yi, f"{v:.3f}".replace(".", ","),
                    va="center", fontsize=8)
        ax.set_yticks(y)
        ax.set_yticklabels(rot, fontsize=7.5)
        ax.set_xlim(0, max(val) * 1.42)
        ax.xaxis.set_major_formatter(VIRGULA)
        ax.tick_params(axis="x", labelsize=7.5)
        ax.set_title(nome, fontsize=9.5, pad=8)
        ax.set_xlabel("magnitude absoluta da diferença", fontsize=8)
    fig.suptitle("Efeito do ajuste fino contra o piso de ruído do renderizador",
                 fontsize=10.5, y=0.97)
    fig.text(0.5, 0.03,
             "As barras vermelhas medem a variação entre duas renderizações do "
             "MESMO áudio.\nQualquer efeito menor que elas é indistinguível de ruído.",
             ha="center", va="bottom", fontsize=7.5, color="#444444")
    salvar(fig, "fig13_efeito_vs_ruido", tight=False)


# =======================================================================
def fig_likert(dados):
    """Distribuição divergente das notas por dimensão."""
    cores = {1: "#a93226", 2: "#e59866", 3: "#d5d8dc", 4: "#7fb3d5", 5: "#2471a3"}
    fig, ax = plt.subplots(figsize=(7.4, 3.5))
    fig.subplots_adjust(bottom=0.30, top=0.88)

    linhas = []
    for j, dim in enumerate(DIMS):
        v = [x for b in range(4) for x in notas(dados, b, j)]
        c = Counter(v)
        pct = {k: 100 * c.get(k, 0) / len(v) for k in range(1, 6)}
        linhas.append((dim, pct, float(np.mean(v))))
    linhas.sort(key=lambda t: t[2])

    for i, (dim, pct, media) in enumerate(linhas):
        inicio = -(pct[1] + pct[2] + pct[3] / 2)
        for k in range(1, 6):
            ax.barh(i, pct[k], left=inicio, color=cores[k], height=0.6,
                    edgecolor="white", lw=0.5)
            if pct[k] >= 7:
                ax.text(inicio + pct[k] / 2, i, f"{pct[k]:.0f}%",
                        ha="center", va="center", fontsize=7,
                        color="white" if k in (1, 5) else "#222222")
            inicio += pct[k]
        ax.text(inicio + 2.5, i, f"média {media:.2f}".replace(".", ","),
                va="center", fontsize=8)

    ax.axvline(0, color="#333333", lw=0.8)
    ax.set_yticks(range(len(linhas)))
    ax.set_yticklabels([l[0] for l in linhas], fontsize=8.5)
    ax.set_xlabel("proporção das respostas (%)")
    ax.set_xlim(-62, 78)
    ax.set_title("Distribuição das notas por dimensão (n = 320 julgamentos)",
                 fontsize=10)
    ax.spines["left"].set_visible(False)
    # eixo em valores absolutos: o lado esquerdo já significa "notas 1 e 2"
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{abs(v):g}"))
    handles = [plt.Rectangle((0, 0), 1, 1, color=cores[k]) for k in range(1, 6)]
    ax.legend(handles, [f"{k}" for k in range(1, 6)], ncol=5, fontsize=7.5,
              loc="upper center", bbox_to_anchor=(0.5, -0.22), frameon=False,
              title="nota atribuída", title_fontsize=7.5)
    salvar(fig, "fig14_likert_dimensoes", tight=False)


# =======================================================================
def fig_convergencia(dados):
    """MOS médio por vídeo contra ASR-BLEU."""
    fig, ax = plt.subplots(figsize=(5.4, 3.4))
    for b, nome in enumerate(ASR_BLEU):
        mos = float(np.mean([np.mean(notas(dados, b, j)) for j in range(4)]))
        x = ASR_BLEU[nome]
        destaque = nome in ("Vídeo 1", "Vídeo 3")
        ax.scatter(x, mos, s=170 if destaque else 90,
                   facecolor=VERMELHO if destaque else CINZA,
                   edgecolor="black" if destaque else "none",
                   lw=1.2, zorder=3)
        desloc = {"Vídeo 1": (0, 14), "Vídeo 2": (34, -4),
                  "Vídeo 3": (0, 14), "Vídeo 4": (-32, -4)}[nome]
        ax.annotate(f"{nome}\n({mos:.2f})".replace(".", ","), (x, mos),
                    textcoords="offset points", xytext=desloc,
                    ha="center", fontsize=8)
    ax.set_xlabel("ASR-BLEU")
    ax.set_ylabel("nota média (MOS)")
    ax.set_xlim(0, 56)
    ax.set_ylim(2.6, 3.62)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v,_: f"{v:.2f}".replace(".", ",")))
    ax.set_title("Convergência entre avaliação automática e percepção humana",
                 fontsize=9.5)
    ax.text(0.5, -0.30, "n = 4; a figura ilustra o ordenamento dos extremos, "
                        "não uma relação estatística.",
            transform=ax.transAxes, ha="center", fontsize=7.5, color="#444444")
    salvar(fig, "fig15_convergencia_mos_bleu")


# =======================================================================
def fig_vieses(dados):
    """Vieses de dispositivo de escuta e de competência em inglês."""
    fig, axes = plt.subplots(1, 2, figsize=(7.8, 3.7))
    fig.subplots_adjust(top=0.80, bottom=0.30, wspace=0.30)

    disp = ["Fones de\nouvido", "Alto-falante\ndo celular",
            "Alto-falantes de\ncomputador"]
    chaves = ["Fones de ouvido", "Alto-falante do celular",
              "Alto-falantes do computador/notebook"]
    vals, ns = [], []
    for ch in chaves:
        idx = [i for i, r in enumerate(dados) if r[20] == ch]
        v = [int(dados[i][3 + b * 4 + 0]) for b in range(4) for i in idx
             if dados[i][3 + b * 4 + 0].strip().isdigit()]
        vals.append(float(np.mean(v)))
        ns.append(len(idx))

    ax = axes[0]
    barras = ax.bar(range(3), vals, color=[CINZA, AZUL, CINZA], width=0.6)
    barras[1].set_edgecolor("black")
    barras[1].set_linewidth(1.6)
    ax.axhline(3.01, color=VERMELHO, ls="--", lw=1)
    ax.text(-0.45, 3.06, "média geral", color=VERMELHO, fontsize=7, ha="left",
            va="bottom")
    ax.set_xticks(range(3))
    rot_disp = [f"{d}\n(n={n})" for d, n in zip(disp, ns)]
    rot_disp[1] += "  ·  66%"
    ax.set_xticklabels(rot_disp, fontsize=7)
    for i, v in enumerate(vals):
        ax.text(i, v + 0.08, f"{v:.2f}".replace(".", ","), ha="center", fontsize=8)
    ax.set_ylim(1, 5)
    ax.yaxis.set_major_formatter(VIRGULA)
    ax.set_ylabel("naturalidade da voz")
    ax.set_title("Condição de escuta", fontsize=9.5)

    niveis = ["Básico", "Intermediário", "Avançado /\nFluente", "Nativo"]
    chaves = ["Básico", "Intermediário", "Avançado / Fluente", "Nativo"]
    vals, ns = [], []
    for ch in chaves:
        idx = [i for i, r in enumerate(dados) if r[19] == ch]
        v = [int(dados[i][3 + b * 4 + 2]) for b in range(4) for i in idx
             if dados[i][3 + b * 4 + 2].strip().isdigit()]
        vals.append(float(np.mean(v)))
        ns.append(len(idx))

    ax = axes[1]
    ax.bar(range(4), vals, color=CINZA, width=0.6)
    ax.axhline(3.48, color=VERMELHO, ls="--", lw=1)
    ax.text(-0.45, 3.53, "média geral", color=VERMELHO, fontsize=7, ha="left",
            va="bottom")
    ax.set_xticks(range(4))
    ax.set_xticklabels([f"{d}\n(n={n})" for d, n in zip(niveis, ns)], fontsize=7)
    for i, v in enumerate(vals):
        ax.text(i, v + 0.08, f"{v:.2f}".replace(".", ","), ha="center", fontsize=8)
    ax.set_ylim(1, 5)
    ax.yaxis.set_major_formatter(VIRGULA)
    ax.set_ylabel("clareza da pronúncia")
    ax.set_title("Competência em inglês", fontsize=9.5)
    ax.text(0.5, -0.34, "a nota decresce conforme aumenta a competência",
            transform=ax.transAxes, ha="center", fontsize=7.5, color="#444444")

    fig.suptitle("Vieses da amostra: as condições predominantes foram as mais "
                 "indulgentes", fontsize=10.5, y=0.98)
    salvar(fig, "fig16_vieses_amostra", tight=False)


if __name__ == "__main__":
    dados = ler_survey()
    print(f"Survey: {len(dados)} respostas")
    fig_curva_lr()
    fig_efeito_vs_ruido()
    fig_likert(dados)
    fig_convergencia(dados)
    fig_vieses(dados)
    print("Concluído.")
