"""Mochila 0-1: leitura das instâncias, avaliação com orçamento, gulosa, reparo e descida.

Não alterem este arquivo. A meta-heurística de vocês vai em `metaheuristica.py`.

Uma solução é uma lista de n inteiros 0/1: x[i] = 1 se o item i vai na mochila.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

PASTA = Path(__file__).resolve().parent / "instancias"


@dataclass(frozen=True)
class Instancia:
    nome: str
    pesos: list[int]
    valores: list[int]
    capacidade: int
    otimo: int

    @property
    def n(self) -> int:
        return len(self.pesos)


def ler_instancia(nome: str) -> Instancia:
    """Lê `instancias/<nome>.txt`: primeira linha "n C", depois n linhas "peso valor"."""
    linhas = (PASTA / f"{nome}.txt").read_text(encoding="utf-8").split("\n")
    n, capacidade = map(int, linhas[0].split())
    pesos, valores = [], []
    for linha in linhas[1 : n + 1]:
        w, v = map(int, linha.split())
        pesos.append(w)
        valores.append(v)
    with open(PASTA / "otimos.csv", encoding="utf-8") as f:
        otimo = next(int(r["otimo"]) for r in csv.DictReader(f) if r["instancia"] == nome)
    return Instancia(nome, pesos, valores, capacidade, otimo)


def instancias() -> list[str]:
    return sorted(p.stem for p in PASTA.glob("mochila-*.txt"))


def peso(inst: Instancia, x: list[int]) -> int:
    return sum(w for w, b in zip(inst.pesos, x) if b)


def valor(inst: Instancia, x: list[int]) -> int:
    return sum(v for v, b in zip(inst.valores, x) if b)


def viavel(inst: Instancia, x: list[int]) -> bool:
    return peso(inst, x) <= inst.capacidade


class OrcamentoEsgotado(Exception):
    """Lançada quando a execução tenta passar de 1000·n avaliações."""


class Avaliador:
    """Conta as avaliações de uma execução. Toda solução avaliada deve passar por aqui.

    `avaliar(x)` devolve (peso, valor) e gasta 1 avaliação.
    Avaliar um vizinho pela diferença (sem somar tudo de novo) também conta 1:
    nesse caso, chamem `gastar()` uma vez por vizinho examinado.
    """

    def __init__(self, inst: Instancia, limite: int | None = None):
        self.inst = inst
        self.limite = limite if limite is not None else 1000 * inst.n
        self.usadas = 0
        self.melhor_valor = -1
        self.melhor_x: list[int] | None = None
        # (iteração, avaliações usadas, melhor valor, valor corrente/médio): gráfico de fitness
        self.iteracoes: list[tuple[int, int, int, float | None]] = []

    @property
    def restantes(self) -> int:
        return self.limite - self.usadas

    def gastar(self, k: int = 1) -> None:
        if self.usadas + k > self.limite:
            raise OrcamentoEsgotado
        self.usadas += k

    def avaliar(self, x: list[int]) -> tuple[int, int]:
        self.gastar()
        w, v = peso(self.inst, x), valor(self.inst, x)
        if w <= self.inst.capacidade and v > self.melhor_valor:
            self.registrar(x, v)
        return w, v

    def registrar(self, x: list[int], v: int) -> None:
        """Guarda x como melhor solução viável (use se avaliar vizinhos pela diferença)."""
        self.melhor_valor, self.melhor_x = v, list(x)

    def nova_iteracao(self, corrente: float | None = None) -> None:
        """Chamem ao fim de cada iteração (Busca Tabu) ou geração (AG, PSO).

        `corrente`: valor da solução corrente (Busca Tabu) ou valor médio da
        população/enxame (AG, PSO). Alimenta o gráfico de fitness por iteração.
        """
        self.iteracoes.append((len(self.iteracoes) + 1, self.usadas, self.melhor_valor, corrente))


def ordem_gulosa(inst: Instancia) -> list[int]:
    """Índices em ordem decrescente de valor/peso; empate pelo menor índice."""
    return sorted(range(inst.n), key=lambda i: (-inst.valores[i] / inst.pesos[i], i))


def gulosa(inst: Instancia) -> list[int]:
    """Heurística construtiva da aula 8: põe os itens por valor/peso enquanto couberem."""
    x = [0] * inst.n
    carga = 0
    for i in ordem_gulosa(inst):
        if carga + inst.pesos[i] <= inst.capacidade:
            x[i] = 1
            carga += inst.pesos[i]
    return x


def reparar(inst: Instancia, x: list[int]) -> list[int]:
    """Torna x viável: tira itens de pior valor/peso até caber e completa pela gulosa.

    Não gasta avaliação (só usa os pesos). Devolve uma nova lista.
    """
    x = list(x)
    ordem = ordem_gulosa(inst)
    carga = peso(inst, x)
    for i in reversed(ordem):
        if carga <= inst.capacidade:
            break
        if x[i]:
            x[i] = 0
            carga -= inst.pesos[i]
    for i in ordem:
        if not x[i] and carga + inst.pesos[i] <= inst.capacidade:
            x[i] = 1
            carga += inst.pesos[i]
    return x


def descida(inst: Instancia, x: list[int], aval: Avaliador) -> list[int]:
    """Busca local da aula 8: melhor aprimorante na vizinhança "inverter um bit".

    Cada vizinho examinado gasta 1 avaliação. Para quando nenhum vizinho viável melhora.
    """
    x = list(x)
    carga, atual = aval.avaliar(x)
    while True:
        melhor, j_melhor = atual, -1
        for j in range(inst.n):
            aval.gastar()
            dw = inst.pesos[j] if not x[j] else -inst.pesos[j]
            dv = inst.valores[j] if not x[j] else -inst.valores[j]
            if carga + dw <= inst.capacidade and atual + dv > melhor:
                melhor, j_melhor = atual + dv, j
        if j_melhor < 0:
            return x
        x[j_melhor] ^= 1
        carga += inst.pesos[j_melhor] if x[j_melhor] else -inst.pesos[j_melhor]
        atual = melhor
        if atual > aval.melhor_valor:
            aval.registrar(x, atual)
