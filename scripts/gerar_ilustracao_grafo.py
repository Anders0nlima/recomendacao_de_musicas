"""Gera uma ilustração real do Grafo Ponderado a partir do catálogo de 1.000 músicas."""

import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from src.carregador import carregar_catalogo


def gerar_ilustracao(destino: Path) -> None:
    raiz = Path(__file__).resolve().parent.parent
    tabela, grafo, _ = carregar_catalogo(raiz / "dados" / "musicas_1000.csv")

    # Vértice central: One Kiss (with Dua Lipa)
    id_central = "7ef4DlsgrMEH11cDZd32M6"
    central = tabela.buscar(id_central)
    if central is None:
        raise ValueError("Música central não encontrada no catálogo.")

    vizinhos = grafo.obter_vizinhos(id_central)[:6]
    ids_exibidos = {id_central} | {a.destino_id for a in vizinhos}

    # Posicionamento radial: central em (0, 0) e 6 vizinhos ao redor
    posicoes: dict[str, tuple[float, float]] = {id_central: (0.0, 0.0)}
    angulos: dict[str, float] = {}
    raio = 3.1

    for idx, aresta in enumerate(vizinhos):
        ang = math.radians(90 - idx * (360 / len(vizinhos)))
        angulos[aresta.destino_id] = ang
        posicoes[aresta.destino_id] = (raio * math.cos(ang), raio * math.sin(ang))

    fig, ax = plt.subplots(figsize=(11, 8.2), dpi=180)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")

    # 1. Arestas secundárias entre os próprios vizinhos (mostra que é uma rede, não apenas estrela)
    pares_desenhados: set[tuple[str, str]] = set()
    for a in vizinhos:
        origem = a.destino_id
        for sub_aresta in grafo.obter_vizinhos(origem):
            destino_id = sub_aresta.destino_id
            if destino_id in ids_exibidos and destino_id != id_central:
                par = tuple(sorted((origem, destino_id)))
                if par not in pares_desenhados:
                    pares_desenhados.add(par)
                    x1, y1 = posicoes[origem]
                    x2, y2 = posicoes[destino_id]
                    ax.plot(
                        [x1, x2],
                        [y1, y2],
                        color="#CBD5E1",
                        linewidth=1.3,
                        linestyle="--",
                        zorder=1,
                    )

    # 2. Arestas principais saindo do vértice central
    for aresta in vizinhos:
        x1, y1 = posicoes[id_central]
        x2, y2 = posicoes[aresta.destino_id]
        mesmo_artista = bool(aresta.detalhes.get("mesmo_artista"))
        cor_aresta = "#2563EB" if mesmo_artista else "#059669"
        espessura = 1.8 + (aresta.peso - 75.0) * 0.14

        ax.plot([x1, x2], [y1, y2], color=cor_aresta, linewidth=max(1.8, espessura), alpha=0.85, zorder=2)

        # Rótulo do peso mais próximo do vizinho para deixar o centro livre
        mx = x1 + (x2 - x1) * 0.65
        my = y1 + (y2 - y1) * 0.65
        ax.text(
            mx,
            my,
            f"{aresta.peso:.2f}%",
            fontsize=9.5,
            fontweight="bold",
            color=cor_aresta,
            ha="center",
            va="center",
            zorder=4,
            bbox=dict(boxstyle="round,pad=0.28", facecolor="#FFFFFF", edgecolor=cor_aresta, linewidth=1.1),
        )

    # 3. Desenha os vértices vizinhos
    for idx, aresta in enumerate(vizinhos, start=1):
        m = tabela.buscar(aresta.destino_id)
        if m is None:
            continue
        x, y = posicoes[aresta.destino_id]
        mesmo_artista = bool(aresta.detalhes.get("mesmo_artista"))
        cor_no = "#3B82F6" if mesmo_artista else "#10B981"

        ax.scatter([x], [y], s=780, color=cor_no, edgecolors="#0F172A", linewidths=1.8, zorder=5)
        ax.text(x, y, f"#{idx}", color="#FFFFFF", fontsize=10, fontweight="bold", ha="center", va="center", zorder=6)

        ang = angulos[aresta.destino_id]
        cos_a, sin_a = math.cos(ang), math.sin(ang)
        lx = x + 0.62 * cos_a
        ly = y + 0.52 * sin_a

        ha = "center"
        if cos_a > 0.35:
            ha = "left"
        elif cos_a < -0.35:
            ha = "right"

        va = "center"
        if sin_a > 0.85:
            va = "bottom"
        elif sin_a < -0.85:
            va = "top"

        titulo_curto = m.titulo if len(m.titulo) <= 28 else m.titulo[:25] + "..."
        ax.text(
            lx,
            ly,
            f"{titulo_curto}\n{m.artista} ({m.genero})",
            fontsize=9.2,
            fontweight="semibold",
            color="#1E293B",
            ha=ha,
            va=va,
            zorder=6,
            bbox=dict(boxstyle="round,pad=0.3", facecolor="#F8FAFC", edgecolor="#E2E8F0", linewidth=0.9),
        )

    # 4. Desenha o vértice central
    ax.scatter([0], [0], s=2100, color="#7C3AED", edgecolors="#0F172A", linewidths=2.2, zorder=7)
    ax.text(
        0,
        0,
        "Vértice\nCentral",
        color="#FFFFFF",
        fontsize=9.2,
        fontweight="bold",
        ha="center",
        va="center",
        zorder=8,
    )
    ax.text(
        0,
        -0.55,
        f"{central.titulo}\n{central.artista} ({central.genero})",
        fontsize=9.0,
        fontweight="bold",
        color="#4C1D95",
        ha="center",
        va="top",
        zorder=8,
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#F3E8FF", edgecolor="#C084FC", linewidth=1.1),
    )

    # Legenda e título
    legenda = [
        Line2D([0], [0], marker="o", color="w", label="Música de referência", markerfacecolor="#7C3AED", markeredgecolor="#0F172A", markersize=11),
        Line2D([0], [0], color="#2563EB", lw=2.5, label="Mesmo artista + gênero + áudio (+40 pts bônus)"),
        Line2D([0], [0], color="#059669", lw=2.5, label="Mesmo gênero + áudio próximo (+25 pts bônus)"),
        Line2D([0], [0], color="#CBD5E1", lw=1.5, ls="--", label="Conexões Top-10 entre os vizinhos"),
    ]
    ax.legend(handles=legenda, loc="lower center", bbox_to_anchor=(0.5, -0.05), ncol=2, frameon=True, facecolor="#F8FAFC", edgecolor="#CBD5E1", fontsize=9.2)

    ax.set_title(
        "Grafo Ponderado — Vizinhança Real de 'One Kiss (with Dua Lipa)' (Top-6 de 10)",
        fontsize=13.5,
        fontweight="bold",
        color="#0F172A",
        pad=14,
    )

    ax.set_xlim(-5.4, 5.4)
    ax.set_ylim(-4.3, 4.3)
    ax.axis("off")
    plt.tight_layout()

    destino.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(destino, dpi=180, bbox_inches="tight")
    plt.close(fig)
    print(f"Ilustração salva em: {destino}")


if __name__ == "__main__":
    raiz = Path(__file__).resolve().parent.parent
    gerar_ilustracao(raiz / "docs" / "grafo_similaridade.png")
