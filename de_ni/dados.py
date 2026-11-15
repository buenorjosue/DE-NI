import csv ## Permite ler o arquivo que contém os 88 pontos.
from dataclasses import dataclass ## Permite representar cada ponto cadastrado como um objeto Python.
from decimal import Decimal, InvalidOperation ## Permite trabalhar com valores decimais, principalmente os custos de instalação, sem introduzir os arredondamentos típicos de números de ponto flutuante.
from pathlib import Path ## Facilita encontrar e abrir o arquivo CSV dentro do projeto.

## Aqui estamos informando quais colunas são necessárias para utilizar o dataset.

COLUNAS = (
    "id", "logradouro", "bairro", "Endereço de Busca",
    "impacto", "criticidade", "custo", "Latitude", "Longitude"
)

## A classe Ponto define como as informações de cada registro serão organizadas dentro do Python.

@dataclass(frozen=True) ## O parâmetro frozen=True impede que o programa altere diretamente os atributos de um ponto após sua criação.
class Ponto:
    id: int
    logradouro: str
    bairro: str
    endereco: str
    impacto: Decimal
    criticidade: int
    custo: Decimal
    latitude: float
    longitude: float

    @property ## Permite acessar o resultado de uma função como se fosse um atributo do objeto.
    def peso(self) -> Decimal:
        return self.impacto * self.criticidade


@dataclass(frozen=True)
class NoBenchmark:
    id: int
    peso: Decimal

NoMCLP = Ponto | NoBenchmark

## Função para converter de 5.704,10 para 5704.10.

def converter_numero(valor: str) -> Decimal:
    numero = Decimal(
        valor.strip().replace(".", "").replace(",", ".")
    )

    if not numero.is_finite():
        raise ValueError("Valor numérico inválido")

    return numero

## A função carregar_pontos recebe o caminho de um arquivo CSV e retorna uma lista de objetos Ponto.

def carregar_pontos(caminho: str | Path) -> list[Ponto]:
    pontos = []
    ids = set()

    with Path(caminho).open(
        encoding="utf-8-sig", newline=""
    ) as arquivo:

        leitor = csv.DictReader(arquivo) ## O csv.DictReader transforma cada linha em um dicionário.

        faltando = set(COLUNAS) - set(leitor.fieldnames or [])

        if faltando:
            raise ValueError(f"Colunas ausentes: {sorted(faltando)}")

        for numero_linha, linha in enumerate(leitor, start=2):

            if None in linha or any(
                linha.get(coluna) is None
                or not linha[coluna].strip()
                for coluna in COLUNAS
            ):
                raise ValueError(
                    f"Linha {numero_linha}: campo vazio ou ausente"
                )

            try:
                ponto = Ponto(
                    id=int(linha["id"]),
                    logradouro=linha["logradouro"].strip(),
                    bairro=linha["bairro"].strip(),
                    endereco=linha["Endereço de Busca"].strip(),
                    impacto=converter_numero(linha["impacto"]),
                    criticidade=int(linha["criticidade"]),
                    custo=converter_numero(linha["custo"]),
                    latitude=float(converter_numero(linha["Latitude"])),
                    longitude=float(converter_numero(linha["Longitude"]))
                )

            except (ValueError, InvalidOperation) as erro:
                raise ValueError(
                    f"Linha {numero_linha}: valor inválido"
                ) from erro

            if ponto.id in ids:
                raise ValueError(
                    f"Linha {numero_linha}: ID repetido"
                )

            if (
                ponto.id <= 0
                or ponto.impacto <= 0
                or ponto.criticidade <= 0
                or ponto.custo <= 0
            ):
                raise ValueError(
                    f"Linha {numero_linha}: valor não positivo"
                )

            if not (
                -90 <= ponto.latitude <= 90
                and -180 <= ponto.longitude <= 180
            ):
                raise ValueError(
                    f"Linha {numero_linha}: coordenada inválida"
                )

            ids.add(ponto.id)
            pontos.append(ponto)

    if not pontos:
        raise ValueError("Arquivo sem registros")

    return pontos


if __name__ == "__main__":
    caminho = (
        Path(__file__).resolve().parent.parent
        / "dados"
        / "dataset_deni.csv"
    )

    pontos = carregar_pontos(caminho)

    print(f"Pontos carregados: {len(pontos)}")
    print(f"Primeiro ponto: {pontos[0].logradouro}")
    print(f"Bairro: {pontos[0].bairro}")
    print(f"Impacto: {pontos[0].impacto}")
    print(f"Criticidade: {pontos[0].criticidade}")