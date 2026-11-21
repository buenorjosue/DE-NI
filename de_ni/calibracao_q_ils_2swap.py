"""DE-NI | Atividade 4.3: calibracao complementar de q para ILS 2-Swap.

Execute a partir da pasta raiz do repositorio:
    py -3.12 -m de_ni.calibracao_q_ils_2swap q135_restantes
    py -3.12 -m de_ni.calibracao_q_ils_2swap q24_completo

Pressuposto: o CSV do piloto de 3 iteracoes ja contem q=1,3,5,
com sementes 1301 e 1302, em pmed2, pmed6 e GR100.

Este modulo executa apenas configuracoes faltantes, sem alterar o ILS.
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

METODOS = ["ils_2swap"]
ALPHAS = [0.8]
ITERACOES = [3]

# Nenhuma configuracao destes lotes repete o piloto complementar anterior.
LOTES = {
    "q135_restantes": {
        "valores_q": [1, 3, 5],
        "sementes": list(range(1303, 1311)),
        "semente_ordem": 9434,
    },
    "q24_completo": {
        "valores_q": [2, 4],
        "sementes": list(range(1301, 1311)),
        "semente_ordem": 9435,
    },
}


def registrar_ambiente(
    caminho: Path,
    raiz: Path,
    lote: str,
    quantidade: int,
    valores_q: list[int],
    sementes: list[int],
) -> None:
    """Registra parametros, maquina e SHA-256 para rastreabilidade."""
    linhas = [
        f"Data local: {datetime.now().isoformat()}",
        f"Python: {sys.version}",
        f"Sistema: {platform.platform()}",
        f"Processador informado: {platform.processor()}",
        f"Lote: {lote}",
        f"Cenarios: {[item[0] for item in CENARIOS]}",
        f"Metodos: {METODOS}",
        f"Alpha: {ALPHAS}",
        f"Iteracoes: {ITERACOES}",
        f"Valores de q: {valores_q}",
        f"Sementes: {sementes}",
        f"Execucoes previstas: {quantidade}",
        "Completar manualmente: CPU, memoria RAM, commit Git e condicoes de execucao.",
        "Arquivos com SHA-256:",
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
        description="Executa apenas as combinacoes faltantes de q do ILS 2-Swap."
    )
    parser.add_argument("lote", choices=sorted(LOTES))
    args = parser.parse_args()

    dados_lote = LOTES[args.lote]
    valores_q = dados_lote["valores_q"]
    sementes = dados_lote["sementes"]

    cenarios = [
        Cenario(nome, grupo, arquivo, p, raio)
        for nome, grupo, arquivo, _, p, raio in CENARIOS
    ]
    configuracoes = gerar_configuracoes(
        metodos=METODOS,
        sementes=sementes,
        alphas=ALPHAS,
        iteracoes=ITERACOES,
        valores_q=valores_q,
    )

    # Altera apenas a ordem das configuracoes, sem interferir na RNG do ILS.
    random.Random(dados_lote["semente_ordem"]).shuffle(configuracoes)

    raiz = Path(__file__).resolve().parent.parent
    destino = raiz / "resultados" / "calibracao_ils" / "calibracao"
    destino.mkdir(parents=True, exist_ok=True)
    momento = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    saida = destino / f"calibracao_q_2swap_{args.lote}_{momento}.csv"
    total = len(cenarios) * len(configuracoes)

    registrar_ambiente(
        saida.with_suffix(".txt"), raiz, args.lote, total, valores_q, sementes
    )
    print(f"Lote: {args.lote}")
    print(f"Execucoes previstas: {total}")
    print(f"Arquivo de resultados: {saida}")
    executar_lote(cenarios, configuracoes, raiz / "dados", saida)


if __name__ == "__main__":
    main()
