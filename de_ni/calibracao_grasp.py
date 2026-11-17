import argparse
import hashlib
import platform
import random
import sys
from datetime import datetime
from pathlib import Path

from de_ni.calibrar_alpha import CENARIOS
from de_ni.experimentos import Cenario, executar_lote, gerar_configuracoes

ALPHAS = [0.5, 0.8, 0.9]

# Cada configuracao aparece em um unico lote; nao repetimos sementes.
# 30 sementes para First e Best; 10 sementes para 2-Swap.
LOTES = {
    "1swap_3_parte1": (["grasp_first", "grasp_best"], [3], range(1101, 1111)),
    "1swap_3_parte2": (["grasp_first", "grasp_best"], [3], range(1111, 1131)),
    "1swap_5": (["grasp_first", "grasp_best"], [5], range(1101, 1131)),
    "1swap_10": (["grasp_first", "grasp_best"], [10], range(1101, 1131)),
    "1swap_25": (["grasp_first", "grasp_best"], [25], range(1101, 1131)),
    "1swap_50": (["grasp_first", "grasp_best"], [50], range(1101, 1131)),
    "2swap_1": (["grasp_2swap"], [1], range(1101, 1111)),
    "2swap_3": (["grasp_2swap"], [3], range(1101, 1111)),
    "2swap_5": (["grasp_2swap"], [5], range(1101, 1111)),
}


def registrar_ambiente(
    caminho: Path, raiz: Path, lote: str,
    metodos: list[str], iteracoes: list[int], sementes: list[int], total: int
) -> None:
    linhas = [
        f"Data local: {datetime.now().isoformat()}",
        f"Python: {sys.version}",
        f"Sistema operacional: {platform.platform()}",
        f"Processador informado pelo sistema: {platform.processor()}",
        f"Lote: {lote}",
        f"Metodos: {metodos}",
        f"Instancias: {[item[0] for item in CENARIOS]}",
        f"Alphas: {ALPHAS}",
        f"Iteracoes: {iteracoes}",
        f"Sementes: {sementes}",
        f"Execucoes planejadas: {total}",
        "Preencher manualmente: CPU, RAM, commit Git e condicoes de execucao.",
        "SHA-256 dos arquivos usados:",
    ]
    arquivos = sorted((raiz / "de_ni").glob("*.py"))
    for _, grupo, nome_arquivo, _, _, _ in CENARIOS:
        arquivos.append(raiz / "dados" / "benchmarks" / grupo / nome_arquivo)
    for arquivo in arquivos:
        digest = hashlib.sha256(arquivo.read_bytes()).hexdigest()
        linhas.append(f"{digest}  {arquivo.relative_to(raiz)}")
    caminho.write_text("\n".join(linhas) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Executa um lote da calibracao gradual do GRASP."
    )
    parser.add_argument("lote", choices=LOTES, help="Nome do lote a executar")
    args = parser.parse_args()

    metodos, iteracoes, intervalo_sementes = LOTES[args.lote]
    sementes = list(intervalo_sementes)
    cenarios = [
        Cenario(nome, grupo, arquivo, p, raio)
        for nome, grupo, arquivo, _, p, raio in CENARIOS
    ]
    configuracoes = gerar_configuracoes(
        metodos=metodos,
        sementes=sementes,
        alphas=ALPHAS,
        iteracoes=iteracoes,
        valores_q=[],
    )

    # A ordem aleatoria e reproduzivel. O gerador interno de cada GRASP
    # continua sendo criado a partir da semente experimental registrada.
    random.Random(9420).shuffle(configuracoes)

    raiz = Path(__file__).resolve().parent.parent
    pasta_saida = raiz / "resultados" / "calibracao_grasp" / "calibracao"
    pasta_saida.mkdir(parents=True, exist_ok=True)
    identificador = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    saida = pasta_saida / f"calibracao_{args.lote}_{identificador}.csv"
    total = len(cenarios) * len(configuracoes)

    registrar_ambiente(
        saida.with_suffix(".txt"), raiz, args.lote,
        metodos, iteracoes, sementes, total
    )
    print(f"Lote: {args.lote}")
    print(f"Execucoes previstas: {total}")
    print(f"Arquivo de resultados: {saida}")
    executar_lote(cenarios, configuracoes, raiz / "dados", saida)


if __name__ == "__main__":
    main()