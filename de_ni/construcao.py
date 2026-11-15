import random ## A biblioteca random será responsável pelo sorteio dos candidatos da LRC.
from decimal import Decimal
from pathlib import Path
from collections.abc import Sequence ## Sequence indica que as funções podem receber uma sequência de elementos, como uma lista, sem exigir que essa sequência seja modificada.

from de_ni.dados import NoMCLP, carregar_pontos
from de_ni.cobertura import construir_matriz_cobertura
from de_ni.avaliacao import avaliar_solucao


def construir_solucao(
    demandas: Sequence[NoMCLP],
    candidatos: Sequence[NoMCLP],
    matriz: list[list[int]],
    p: int,
    alpha: float,
    gerador: random.Random,
    mostrar_passos: bool = False
) -> set[int]: ## A função retorna um conjunto de IDs.

    if not 1 <= p <= len(candidatos): ## A quantidade de instalações deve ser positiva e não pode ultrapassar o número de locais candidatos.
        raise ValueError(
            "p deve estar entre 1 e o número de candidatos"
        )

    if not 0 <= alpha <= 1: ## Garante que lpha permaneça no intervalo definido no pseudocódigo.
        raise ValueError("alpha deve estar entre 0 e 1")

    alpha_decimal = Decimal(str(alpha))

    pesos = [
        demanda.peso
        for demanda in demandas
    ]

    ## Inicializa a lista de coberturas e o conjunto de selecionados.

    cobertas = [False] * len(demandas)
    selecionados = set()

    ## Relacionando os IDs às posições das colunas da matriz.
    
    posicoes = {
        candidato.id: j
        for j, candidato in enumerate(candidatos)
    }

    ## O while mantém a construção em execução enquanto a quantidade de selecionados for menor que p.

    while len(selecionados) < p:
        ganhos = {} ## Se mantivéssemos os ganhos calculados na primeira escolha, a construção deixaria de ser adaptativa.

        for j, candidato in enumerate(candidatos):
            if candidato.id in selecionados:
                continue

            ganho = Decimal("0")

            for i in range(len(demandas)):
                if matriz[i][j] == 1 and not cobertas[i]: ## Se a demanda i for coberta pelo candidato j e ainda não estiver coberta, o ganho é incrementado pelo peso da demanda.
                    ganho += pesos[i]

            ganhos[candidato.id] = ganho ## Guardamos o ganho calculado para o candidato.

        g_min = min(ganhos.values())
        g_max = max(ganhos.values())

        limiar = g_min + alpha_decimal * (g_max - g_min) ## Esse limiar define o ganho mínimo necessário para participar da LRC.

        lista_restrita = [ ## Esse trecho percorre os ganhos calculados e guarda somente os IDs dos candidatos que atingem o limiar.
            id_candidato
            for id_candidato, ganho in ganhos.items()
            if ganho >= limiar
        ]

        escolhido = gerador.choice(lista_restrita)
        selecionados.add(escolhido)

        j_escolhido = posicoes[escolhido]

        for i in range(len(demandas)): ## Percorremos todas as demandas e marcamos como cobertas aquelas que estão ao alcance do candidato escolhido.
            if matriz[i][j_escolhido] == 1: ## Esta é a atualização adaptativa.
                cobertas[i] = True

        if mostrar_passos:
            print(
                f"Escolha {len(selecionados):2d}: "
                f"ID {escolhido:2d}, "
                f"ganho = {ganhos[escolhido]}, "
                f"LRC = {len(lista_restrita)} candidatos"
            )

    return selecionados


if __name__ == "__main__":
    caminho = (
        Path(__file__).resolve().parent.parent
        / "dados"
        / "dataset_deni.csv"
    )

    pontos = carregar_pontos(caminho)

    matriz = construir_matriz_cobertura(
        pontos, pontos, 500.0
    )

    p_exemplo = 10
    alpha_exemplo = 0.5
    semente_exemplo = 1

    gerador = random.Random(semente_exemplo)

    solucao = construir_solucao(
        pontos,
        pontos,
        matriz,
        p_exemplo,
        alpha_exemplo,
        gerador,
        mostrar_passos=True
    )

    beneficio = avaliar_solucao(
        pontos, pontos, matriz, solucao
    )

    print(f"\nIDs selecionados: {sorted(solucao)}")
    print(f"Quantidade selecionada: {len(solucao)}")
    print(f"Benefício da solução: {beneficio}")