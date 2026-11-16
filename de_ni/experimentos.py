import csv ## Exportar os resultados experimentais
import random
from collections.abc import Sequence
from dataclasses import dataclass ## Organizar os cenários e as configurações
from datetime import datetime ## Identificar cada lote de execuções com data e hora
from decimal import Decimal
from pathlib import Path

from de_ni.dados import NoMCLP, carregar_pontos
from de_ni.cobertura import construir_matriz_cobertura
from de_ni.benchmarks import ler_or_library, ler_galvao_revelle
from de_ni.redes import floyd_warshall, construir_cobertura_rede
from de_ni.construcao import construir_solucao
from de_ni.avaliacao import avaliar_solucao
from de_ni.grasp import executar_grasp
from de_ni.ils import executar_ils
from de_ni.metricas import ResultadoExecucao, medir_execucao


METODOS = (
    "construcao",
    "grasp_first", "grasp_best", "grasp_2swap",
    "ils_first", "ils_best", "ils_2swap"
)

BUSCAS = {
    "first": "first",
    "best": "best",
    "2swap": "2-swap"
}


@dataclass(frozen=True)
class Cenario: ## Essa classe representa uma instância do problema com seus parâmetros de cobertura.
    nome: str
    grupo: str
    arquivo: str
    p: int
    raio: float


@dataclass(frozen=True)
class Configuracao: ## Essa segunda classe representa a configuração de um algoritmo.
    metodo: str
    semente: int
    alpha: float
    iteracoes: int | None = None
    q: int | None = None


def gerar_configuracoes( ## Ela recebe as listas de métodos, sementes e parâmetros e produz todas as combinações correspondentes.
    metodos: Sequence[str], ## Inicialmente, verifica se os métodos existem, se alpha está entre zero e um e se as iterações e os valores de q são positivos, quando aplicáveis.
    sementes: Sequence[int],
    alphas: Sequence[float],
    iteracoes: Sequence[int],
    valores_q: Sequence[int]
) -> list[Configuracao]:

    if not metodos or not sementes or not alphas:
        raise ValueError("Informe metodos, sementes e alphas.")

    if any(metodo not in METODOS for metodo in metodos):
        raise ValueError("Metodo desconhecido.")

    if any(not 0 <= alpha <= 1 for alpha in alphas):
        raise ValueError("Alpha invalido.")

    if any(m != "construcao" for m in metodos):
        if not iteracoes or any(t < 1 for t in iteracoes):
            raise ValueError("Numero de iteracoes invalido.")

    if any(m.startswith("ils_") for m in metodos):
        if not valores_q or any(q < 1 for q in valores_q):
            raise ValueError("Valor de q invalido.")

    configuracoes = []

    for metodo in metodos:
        for semente in sementes:
            for alpha in alphas:
                if metodo == "construcao":
                    configuracoes.append(
                        Configuracao(metodo, semente, alpha)
                    )

                elif metodo.startswith("grasp_"):
                    for t in iteracoes:
                        configuracoes.append(
                            Configuracao(metodo, semente, alpha, t)
                        )

                else:
                    for t in iteracoes:
                        for q in valores_q:
                            configuracoes.append(
                                Configuracao(metodo, semente, alpha, t, q)
                            )

    return configuracoes


def preparar_cenario( ## Essa função é responsável por carregar os dados e construir a matriz de cobertura adequada para cada instância.
    cenario: Cenario,
    pasta_dados: Path,
    permitir_gr_provisorio: bool = False
) -> tuple[Sequence[NoMCLP], list[list[int]]]:

    if cenario.grupo == "nova_iguacu":
        pontos = carregar_pontos(pasta_dados / cenario.arquivo)
        matriz = construir_matriz_cobertura(
            pontos, pontos, cenario.raio
        )
        return pontos, matriz

    caminho = pasta_dados / "benchmarks" / cenario.grupo / cenario.arquivo

    if cenario.grupo == "or_library":
        instancia = ler_or_library(caminho)

    elif cenario.grupo == "galvao_revelle":
        instancia = ler_galvao_revelle(
            caminho,
            aceitar_formato_provisorio=permitir_gr_provisorio
        )

    else:
        raise ValueError("Grupo de instancia desconhecido.")

    distancias = floyd_warshall(instancia.distancias_diretas)
    matriz = construir_cobertura_rede(distancias, cenario.raio)

    return instancia.nos, matriz


def executar_configuracao(
    config: Configuracao,
    nos: Sequence[NoMCLP],
    matriz: list[list[int]],
    p: int
) -> tuple[set[int], Decimal]:

    if config.metodo == "construcao":
        gerador = random.Random(config.semente)
        solucao = construir_solucao(
            nos, nos, matriz, p, config.alpha, gerador,
            mostrar_passos=False
        )
        beneficio = avaliar_solucao(nos, nos, matriz, solucao)
        return solucao, beneficio

    familia, busca = config.metodo.split("_", 1)
    tipo_busca = BUSCAS[busca]

    if config.iteracoes is None:
        raise ValueError("Informe o numero de iteracoes.")

    if familia == "grasp":
        return executar_grasp(
            demandas=nos, candidatos=nos, matriz=matriz,
            p=p, alpha=config.alpha,
            max_iteracoes=config.iteracoes,
            tipo_busca=tipo_busca, semente=config.semente,
            mostrar_passos=False
        )

    if familia == "ils":
        if config.q is None:
            raise ValueError("Informe q para o ILS.")

        return executar_ils(
            demandas=nos, candidatos=nos, matriz=matriz,
            p=p, alpha=config.alpha, q=config.q,
            max_iteracoes=config.iteracoes,
            tipo_busca=tipo_busca, semente=config.semente,
            mostrar_passos=False
        )

    raise ValueError("Familia de metodo desconhecida.")


