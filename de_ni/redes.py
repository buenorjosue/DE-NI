from math import inf, isfinite

def criar_matriz_distancias(
    n: int,
    arestas: list[tuple[int, int, int]]
) -> list[list[float]]:

    matriz = [ ## Inicialmente, consideramos que nenhum vértice está conectado aos demais.
        [inf] * n
        for _ in range(n)
    ]

    for i in range(n): ## Definimos que a distância de cada vértice até ele mesmo é zero.
        matriz[i][i] = 0

    for origem, destino, comprimento in arestas:
        if not (1 <= origem <= n and 1 <= destino <= n):
            raise ValueError("Vertice inexistente.")

        if comprimento < 0:
            raise ValueError("Comprimento negativo.")

        i = origem - 1
        j = destino - 1

        if i != j:
            matriz[i][j] = comprimento ## Registramos o comprimento nos dois sentidos, pois consideramos a rede não direcionada.
            matriz[j][i] = comprimento

    return matriz


def floyd_warshall(
    matriz: list[list[float]]
) -> list[list[float]]:

    distancias = [
        linha.copy()
        for linha in matriz
    ]

    n = len(distancias)

    for k in range(n): ## O algoritmo investiga se passar por k produz um caminho menor entre i e j.
        for i in range(n):
            for j in range(n):

                alternativa = (
                    distancias[i][k] + distancias[k][j]
                )

                if alternativa < distancias[i][j]:
                    distancias[i][j] = alternativa

    return distancias


def construir_cobertura_rede(
    distancias: list[list[float]],
    raio: float
) -> list[list[int]]:

    if not isfinite(raio) or raio < 0:
        raise ValueError("Raio de cobertura invalido.")

    matriz = []

    for linha_distancias in distancias:
        linha_cobertura = []

        for distancia in linha_distancias:
            if distancia <= raio:
                linha_cobertura.append(1)
            else:
                linha_cobertura.append(0)

        matriz.append(linha_cobertura)

    return matriz