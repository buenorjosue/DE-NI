"""DE-NI | Atividade 4.4: completa as cinco iteracoes do ILS.

Uso, a partir da raiz do repositorio:
    py -3.12 -m de_ni.calibracao_iteracoes_ils_complemento --plano
    py -3.12 -m de_ni.calibracao_iteracoes_ils_complemento 1swap_5_parte2
    py -3.12 -m de_ni.calibracao_iteracoes_ils_complemento 2swap_5_restantes

Nao repete as execucoes de cinco iteracoes ja feitas na Atividade 4.4.
Nao modifica os algoritmos de construcao, perturbacao, busca ou aceitacao.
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

LOTES = {
    "1swap_5_parte2": {
        "sementes": list(range(1311, 1331)),
        "metodos_q": {"ils_first": [3, 5], "ils_best": [4, 5]},
        "semente_ordem": 9443,
    },
    "2swap_5_restantes": {
        "sementes": list(range(1303, 1311)),
        "metodos_q": {"ils_2swap": [1, 3, 5]},
        "semente_ordem": 9444,
    },
}


def montar_cenarios() -> list[Cenario]:
    return [
        Cenario(nome, grupo, arquivo, p, raio)
        for nome, grupo, arquivo, _, p, raio in CENARIOS
    ]


def montar_configuracoes(lote: str):
    definicao = LOTES[lote]
    configs = []
    for metodo, valores_q in definicao["metodos_q"].items():
        configs.extend(
            gerar_configuracoes(
                metodos=[metodo],
                sementes=definicao["sementes"],
                alphas=[ALPHA],
                iteracoes=[ITERACOES],
                valores_q=valores_q,
            )
        )
    random.Random(definicao["semente_ordem"]).shuffle(configs)
    return configs


def registrar_ambiente(caminho: Path, raiz: Path, lote: str, total: int) -> None:
    definicao = LOTES[lote]
    linhas = [
        "DE-NI | Atividade 4.4 | Complemento da calibracao de iteracoes",
        f"Data local: {datetime.now().isoformat()}",
        f"Python: {sys.version}",
        f"Sistema operacional: {platform.platform()}",
        f"Processador informado: {platform.processor()}",
        f"Lote: {lote}",
        f"Instancias: {[c[0] for c in CENARIOS]}",
        f"Alpha: {ALPHA}",
        f"Iteracoes: {ITERACOES}",
        f"Metodos e q: {definicao['metodos_q']}",
        f"Sementes dos algoritmos: {definicao['sementes']}",
        f"Semente de embaralhamento: {definicao['semente_ordem']}",
        f"Execucoes previstas: {total}",
        "Nao repetir os lotes 1swap_5_parte1 e 2swap_5_piloto.",
        "Referencia de 3 iteracoes: CSVs originais da Atividade 4.3.",
        "Registrar manualmente: commit Git, CPU, RAM e condicoes de execucao.",
        "Arquivos com hashes SHA-256:",
    ]

    arquivos = list(sorted((raiz / "de_ni").glob("*.py")))
    for _, grupo, arquivo, _, _, _ in CENARIOS:
        arquivos.append(raiz / "dados" / "benchmarks" / grupo / arquivo)

    for arquivo in arquivos:
        resumo = hashlib.sha256(arquivo.read_bytes()).hexdigest()
        linhas.append(f"{resumo}  {arquivo.relative_to(raiz)}")

    caminho.write_text("\n".join(linhas) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Completa os lotes de cinco iteracoes do ILS."
    )
    parser.add_argument("lote", nargs="?", choices=sorted(LOTES))
    parser.add_argument("--plano", action="store_true")
    args = parser.parse_args()

    if args.plano:
        for nome, definicao in sorted(LOTES.items()):
            total = len(CENARIOS) * len(definicao["sementes"]) * sum(
                len(valores) for valores in definicao["metodos_q"].values()
            )
            print(
                f"{nome}: {total} execucoes | "
                f"sementes={definicao['sementes']} | "
                f"q por metodo={definicao['metodos_q']} | "
                f"alpha={ALPHA} | iteracoes={ITERACOES}"
            )
        return

    if args.lote is None:
        parser.error("Informe o lote ou use --plano.")

    raiz = Path(__file__).resolve().parent.parent
    cenarios = montar_cenarios()
    configuracoes = montar_configuracoes(args.lote)
    total = len(cenarios) * len(configuracoes)
    saida_pasta = raiz / "resultados" / "calibracao_ils" / "iteracoes"
    saida_pasta.mkdir(parents=True, exist_ok=True)
    momento = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    saida = saida_pasta / f"calibracao_iter_ils_{args.lote}_{momento}.csv"

    registrar_ambiente(saida.with_suffix(".txt"), raiz, args.lote, total)
    print(f"Lote: {args.lote}")
    print(f"Execucoes previstas: {total}")
    print(f"CSV: {saida}")
    executar_lote(cenarios, configuracoes, raiz / "dados", saida)


if __name__ == "__main__":
    main()
