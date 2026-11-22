"""DE-NI | Atividade 4.4 | Piloto de 25 iteracoes do ILS First e Best.

Executar a partir da raiz do repositorio (Python 3.12):

    py -3.12 -m de_ni.calibracao_iteracoes_ils_25 --plano
    py -3.12 -m de_ni.calibracao_iteracoes_ils_25 1swap_25_piloto

O piloto usa as mesmas sementes, instancias, alpha e q das execucoes
com 3, 5 e 10 iteracoes. Nenhum algoritmo e alterado.
"""

from __future__ import annotations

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
ITERACOES = 25

LOTES = {
    "1swap_25_piloto": {
        "sementes": list(range(1301, 1311)),
        "metodos_q": {"ils_first": [3, 5], "ils_best": [4, 5]},
        "semente_ordem": 9450,
    },
}


def montar_cenarios() -> list[Cenario]:
    """Reutiliza as tres instancias reservadas para a calibracao."""
    return [
        Cenario(nome, grupo, arquivo, p, raio)
        for nome, grupo, arquivo, _, p, raio in CENARIOS
    ]


def montar_configuracoes(lote: str):
    """Gera a grade do lote sem alterar os geradores dos algoritmos."""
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
    # Gerador separado: a ordem do lote nao altera a semente do ILS.
    random.Random(definicao["semente_ordem"]).shuffle(configuracoes)
    return configuracoes


def registrar_ambiente(
    caminho: Path, raiz: Path, lote: str, quantidade: int
) -> None:
    definicao = LOTES[lote]
    linhas = [
        "DE-NI | Atividade 4.4 | Piloto de 25 iteracoes do ILS",
        f"Data local: {datetime.now().isoformat()}",
        f"Python: {sys.version}",
        f"Sistema operacional: {platform.platform()}",
        f"Processador informado pelo sistema: {platform.processor()}",
        f"Lote: {lote}",
        f"Instancias: {[cenario[0] for cenario in CENARIOS]}",
        f"Alpha: {ALPHA}",
        f"Iteracoes do ILS: {ITERACOES}",
        f"Metodos e q: {definicao['metodos_q']}",
        f"Sementes do ILS: {definicao['sementes']}",
        f"Semente para embaralhar o lote: {definicao['semente_ordem']}",
        f"Quantidade esperada: {quantidade}",
        "Comparar com os CSVs de 10 iteracoes usando a mesma configuracao.",
        "Preservar os CSVs originais de 3, 5 e 10 iteracoes.",
        "Completar manualmente: CPU, memoria RAM, commit e observacoes.",
        "SHA-256 dos modulos Python e benchmarks:",
    ]
    arquivos = sorted((raiz / "de_ni").glob("*.py"))
    arquivos += [
        raiz / "dados" / "benchmarks" / grupo / arquivo
        for _, grupo, arquivo, _, _, _ in CENARIOS
    ]
    for arquivo in arquivos:
        resumo = hashlib.sha256(arquivo.read_bytes()).hexdigest()
        linhas.append(f"{resumo}  {arquivo.relative_to(raiz)}")
    caminho.write_text("\n".join(linhas) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Planeja ou executa o piloto de 25 iteracoes do ILS."
    )
    parser.add_argument("lote", nargs="?", choices=sorted(LOTES))
    parser.add_argument(
        "--plano", action="store_true",
        help="Mostra o planejamento, sem executar os algoritmos.",
    )
    args = parser.parse_args()

    if args.plano:
        for nome, definicao in LOTES.items():
            total = len(CENARIOS) * len(definicao["sementes"]) * sum(
                len(valores) for valores in definicao["metodos_q"].values()
            )
            print(
                f"{nome}: {total} execucoes | alpha={ALPHA} | "
                f"iteracoes={ITERACOES} | "
                f"metodos e q={definicao['metodos_q']} | "
                f"sementes={definicao['sementes']}"
            )
        return

    if args.lote is None:
        parser.error("Informe o lote ou use --plano.")

    raiz = Path(__file__).resolve().parent.parent
    cenarios = montar_cenarios()
    configuracoes = montar_configuracoes(args.lote)
    total = len(cenarios) * len(configuracoes)

    pasta = raiz / "resultados" / "calibracao_ils" / "iteracoes"
    pasta.mkdir(parents=True, exist_ok=True)
    carimbo = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    saida = pasta / f"calibracao_iter_ils_{args.lote}_{carimbo}.csv"
    registrar_ambiente(saida.with_suffix(".txt"), raiz, args.lote, total)
    print(f"Lote: {args.lote}")
    print(f"Execucoes previstas: {total}")
    print(f"CSV: {saida}")
    executar_lote(cenarios, configuracoes, raiz / "dados", saida)


if __name__ == "__main__":
    main()
