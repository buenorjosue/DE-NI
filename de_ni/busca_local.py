import random
from pathlib import Path
from itertools import combinations
from collections.abc import Sequence

from de_ni.dados import NoMCLP, carregar_pontos
from de_ni.cobertura import construir_matriz_cobertura
from de_ni.avaliacao import avaliar_solucao
from de_ni.construcao import construir_solucao


def first_improvement(
    demandas: Sequence[NoMCLP],
    candidatos: Sequence[NoMCLP],
    matriz: list[list[int]],
    solucao_inicial: set[int],
    mostrar_passos: bool = False
) -> set[int]:

    solucao = solucao_inicial.copy()

    ids_candidatos = {
        candidato.id for candidato in candidatos
    }

    if not solucao.issubset(ids_candidatos): ## Essa verificação impede que a busca tente trabalhar com um candidato que não existe na instância.
        raise ValueError(
            "A solução contém IDs de candidatos inexistentes."
        )

    beneficio_atual = avaliar_solucao(
        demandas, candidatos, matriz, solucao
    )

    melhoria = True
    numero_trocas = 0

    while melhoria:
        melhoria = False

        for id_saida in sorted(solucao):

            nao_selecionados = ids_candidatos - solucao

            for id_entrada in sorted(nao_selecionados):

                solucao_vizinha = solucao.copy()

                solucao_vizinha.remove(id_saida)
                solucao_vizinha.add(id_entrada)

                beneficio_novo = avaliar_solucao(
                    demandas,
                    candidatos,
                    matriz,
                    solucao_vizinha
                )

                if beneficio_novo > beneficio_atual:
                    beneficio_anterior = beneficio_atual

                    solucao = solucao_vizinha
                    beneficio_atual = beneficio_novo

                    melhoria = True
                    numero_trocas += 1

                    if mostrar_passos:
                        print(
                            f"Troca {numero_trocas}: "
                            f"sai ID {id_saida}, "
                            f"entra ID {id_entrada}"
                        )
                        print(
                            f"Beneficio: "
                            f"{beneficio_anterior} -> "
                            f"{beneficio_atual}"
                        )

                    break

            if melhoria:
                break

    return solucao

def best_improvement(
    demandas: Sequence[NoMCLP],
    candidatos: Sequence[NoMCLP],
    matriz: list[list[int]],
    solucao_inicial: set[int],
    mostrar_passos: bool = False
) -> set[int]:

    solucao = solucao_inicial.copy()

    ids_candidatos = {
        candidato.id for candidato in candidatos
    }

    if not solucao.issubset(ids_candidatos):
        raise ValueError(
            "A solução contém IDs de candidatos inexistentes."
        )

    beneficio_atual = avaliar_solucao(
        demandas, candidatos, matriz, solucao
    )

    melhoria = True
    numero_trocas = 0

    while melhoria:
        melhoria = False

        melhor_solucao_rodada = solucao.copy()
        melhor_beneficio_rodada = beneficio_atual

        melhor_saida = None
        melhor_entrada = None

        nao_selecionados = sorted(ids_candidatos - solucao)

        for id_saida in sorted(solucao):
            for id_entrada in nao_selecionados:

                solucao_vizinha = solucao.copy()

                solucao_vizinha.remove(id_saida)
                solucao_vizinha.add(id_entrada)

                beneficio_novo = avaliar_solucao(
                    demandas,
                    candidatos,
                    matriz,
                    solucao_vizinha
                )

                if beneficio_novo > melhor_beneficio_rodada:
                    melhor_solucao_rodada = solucao_vizinha
                    melhor_beneficio_rodada = beneficio_novo

                    melhor_saida = id_saida
                    melhor_entrada = id_entrada

        if melhor_beneficio_rodada > beneficio_atual:
            beneficio_anterior = beneficio_atual

            solucao = melhor_solucao_rodada
            beneficio_atual = melhor_beneficio_rodada

            melhoria = True
            numero_trocas += 1

            if mostrar_passos:
                print(
                    f"Troca {numero_trocas}: "
                    f"sai ID {melhor_saida}, "
                    f"entra ID {melhor_entrada}"
                )
                print(
                    f"Beneficio: "
                    f"{beneficio_anterior} -> "
                    f"{beneficio_atual}"
                )

    return solucao

