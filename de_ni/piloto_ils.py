"""DE-NI | Atividade 4.3.1: piloto da intensidade de perturbacao q.

Execucao (pasta raiz do repositorio):
    py -3.12 -m de_ni.piloto_ils 1swap
    py -3.12 -m de_ni.piloto_ils base
    py -3.12 -m de_ni.piloto_ils 2swap

Reutiliza os algoritmos existentes. Nao altera ILS, GRASP nem as buscas locais.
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

ALPHAS = [0.8]
SEMENTES_1SWAP = [951, 952]
SEMENTES_2SWAP = [951]
VALORES_Q_1SWAP = [1, 2, 3, 4, 5]
VALORES_Q_2SWAP = [1, 3, 5]
ITERACOES_1SWAP = 3
ITERACOES_2SWAP = 1
LOTES = ("1swap", "base", "2swap")


def montar_configuracoes(lote: str):
    """Monta apenas as combinacoes aplicaveis ao lote informado."""
    if lote == "1swap":
        return gerar_configuracoes(
            metodos=["ils_first", "ils_best"],
            sementes=SEMENTES_1SWAP,
            alphas=ALPHAS,
            iteracoes=[ITERACOES_1SWAP],
            valores_q=VALORES_Q_1SWAP,
        )

    if lote == "2swap":
        return gerar_configuracoes(
            metodos=["ils_2swap"],
            sementes=SEMENTES_2SWAP,
            alphas=ALPHAS,
            iteracoes=[ITERACOES_2SWAP],
            valores_q=VALORES_Q_2SWAP,
        )

    if lote == "base":
        # Uma construcao + uma busca local, sem perturbacao.
        # Serve como referencia da solucao inicial melhorada do ILS.
        basicas = gerar_configuracoes(
            metodos=["grasp_first", "grasp_best"],
            sementes=SEMENTES_1SWAP,
            alphas=ALPHAS,
            iteracoes=[1],
            valores_q=[],
        )
        intensiva = gerar_configuracoes(
            metodos=["grasp_2swap"],
            sementes=SEMENTES_2SWAP,
            alphas=ALPHAS,
            iteracoes=[1],
            valores_q=[],
        )
        return basicas + intensiva

    raise ValueError(f"Lote desconhecido: {lote}")


def registrar_ambiente(
    caminho: Path,
    raiz: Path,
    lote: str,
    quantidade_execucoes: int,
) -> None:
    """Preserva configuracao e hashes para rastreabilidade do piloto."""
    linhas = [
        f"Data local: {datetime.now().isoformat()}",
        f"Python: {sys.version}",
        f"Sistema operacional: {platform.platform()}",
        f"Processador informado pelo sistema: {platform.processor()}",
        f"Lote: {lote}",
        f"Cenarios: {[item[0] for item in CENARIOS]}",
        f"Alphas: {ALPHAS}",
        f"Sementes 1-Swap: {SEMENTES_1SWAP}",
        f"Sementes 2-Swap: {SEMENTES_2SWAP}",
        f"q 1-Swap: {VALORES_Q_1SWAP}",
        f"q 2-Swap: {VALORES_Q_2SWAP}",
        f"Iteracoes ILS 1-Swap: {ITERACOES_1SWAP}",
        f"Iteracoes ILS 2-Swap: {ITERACOES_2SWAP}",
        f"Execucoes previstas: {quantidade_execucoes}",
        "Completar manualmente: CPU, RAM, commit Git e condicoes de execucao.",
        "SHA-256 dos arquivos usados:",
    ]

    arquivos = sorted((raiz / "de_ni").glob("*.py"))
    for _, grupo, nome_arquivo, _, _, _ in CENARIOS:
        arquivos.append(raiz / "dados" / "benchmarks" / grupo / nome_arquivo)

    for arquivo in arquivos:
        resumo = hashlib.sha256(arquivo.read_bytes()).hexdigest()
        linhas.append(f"{resumo}  {arquivo.relative_to(raiz)}")

    caminho.write_text("\n".join(linhas) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Executa um lote do piloto de q do ILS."
    )
    parser.add_argument(
        "lote", choices=LOTES,
        help="1swap: ILS First/Best; base: solucoes iniciais; 2swap: ILS 2-Swap",
    )
    args = parser.parse_args()

    cenarios = [
        Cenario(nome, grupo, nome_arquivo, p, raio)
        for nome, grupo, nome_arquivo, _, p, raio in CENARIOS
    ]
    configuracoes = montar_configuracoes(args.lote)

    # Apenas a ordem do lote muda. Cada algoritmo recebe sua propria semente.
    random.Random(9431).shuffle(configuracoes)

    raiz = Path(__file__).resolve().parent.parent
    pasta = raiz / "resultados" / "calibracao_ils" / "piloto"
    pasta.mkdir(parents=True, exist_ok=True)
    instante = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    saida = pasta / f"piloto_ils_{args.lote}_{instante}.csv"
    total = len(cenarios) * len(configuracoes)

    registrar_ambiente(saida.with_suffix(".txt"), raiz, args.lote, total)
    print(f"Lote: {args.lote}")
    print(f"Execucoes previstas: {total}")
    print(f"Arquivo: {saida}")
    executar_lote(cenarios, configuracoes, raiz / "dados", saida)


if __name__ == "__main__":
    main()
