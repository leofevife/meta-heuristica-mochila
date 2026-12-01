"""Meta-heurística do grupo: Busca Tabu, Algoritmo Genético ou PSO binário.

Implementem `resolver`. Regras:

- toda solução avaliada passa por `aval.avaliar(x)` (ou `aval.gastar()` quando
  avaliarem um vizinho pela diferença de peso e valor);
- quando o orçamento acaba, `aval` lança `OrcamentoEsgotado`. Não precisam
  tratar: `experimento.py` captura e usa a melhor solução viável já avaliada
  (`aval.melhor_x`);
- ao fim de cada iteração (Busca Tabu) ou geração (AG, PSO), chamem
  `aval.nova_iteracao(corrente)`, em que `corrente` é o valor da solução
  corrente (Tabu) ou o valor médio da população/enxame (AG, PSO). Isso gera o
  gráfico de fitness por iteração pedido no enunciado;
- usem só `rng` para sortear (random.Random com a semente da execução), para
  que cada execução possa ser repetida;
- não usem bibliotecas prontas de meta-heurística (DEAP, pyswarms, mealpy...).

Podem usar `gulosa`, `reparar` e `descida` de `mochila.py`.
"""

from __future__ import annotations

import random

from mochila import Avaliador, Instancia, gulosa, reparar  # noqa: F401

NOME = "minha meta-heurística"  # ex.: "Busca Tabu", "AG", "PSO binário"


def resolver(inst: Instancia, aval: Avaliador, rng: random.Random) -> list[int]:
    """Devolve a melhor solução viável encontrada dentro do orçamento."""
    raise NotImplementedError("implementem a meta-heurística do grupo aqui")