def dois_swap(
    demandas: Sequence[NoMCLP],
    candidatos: Sequence[NoMCLP],
    matriz: list[list[int]],
    solucao_inicial: set[int],
    mostrar_passos: bool = False
) -> set[int]:

    solucao = solucao_inicial.copy()

    ids_candidatos = {
        candidato.id for candidato in candidatos
    }

    if not solucao.issubset(ids_candidatos):
        raise ValueError(
            "A solução contém IDs de candidatos inexistentes."
        )

    if len(solucao) < 2 or len(ids_candidatos - solucao) < 2:
        return solucao

    beneficio_atual = avaliar_solucao(
        demandas, candidatos, matriz, solucao
    )

    melhoria = True
    numero_trocas = 0
    rodada = 0

    while melhoria:
        melhoria = False
        rodada += 1

        if mostrar_passos:
            print(f"\nRodada {rodada}: procurando melhorias...")

        nao_selecionados = sorted(ids_candidatos - solucao)

        for saida_1, saida_2 in combinations(
            sorted(solucao), 2
        ):

            for entrada_1, entrada_2 in combinations(
                nao_selecionados, 2
            ):

                solucao_vizinha = solucao.copy()

                solucao_vizinha.remove(saida_1)
                solucao_vizinha.remove(saida_2)

                solucao_vizinha.add(entrada_1)
                solucao_vizinha.add(entrada_2)

                beneficio_novo = avaliar_solucao(
                    demandas,
                    candidatos,
                    matriz,
                    solucao_vizinha
                )

                if beneficio_novo > beneficio_atual:
                    beneficio_anterior = beneficio_atual

                    solucao = solucao_vizinha
                    beneficio_atual = beneficio_novo

                    melhoria = True
                    numero_trocas += 1

                    if mostrar_passos:
                        print(
                            f"Troca {numero_trocas}: "
                            f"saem IDs {saida_1} e {saida_2}, "
                            f"entram IDs {entrada_1} e {entrada_2}"
                        )
                        print(
                            f"Beneficio: "
                            f"{beneficio_anterior} -> "
                            f"{beneficio_atual}"
                        )

                    break

            if melhoria:
                break

        if not melhoria and mostrar_passos:
            print("Nenhuma melhoria encontrada nesta rodada.")

    return solucao

if __name__ == "__main__":
    caminho = (
        Path(__file__).resolve().parent.parent
        / "dados"
        / "dataset_deni.csv"
    )

    pontos = carregar_pontos(caminho)

    raio_exemplo = 500.0
    p_exemplo = 10
    alpha_exemplo = 0.5
    semente_exemplo = 42

    matriz = construir_matriz_cobertura(
        pontos, pontos, raio_exemplo
    )

    gerador = random.Random(semente_exemplo)

    solucao_inicial = construir_solucao(
        pontos,
        pontos,
        matriz,
        p=p_exemplo,
        alpha=alpha_exemplo,
        gerador=gerador
    )

    beneficio_inicial = avaliar_solucao(
        pontos, pontos, matriz, solucao_inicial
    )

    print("Iniciando busca local 2-Swap...")

    solucao_melhorada = dois_swap(
        pontos,
        pontos,
        matriz,
        solucao_inicial,
        mostrar_passos=True
    )

    beneficio_final = avaliar_solucao(
        pontos, pontos, matriz, solucao_melhorada
    )

    print("\n--- RESULTADO FINAL ---")
    print(f"Solucao inicial: {sorted(solucao_inicial)}")
    print(f"Beneficio inicial: {beneficio_inicial}")

    print(f"\nSolucao 2-Swap: {sorted(solucao_melhorada)}")
    print(f"Beneficio final: {beneficio_final}")

    print(f"Instalacoes selecionadas: {len(solucao_melhorada)}")