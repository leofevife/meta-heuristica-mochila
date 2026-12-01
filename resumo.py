"""Confere `resultados.csv` e gera a tabela de resultados (`tabela.md`).

    python resumo.py [resultados.csv]

Funciona com CSV gerado em qualquer linguagem, desde que siga as colunas de
`experimento.py`. Cada solução é conferida: peso dentro da capacidade, valor
igual ao informado e no máximo 1000·n avaliações.
"""

from __future__ import annotations

import csv
import statistics
import sys
from collections import defaultdict

from mochila import ler_instancia, peso, valor


def main():
    arquivo = sys.argv[1] if len(sys.argv) > 1 else "resultados.csv"
    grupos = defaultdict(list)
    problemas = []
    cache = {}
    with open(arquivo, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            inst = cache.setdefault(r["instancia"], ler_instancia(r["instancia"]))
            x = [int(c) for c in r["solucao"]]
            if len(x) != inst.n:
                problemas.append(f"{r['instancia']} {r['metodo']} semente {r['semente']}: solução com {len(x)} bits")
                continue
            if peso(inst, x) > inst.capacidade:
                problemas.append(f"{r['instancia']} {r['metodo']} semente {r['semente']}: solução inviável")
            if valor(inst, x) != int(r["valor"]):
                problemas.append(f"{r['instancia']} {r['metodo']} semente {r['semente']}: valor não confere")
            if int(r["avaliacoes"]) > 1000 * inst.n:
                problemas.append(f"{r['instancia']} {r['metodo']} semente {r['semente']}: passou do orçamento")
            grupos[(r["instancia"], r["metodo"])].append((valor(inst, x), float(r["tempo_s"]), inst.otimo))

    linhas = [
        "| instância | método | execuções | ótimo | melhor | média | desvio | gap médio (%) | acertos do ótimo | tempo médio (s) |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for (nome, metodo), rs in sorted(grupos.items()):
        vals = [v for v, _, _ in rs]
        ot = rs[0][2]
        gaps = [100 * (ot - v) / ot for v in vals]
        linhas.append(
            f"| {nome} | {metodo} | {len(rs)} | {ot} | {max(vals)} | {statistics.mean(vals):.1f} | "
            f"{statistics.pstdev(vals):.1f} | {statistics.mean(gaps):.2f} | {sum(v == ot for v in vals)} | "
            f"{statistics.mean(t for _, t, _ in rs):.2f} |"
        )
    tabela = "\n".join(linhas) + "\n"
    with open("tabela.md", "w", encoding="utf-8") as f:
        f.write(tabela)
    print(tabela)
    if problemas:
        print("PROBLEMAS ENCONTRADOS:")
        print("\n".join(problemas))
        sys.exit(1)
    print("Todas as soluções conferem. Tabela gravada em tabela.md")


if __name__ == "__main__":
    main()
