from decimal import Decimal
from collections.abc import Sequence

from de_ni.dados import NoMCLP


def validar_solucao( ## A validação recebe uma solução pronta. Ela não realiza construções, buscas locais ou perturbações.
    demandas: Sequence[NoMCLP],
    candidatos: Sequence[NoMCLP],
    matriz: list[list[int]],
    solucao: set[int],
    p: int,
    beneficio_informado: Decimal
) -> tuple[set[int], Decimal]:

    if not 1 <= p <= len(candidatos):
        raise ValueError("Valor de p invalido.")

    if len(solucao) != p:
        raise ValueError(
            "Quantidade de instalacoes incorreta."
        )

    posicoes_candidatos = { ## Ela relaciona os identificadores dos candidatos às posições correspondentes na matriz.
        candidato.id: j
        for j, candidato in enumerate(candidatos)
    }

    if len(posicoes_candidatos) != len(candidatos):
        raise ValueError("IDs de candidatos repetidos.")

    ids_demandas = {
        demanda.id for demanda in demandas
    }

    if len(ids_demandas) != len(demandas):
        raise ValueError("IDs de demandas repetidos.")

    if not solucao.issubset(posicoes_candidatos.keys()):
        raise ValueError(
            "A solucao contem candidatos inexistentes."
        )

    if len(matriz) != len(demandas):
        raise ValueError(
            "Quantidade de linhas da matriz incorreta."
        )

    for linha in matriz:
        if len(linha) != len(candidatos):
            raise ValueError(
                "Quantidade de colunas incorreta."
            )

        if any(valor not in (0, 1) for valor in linha):
            raise ValueError(
                "A matriz deve conter apenas 0 e 1."
            )

    demandas_cobertas = set()

    for id_candidato in solucao:
        j = posicoes_candidatos[id_candidato]

        for i in range(len(demandas)):
            if matriz[i][j] == 1:
                demandas_cobertas.add(i)

    beneficio_recalculado = Decimal("0")

    for i in sorted(demandas_cobertas):
        beneficio_recalculado += demandas[i].peso

    if beneficio_recalculado != beneficio_informado:
        raise ValueError(
            f"Beneficio inconsistente: "
            f"informado = {beneficio_informado}, "
            f"recalculado = {beneficio_recalculado}"
        )

    ids_cobertos = {
        demandas[i].id
        for i in demandas_cobertas
    }

    return ids_cobertos, beneficio_recalculado