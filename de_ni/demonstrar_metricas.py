import random
from pathlib import Path
from collections.abc import Sequence

from de_ni.dados import NoMCLP, carregar_pontos
from de_ni.cobertura import construir_matriz_cobertura
from de_ni.benchmarks import ler_or_library
from de_ni.redes import (
    floyd_warshall,
    construir_cobertura_rede
)
from de_ni.construcao import construir_solucao
from de_ni.avaliacao import avaliar_solucao
from de_ni.grasp import executar_grasp
from de_ni.ils import executar_ils
from de_ni.metricas import (
    ResultadoExecucao,
    medir_execucao
)


def exibir_resultado(resultado: ResultadoExecucao):

    print(f"\n=== {resultado.metodo} ===")

    print(f"Solucao: {sorted(resultado.solucao)}")
    print(f"Instalacoes: {len(resultado.solucao)}")

    print(f"Beneficio: {resultado.beneficio}")
    print(f"Peso total: {resultado.peso_total}")

    print(
        f"Demandas cobertas: "
        f"{len(resultado.ids_cobertos)}"
        f"/{resultado.total_demandas}"
    )

    print(
        f"Cobertura simples: "
        f"{resultado.cobertura_simples:.2f}%"
    )

    if resultado.cobertura_ponderada is not None:
        print(
            f"Cobertura ponderada: "
            f"{resultado.cobertura_ponderada:.2f}%"
        )
    else:
        print("Cobertura ponderada: N/A")

    if resultado.custo_implantacao is not None:
        print(
            f"Custo de implantacao: "
            f"R$ {resultado.custo_implantacao:.2f}"
        )
    else:
        print("Custo de implantacao: N/A")

    print(
        f"Tempo computacional: "
        f"{resultado.tempo_segundos:.6f} segundos"
    )


def demonstrar(
    nome: str,
    nos: Sequence[NoMCLP],
    matriz: list[list[int]],
    p: int,
    raio: float,
    semente: int
):

    alpha = 0.5
    max_iteracoes = 5
    q = 2

    print(f"\n===== INSTANCIA: {nome} =====")
    print(f"Quantidade de nos: {len(nos)}")
    print(f"Raio: {raio}")
    print(f"p: {p}")
    print(f"Alpha: {alpha}")
    print(f"Semente: {semente}")
    print(f"Iteracoes das metaheuristicas: {max_iteracoes}")
    print(f"q do ILS: {q}")

    def executar_construcao():

        gerador = random.Random(semente)

        solucao = construir_solucao(
            demandas=nos,
            candidatos=nos,
            matriz=matriz,
            p=p,
            alpha=alpha,
            gerador=gerador,
            mostrar_passos=False
        )

        beneficio = avaliar_solucao(
            nos, nos, matriz, solucao
        )

        return solucao, beneficio

    resultado_construcao = medir_execucao(
        metodo="Construcao",
        executar=executar_construcao,
        demandas=nos,
        candidatos=nos,
        matriz=matriz,
        p=p
    )

    resultado_grasp = medir_execucao(
        metodo="GRASP First",
        executar=lambda: executar_grasp( ## O lambda permite criar uma pequena função sem precisar atribuir um nome a ela.
            demandas=nos,
            candidatos=nos,
            matriz=matriz,
            p=p,
            alpha=alpha,
            max_iteracoes=max_iteracoes,
            tipo_busca="first",
            semente=semente,
            mostrar_passos=False
        ),
        demandas=nos,
        candidatos=nos,
        matriz=matriz,
        p=p
    )

    resultado_ils = medir_execucao(
        metodo="ILS First",
        executar=lambda: executar_ils(
            demandas=nos,
            candidatos=nos,
            matriz=matriz,
            p=p,
            alpha=alpha,
            q=q,
            max_iteracoes=max_iteracoes,
            tipo_busca="first",
            semente=semente,
            mostrar_passos=False
        ),
        demandas=nos,
        candidatos=nos,
        matriz=matriz,
        p=p
    )

    exibir_resultado(resultado_construcao)
    exibir_resultado(resultado_grasp)
    exibir_resultado(resultado_ils)


if __name__ == "__main__":

    pasta = (
        Path(__file__).resolve().parent.parent
        / "dados"
    )

    # Instancia de Nova Iguacu

    pontos = carregar_pontos(
        pasta / "dataset_deni.csv"
    )

    matriz_ni = construir_matriz_cobertura(
        pontos, pontos, 500.0
    )

    demonstrar(
        nome="Nova Iguacu",
        nos=pontos,
        matriz=matriz_ni,
        p=10,
        raio=500.0,
        semente=42
    )

    # Instancia da OR-Library

    instancia = ler_or_library(
        pasta
        / "benchmarks"
        / "or_library"
        / "pmed6.txt"
    )

    distancias = floyd_warshall(
        instancia.distancias_diretas
    )

    matriz_benchmark = construir_cobertura_rede(
        distancias, 50
    )

    demonstrar(
        nome=instancia.nome,
        nos=instancia.nos,
        matriz=matriz_benchmark,
        p=5,
        raio=50,
        semente=7
    )