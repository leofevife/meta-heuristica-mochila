from __future__ import annotations

import random

from mochila import Avaliador, Instancia, descida, gulosa, ordem_gulosa

COMANDO_EXECUCAO = "python metaheuristica.py"
NOME = "AG"
TAMANHO_POPULACAO = 60
TAMANHO_TORNEIO = 3
TAXA_CRUZAMENTO = 0.9
QUANTIDADE_ELITE = 2
GERACOES_ESTAGNACAO = 30
MUTACAO_BASE = 2
MUTACAO_ESTAGNACAO = 4
PROBABILIDADE_MUTACAO_ADICIONAL = 0.6
PROBABILIDADE_REMOCAO_ALEATORIA = 0.5
PROBABILIDADE_INSERCAO_ALEATORIA = 0.6
PERTURBACAO_DUPLICATA = 3
DENSIDADE_MINIMA_INICIAL = 0.3
DENSIDADE_MAXIMA_INICIAL = 0.7


def reparar_solucao(
    x: list[int],
    pesos: list[int],
    capacidade: int,
    ordem: list[int],
    ordem_reversa: list[int],
    rng: random.Random,
) -> list[int]:
    n = len(x)
    carga = sum(w for w, b in zip(pesos, x) if b)
    if carga > capacidade:
        if rng.random() < PROBABILIDADE_REMOCAO_ALEATORIA:
            uns = [i for i, b in enumerate(x) if b]
            while carga > capacidade:
                pos = rng.randrange(len(uns))
                idx = uns[pos]
                uns[pos] = uns[-1]
                uns.pop()
                x[idx] = 0
                carga -= pesos[idx]
        else:
            inicio = rng.randrange(max(1, n // 4))
            for idx in ordem_reversa[inicio:] + ordem_reversa[:inicio]:
                if carga <= capacidade:
                    break
                if x[idx]:
                    x[idx] = 0
                    carga -= pesos[idx]
    if carga < capacidade:
        if rng.random() < PROBABILIDADE_INSERCAO_ALEATORIA:
            inicio = rng.randrange(n)
            for k in range(inicio, inicio + n):
                idx = k % n
                if not x[idx] and carga + pesos[idx] <= capacidade:
                    x[idx] = 1
                    carga += pesos[idx]
        else:
            for idx in ordem:
                if not x[idx] and carga + pesos[idx] <= capacidade:
                    x[idx] = 1
                    carga += pesos[idx]
    return x


def gerar_populacao_inicial(
    inst: Instancia,
    aval: Avaliador,
    rng: random.Random,
    ordem: list[int],
    ordem_reversa: list[int],
) -> list[tuple[int, list[int]]]:
    n = inst.n
    populacao: list[tuple[int, list[int]]] = []
    x0 = descida(inst, gulosa(inst), aval)
    populacao.append((aval.melhor_valor, x0))
    while len(populacao) < TAMANHO_POPULACAO and aval.restantes > 0:
        if len(populacao) < TAMANHO_POPULACAO // 3:
            cand = list(x0)
            qtd_flips = rng.randint(2, max(3, n // 8))
            for idx in rng.sample(range(n), qtd_flips):
                cand[idx] ^= 1
        else:
            p = rng.uniform(DENSIDADE_MINIMA_INICIAL, DENSIDADE_MAXIMA_INICIAL)
            cand = [1 if rng.random() < p else 0 for _ in range(n)]
        reparar_solucao(cand, inst.pesos, inst.capacidade, ordem, ordem_reversa, rng)
        _, v = aval.avaliar(cand)
        populacao.append((v, cand))
    aval.nova_iteracao(sum(v for v, _ in populacao) / len(populacao))
    return populacao


def selecionar_torneio(
    populacao: list[tuple[int, list[int]]],
    rng: random.Random,
) -> list[int]:
    candidatos = rng.sample(populacao, min(TAMANHO_TORNEIO, len(populacao)))
    return max(candidatos, key=lambda item: item[0])[1]


def cruzar_dois_pontos(
    pai1: list[int],
    pai2: list[int],
    rng: random.Random,
) -> list[int]:
    if rng.random() < TAXA_CRUZAMENTO:
        n = len(pai1)
        a = rng.randrange(n)
        b = rng.randrange(n)
        if a > b:
            a, b = b, a
        return pai1[:a] + pai2[a:b] + pai1[b:]
    return list(pai1)


def mutar_bits(
    filho: list[int],
    sem_melhora: int,
    rng: random.Random,
) -> None:
    limite_extra = MUTACAO_BASE if sem_melhora < GERACOES_ESTAGNACAO else MUTACAO_ESTAGNACAO
    qtd_inversoes = (
        1
        + (1 if rng.random() < PROBABILIDADE_MUTACAO_ADICIONAL else 0)
        + (rng.randrange(limite_extra) if sem_melhora >= GERACOES_ESTAGNACAO else 0)
    )
    n = len(filho)
    for _ in range(qtd_inversoes):
        filho[rng.randrange(n)] ^= 1


def selecionar_sobreviventes(
    pais_ordenados: list[tuple[int, list[int]]],
    filhos: list[tuple[int, list[int]]],
) -> list[tuple[int, list[int]]]:
    nova_pop = pais_ordenados[:QUANTIDADE_ELITE] + filhos
    if len(nova_pop) < len(pais_ordenados):
        faltam = len(pais_ordenados) - len(nova_pop)
        nova_pop.extend(pais_ordenados[QUANTIDADE_ELITE : QUANTIDADE_ELITE + faltam])
    return nova_pop


def resolver(inst: Instancia, aval: Avaliador, rng: random.Random) -> list[int]:
    ordem = ordem_gulosa(inst)
    ordem_reversa = list(reversed(ordem))
    populacao = gerar_populacao_inicial(inst, aval, rng, ordem, ordem_reversa)
    sem_melhora = 0
    melhor_global = aval.melhor_valor

    while aval.restantes > 0:
        populacao.sort(key=lambda item: item[0], reverse=True)
        vistos = {tuple(ind) for _, ind in populacao[:QUANTIDADE_ELITE]}
        filhos: list[tuple[int, list[int]]] = []
        qtd_filhos = TAMANHO_POPULACAO - QUANTIDADE_ELITE

        while len(filhos) < qtd_filhos and aval.restantes > 0:
            p1 = selecionar_torneio(populacao, rng)
            p2 = selecionar_torneio(populacao, rng)
            filho = cruzar_dois_pontos(p1, p2, rng)
            mutar_bits(filho, sem_melhora, rng)
            reparar_solucao(filho, inst.pesos, inst.capacidade, ordem, ordem_reversa, rng)
            chave = tuple(filho)
            if chave in vistos:
                for _ in range(PERTURBACAO_DUPLICATA):
                    filho[rng.randrange(inst.n)] ^= 1
                reparar_solucao(filho, inst.pesos, inst.capacidade, ordem, ordem_reversa, rng)
                chave = tuple(filho)
            _, vf = aval.avaliar(filho)
            filhos.append((vf, filho))
            vistos.add(chave)

        if filhos:
            populacao = selecionar_sobreviventes(populacao, filhos)
            aval.nova_iteracao(sum(v for v, _ in populacao) / len(populacao))
            if aval.melhor_valor > melhor_global:
                melhor_global = aval.melhor_valor
                sem_melhora = 0
            else:
                sem_melhora += 1

    return aval.melhor_x


def executar_pipeline_completo() -> None:
    import experimento
    import graficos
    import resumo

    experimento.main()
    resumo.main()
    graficos.main()


if __name__ == "__main__":
    executar_pipeline_completo()
