"""DE-NI | Avaliacao final | Lote GR150 pre-registrado da Fase A.

Cenario: GR150. Metodos: GRASP First e Best. Perfis: compromisso e
maior qualidade. Sementes: 2101..2110. Total de 40 execucoes.

Executar NA RAIZ DO REPOSITORIO, em Python 3.12:

    py -3.12 -m de_ni.avaliacao_final_fase_a_grasp_1swap_gr150 --plano
    py -3.12 -m de_ni.avaliacao_final_fase_a_grasp_1swap_gr150 --validar
    py -3.12 -m de_ni.avaliacao_final_fase_a_grasp_1swap_gr150 GR150_grasp_1swap_faseA

Este modulo apenas orquestra a API existente de de_ni.experimentos.
Nao altera os algoritmos nem seleciona parametros a partir dos resultados.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import platform
import random
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from de_ni.experimentos import Cenario, Configuracao, executar_lote, preparar_cenario

LOTE = "GR150_grasp_1swap_faseA"
FASE = "A_10_sementes_comuns"
INSTANCIA = "GR150"
METODOS = ("grasp_first", "grasp_best")
PERFIS = ("compromisso_0_5pp", "maior_qualidade_observada")
SEMENTES = tuple(range(2101, 2111))
TOTAL_ESPERADO = 40
HASH_GR150 = "c073b03b9281aff834f11868fd39a2f7b757710155b326734aaa3642bfd7281d"
HASH_PERFIS_CONGELADOS = (
    "afe6ef0f781963eeb92c7ecbc96ff432444ee661deca6032e6fde39857286901"
)
ORDEM_SEMENTE = 20261122  # SOMENTE ordem; nao altera sementes das metaheuristicas


def sha256(caminho: Path) -> str:
    digest = hashlib.sha256()
    with caminho.open("rb") as arquivo:
        for bloco in iter(lambda: arquivo.read(1024 * 1024), b""):
            digest.update(bloco)
    return digest.hexdigest()


def git_info(raiz: Path, *args: str) -> str:
    try:
        resultado = subprocess.run(
            ["git", *args], cwd=raiz, capture_output=True, text=True,
            check=True, timeout=5,
        )
        return resultado.stdout.strip() or "(sem saida)"
    except (OSError, subprocess.SubprocessError):
        return "indisponivel"


def carregar_plano(raiz: Path):
    pasta = raiz / "resultados" / "avaliacao_final" / "planejamento"
    arquivo_perfis = pasta / "perfis_parametros_45_congelados.json"
    arquivo_grade = pasta / "matriz_execucoes_planejadas_840.csv"
    for caminho in (arquivo_perfis, arquivo_grade):
        if not caminho.is_file():
            raise FileNotFoundError(f"Arquivo de planejamento ausente: {caminho}")

    hash_atual = sha256(arquivo_perfis)
    if hash_atual != HASH_PERFIS_CONGELADOS:
        raise ValueError(
            "SHA-256 dos perfis difere da decisao congelada 4.5. "
            "Nao executar nem editar o JSON. Verifique sua copia versionada."
        )

    perfis = json.loads(arquivo_perfis.read_text(encoding="utf-8-sig"))
    with arquivo_grade.open(encoding="utf-8-sig", newline="") as arquivo:
        todas = list(csv.DictReader(arquivo, delimiter=";"))
    escolhidas = [
        r for r in todas
        if r["fase"] == FASE and r["instancia"] == INSTANCIA
        and r["metodo"] in METODOS and r["perfil"] in PERFIS
    ]
    if len(escolhidas) != TOTAL_ESPERADO:
        raise ValueError(
            f"Esperadas {TOTAL_ESPERADO} linhas na matriz, "
            f"encontradas {len(escolhidas)}."
        )

    configuracoes = []
    chaves = set()
    for r in escolhidas:
        metodo = r["metodo"]
        perfil = r["perfil"]
        semente = int(r["semente"])
        if semente not in SEMENTES:
            raise ValueError(f"Semente nao aprovada na matriz: {semente}")
        if r["sha256_perfil_congelado"] != HASH_PERFIS_CONGELADOS:
            raise ValueError("Matriz referencia um JSON de parametros diferente.")
        if r["estado"] != "PLANEJADO_NAO_EXECUTADO":
            raise ValueError("Estado inesperado na matriz: " + r["estado"])
        if (r["grupo"], r["arquivo"]) != ("galvao_revelle", "GR150.txt"):
            raise ValueError("Origem do GR150 nao corresponde ao protocolo.")
        if int(r["p_preliminar"]) != 8 or float(r["raio_preliminar"]) != 80:
            raise ValueError("p/raio de GR150 divergentes da matriz aprovada.")
        item = perfis["variantes"][metodo][perfil]
        alpha, iteracoes = float(item["alpha"]), int(item["iteracoes"])
        if item["q"] is not None or r["q"]:
            raise ValueError("GRASP nao utiliza q.")
        if float(r["alpha"]) != alpha or int(r["iteracoes"]) != iteracoes:
            raise ValueError(f"Parametros divergentes: {metodo}, {perfil}.")
        chave = (metodo, perfil, semente)
        if chave in chaves:
            raise ValueError(f"Configuracao duplicada: {chave}")
        chaves.add(chave)
        configuracoes.append(Configuracao(metodo, semente, alpha, iteracoes, None))

    esperadas = {
        (m, p, s) for m in METODOS for p in PERFIS for s in SEMENTES
    }
    if chaves != esperadas:
        raise ValueError("Grade incompleta ou nao corresponde aos 40 pares aprovados.")
    # Embaralha somente a ordem de execucao. Cada algoritmo recebe sua semente fixa.
    random.Random(ORDEM_SEMENTE).shuffle(configuracoes)
    cenario = Cenario("GR150", "galvao_revelle", "GR150.txt", 8, 80)
    return cenario, configuracoes, arquivo_perfis, arquivo_grade, escolhidas


def validar_entrada(raiz: Path, cenario: Cenario) -> Path:
    entrada = raiz / "dados" / "benchmarks" / "galvao_revelle" / "GR150.txt"
    if not entrada.is_file():
        raise FileNotFoundError(f"Benchmark nao encontrado: {entrada}")
    if sha256(entrada) != HASH_GR150:
        raise ValueError(
            "GR150 difere do arquivo auditado: nao executar sem revisar a origem."
        )
    linhas = entrada.read_text(encoding="utf-8-sig").splitlines()
    cabecalho = linhas[0].split()
    if len(cabecalho) != 4 or list(map(int, cabecalho)) != [150, 595, 0, 0]:
        raise ValueError(f"Cabecalho de GR150 inesperado: {cabecalho}")
    registros = [linha.split() for linha in linhas[1:] if linha.strip()]
    if len(registros) != 595:
        raise ValueError("GR150 exige exatamente 595 registros de aresta.")
    if any(len(linha) != (4 if indice < 150 else 3)
           for indice, linha in enumerate(registros)):
        raise ValueError("Formato de pesos/arestas de GR150 inesperado.")
    nos, matriz = preparar_cenario(cenario, raiz / "dados")
    if len(nos) != 150 or len(matriz) != 150 or any(len(l) != 150 for l in matriz):
        raise ValueError("Leitura ou matriz de cobertura do GR150 invalida.")
    return entrada


def registrar_ambiente(
    destino: Path, raiz: Path, configs: list[Configuracao], fontes: list[Path]
) -> None:
    linhas = [
        "DE-NI | AVALIACAO FINAL | Fase A, primeiro lote",
        f"Lote: {LOTE}",
        f"Criado em: {datetime.now().isoformat(timespec='seconds')}",
        f"Python: {sys.version}",
        f"Sistema: {platform.platform()}",
        f"Processador: {platform.processor()}",
        f"Commit Git: {git_info(raiz, 'rev-parse', 'HEAD')}",
        f"Branch Git: {git_info(raiz, 'branch', '--show-current')}",
        "Comportamento: nao altera algoritmos ou parametros congelados.",
        "Instancia: GR150; n=150; p=8; raio=80 (rede)",
        "Metodos: grasp_first e grasp_best",
        "Perfis: compromisso_0_5pp e maior_qualidade_observada",
        "Sementes: 2101..2110",
        f"Quantidade esperada: {len(configs)}",
        f"Semente da ordem: {ORDEM_SEMENTE}",
        "Dados e codigo SHA-256:",
    ]
    for arquivo in sorted(set(fontes)):
        linhas.append(f"{sha256(arquivo)}  {arquivo.relative_to(raiz)}")
    linhas.extend((
        "Preencher: modelo de CPU, RAM e condicoes de carga, se necessario.",
        "AUSENCIA DE 'EXECUCAO_CONCLUIDA' significa execucao incompleta.",
    ))
    destino.write_text("\n".join(linhas) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lote", nargs="?", choices=[LOTE])
    grupo = parser.add_mutually_exclusive_group()
    grupo.add_argument("--plano", action="store_true", help="Lista o lote sem rodar algoritmos")
    grupo.add_argument("--validar", action="store_true", help="Audita dados e parametros sem rodar GRASP")
    args = parser.parse_args()
    if not (args.plano or args.validar or args.lote):
        parser.error("Use --plano, --validar ou o nome do lote.")

    raiz = Path(__file__).resolve().parent.parent
    cenario, configuracoes, perfis, grade, linhas = carregar_plano(raiz)
    print(f"Lote: {LOTE} | Total: {len(configuracoes)} execucoes")
    print("GR150 | GRASP First/Best | 2 perfis | sementes 2101..2110")
    for metodo in METODOS:
        for perfil in PERFIS:
            exemplo = next(r for r in linhas if r["metodo"] == metodo and r["perfil"] == perfil)
            print(f"  {metodo} | {perfil} | alpha={exemplo['alpha']} "
                  f"| iteracoes={exemplo['iteracoes']} | 10 sementes")

    if args.plano:
        print("Nenhuma heuristica executada; nenhum arquivo alterado.")
        return

    entrada = validar_entrada(raiz, cenario)
    print(f"Leitura do GR150: OK (150 nos, matriz 150 x 150); SHA-256={sha256(entrada)}")
    if args.validar:
        print("Validacao concluida sem executar GRASP ou ILS.")
        return

    pasta_saida = raiz / "resultados" / "avaliacao_final" / "brutos"
    anteriores = sorted(pasta_saida.glob(f"avaliacao_final_{LOTE}_*.csv"))
    if anteriores:
        raise FileExistsError(
            "Ja existe CSV deste lote. Nao repetir sem revisar os registros existentes: "
            + ", ".join(str(x) for x in anteriores)
        )

    pasta_saida.mkdir(parents=True, exist_ok=True)
    carimbo = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    saida_csv = pasta_saida / f"avaliacao_final_{LOTE}_{carimbo}.csv"
    saida_txt = saida_csv.with_suffix(".txt")
    fontes = [entrada, perfis, grade] + list((raiz / "de_ni").glob("*.py"))
    registrar_ambiente(saida_txt, raiz, configuracoes, fontes)
    print(f"Saida CSV: {saida_csv}")
    executar_lote([cenario], configuracoes, raiz / "dados", saida_csv)

    with saida_csv.open(encoding="utf-8-sig", newline="") as arquivo:
        registros = list(csv.DictReader(arquivo, delimiter=";"))
    if len(registros) != TOTAL_ESPERADO:
        raise ValueError(f"CSV incompleto: {len(registros)}/{TOTAL_ESPERADO} linhas")
    chaves = {(r["instancia"], r["metodo"], r["semente"], r["alpha"],
               r["iteracoes"]) for r in registros}
    if len(chaves) != TOTAL_ESPERADO:
        raise ValueError("Chaves duplicadas no CSV de resultados")
    with saida_txt.open("a", encoding="utf-8") as arquivo:
        arquivo.write("EXECUCAO_CONCLUIDA\n")
        arquivo.write(f"Fim: {datetime.now().isoformat(timespec='seconds')}\n")
        arquivo.write(f"CSV_SHA256: {sha256(saida_csv)}\n")
        arquivo.write(f"Registros: {len(registros)}\n")
    print(f"Concluido: {len(registros)} registros. Preserve CSV/TXT originais.")


if __name__ == "__main__":
    main()
