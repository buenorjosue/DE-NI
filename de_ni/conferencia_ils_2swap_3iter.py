"""DE-NI | Atividade 4.3: conferencia do custo do ILS 2-Swap com 3 iteracoes.

Execute a partir da raiz do repositorio:
    py -3.12 -m de_ni.conferencia_ils_2swap_3iter

Este modulo nao modifica os algoritmos e utiliza os modulos experimentais existentes.
"""

import hashlib
import platform
import random
import sys
from datetime import datetime
from pathlib import Path

from de_ni.calibrar_alpha import CENARIOS
from de_ni.experimentos import Cenario, executar_lote, gerar_configuracoes

ALPHAS = [0.8]
VALORES_Q = [1, 3, 5]
SEMENTES = [1301, 1302]
ITERACOES = [3]
METODOS = ["ils_2swap"]


def registrar_ambiente(caminho: Path, raiz: Path, total: int) -> None:
    """Registra protocolo e identificadores dos arquivos usados no lote."""
    linhas = [
        f"Data local: {datetime.now().isoformat()}",
        f"Python: {sys.version}",
        f"Sistema operacional: {platform.platform()}",
        f"Processador informado: {platform.processor()}",
        f"Cenarios: {[item[0] for item in CENARIOS]}",
        f"Metodos: {METODOS}",
        f"Alphas: {ALPHAS}",
        f"Iteracoes: {ITERACOES}",
        f"Valores de q: {VALORES_Q}",
        f"Sementes: {SEMENTES}",
        f"Execucoes previstas: {total}",
        "Completar manualmente: CPU, RAM, commit Git e condicoes de execucao.",
        "SHA-256 dos arquivos usados:",
    ]
    arquivos = sorted((raiz / "de_ni").glob("*.py"))
    for _, grupo, arquivo, _, _, _ in CENARIOS:
        arquivos.append(raiz / "dados" / "benchmarks" / grupo / arquivo)
    for arquivo in arquivos:
        digest = hashlib.sha256(arquivo.read_bytes()).hexdigest()
        linhas.append(f"{digest}  {arquivo.relative_to(raiz)}")
    caminho.write_text("\n".join(linhas) + "\n", encoding="utf-8")


def main() -> None:
    raiz = Path(__file__).resolve().parent.parent
    cenarios = [
        Cenario(nome, grupo, arquivo, p, raio)
        for nome, grupo, arquivo, _, p, raio in CENARIOS
    ]
    configuracoes = gerar_configuracoes(
        metodos=METODOS,
        sementes=SEMENTES,
        alphas=ALPHAS,
        iteracoes=ITERACOES,
        valores_q=VALORES_Q,
    )

    # Semente exclusiva para a ordem do lote, sem alterar a RNG do ILS.
    random.Random(9433).shuffle(configuracoes)

    destino = raiz / "resultados" / "calibracao_ils" / "piloto"
    destino.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    saida = destino / f"conferencia_ils_2swap_3iter_{timestamp}.csv"
    total = len(cenarios) * len(configuracoes)

    registrar_ambiente(saida.with_suffix(".txt"), raiz, total)
    print(f"Execucoes previstas: {total}")
    print(f"Arquivo de resultados: {saida}")
    executar_lote(cenarios, configuracoes, raiz / "dados", saida)


if __name__ == "__main__":
    main()
