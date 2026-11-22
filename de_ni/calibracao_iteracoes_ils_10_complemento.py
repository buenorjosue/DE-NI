"""DE-NI | Atividade 4.4: complemento de 10 iteracoes do ILS.

A partir da raiz do repositorio, no Python 3.12:
    py -3.12 -m de_ni.calibracao_iteracoes_ils_10_complemento --plano
    py -3.12 -m de_ni.calibracao_iteracoes_ils_10_complemento 1swap_10_parte2

Execute primeiro 1swap_10_parte2 e analise seus resultados.
O lote 2swap_10_restantes so deve ser executado apos decisao metodologica.
Nenhum dos algoritmos e modificado por este modulo.
As referencias de 5 iteracoes existentes nao serao repetidas.
"""

import argparse
import hashlib
import platform
import random
import sys
from datetime import datetime
from pathlib import Path

from de_ni.calibrar_alpha import CENARIOS
from de_ni.experimentos import Cenario, executar_lote, gerar_configuracoes

ALPHA = 0.8
ITERACOES = 10

LOTES = {
    "1swap_10_parte2": {
        "sementes": list(range(1311, 1331)),
        "metodos_q": {"ils_first": [3, 5], "ils_best": [4, 5]},
        "semente_ordem": 9447,
    },
    "2swap_10_restantes": {
        "sementes": list(range(1303, 1311)),
        "metodos_q": {"ils_2swap": [3, 5]},
        "semente_ordem": 9448,
    },
}


def montar_cenarios() -> list[Cenario]:
    """Reaproveita exatamente os cenarios da calibracao 4.3/4.4."""
    return [
        Cenario(nome, grupo, arquivo, p, raio)
        for nome, grupo, arquivo, _, p, raio in CENARIOS
    ]


def montar_configuracoes(lote: str):
    definicao = LOTES[lote]
    configuracoes = []
    for metodo, valores_q in definicao["metodos_q"].items():
        configuracoes.extend(
            gerar_configuracoes(
                metodos=[metodo],
                sementes=definicao["sementes"],
                alphas=[ALPHA],
                iteracoes=[ITERACOES],
                valores_q=valores_q,
            )
        )
    random.Random(definicao["semente_ordem"]).shuffle(configuracoes)
    return configuracoes


def registrar_ambiente(
    caminho: Path, raiz: Path, lote: str, quantidade: int
) -> None:
    definicao = LOTES[lote]
    linhas = [
        "DE-NI | Atividade 4.4 | Complemento de 10 iteracoes do ILS",
        f"Data local: {datetime.now().isoformat()}",
        f"Versao do Python: {sys.version}",
        f"Sistema operacional: {platform.platform()}",
        f"Processador informado pelo sistema: {platform.processor()}",
        f"Lote: {lote}",
        f"Instancias: {[cenario[0] for cenario in CENARIOS]}",
        f"Alpha fixo: {ALPHA}",
        f"Maximo de iteracoes do ILS: {ITERACOES}",
        f"Metodos e valores de q: {definicao['metodos_q']}",
        f"Sementes dos algoritmos: {definicao['sementes']}",
        f"Semente usada apenas para embaralhar: {definicao['semente_ordem']}",
        f"Execucoes previstas: {quantidade}",
        "Comparar com o(s) CSV(s) de 5 iteracoes da Atividade 4.4.",
        "Nao repetir as execucoes de 3 nem de 5 iteracoes.",
        "Registrar manualmente: commit Git, CPU, RAM e condicoes de execucao.",
        "Hashes SHA-256 de codigo e benchmarks:",
    ]
    arquivos = sorted((raiz / "de_ni").glob("*.py"))
    arquivos += [
        raiz / "dados" / "benchmarks" / grupo / arquivo
        for _, grupo, arquivo, _, _, _ in CENARIOS
    ]
    for arquivo in arquivos:
        hash_sha256 = hashlib.sha256(arquivo.read_bytes()).hexdigest()
        linhas.append(f"{hash_sha256}  {arquivo.relative_to(raiz)}")
    caminho.write_text("\n".join(linhas) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Planeja ou executa o complemento de 10 iteracoes do ILS."
    )
    parser.add_argument("lote", nargs="?", choices=sorted(LOTES))
    parser.add_argument(
        "--plano", action="store_true",
        help="Exibe o planejamento sem executar os algoritmos.",
    )
    argumentos = parser.parse_args()

    if argumentos.plano:
        for nome, definicao in sorted(LOTES.items()):
            total = len(CENARIOS) * len(definicao["sementes"]) * sum(
                len(valores) for valores in definicao["metodos_q"].values()
            )
            print(
                f"{nome}: {total} execucoes | "
                f"iteracoes={ITERACOES} | alpha={ALPHA} | "
                f"metodos e q={definicao['metodos_q']} | "
                f"sementes={definicao['sementes']}"
            )
        return

    if argumentos.lote is None:
        parser.error("Informe o lote ou use --plano.")

    raiz = Path(__file__).resolve().parent.parent
    cenarios = montar_cenarios()
    configuracoes = montar_configuracoes(argumentos.lote)
    total = len(cenarios) * len(configuracoes)

    pasta_saida = raiz / "resultados" / "calibracao_ils" / "iteracoes"
    pasta_saida.mkdir(parents=True, exist_ok=True)
    carimbo = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    saida = pasta_saida / (
        f"calibracao_iter_ils_{argumentos.lote}_{carimbo}.csv"
    )

    registrar_ambiente(saida.with_suffix(".txt"), raiz, argumentos.lote, total)
    print(f"Lote: {argumentos.lote}")
    print(f"Execucoes previstas: {total}")
    print(f"Arquivo CSV: {saida}")
    executar_lote(cenarios, configuracoes, raiz / "dados", saida)


if __name__ == "__main__":
    main()
