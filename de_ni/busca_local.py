import random
from pathlib import Path

from de_ni.dados import Ponto, carregar_pontos
from de_ni.cobertura import construir_matriz_cobertura
from de_ni.avaliacao import avaliar_solucao
from de_ni.construcao import construir_solucao


def first_improvement(
    demandas: list[Ponto],
    candidatos: list[Ponto],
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
    demandas: list[Ponto],
    candidatos: list[Ponto],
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

    gerador = random.Random(42)

    solucao_inicial = construir_solucao(
        pontos,
        pontos,
        matriz,
        p=10,
        alpha=0.5,
        gerador=gerador
    )

    beneficio_inicial = avaliar_solucao(
        pontos, pontos, matriz, solucao_inicial
    )

    solucao_first = first_improvement(
        pontos, pontos, matriz, solucao_inicial
    )

    solucao_best = best_improvement(
        pontos,
        pontos,
        matriz,
        solucao_inicial,
        mostrar_passos=True
    )

    beneficio_first = avaliar_solucao(
        pontos, pontos, matriz, solucao_first
    )

    beneficio_best = avaliar_solucao(
        pontos, pontos, matriz, solucao_best
    )

    print("\n--- COMPARACAO ---")

    print(f"Solucao inicial: {sorted(solucao_inicial)}")
    print(f"Beneficio inicial: {beneficio_inicial}")

    print(f"\nFirst Improvement: {sorted(solucao_first)}")
    print(f"Beneficio First: {beneficio_first}")

    print(f"\nBest Improvement: {sorted(solucao_best)}")
    print(f"Beneficio Best: {beneficio_best}")

    print(f"\nInstalacoes selecionadas: {len(solucao_best)}")
