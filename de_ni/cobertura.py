from math import asin, cos, radians, sin, sqrt
from pathlib import Path

from de_ni.dados import Ponto, carregar_pontos

RAIO_TERRA_METROS = 6_371_000.0 ## Esse valor representa o raio aproximado da Terra em metros.


def distancia_haversine(ponto_i: Ponto, ponto_j: Ponto) -> float:
    lat_i = radians(ponto_i.latitude)
    lon_i = radians(ponto_i.longitude)

    lat_j = radians(ponto_j.latitude)
    lon_j = radians(ponto_j.longitude)

    delta_lat = lat_j - lat_i
    delta_lon = lon_j - lon_i

    a = (
        sin(delta_lat / 2) ** 2 ## A operação ** 2 significa elevar um valor ao quadrado.
        + cos(lat_i) * cos(lat_j) * sin(delta_lon / 2) ** 2
    )

    a = min(1.0, max(0.0, a))

    distancia = 2 * RAIO_TERRA_METROS * asin(sqrt(a))

    return distancia


def construir_matriz_cobertura(
    demandas: list[Ponto],
    candidatos: list[Ponto],
    raio_metros: float
) -> list[list[int]]:

    if raio_metros <= 0:
        raise ValueError(
            "O raio de cobertura deve ser maior que zero."
        )

    matriz = []

    for demanda in demandas:
        linha = []

        for candidato in candidatos:
            distancia = distancia_haversine(demanda, candidato)

            if distancia <= raio_metros:
                linha.append(1)
            else:
                linha.append(0)

        matriz.append(linha)

    return matriz


if __name__ == "__main__":
    caminho = (
        Path(__file__).resolve().parent.parent
        / "dados"
        / "dataset_deni.csv"
    )

    pontos = carregar_pontos(caminho)

    demandas = pontos
    candidatos = pontos

    raio_exemplo = 500.0

    matriz = construir_matriz_cobertura(
        demandas, candidatos, raio_exemplo
    )

    indices = {
        ponto.id: indice
        for indice, ponto in enumerate(pontos)
    }

    i = indices[5]
    j = indices[45]

    distancia = distancia_haversine(pontos[i], pontos[j])

    print(f"Pontos de demanda: {len(demandas)}")
    print(f"Locais candidatos: {len(candidatos)}")
    print(f"Raio utilizado: {raio_exemplo} metros")
    print(f"Dimensões: {len(matriz)} x {len(matriz[0])}")
    print(f"Distância entre IDs 5 e 45: {distancia:.1f} m")
    print(f"Cobertura da demanda 5 pelo candidato 45: {matriz[i][j]}")
    print(f"Total de valores 1: {sum(sum(linha) for linha in matriz)}")
    print(f"Cobertura da demanda 5 pelo candidato 45: {matriz}")