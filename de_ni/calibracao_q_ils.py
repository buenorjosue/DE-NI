"""DE-NI | Atividade 4.3.2: calibracao gradual da perturbacao q do ILS.

Uso no diretorio raiz do repositorio:
    py -3.12 -m de_ni.calibracao_q_ils 1swap_parte1
    py -3.12 -m de_ni.calibracao_q_ils 1swap_parte2

Este modulo executa apenas ILS First e ILS Best, sem alterar os
algoritmos e sem executar testes automatizados.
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
VALORES_Q = [1, 2, 3, 4, 5]
ITERACOES = [3]
METODOS = ["ils_first", "ils_best"]

# As duas faixas nao se sobrepoem: 30 sementes por configuracao.
LOTES = {
    "1swap_parte1": list(range(1301, 1311)),
    "1swap_parte2": list(range(1311, 1331)),
}


def registrar_ambiente(
    caminho: Path, raiz: Path, lote: str,
    sementes: list[int], total: int
) -> None:
    """Registra o protocolo, o ambiente e os arquivos que participaram."""
    linhas = [
        f"Data local: {datetime.now().isoformat()}",
        f"Python: {sys.version}",
        f"Sistema operacional: {platform.platform()}",
        f"Processador informado pelo sistema: {platform.processor()}",
        f"Lote: {lote}",
        f"Cenarios: {[item[0] for item in CENARIOS]}",
        f"Metodos: {METODOS}",
        f"Alphas: {ALPHAS}",
        f"Iteracoes: {ITERACOES}",
        f"Valores de q: {VALORES_Q}",
        f"Sementes: {sementes}",
        f"Execucoes previstas: {total}",
        "Registrar manualmente: CPU, RAM, commit Git e condicoes de execucao.",
        "Hashes SHA-256:",
    ]
    arquivos = sorted((raiz / "de_ni").glob("*.py"))
    for _, grupo, arquivo, _, _, _ in CENARIOS:
        arquivos.append(raiz / "dados" / "benchmarks" / grupo / arquivo)
    for arquivo in arquivos:
        resumo = hashlib.sha256(arquivo.read_bytes()).hexdigest()
        linhas.append(f"{resumo}  {arquivo.relative_to(raiz)}")
    caminho.write_text("\n".join(linhas) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Executa um lote da calibracao de q do ILS First e Best."
    )
    parser.add_argument("lote", choices=LOTES)
    args = parser.parse_args()

    sementes = LOTES[args.lote]
    cenarios = [
        Cenario(nome, grupo, arquivo, p, raio)
        for nome, grupo, arquivo, _, p, raio in CENARIOS
    ]
    configuracoes = gerar_configuracoes(
        metodos=METODOS,
        sementes=sementes,
        alphas=ALPHAS,
        iteracoes=ITERACOES,
        valores_q=VALORES_Q,
    )

    # Esta semente so embaralha a ordem do lote; nao interfere no ILS.
    random.Random(9432).shuffle(configuracoes)
    raiz = Path(__file__).resolve().parent.parent
    pasta_saida = raiz / "resultados" / "calibracao_ils" / "calibracao"
    pasta_saida.mkdir(parents=True, exist_ok=True)
    momento = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    saida = pasta_saida / f"calibracao_q_{args.lote}_{momento}.csv"
    total = len(cenarios) * len(configuracoes)

    registrar_ambiente(saida.with_suffix(".txt"), raiz, args.lote, sementes, total)
    print(f"Lote: {args.lote}")
    print(f"Execucoes previstas: {total}")
    print(f"Arquivo de resultados: {saida}")
    executar_lote(cenarios, configuracoes, raiz / "dados", saida)


if __name__ == "__main__":
    main()
