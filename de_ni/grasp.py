import random
from decimal import Decimal
from pathlib import Path

from de_ni.dados import Ponto, carregar_pontos
from de_ni.cobertura import construir_matriz_cobertura
from de_ni.construcao import construir_solucao
from de_ni.avaliacao import avaliar_solucao
from de_ni.busca_local import (
    first_improvement,
    best_improvement,
    dois_swap
)


def executar_grasp(
    demandas: list[Ponto],
    candidatos: list[Ponto],
    matriz: list[list[int]],
    p: int,
    alpha: float,
    max_iteracoes: int,
    tipo_busca: str,
    semente: int,
    mostrar_passos: bool = False
) -> tuple[set[int], Decimal]:

    if max_iteracoes < 1:
        raise ValueError(
            "O número de iterações deve ser maior que zero."
        )

    if tipo_busca not in ("first", "best", "2-swap"):
        raise ValueError(
            "Busca inválida. Use: first, best ou 2-swap."
        )

    gerador = random.Random(semente)

    melhor_solucao = set()
    melhor_beneficio = Decimal("-Infinity")

    for iteracao in range(1, max_iteracoes + 1):
        

        solucao_inicial = construir_solucao(
            demandas,
            candidatos,
            matriz,
            p,
            alpha,
            gerador
        )

        print(solucao_inicial)
        

        if tipo_busca == "first":
            solucao_melhorada = first_improvement(
                demandas, candidatos, matriz, solucao_inicial
            )

        elif tipo_busca == "best":
            solucao_melhorada = best_improvement(
                demandas, candidatos, matriz, solucao_inicial
            )

        else:
            solucao_melhorada = dois_swap(
                demandas, candidatos, matriz, solucao_inicial
            )

        beneficio = avaliar_solucao(
            demandas, candidatos, matriz, solucao_melhorada
        )

        if beneficio > melhor_beneficio:
            melhor_solucao = solucao_melhorada.copy()
            melhor_beneficio = beneficio

        if mostrar_passos:
            beneficio_inicial = avaliar_solucao(
                demandas, candidatos, matriz, solucao_inicial
            )

            print(
                f"Iteracao {iteracao}: "
                f"construcao = {beneficio_inicial}, "
                f"apos busca = {beneficio}, "
                f"melhor beneficio encontrado ate agora = {melhor_beneficio}"
            )

        print(beneficio_inicial)

    return melhor_solucao, melhor_beneficio


if __name__ == "__main__":
    caminho = (
        Path(__file__).resolve().parent.parent
        / "dados"
        / "dataset_deni.csv"
    )

    pontos = carregar_pontos(caminho)

    raio_exemplo = 600.0

    matriz = construir_matriz_cobertura(
        pontos, pontos, raio_exemplo
    )

    melhor_solucao, melhor_beneficio = executar_grasp(
        demandas=pontos,
        candidatos=pontos,
        matriz=matriz,
        p=10,
        alpha=0.5,
        max_iteracoes=100,
        tipo_busca="best",
        semente=1911,
        mostrar_passos=True
    )

    print("\n--- RESULTADO DO GRASP ---")
    print(f"Busca local utilizada: Best Improvement")
    print(
        f"Melhor solucao encontrada nesta execucao: "
        f"{sorted(melhor_solucao)}"
    )
    print(f"Beneficio dessa solucao: {melhor_beneficio}")
    print(f"Instalacoes selecionadas: {len(melhor_solucao)}")