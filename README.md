# Esqueleto do trabalho da C3: meta-heurísticas para a mochila 0-1

Requer Python 3.9 ou mais recente. Só o `graficos.py` usa uma biblioteca externa (`pip install matplotlib`).

```bash
python experimento.py --so-base   # só a referência (gulosa + descida), para testar
python experimento.py             # referência e a meta-heurística do grupo, sementes 1 a 10
python resumo.py                  # confere o resultados.csv e gera tabela.md
python graficos.py                # grafico-gap.png e grafico-fitness.png
```

Para um teste rápido: `python experimento.py --instancias mochila-020 --sementes 1 2`.

## O que editar

Só `metaheuristica.py`: preencham `NOME` e implementem `resolver(inst, aval, rng)`.

- `inst.pesos`, `inst.valores`, `inst.capacidade`, `inst.n`: dados da instância.
- `aval.avaliar(x)` devolve `(peso, valor)` e gasta 1 avaliação. Avaliando um
  vizinho pela diferença, chamem `aval.gastar()` uma vez por vizinho.
- Ao passar de 1000·n avaliações, `aval` lança `OrcamentoEsgotado`. O
  `experimento.py` captura a exceção e usa a melhor solução viável avaliada.
- `rng` é um `random.Random` com a semente da execução: usem só ele para sortear.
- Ao fim de cada iteração (Busca Tabu) ou geração (AG, PSO), chamem
  `aval.nova_iteracao(corrente)`, com o valor da solução corrente (Tabu) ou o
  valor médio da população/enxame (AG, PSO). Isso alimenta o gráfico de fitness.
- Se avaliarem vizinhos pela diferença e acharem uma solução melhor que todas
  as anteriores, chamem `aval.registrar(x, valor)`.
- `gulosa(inst)`, `reparar(inst, x)` e `descida(inst, x, aval)` estão em `mochila.py`.

## Outra linguagem

Gravem um `resultados.csv` com as colunas

```
instancia,metodo,semente,valor,peso,otimo,gap,avaliacoes,tempo_s,solucao
```

em que `solucao` é a string de bits (por exemplo, `0110...`), e um `fitness.csv` com as colunas
`instancia,metodo,semente,iteracao,avaliacoes,melhor,corrente` (uma linha por iteração/geração), e usem
`resumo.py` e `graficos.py` para conferir e gerar a tabela e os gráficos. As regras de contagem de avaliações
são as do `Avaliador`.

## Formato das instâncias

`instancias/mochila-NNN.txt`: primeira linha `n C`, depois `n` linhas `peso valor`.
O ótimo de cada uma está em `instancias/otimos.csv`.
