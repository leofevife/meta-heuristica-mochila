"""Roda o experimento e grava `resultados.csv`.

    python experimento.py               # referência e meta-heurística, 4 instâncias, sementes 1 a 10
    python experimento.py --so-base     # só gulosa + descida (para testar o esqueleto)
    python experimento.py --instancias mochila-020 --sementes 1 2 3

Cada linha do CSV é uma execução:
instancia,metodo,semente,valor,peso,otimo,gap,avaliacoes,tempo_s,solucao

Também grava `fitness.csv` (instancia,metodo,semente,iteracao,avaliacoes,melhor,corrente),
com uma linha por chamada de `aval.nova_iteracao(...)`. `graficos.py` usa os dois.
"""

from __future__ import annotations

import argparse
import csv
import random
import time
from pathlib import Path

import metaheuristica
from mochila import Avaliador, OrcamentoEsgotado, descida, gulosa, instancias, ler_instancia, peso, valor

CAMPOS_FIT = ["instancia", "metodo", "semente", "iteracao", "avaliacoes", "melhor", "corrente"]
CAMPOS = ["instancia", "metodo", "semente", "valor", "peso", "otimo", "gap", "avaliacoes", "tempo_s", "solucao"]


def base(inst, aval, rng):
    return descida(inst, gulosa(inst), aval)


def executar(inst, metodo, funcao, semente):
    aval = Avaliador(inst)
    rng = random.Random(semente)
    inicio = time.perf_counter()
    try:
        x = funcao(inst, aval, rng)
    except OrcamentoEsgotado:
        x = aval.melhor_x
    tempo = time.perf_counter() - inicio
    if x is None or peso(inst, x) > inst.capacidade:
        # devolveu algo inviável: vale a melhor viável avaliada, se houver
        x = aval.melhor_x
    if x is None:
        raise RuntimeError(f"{metodo} não avaliou nenhuma solução viável em {inst.nome}")
    v = valor(inst, x)
    return aval.iteracoes, {
        "instancia": inst.nome, "metodo": metodo, "semente": semente,
        "valor": v, "peso": peso(inst, x), "otimo": inst.otimo,
        "gap": round(100 * (inst.otimo - v) / inst.otimo, 4),
        "avaliacoes": aval.usadas, "tempo_s": round(tempo, 4),
        "solucao": "".join(map(str, x)),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--instancias", nargs="*", default=instancias())
    ap.add_argument("--sementes", nargs="*", type=int, default=list(range(1, 11)))
    ap.add_argument("--so-base", action="store_true")
    ap.add_argument("--saida", default="resultados.csv")
    ap.add_argument("--fitness", default="fitness.csv")
    args = ap.parse_args()

    metodos = [("gulosa + descida", base)]
    if not args.so_base:
        metodos.append((metaheuristica.NOME, metaheuristica.resolver))

    with open(Path(args.saida), "w", newline="", encoding="utf-8") as f, \
            open(Path(args.fitness), "w", newline="", encoding="utf-8") as fc:
        w = csv.DictWriter(f, fieldnames=CAMPOS)
        w.writeheader()
        wc = csv.DictWriter(fc, fieldnames=CAMPOS_FIT)
        wc.writeheader()
        for nome in args.instancias:
            inst = ler_instancia(nome)
            for metodo, funcao in metodos:
                for s in args.sementes:
                    iteracoes, r = executar(inst, metodo, funcao, s)
                    w.writerow(r)
                    for it, a, m, c in iteracoes:
                        wc.writerow({"instancia": nome, "metodo": metodo, "semente": s, "iteracao": it,
                                     "avaliacoes": a, "melhor": m, "corrente": "" if c is None else c})
                    f.flush()
                    print(f"{nome:12s} {metodo:22s} semente {s:2d}: valor {r['valor']:5d} "
                          f"gap {r['gap']:6.2f}% ({r['avaliacoes']} aval., {r['tempo_s']:.2f} s)")
    print(f"resultados em {args.saida}; rode `python resumo.py` e `python graficos.py`")


if __name__ == "__main__":
    main()
