"""DE-NI | Atividade 4.5 | Sensibilidade de alpha no ILS First/Best.

Executar na raiz do repositorio, com Python 3.12:

    py -3.12 -m de_ni.sensibilidade_alpha_ils_45 --plano
    py -3.12 -m de_ni.sensibilidade_alpha_ils_45 alpha05_1swap_piloto
    py -3.12 -m de_ni.sensibilidade_alpha_ils_45 alpha09_1swap_piloto

ATENCAO: a referencia alpha=0.8 e as sementes 1301..1310 com
10 iteracoes JA ESTAO nos CSVs da Atividade 4.4. Nao as repetir.
Cada lote aqui possui 120 execucoes. Os lotes sao independentes.
Este arquivo apenas orquestra experimentos. Nao altera os algoritmos.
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

ITERACOES = 10
SEMENTES = list(range(1301, 1311))
METODOS_Q = {"ils_first": (3, 5), "ils_best": (4, 5)}

LOTES = {
    "alpha05_1swap_piloto": {"alpha": 0.5, "semente_ordem": 9452},
    "alpha09_1swap_piloto": {"alpha": 0.9, "semente_ordem": 9453},
}


def montar_cenarios() -> list[Cenario]:
    """Usa as tres instancias reservadas para a calibracao 4.1 a 4.4."""
    return [
        Cenario(nome, grupo, arquivo, p, raio)
        for nome, grupo, arquivo, _, p, raio in CENARIOS
    ]


def montar_configuracoes(lote: str):
    definicao = LOTES[lote]
    configuracoes = []
    for metodo, valores_q in METODOS_Q.items():
        configuracoes.extend(
            gerar_configuracoes(
                metodos=[metodo],
                sementes=SEMENTES,
                alphas=[definicao["alpha"]],
                iteracoes=[ITERACOES],
                valores_q=list(valores_q),
            )
        )
    # Apenas a ordem de execucao. Nao altera a semente de cada ILS.
    random.Random(definicao["semente_ordem"]).shuffle(configuracoes)
    chaves = [
        (c.metodo, c.semente, c.alpha, c.iteracoes, c.q)
        for c in configuracoes
    ]
    if len(chaves) != len(set(chaves)):
        raise ValueError("Configuracoes duplicadas no lote.")
    return configuracoes


def arquivos_de_entrada(raiz: Path) -> list[Path]:
    codigo = sorted((raiz / "de_ni").glob("*.py"))
    benchmarks = [
        raiz / "dados" / "benchmarks" / grupo / arquivo
        for _, grupo, arquivo, _, _, _ in CENARIOS
    ]
    if not codigo:
        raise FileNotFoundError("Nenhum modulo em de_ni/*.py.")
    for caminho in benchmarks:
        if not caminho.is_file():
            raise FileNotFoundError(f"Benchmark nao encontrado: {caminho}")
    return codigo + benchmarks


def sha256(caminho: Path) -> str:
    hash_obj = hashlib.sha256()
    with caminho.open("rb") as arq:
        while bloco := arq.read(1024 * 1024):
            hash_obj.update(bloco)
    return hash_obj.hexdigest()


def registrar_ambiente(
    saida_txt: Path, raiz: Path, lote: str, total: int,
    arquivos: list[Path]
) -> None:
    definicao = LOTES[lote]
    linhas = [
        "DE-NI | Atividade 4.5 | Sensibilidade de alpha do ILS",
        f"Data local: {datetime.now().isoformat(timespec='seconds')}",
        f"Python: {sys.version}",
        f"Sistema: {platform.platform()}",
        f"Processador identificado: {platform.processor()}",
        f"Lote: {lote}",
        f"Instancias: {[c[0] for c in CENARIOS]}",
        f"Alpha: {definicao['alpha']}",
        f"Iteracoes: {ITERACOES}",
        f"Metodos e q: {METODOS_Q}",
        f"Sementes de execucao: {SEMENTES}",
        f"Semente para ordenar: {definicao['semente_ordem']}",
        f"Quantidade esperada: {total}",
        "Comparacao: alpha=0.8, 10 iteracoes, mesmas 10 sementes,",
        "CSV original de First/Best da Atividade 4.4.",
        "Nao utilizar pmed1, GR150 ou Nova Iguacu na selecao.",
        "Preencher manualmente: CPU, RAM, commit e observacoes.",
        "SHA-256 dos modulos e dos dados de entrada:",
    ]
    for arquivo in arquivos:
        linhas.append(f"{sha256(arquivo)}  {arquivo.relative_to(raiz)}")
    saida_txt.write_text("\n".join(linhas) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Sensibilidade do alpha do ILS em 3 instancias."
    )
    parser.add_argument("lote", nargs="?", choices=sorted(LOTES))
    parser.add_argument(
        "--plano", action="store_true",
        help="Mostra os lotes e as quantidades, sem executar algoritmos."
    )
    args = parser.parse_args()

    if args.plano:
        for nome, definicao in LOTES.items():
            configuracoes = montar_configuracoes(nome)
            print(
                f"{nome}: {len(CENARIOS) * len(configuracoes)} execucoes | "
                f"alpha={definicao['alpha']} | iteracoes={ITERACOES} | "
                f"metodos e q={METODOS_Q} | sementes={SEMENTES}"
            )
        print("Referencia alpha=0.8: reutilizar CSVs da Atividade 4.4.")
        return

    if args.lote is None:
        parser.error("Informe um lote ou use --plano.")

    raiz = Path(__file__).resolve().parent.parent
    entradas = arquivos_de_entrada(raiz)
    cenarios = montar_cenarios()
    configuracoes = montar_configuracoes(args.lote)
    total = len(cenarios) * len(configuracoes)
    if total != 120:
        raise ValueError(f"Total inesperado para o lote: {total}.")

    pasta = raiz / "resultados" / "calibracao_ils" / "sensibilidade_alpha"
    pasta.mkdir(parents=True, exist_ok=True)
    carimbo = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    saida_csv = pasta / f"sensibilidade_alpha_ils_{args.lote}_{carimbo}.csv"
    saida_txt = saida_csv.with_suffix(".txt")
    registrar_ambiente(saida_txt, raiz, args.lote, total, entradas)

    print(f"Lote: {args.lote}")
    print(f"Execucoes previstas: {total}")
    print(f"CSV: {saida_csv}")
    executar_lote(cenarios, configuracoes, raiz / "dados", saida_csv)

    with saida_txt.open("a", encoding="utf-8") as arquivo:
        arquivo.write(f"CSV concluido SHA-256: {sha256(saida_csv)}\n")
        arquivo.write(f"Fim local: {datetime.now().isoformat(timespec='seconds')}\n")
    print("Arquivos CSV e TXT preservados. Nao modificar os CSVs originais.")


if __name__ == "__main__":
    main()
