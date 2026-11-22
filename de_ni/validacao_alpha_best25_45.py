"""DE-NI | Atividade 4.5 | Verificacao focalizada de alpha no ILS Best.

Executar a partir da raiz do repositorio DE-NI, com Python 3.12:

    py -3.12 -m de_ni.validacao_alpha_best25_45 --plano
    py -3.12 -m de_ni.validacao_alpha_best25_45 best_q5_alpha09_25_piloto

Este lote executa apenas 30 configuracoes novas com alpha=0.9,
ILS Best, q=5, 25 iteracoes, sementes 1301..1310 e 3 instancias.
A referencia alpha=0.8 ja existe no piloto de 25 iteracoes da Atividade 4.4.
Nao repetir a referencia e nao alterar os algoritmos originais.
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

LOTES = {
    "best_q5_alpha09_25_piloto": {
        "metodo": "ils_best",
        "alpha": 0.9,
        "q": 5,
        "iteracoes": 25,
        "sementes": list(range(1301, 1311)),
        "semente_ordem": 9454,
    }
}


def montar_configuracoes(lote: str):
    d = LOTES[lote]
    configs = gerar_configuracoes(
        metodos=[d["metodo"]],
        sementes=d["sementes"],
        alphas=[d["alpha"]],
        iteracoes=[d["iteracoes"]],
        valores_q=[d["q"]],
    )
    # Embaralhar a ordem de execucao nao altera as sementes do ILS.
    random.Random(d["semente_ordem"]).shuffle(configs)
    chaves = [(c.metodo, c.semente, c.alpha, c.iteracoes, c.q) for c in configs]
    if len(chaves) != len(set(chaves)) or len(chaves) != 10:
        raise ValueError("Grade experimental inesperada ou duplicada.")
    return configs


def hash_arquivo(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for bloco in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(bloco)
    return digest.hexdigest()


def registrar_ambiente(path: Path, raiz: Path, lote: str, n_exec: int) -> None:
    d = LOTES[lote]
    arquivos = sorted((raiz / "de_ni").glob("*.py"))
    arquivos += [
        raiz / "dados" / "benchmarks" / grupo / arquivo
        for _, grupo, arquivo, _, _, _ in CENARIOS
    ]
    if not arquivos or any(not p.is_file() for p in arquivos):
        raise FileNotFoundError("Modulos ou benchmarks nao encontrados.")
    linhas = [
        "DE-NI | Atividade 4.5 | Validacao focalizada de alpha no ILS Best",
        f"Data local: {datetime.now().isoformat(timespec='seconds')}",
        f"Python: {sys.version}",
        f"Sistema operacional: {platform.platform()}",
        f"Processador identificado: {platform.processor()}",
        f"Lote: {lote}",
        f"Instancias: {[c[0] for c in CENARIOS]}",
        f"Metodo: {d['metodo']}",
        f"Alpha: {d['alpha']}",
        f"q: {d['q']}",
        f"Iteracoes: {d['iteracoes']}",
        f"Sementes: {d['sementes']}",
        f"Semente da ordem do lote: {d['semente_ordem']}",
        f"Execucoes planejadas: {n_exec}",
        "Referencia: alpha=0.8, ils_best, q=5, 25 iteracoes, mesmas 10 sementes;",
        "reutilizar CSV da Atividade 4.4 (piloto 25 iteracoes).",
        "Nao utilizar instancias de avaliacao final para escolher parametros.",
        "Preencher manualmente: CPU, RAM, commit e observacoes.",
        "SHA-256 dos modulos e benchmarks:",
    ]
    linhas += [f"{hash_arquivo(p)}  {p.relative_to(raiz)}" for p in arquivos]
    path.write_text("\n".join(linhas) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Validacao focalizada de alpha no ILS Best.")
    parser.add_argument("lote", nargs="?", choices=sorted(LOTES))
    parser.add_argument("--plano", action="store_true", help="Exibe a grade sem executar o ILS.")
    args = parser.parse_args()

    if args.plano:
        for nome, d in LOTES.items():
            qtd = len(CENARIOS) * len(montar_configuracoes(nome))
            print(
                f"{nome}: {qtd} execucoes | metodo={d['metodo']} | "
                f"alpha={d['alpha']} | q={d['q']} | iteracoes={d['iteracoes']} | "
                f"sementes={d['sementes']}"
            )
        print("Referencia alpha=0.8: reutilizar piloto de 25 iteracoes da Atividade 4.4.")
        return

    if args.lote is None:
        parser.error("Informe o lote ou utilize --plano.")

    raiz = Path(__file__).resolve().parent.parent
    cenarios = [
        Cenario(nome, grupo, arquivo, p, raio)
        for nome, grupo, arquivo, _, p, raio in CENARIOS
    ]
    configs = montar_configuracoes(args.lote)
    n_exec = len(cenarios) * len(configs)
    if n_exec != 30:
        raise ValueError(f"Esperadas 30 execucoes; recebidas {n_exec}.")

    pasta = raiz / "resultados" / "calibracao_ils" / "sensibilidade_alpha"
    pasta.mkdir(parents=True, exist_ok=True)
    carimbo = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    saida = pasta / f"validacao_alpha_ils_{args.lote}_{carimbo}.csv"
    registro = saida.with_suffix(".txt")
    registrar_ambiente(registro, raiz, args.lote, n_exec)

    print(f"Lote: {args.lote}")
    print(f"Execucoes previstas: {n_exec}")
    print(f"CSV: {saida}")
    executar_lote(cenarios, configs, raiz / "dados", saida)

    with registro.open("a", encoding="utf-8") as f:
        f.write(f"CSV concluido SHA-256: {hash_arquivo(saida)}\n")
        f.write(f"Fim local: {datetime.now().isoformat(timespec='seconds')}\n")
    print(f"Execucoes concluidas: {n_exec}/{n_exec}")
    print("Preserve os arquivos CSV e TXT originais.")


if __name__ == "__main__":
    main()
