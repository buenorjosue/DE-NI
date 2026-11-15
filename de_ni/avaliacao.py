from decimal import Decimal
from pathlib import Path
from collections.abc import Sequence

from de_ni.dados import NoMCLP, carregar_pontos
from de_ni.cobertura import construir_matriz_cobertura


def avaliar_solucao(
    demandas: Sequence[NoMCLP],
    candidatos: Sequence[NoMCLP],
    matriz: list[list[int]],
    selecionados: set[int]
) -> Decimal:

    posicoes_candidatos = {
        ponto.id: indice
        for indice, ponto in enumerate(candidatos)
    }

    colunas_selecionadas = []

    for id_candidato in selecionados:
        if id_candidato not in posicoes_candidatos:
            raise ValueError(
                f"ID de candidato inexistente: {id_candidato}"
            )

        colunas_selecionadas.append(
            posicoes_candidatos[id_candidato]
        )

    beneficio_total = Decimal("0")

    for i, demanda in enumerate(demandas):
        coberto = False

        for j in colunas_selecionadas:
            if matriz[i][j] == 1:
                coberto = True
                break

        if coberto:
            peso = demanda.peso
            beneficio_total += peso

    return beneficio_total


if __name__ == "__main__":
    caminho = (
        Path(__file__).resolve().parent.parent
        / "dados"
        / "dataset_deni.csv"
    )

    pontos = carregar_pontos(caminho)

    raio_exemplo = 500.0

    matriz = construir_matriz_cobertura(
        pontos, pontos, raio_exemplo
    )

    solucao_1 = {5}
    solucao_2 = {45}
    solucao_3 = {5, 45}
    solucao_4 = {5, 9}

    for numero, solucao in enumerate(
        [solucao_1, solucao_2, solucao_3, solucao_4],
        start=1
    ):
        beneficio = avaliar_solucao(
            pontos, pontos, matriz, solucao
        )

        print(f"Solucao {numero}: {sorted(solucao)}")
        print(f"Beneficio total: {beneficio}")
        print()