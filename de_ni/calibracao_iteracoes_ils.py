"""DE-NI | Atividade 4.4.1: inicio da calibracao de iteracoes do ILS.

Executar a partir da raiz do repositorio, no Python 3.12:
    py -3.12 -m de_ni.calibracao_iteracoes_ils --plano
    py -3.12 -m de_ni.calibracao_iteracoes_ils 1swap_5_parte1
    py -3.12 -m de_ni.calibracao_iteracoes_ils 2swap_5_piloto

Reutiliza as 3 iteracoes e as sementes 1301... existentes da Atividade 4.3
como referencia para as comparacoes pareadas; nao as executa novamente.
Nao altera os algoritmos nem executa testes automatizados.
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
ITERACOES = 5

# q escolhido na 4.3: compromisso e maior qualidade media.
# Para 2-Swap, q=1 e apenas referencia adicional de menor tempo.
LOTES = {
    "1swap_5_parte1": {
        "sementes": list(range(1301, 1311)),
        "metodos_q": {
            "ils_first": [3, 5],
            "ils_best": [4, 5],
        },
        "semente_ordem": 9441,
    },
    "2swap_5_piloto": {
        "sementes": [1301, 1302],
        "metodos_q": {
            "ils_2swap": [1, 3, 5],
        },
        "semente_ordem": 9442,
    },
}


def montar_cenarios() -> list[Cenario]:
    """Usa exatamente as tres instancias de calibracao ja conhecidas."""
    return [
        Cenario(nome, grupo, arquivo, p, raio)
        for nome, grupo, arquivo, _, p, raio in CENARIOS
    ]


def montar_configuracoes(lote: str):
    """Monta cada busca com seus q candidatos, sem combinacoes indevidas."""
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
    caminho: Path, raiz: Path, lote: str, total: int
) -> None:
    """Guarda protocolo, ambiente e hashes dos arquivos do experimento."""
    definicao = LOTES[lote]
    linhas = [
        "DE-NI | Atividade 4.4.1 | Calibracao de iteracoes do ILS",
        f"Data local: {datetime.now().isoformat()}",
        f"Python: {sys.version}",
        f"Sistema operacional: {platform.platform()}",
        f"Processador informado pelo sistema: {platform.processor()}",
        f"Lote: {lote}",
        f"Cenarios: {[item[0] for item in CENARIOS]}",
        f"Alpha fixo: {ALPHA}",
        f"Maximo de iteracoes do ILS: {ITERACOES}",
        f"Metodos e valores de q: {definicao['metodos_q']}",
        f"Sementes dos algoritmos: {definicao['sementes']}",
        f"Semente apenas para embaralhar o lote: {definicao['semente_ordem']}",
        f"Execucoes previstas: {total}",
        "Referencia de 3 iteracoes: CSVs originais da Atividade 4.3; ",
        "nao repetidos neste lote.",
        "Registrar manualmente: CPU, RAM, commit Git e condicoes de execucao.",
        "Hashes SHA-256 dos arquivos envolvidos:",
    ]
    arquivos = list(sorted((raiz / "de_ni").glob("*.py")))
    for _, grupo, nome_arquivo, _, _, _ in CENARIOS:
        arquivos.append(raiz / "dados" / "benchmarks" / grupo / nome_arquivo)

    for arquivo in arquivos:
        resumo = hashlib.sha256(arquivo.read_bytes()).hexdigest()
        linhas.append(f"{resumo}  {arquivo.relative_to(raiz)}")

    caminho.write_text("\n".join(linhas) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Primeiros lotes da calibracao de iteracoes do ILS."
    )
    parser.add_argument("lote", nargs="?", choices=sorted(LOTES))
    parser.add_argument(
        "--plano", action="store_true",
        help="Mostra o planejamento sem executar algoritmos nem criar arquivos.",
    )
    args = parser.parse_args()

    if args.plano:
        for nome in sorted(LOTES):
            definicao = LOTES[nome]
            total = (
                len(CENARIOS) * len(definicao["sementes"])
                * sum(len(valores) for valores in definicao["metodos_q"].values())
            )
            print(
                f"{nome}: {total} execucoes | "
                f"q por metodo={definicao['metodos_q']} | "
                f"sementes={definicao['sementes']} | "
                f"iteracoes={ITERACOES} | alpha={ALPHA}"
            )
        return

    if args.lote is None:
        parser.error("Informe o lote ou utilize --plano.")

    raiz = Path(__file__).resolve().parent.parent
    cenarios = montar_cenarios()
    configuracoes = montar_configuracoes(args.lote)
    total = len(cenarios) * len(configuracoes)

    pasta_saida = raiz / "resultados" / "calibracao_ils" / "iteracoes"
    pasta_saida.mkdir(parents=True, exist_ok=True)
    momento = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    saida = pasta_saida / f"calibracao_iter_ils_{args.lote}_{momento}.csv"

    registrar_ambiente(saida.with_suffix(".txt"), raiz, args.lote, total)
    print(f"Lote: {args.lote}")
    print(f"Execucoes previstas: {total}")
    print(f"CSV: {saida}")
    executar_lote(cenarios, configuracoes, raiz / "dados", saida)


if __name__ == "__main__":
    main()