CAMPOS = (
    "instancia", "grupo", "arquivo", "leitura_gr_provisoria",
    "total_demandas", "p", "raio", "unidade_raio",
    "metodo", "semente", "alpha", "iteracoes", "q",
    "beneficio", "peso_total", "quantidade_coberta",
    "cobertura_simples", "cobertura_ponderada",
    "custo_implantacao", "tempo_segundos",
    "ids_selecionados", "ids_cobertos"
)


def montar_linha( ## Essa função transforma os objetos Cenario, Configuracao e ResultadoExecucao em um dicionário.
    cenario: Cenario,
    config: Configuracao,
    resultado: ResultadoExecucao
) -> dict:

    return {
        "instancia": cenario.nome,
        "grupo": cenario.grupo,
        "arquivo": cenario.arquivo,
        "leitura_gr_provisoria": (
            "sim" if cenario.grupo == "galvao_revelle" else None
        ),
        "total_demandas": resultado.total_demandas,
        "p": cenario.p,
        "raio": cenario.raio,
        "unidade_raio": (
            "m" if cenario.grupo == "nova_iguacu" else "rede"
        ),
        "metodo": resultado.metodo,
        "semente": config.semente,
        "alpha": config.alpha,
        "iteracoes": config.iteracoes,
        "q": config.q,
        "beneficio": resultado.beneficio,
        "peso_total": resultado.peso_total,
        "quantidade_coberta": len(resultado.ids_cobertos),
        "cobertura_simples": resultado.cobertura_simples,
        "cobertura_ponderada": resultado.cobertura_ponderada,
        "custo_implantacao": resultado.custo_implantacao,
        "tempo_segundos": resultado.tempo_segundos,
        "ids_selecionados": " ".join(map(str, sorted(resultado.solucao))),
        "ids_cobertos": " ".join(map(str, sorted(resultado.ids_cobertos)))
    }


def executar_lote( ## Essa função integra todas as outras partes.
    cenarios: Sequence[Cenario], 
    configuracoes: Sequence[Configuracao],
    pasta_dados: Path,
    caminho_saida: Path,
    permitir_gr_provisorio: bool = False
) -> None:

    if not cenarios or not configuracoes:
        raise ValueError("Nenhuma execucao planejada.")

    caminho_saida.parent.mkdir(parents=True, exist_ok=True)
    total = len(cenarios) * len(configuracoes)
    numero = 0

    with caminho_saida.open("x", encoding="utf-8-sig", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=CAMPOS, delimiter=";")
        escritor.writeheader()
        arquivo.flush()

        for cenario in cenarios:
            nos, matriz = preparar_cenario(
                cenario, pasta_dados, permitir_gr_provisorio
            )

            if not 1 <= cenario.p <= len(nos):
                raise ValueError(f"p invalido em {cenario.nome}.")

            for config in configuracoes:
                if config.q is not None:
                    limite_q = min(cenario.p, len(nos) - cenario.p)
                    if not 1 <= config.q <= limite_q:
                        raise ValueError(f"q invalido em {cenario.nome}.")

            for config in configuracoes:
                print(
                    f"[{numero + 1}/{total}] {cenario.nome} | "
                    f"{config.metodo} | semente={config.semente} | "
                    f"alpha={config.alpha} | iteracoes={config.iteracoes} | "
                    f"q={config.q}", flush=True
                )

                resultado = medir_execucao(
                    metodo=config.metodo,
                    executar=lambda: executar_configuracao(
                        config, nos, matriz, cenario.p
                    ),
                    demandas=nos, candidatos=nos,
                    matriz=matriz, p=cenario.p
                )

                escritor.writerow(montar_linha(cenario, config, resultado))
                arquivo.flush()
                numero += 1

                print(
                    f"Beneficio = {resultado.beneficio} | "
                    f"Tempo = {resultado.tempo_segundos:.6f} s"
                )

    print(f"\nExecucoes concluidas: {numero}/{total}")
    print(f"Resultados salvos em: {caminho_saida}")


if __name__ == "__main__":
    raiz = Path(__file__).resolve().parent.parent

    disponiveis = {
        "nova_iguacu": Cenario("nova_iguacu", "nova_iguacu", "dataset_deni.csv", 10, 500),
        "pmed1": Cenario("pmed1", "or_library", "pmed1.txt", 5, 50),
        "pmed2": Cenario("pmed2", "or_library", "pmed2.txt", 10, 50),
        "pmed6": Cenario("pmed6", "or_library", "pmed6.txt", 5, 50),
        "GR100": Cenario("GR100", "galvao_revelle", "GR100.txt", 8, 65),
        "GR150": Cenario("GR150", "galvao_revelle", "GR150.txt", 8, 80)
    }

    cenarios = [
        Cenario(
            "nova_iguacu_p2",
            "nova_iguacu",
            "dataset_deni.csv",
            2,
            500
        )
    ]

    metodos = list(METODOS)

    configuracoes = gerar_configuracoes(
        metodos=metodos,
        sementes=[42],
        alphas=[0.5],
        iteracoes=[1],
        valores_q=[2]
    )

    identificador = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    caminho_saida = raiz / "resultados" / f"piloto_{identificador}.csv"

    executar_lote(
        cenarios, configuracoes, raiz / "dados", caminho_saida,
        permitir_gr_provisorio=False
    )