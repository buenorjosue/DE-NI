from collections.abc import Callable, Sequence ## Callable representa uma função ou outro objeto que pode ser chamado
from dataclasses import dataclass
from decimal import Decimal
from time import perf_counter ## Responsável pela medição do tempo

from de_ni.dados import NoMCLP, Ponto
from de_ni.validacao import validar_solucao


@dataclass
class ResultadoExecucao:
    metodo: str
    solucao: set[int]
    ids_cobertos: set[int]
    total_demandas: int
    beneficio: Decimal
    peso_total: Decimal
    cobertura_simples: Decimal
    cobertura_ponderada: Decimal | None
    custo_implantacao: Decimal | None
    tempo_segundos: float


def calcular_custo(
    candidatos: Sequence[NoMCLP],
    solucao: set[int]
) -> Decimal | None:

    custo_total = Decimal("0")

    for candidato in candidatos: ## Percorremos todos os candidatos, mas consideramos somente aqueles que foram selecionados.
        if candidato.id in solucao:

            if not isinstance(candidato, Ponto):
                return None

            custo_total += candidato.custo

    return custo_total


def medir_execucao(
    metodo: str,
    executar: Callable[[], tuple[set[int], Decimal]], ## Isso indica que o parâmetro executar recebe uma função que não exige argumentos no momento da chamada e que retorna uma tupla contendo um conjunto de IDs e um benefício.
    demandas: Sequence[NoMCLP],
    candidatos: Sequence[NoMCLP],
    matriz: list[list[int]],
    p: int
) -> ResultadoExecucao:

    inicio = perf_counter()

    solucao, beneficio = executar()

    fim = perf_counter()

    tempo_segundos = fim - inicio

    ids_cobertos, beneficio_validado = validar_solucao( ## Ele verificará a viabilidade da solução e a consistência do benefício informado pelo algoritmo.
        demandas,
        candidatos,
        matriz,
        solucao,
        p,
        beneficio
    )

    total_demandas = len(demandas)

    if total_demandas == 0:
        raise ValueError("A instancia nao possui demandas.")

    peso_total = sum( ## Esse valor representa o benefício que seria obtido caso todas as demandas estivessem cobertas.
        (demanda.peso for demanda in demandas),
        Decimal("0")
    )

    cobertura_simples = (
        Decimal(len(ids_cobertos))
        / Decimal(total_demandas)
        * 100
    )

    if peso_total > 0:
        cobertura_ponderada = (
            beneficio_validado / peso_total * 100
        )
    else:
        cobertura_ponderada = None ## Nas nossas instâncias atuais, esperamos que o peso total seja positivo. Ainda assim, deixamos o tratamento dessa situação explícito.
 
    custo_implantacao = calcular_custo(
        candidatos, solucao
    )

    return ResultadoExecucao(
        metodo=metodo,
        solucao=solucao.copy(),
        ids_cobertos=ids_cobertos,
        total_demandas=total_demandas,
        beneficio=beneficio_validado,
        peso_total=peso_total,
        cobertura_simples=cobertura_simples,
        cobertura_ponderada=cobertura_ponderada,
        custo_implantacao=custo_implantacao,
        tempo_segundos=tempo_segundos
    )