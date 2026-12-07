"""Gera o esquema visual comparando a Lista de Adjacência na memória e o Grafo Direcionado."""

from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch


def _desenhar_caixa(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    texto: str,
    cor_fundo: str,
    cor_borda: str,
    cor_texto: str = "#0F172A",
    fontsize: float = 9.0,
    negrito: bool = False,
) -> None:
    caixa = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.04,rounding_size=0.08",
        facecolor=cor_fundo,
        edgecolor=cor_borda,
        linewidth=1.5,
        zorder=3,
    )
    ax.add_patch(caixa)
    ax.text(
        x + w / 2,
        y + h / 2,
        texto,
        ha="center",
        va="center",
        fontsize=fontsize,
        fontweight="bold" if negrito else "normal",
        color=cor_texto,
        zorder=4,
    )


def gerar_esquema(destino: Path) -> None:
    fig, ax = plt.subplots(figsize=(13.5, 6.2), dpi=180)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")

    # Títulos dos dois painéis
    ax.text(3.55, 5.65, "1. Como fica na memória RAM (_adjacencias)", fontsize=12, fontweight="bold", color="#1E293B", ha="center")
    ax.text(10.95, 5.65, "2. Grafo Direcionado correspondente", fontsize=12, fontweight="bold", color="#1E293B", ha="center")

    # Divisória vertical sutil
    ax.plot([7.55, 7.55], [0.4, 5.4], color="#E2E8F0", linestyle="--", linewidth=1.2)

    # --- PAINEL ESQUERDO: Vetor / Índice de Vértices + Listas de Adjacência ---
    vertices = [
        ("0", "One Kiss", True),
        ("1", "No Lie", False),
        ("2", "Levitating", False),
        ("3", "Bad Habits", False),
        ("...", "996 outras", False),
    ]

    ax.text(1.05, 5.1, "Vértice (origem)", fontsize=9.5, fontweight="bold", color="#475569", ha="center")
    ax.text(4.5, 5.1, "Lista de Arestas (Top-10 vizinhos)", fontsize=9.5, fontweight="bold", color="#475569", ha="center")

    y_topo = 4.25
    passo_y = 0.92
    largura_v = 1.75
    altura = 0.62

    for idx, (num, nome, destaque) in enumerate(vertices):
        y = y_topo - idx * passo_y
        cor_f = "#F3E8FF" if destaque else "#F8FAFC"
        cor_b = "#7C3AED" if destaque else "#64748B"
        cor_t = "#4C1D95" if destaque else "#1E293B"
        _desenhar_caixa(ax, 0.2, y, largura_v, altura, f"{num} · {nome}", cor_f, cor_b, cor_t, fontsize=9.2, negrito=destaque)

    # Listas encadeadas saindo de cada linha
    listas = [
        [("1 · No Lie", "92.66"), ("2 · Levitating", "84.89"), ("3 · Bad Habits", "81.33")],
        [("0 · One Kiss", "92.66"), ("2 · Levitating", "81.28")],
        [("0 · One Kiss", "84.89"), ("1 · No Lie", "81.28")],
        [("0 · One Kiss", "81.33"), ("1 · No Lie", "79.59")],
    ]

    for idx, itens in enumerate(listas):
        y = y_topo - idx * passo_y
        destaque = idx == 0
        cor_b = "#7C3AED" if destaque else "#3B82F6"
        cor_f = "#FAF5FF" if destaque else "#EFF6FF"

        x_atual = 2.45
        # Seta saindo do vetor para o 1º item da lista
        ax.annotate(
            "",
            xy=(x_atual - 0.04, y + altura / 2),
            xytext=(0.2 + largura_v + 0.04, y + altura / 2),
            arrowprops=dict(arrowstyle="-|>", color=cor_b, lw=1.8 if destaque else 1.3),
        )

        for j, (label, peso) in enumerate(itens):
            largura_n = 1.32
            _desenhar_caixa(
                ax,
                x_atual,
                y,
                largura_n,
                altura,
                f"{label}\npeso: {peso}",
                cor_f,
                cor_b,
                cor_texto="#1E293B",
                fontsize=8.2,
                negrito=destaque,
            )
            prox_x = x_atual + largura_n + 0.34
            ax.annotate(
                "",
                xy=(prox_x - 0.04, y + altura / 2),
                xytext=(x_atual + largura_n + 0.04, y + altura / 2),
                arrowprops=dict(arrowstyle="-|>", color=cor_b, lw=1.5 if destaque else 1.2),
            )
            x_atual = prox_x

        ax.text(x_atual + 0.05, y + altura / 2, "... (Top-10)", fontsize=8.3, color="#64748B", va="center", ha="left")

    # Linha "..."
    y_ret = y_topo - 4 * passo_y
    ax.text(2.45, y_ret + altura / 2, "... até 1.000 músicas × 10 arestas = 10.000 arestas na RAM", fontsize=8.8, color="#64748B", va="center", style="italic")

    # --- PAINEL DIREITO: Grafo Direcionado correspondente ---
    pos_grafo = {
        "0": (8.6, 2.75),   # One Kiss
        "1": (10.9, 4.45),  # No Lie
        "2": (12.9, 2.75),  # Levitating
        "3": (10.9, 1.05),  # Bad Habits
    }
    nomes_grafo = {
        "0": "0\nOne Kiss",
        "1": "1\nNo Lie",
        "2": "2\nLevitating",
        "3": "3\nBad Habits",
    }

    # Arestas secundárias (entre 1, 2, 3) em cinza discreto
    secundarias = [
        ("1", "2", "81.28", 0.14),
        ("2", "1", "", 0.14),
        ("3", "1", "79.59", -0.22),
    ]
    for orig, dest, peso_txt, rad in secundarias:
        x1, y1 = pos_grafo[orig]
        x2, y2 = pos_grafo[dest]
        seta = FancyArrowPatch(
            (x1, y1),
            (x2, y2),
            connectionstyle=f"arc3,rad={rad}",
            arrowstyle="-|>,head_length=7,head_width=4",
            color="#94A3B8",
            linewidth=1.5,
            shrinkA=31,
            shrinkB=31,
            zorder=2,
        )
        ax.add_patch(seta)
        if peso_txt:
            if orig == "1":
                mx, my = (x1 + x2) / 2 + 0.45, (y1 + y2) / 2 + 0.2
            else:
                mx, my = 10.42, 3.55
            ax.text(mx, my, peso_txt, fontsize=8.0, color="#64748B", ha="center", va="center",
                    bbox=dict(boxstyle="round,pad=0.18", facecolor="#FFFFFF", edgecolor="#CBD5E1", lw=0.8), zorder=3)

    # Arestas principais saindo de 0 (One Kiss) em roxo destacado
    principais = [
        ("0", "1", "92.66", 0.10),
        ("0", "2", "84.89", 0.00),
        ("0", "3", "81.33", -0.10),
    ]
    for orig, dest, peso_txt, rad in principais:
        x1, y1 = pos_grafo[orig]
        x2, y2 = pos_grafo[dest]
        seta = FancyArrowPatch(
            (x1, y1),
            (x2, y2),
            connectionstyle=f"arc3,rad={rad}",
            arrowstyle="-|>,head_length=8,head_width=5",
            color="#7C3AED",
            linewidth=2.6,
            shrinkA=32,
            shrinkB=32,
            zorder=4,
        )
        ax.add_patch(seta)
        t_pos = 0.65 if dest == "2" else 0.50
        mx = x1 + (x2 - x1) * t_pos
        my = y1 + (y2 - y1) * t_pos + (0.20 if dest == "1" else (-0.20 if dest == "3" else 0.0))
        ax.text(
            mx,
            my,
            peso_txt,
            fontsize=8.8,
            fontweight="bold",
            color="#5B21B6",
            ha="center",
            va="center",
            zorder=6,
            bbox=dict(boxstyle="round,pad=0.22", facecolor="#F3E8FF", edgecolor="#A855F7", lw=1.1),
        )

    # Desenha os 4 nós circulares do grafo
    for key, (gx, gy) in pos_grafo.items():
        destaque = key == "0"
        cor_no = "#7C3AED" if destaque else "#3B82F6"
        ax.scatter([gx], [gy], s=2950, color=cor_no, edgecolors="#0F172A", linewidths=1.8, zorder=5)
        ax.text(gx, gy, nomes_grafo[key], color="#FFFFFF", fontsize=7.9, fontweight="bold", ha="center", va="center", zorder=6)

    ax.text(
        10.9,
        0.2,
        "Destaque em roxo: as arestas saindo de 'One Kiss' no grafo são exatamente os itens da lista na linha 0.",
        fontsize=8.8,
        color="#4C1D95",
        ha="center",
        style="italic",
    )

    ax.set_xlim(0, 14.0)
    ax.set_ylim(-0.05, 6.0)
    ax.axis("off")
    plt.tight_layout()

    destino.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(destino, dpi=180, bbox_inches="tight")
    plt.close(fig)
    print(f"Esquema salvo em: {destino}")


if __name__ == "__main__":
    raiz = Path(__file__).resolve().parent.parent
    gerar_esquema(raiz / "docs" / "lista_adjacencia.png")
