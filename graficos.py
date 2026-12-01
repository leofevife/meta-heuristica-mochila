"""Gera os gráficos pedidos no enunciado a partir de `resultados.csv` e `fitness.csv`.

    pip install matplotlib
    python graficos.py

Grava:
- `grafico-gap.png`: distribuição do gap (%) das 10 sementes, por instância e método;
- `grafico-fitness.png`: fitness por iteração (Tabu) ou geração (AG, PSO): melhor
  valor encontrado e valor corrente (ou média da população), mediana das
  sementes, com o ótimo e a gulosa + descida como referência.

Funciona com CSVs gerados em qualquer linguagem, desde que sigam as colunas de
`experimento.py`.
"""

from __future__ import annotations

import csv
import statistics
from collections import defaultdict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

CORES = ["#687386", "#1f5f9f", "#b35c11", "#3d7a5a"]


def ler(arquivo):
    with open(arquivo, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def grafico_gap(resultados):
    gaps = defaultdict(list)
    for r in resultados:
        gaps[(r["instancia"], r["metodo"])].append(float(r["gap"]))
    instancias = sorted({i for i, _ in gaps})
    metodos = list(dict.fromkeys(r["metodo"] for r in resultados))
    fig, axs = plt.subplots(1, len(instancias), figsize=(3.2 * len(instancias), 4), squeeze=False)
    for ax, inst in zip(axs[0], instancias):
        dados = [gaps[(inst, m)] for m in metodos]
        caixas = ax.boxplot(dados, patch_artist=True, widths=0.55)
        for caixa, cor in zip(caixas["boxes"], CORES):
            caixa.set_facecolor(cor + "55")
            caixa.set_edgecolor(cor)
        ax.set_xticks(range(1, len(metodos) + 1), [m.replace(" + ", "\n+ ") for m in metodos], fontsize=8)
        ax.set_title(inst, fontsize=10)
        ax.grid(axis="y", color="#d9dee7")
        ax.set_ylim(bottom=min(-0.2, ax.get_ylim()[0]))
    axs[0][0].set_ylabel("gap (%)  ·  menor é melhor")
    fig.tight_layout()
    fig.savefig("grafico-gap.png", dpi=200)
    plt.close(fig)


def grafico_fitness(resultados, fitness):
    """Melhor valor e valor corrente/médio por iteração (mediana das sementes)."""
    otimo = {r["instancia"]: int(r["otimo"]) for r in resultados}
    referencia = defaultdict(list)
    for r in resultados:
        if r["metodo"] == "gulosa + descida":
            referencia[r["instancia"]].append(int(r["valor"]))
    series = defaultdict(lambda: defaultdict(dict))  # (inst, método) -> semente -> it -> (melhor, corrente)
    for r in fitness:
        if r["metodo"] == "gulosa + descida":
            continue
        corrente = float(r["corrente"]) if r["corrente"] not in ("", None) else None
        series[(r["instancia"], r["metodo"])][r["semente"]][int(r["iteracao"])] = (int(r["melhor"]), corrente)
    if not series:
        print("fitness.csv sem iterações: chamem aval.nova_iteracao(...) na meta-heurística")
        return False
    instancias = sorted(otimo)
    fig, axs = plt.subplots(1, len(instancias), figsize=(3.6 * len(instancias), 3.8), squeeze=False)
    for ax, inst in zip(axs[0], instancias):
        for (i, metodo), sementes in series.items():
            if i != inst:
                continue
            ultimo = min(max(its) for its in sementes.values())
            xs = list(range(1, ultimo + 1))
            melhor = [statistics.median(its[k][0] for its in sementes.values() if k in its) for k in xs]
            corr = [[its[k][1] for its in sementes.values() if k in its and its[k][1] is not None] for k in xs]
            if all(corr):
                ax.plot(xs, [statistics.median(c) for c in corr], color=CORES[1], lw=1.2, alpha=0.8,
                        label="corrente / média")
            ax.plot(xs, melhor, color=CORES[3], lw=2.2, label="melhor encontrada")
        ax.axhline(otimo[inst], color=CORES[0], lw=1.2, ls="--", label="ótimo")
        if referencia[inst]:
            ax.axhline(statistics.median(referencia[inst]), color=CORES[2], lw=1.5, ls=":", label="gulosa + descida")
        ax.set_title(inst, fontsize=10)
        ax.set_xscale("log")
        ax.set_xlabel("iteração / geração (escala log)")
        ax.grid(color="#d9dee7")
    axs[0][0].set_ylabel("fitness (valor da mochila)")
    axs[0][-1].legend(fontsize=7, frameon=False, loc="lower right")
    fig.tight_layout()
    fig.savefig("grafico-fitness.png", dpi=200)
    plt.close(fig)
    return True


def main():
    resultados = ler("resultados.csv")
    grafico_gap(resultados)
    print("grafico-gap.png gravado")
    if grafico_fitness(resultados, ler("fitness.csv")):
        print("grafico-fitness.png gravado")


if __name__ == "__main__":
    main()
