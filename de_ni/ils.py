import random
from decimal import Decimal
from pathlib import Path
from collections.abc import Sequence

from de_ni.dados import NoMCLP, carregar_pontos
from de_ni.cobertura import construir_matriz_cobertura
from de_ni.construcao import construir_solucao
from de_ni.avaliacao import avaliar_solucao
from de_ni.busca_local import (
    first_improvement,
    best_improvement,
    dois_swap
)


def perturbar_solucao(
    solucao_atual: set[int],
    candidatos: Sequence[NoMCLP],
    q: int,
    gerador: random.Random
) -> set[int]:

    ids_candidatos = {
        candidato.id for candidato in candidatos
    }

    if not solucao_atual.issubset(ids_candidatos):
        raise ValueError(
            "A solução contém IDs de candidatos inexistentes."
        )

    disponiveis = ids_candidatos - solucao_atual

    if not 1 <= q <= min(len(solucao_atual), len(disponiveis)):
        raise ValueError(
            "q deve permitir remover e inserir "
            "a mesma quantidade de candidatos."
        )

    removidos = set(
        gerador.sample(sorted(solucao_atual), q)
    )

    inseridos = set(
        gerador.sample(sorted(disponiveis), q)
    )

    solucao_perturbada = (
        (solucao_atual - removidos) | inseridos
    )

    return solucao_perturbada


def executar_ils(
    demandas: Sequence[NoMCLP],
    candidatos: Sequence[NoMCLP],
    matriz: list[list[int]],
    p: int,
    alpha: float,
    q: int,
    max_iteracoes: int,
    tipo_busca: str,
    semente: int,
    mostrar_passos: bool = False
) -> tuple[set[int], Decimal]:

    if max_iteracoes < 1:
        raise ValueError(
            "O número de iterações deve ser maior que zero."
        )

    if not 1 <= p <= len(candidatos):
        raise ValueError(
            "p deve estar entre 1 e o número de candidatos."
        )

    if not 1 <= q <= min(p, len(candidatos) - p):
        raise ValueError(
            "q deve permitir a retirada e a inserção "
            "de candidatos distintos."
        )

    buscas = {
        "first": first_improvement,
        "best": best_improvement,
        "2-swap": dois_swap
    }

    if tipo_busca not in buscas:
        raise ValueError(
            "Busca inválida. Use: first, best ou 2-swap."
        )

    busca_local = buscas[tipo_busca]

    gerador = random.Random(semente)

    solucao_inicial = construir_solucao(
        demandas,
        candidatos,
        matriz,
        p,
        alpha,
        gerador
    )

    solucao_corrente = busca_local(
        demandas,
        candidatos,
        matriz,
        solucao_inicial
    )

    beneficio_corrente = avaliar_solucao(
        demandas,
        candidatos,
        matriz,
        solucao_corrente
    )

    melhor_solucao = solucao_corrente.copy()
    melhor_beneficio = beneficio_corrente

    if mostrar_passos:
        beneficio_inicial = avaliar_solucao(
            demandas,
            candidatos,
            matriz,
            solucao_inicial
        )

        print(
            f"Inicial: construcao = {beneficio_inicial}, "
            f"apos busca = {beneficio_corrente}"
        )

    for iteracao in range(1, max_iteracoes + 1):

        solucao_perturbada = perturbar_solucao(
            solucao_corrente,
            candidatos,
            q,
            gerador
        )

        if mostrar_passos:
            removidos = sorted(
                solucao_corrente - solucao_perturbada
            )
            inseridos = sorted(
                solucao_perturbada - solucao_corrente
            )

            beneficio_perturbado = avaliar_solucao(
                demandas,
                candidatos,
                matriz,
                solucao_perturbada
            )

        solucao_candidata = busca_local(
            demandas,
            candidatos,
            matriz,
            solucao_perturbada
        )

        beneficio_candidato = avaliar_solucao(
            demandas,
            candidatos,
            matriz,
            solucao_candidata
        )

        aceita = beneficio_candidato > beneficio_corrente

        if aceita:
            solucao_corrente = solucao_candidata.copy()
            beneficio_corrente = beneficio_candidato

        if beneficio_candidato > melhor_beneficio:
            melhor_solucao = solucao_candidata.copy()
            melhor_beneficio = beneficio_candidato

        if mostrar_passos:
            resposta = "sim" if aceita else "nao"

            print(
                f"\nIteracao {iteracao}: "
                f"saem {removidos}, entram {inseridos}"
            )
            print(
                f"Perturbada = {beneficio_perturbado}, "
                f"apos busca = {beneficio_candidato}"
            )
            print(
                f"Aceita = {resposta}, "
                f"melhor beneficio encontrado ate agora = {melhor_beneficio}"
            )

    return melhor_solucao, melhor_beneficio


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

    melhor_solucao, melhor_beneficio = executar_ils(
        demandas=pontos,
        candidatos=pontos,
        matriz=matriz,
        p=10,
        alpha=0.5,
        q=2,
        max_iteracoes=10,
        tipo_busca="best",
        semente=42,
        mostrar_passos=True
    )

    print("\n--- RESULTADO DO ILS ---")
    print(
        f"Melhor solucao encontrada nesta execucao: "
        f"{sorted(melhor_solucao)}"
    )
    print(f"Beneficio dessa solucao: {melhor_beneficio}")
    print(f"Instalacoes selecionadas: {len(melhor_solucao)}")