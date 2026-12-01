# Meta-heurística para o Problema da Mochila 0-1 (C3)

Implementação de um **Algoritmo Genético (AG)** para o problema da mochila 0-1 (instâncias fortemente correlacionadas de 20 a 200 itens), com comparação experimental frente à heurística de referência **gulosa + busca local por descida**.

## Estrutura do Projeto

- `mochila.py`: Leitura das instâncias, controle de orçamento (`Avaliador`, limite de `1000 * n` avaliações), função objetivo, heurística gulosa, reparo e busca local por descida (arquivo original do esqueleto, sem alterações).
- `metaheuristica.py`: Implementação do **Algoritmo Genético** (`NOME = "AG"` e função `resolver(inst, aval, rng)`), além do ponto de entrada para execução completa do experimento.
- `experimento.py`: Executa a referência (`gulosa + descida`) e o `AG` nas 4 instâncias e sementes `1` a `10` (80 execuções), gravando `resultados.csv` e `fitness.csv` (arquivo original do esqueleto).
- `resumo.py`: Valida viabilidade, consistência de valores e orçamento de cada execução em `resultados.csv`, gerando `tabela.md` (arquivo original do esqueleto).
- `graficos.py`: Gera `grafico-gap.png` e `grafico-fitness.png` a partir de `resultados.csv` e `fitness.csv` (arquivo original do esqueleto).
- `instancias/`: Contém `mochila-020.txt`, `mochila-050.txt`, `mochila-100.txt`, `mochila-200.txt` e `otimos.csv`.

## Componentes e Parâmetros do Algoritmo Genético

A implementação em `metaheuristica.py` contempla todos os componentes exigidos para o AG:

- **Representação binária**: vetor de `n` bits (`0` ou `1`).
- **População inicial**: inclui a solução gerada por `gulosa + descida`, vizinhos perturbados a partir dela (1/3 da população) e indivíduos aleatórios com densidade entre 30% e 70%, todos reparados e avaliados via `Avaliador`.
- **Seleção**: torneio de tamanho `3`.
- **Cruzamento**: cruzamento de dois pontos com taxa `0.9`.
- **Mutação**: inversão de bits com intensidade adaptativa após estagnação.
- **Tratamento de soluções inviáveis**: reparo híbrido (remoção aleatória ou por razão valor/peso reversa quando excede a capacidade, seguida de preenchimento aleatório circular ou guloso dentro da capacidade), além de perturbação para evitar indivíduos duplicados na geração.
- **Sobrevivência**: elitismo preservando os `2` melhores indivíduos da geração anterior combinados aos filhos gerados.

| Parâmetro | Valor |
|---|---:|
| `TAMANHO_POPULACAO` | 60 |
| `TAMANHO_TORNEIO` | 3 |
| `TAXA_CRUZAMENTO` | 0.9 |
| `QUANTIDADE_ELITE` | 2 |
| `GERACOES_ESTAGNACAO` | 30 |
| `MUTACAO_BASE` | 2 |
| `MUTACAO_ESTAGNACAO` | 4 |
| `PROBABILIDADE_MUTACAO_ADICIONAL` | 0.6 |
| `PROBABILIDADE_REMOCAO_ALEATORIA` | 0.5 |
| `PROBABILIDADE_INSERCAO_ALEATORIA` | 0.6 |
| `PERTURBACAO_DUPLICATA` | 3 |
| `DENSIDADE_MINIMA_INICIAL` | 0.3 |
| `DENSIDADE_MAXIMA_INICIAL` | 0.7 |

## Como Executar

Requer Python 3.9 ou mais recente e `matplotlib` para geração dos gráficos (`pip install matplotlib`).

Comando único para executar o experimento completo, validar os resultados, gerar `tabela.md` e plotar os gráficos:

```bash
python metaheuristica.py
```

Comandos individuais:

```bash
python experimento.py --so-base
python experimento.py
python resumo.py
python graficos.py
```

## Resultados Comparativos

| instância | método | execuções | ótimo | melhor | média | desvio | gap médio (%) | acertos do ótimo | tempo médio (s) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| mochila-020 | AG | 10 | 5879 | 5879 | 5879.0 | 0.0 | 0.00 | 10 | 0.27 |
| mochila-020 | gulosa + descida | 10 | 5879 | 5364 | 5364.0 | 0.0 | 8.76 | 0 | 0.00 |
| mochila-050 | AG | 10 | 16118 | 16118 | 16118.0 | 0.0 | 0.00 | 10 | 1.11 |
| mochila-050 | gulosa + descida | 10 | 16118 | 15567 | 15567.0 | 0.0 | 3.42 | 0 | 0.00 |
| mochila-100 | AG | 10 | 33618 | 33618 | 33618.0 | 0.0 | 0.00 | 10 | 3.03 |
| mochila-100 | gulosa + descida | 10 | 33618 | 33515 | 33515.0 | 0.0 | 0.31 | 0 | 0.00 |
| mochila-200 | AG | 10 | 62346 | 62346 | 62346.0 | 0.0 | 0.00 | 10 | 11.21 |
| mochila-200 | gulosa + descida | 10 | 62346 | 62055 | 62055.0 | 0.0 | 0.47 | 0 | 0.00 |
