from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

from de_ni.dados import NoBenchmark
from de_ni.redes import criar_matriz_distancias

@dataclass
class InstanciaBenchmark:
    nome: str
    nos: list[NoBenchmark]
    distancias_diretas: list[list[float]]
    p_original: int | None ## Utilizamos int | None porque alguns arquivos possuem um valor original de p, enquanto outros não.

def ler_linhas(caminho: str | Path) -> list[list[str]]:
    with Path(caminho).open(encoding="utf-8-sig") as arquivo:
        linhas = [
            linha.split()
            for linha in arquivo
            if linha.strip()
        ]

    if not linhas:
        raise ValueError("Arquivo vazio.")

    return linhas

def ler_or_library(
    caminho: str | Path
) -> InstanciaBenchmark:

    linhas = ler_linhas(caminho)

    n, m, p = map(int, linhas[0])

    if n < 1 or not 1 <= p <= n:
        raise ValueError("Cabecalho invalido.")

    registros = linhas[1:]

    if len(registros) != m:
        raise ValueError("Quantidade de arestas incorreta.")

    arestas = []

    for registro in registros:
        origem, destino, comprimento = map(int, registro)

        arestas.append(
            (origem, destino, comprimento)
        )

    nos = [
        NoBenchmark(id=i, peso=Decimal("1")) ## Como a OR-Library não fornece pesos de demanda nesses arquivos, atribuímos peso 1 a cada nó.
        for i in range(1, n + 1)
    ]

    distancias = criar_matriz_distancias(n, arestas)

    return InstanciaBenchmark(
        nome=Path(caminho).stem,
        nos=nos,
        distancias_diretas=distancias,
        p_original=p
    )

def ler_galvao_revelle(
    caminho: str | Path,
    aceitar_formato_provisorio: bool = False
) -> InstanciaBenchmark:

    if not aceitar_formato_provisorio:
        raise ValueError(
            "A interpretacao dos pesos GR ainda "
            "precisa ser confirmada."
        )

    linhas = ler_linhas(caminho)

    n, m, campo_3, campo_4 = map(int, linhas[0])

    registros = linhas[1:]

    if n < 1 or m < n:
        raise ValueError("Cabecalho invalido.")

    if len(registros) != m:
        raise ValueError("Quantidade de arestas incorreta.")

    arestas = []
    nos = []

    for indice, registro in enumerate(registros):

        quantidade_campos = 4 if indice < n else 3

        if len(registro) != quantidade_campos:
            raise ValueError("Formato GR inesperado.")

        origem, destino, comprimento = map(
            int, registro[:3]
        )

        arestas.append(
            (origem, destino, comprimento)
        )

        if indice < n:
            peso = Decimal(registro[3])

            if not peso.is_finite() or peso < 0:
                raise ValueError("Peso invalido.")

            nos.append(
                NoBenchmark(
                    id=indice + 1,
                    peso=peso
                )
            )

    distancias = criar_matriz_distancias(n, arestas)

    return InstanciaBenchmark(
        nome=Path(caminho).stem,
        nos=nos,
        distancias_diretas=distancias,
        p_original=None
    )

if __name__ == "__main__":
    from de_ni.redes import (
        floyd_warshall,
        construir_cobertura_rede
    )
    from de_ni.grasp import executar_grasp
    from de_ni.ils import executar_ils
    from de_ni.validacao import validar_solucao

    pasta = (
        Path(__file__).resolve().parent.parent
        / "dados"
        / "benchmarks"
    )

    configuracoes = [
        ("or_library", "pmed1.txt", 5, 50),
        ("or_library", "pmed2.txt", 10, 50),
        ("or_library", "pmed6.txt", 5, 30),
        ("galvao_revelle", "GR100.txt", 8, 65),
        ("galvao_revelle", "GR150.txt", 8, 80)
    ]

    for grupo, arquivo, p, raio in configuracoes:

        caminho = pasta / grupo / arquivo

        if grupo == "or_library":
            instancia = ler_or_library(caminho)
        else:
            instancia = ler_galvao_revelle(
                caminho,
                aceitar_formato_provisorio=True
            )

        distancias = floyd_warshall(
            instancia.distancias_diretas
        )

        matriz = construir_cobertura_rede(
            distancias, raio
        )

        nos = instancia.nos

        print(f"\n=== {instancia.nome} ===")

        if grupo == "galvao_revelle":
            print("Interpretacao provisoria dos pesos GR.")

        print(f"Quantidade de nos: {len(nos)}")
        print(f"Instalacoes: {p}")
        print(f"Raio: {raio}")
        print(f"Peso total: {sum(no.peso for no in nos)}")
        print(f"Relacoes de cobertura: {sum(map(sum, matriz))}")

        solucao_grasp, beneficio_grasp = executar_grasp(
            demandas=nos,
            candidatos=nos,
            matriz=matriz,
            p=p,
            alpha=0.5,
            max_iteracoes=5,
            tipo_busca="first",
            semente=7,
            mostrar_passos=True
        )

        solucao_ils, beneficio_ils = executar_ils(
            demandas=nos,
            candidatos=nos,
            matriz=matriz,
            p=p,
            alpha=0.5,
            q=2,
            max_iteracoes=5,
            tipo_busca="first",
            semente=7,
            mostrar_passos=True
        )

        
        cobertas_grasp, _ = validar_solucao(
            nos,
            nos,
            matriz,
            solucao_grasp,
            p,
            beneficio_grasp
        )

        cobertas_ils, _ = validar_solucao(
            nos,
            nos,
            matriz,
            solucao_ils,
            p,
            beneficio_ils
        )

        print("\nValidacao GRASP: OK")
        print(f"Demandas cobertas: {len(cobertas_grasp)}")
        print(f"Solucao GRASP: {sorted(solucao_grasp)}")
        print(f"Beneficio GRASP: {beneficio_grasp}")

        print("\nValidacao ILS: OK")
        print(f"Demandas cobertas: {len(cobertas_ils)}")
        print(f"Solucao ILS: {sorted(solucao_ils)}")
        print(f"Beneficio ILS: {beneficio_ils}")