"""Ponto de entrada em terminal do DE-NI.

Este modulo apresenta um fluxo de uso simples sem modificar algoritmos.
As execucoes utilizam exclusivamente os parametros congelados da
Atividade 4.5 e salvam seus resultados fora da avaliacao final.

Na raiz do repositorio:
    py -3.12 -m de_ni.principal --listar
    py -3.12 -m de_ni.principal --validar
    py -3.12 -m de_ni.principal --instancia nova_iguacu --validar
    py -3.12 -m de_ni.principal --instancia nova_iguacu --metodo grasp_first \
        --perfil compromisso_0_5pp --semente 42 --executar
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import platform
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from de_ni.experimentos import Cenario, Configuracao, executar_lote, preparar_cenario

RAIZ = Path(__file__).resolve().parent.parent
PASTA_DADOS = RAIZ / "dados"
PERFIS_ARQUIVO = RAIZ / "resultados" / "avaliacao_final" / "planejamento" / "perfis_parametros_45_congelados.json"
PERFIS_SHA256 = "afe6ef0f781963eeb92c7ecbc96ff432444ee661deca6032e6fde39857286901"

CENARIOS = {
    "nova_iguacu": Cenario("nova_iguacu", "nova_iguacu", "dataset_deni.csv", 10, 500),
    "pmed1": Cenario("pmed1", "or_library", "pmed1.txt", 5, 50),
    "GR150": Cenario("GR150", "galvao_revelle", "GR150.txt", 8, 80),
    # Instancias utilizadas na calibracao, disponiveis para uso demonstrativo.
    "pmed2": Cenario("pmed2", "or_library", "pmed2.txt", 10, 50),
    "pmed6": Cenario("pmed6", "or_library", "pmed6.txt", 5, 50),
    "GR100": Cenario("GR100", "galvao_revelle", "GR100.txt", 8, 65),
}

INSTANCIAS_FINAIS = ("nova_iguacu", "pmed1", "GR150")
INSTANCIAS_CALIBRACAO = ("pmed2", "pmed6", "GR100")

ARQUIVOS_SHA256 = {
    "nova_iguacu": "d1547f94652b327c6b6823c2fbf85d1805c9bc641b2eee56695673e7ac1817ce",
    "pmed1": "31d18cd12703580dad2429ab91ba640f6197e3af0fac366240884e76b33edf3a",
    "GR150": "c073b03b9281aff834f11868fd39a2f7b757710155b326734aaa3642bfd7281d",
    "pmed2": "cf3327037f8f60d2207275a20c094d3ccd0d0bda92b918494e205f3857e55c26",
    "pmed6": "f0a2e1b40b21f43bf34eaf7b400c6d6f89be50214d9c51d30720e92fc14ea308",
    "GR100": "12b5f95891f1a45110f2c55b321ac5f27ef9a2432ef9a480dc37913a6ff86e8b",
}

NUCLEO_SHA256 = {
    "benchmarks.py": "c7578c5e7fef841bc77d2c7e4c259b316de277dbc25665cf267fe14bb94b7dcd",
    "experimentos.py": "90375c55dd1a77f1c9f22d3a7bc354b16874013751734ddaed31a4f8581cfda1",
    "grasp.py": "a68bd6ea6ed3695f83fd91612ab833256afbefc3b4365e7ef89b04648908dbc5",
    "ils.py": "8fa37403a053e6a1e35530b341d360bd63382b68299e26c491e9ec57fa74eb9d",
    "busca_local.py": "be9125438fe7092d7bccbdf49acd6223de3b45a9ea12b27ead59d0dd4060bb21",
    "construcao.py": "08a7d6e4cdab4bc1aebc73cfb92a517507b158c75136ea8ffdc5edc3d7c33f6b",
    "redes.py": "4d269cd9fd5de90d115735dbf301e19222279472e4a19d0b92b693fc1f6b5035",
    "cobertura.py": "4676184a0d39be749ce307aeca9edf18c0db1eb25b331e4e9c21fb8eca158fb8",
}

PERFIS = ("compromisso_0_5pp", "maior_qualidade_observada")
METODOS = ("grasp_first", "grasp_best", "grasp_2swap", "ils_first", "ils_best", "ils_2swap")


def sha256(arquivo: Path) -> str:
    resumo = hashlib.sha256()
    with arquivo.open("rb") as leitor:
        for bloco in iter(lambda: leitor.read(1024 * 1024), b""):
            resumo.update(bloco)
    return resumo.hexdigest()


def arquivo_cenario(nome: str) -> Path:
    cenario = CENARIOS[nome]
    if cenario.grupo == "nova_iguacu":
        return PASTA_DADOS / cenario.arquivo
    return PASTA_DADOS / "benchmarks" / cenario.grupo / cenario.arquivo


def carregar_parametros() -> dict:
    if not PERFIS_ARQUIVO.is_file():
        raise FileNotFoundError(f"JSON de parametros congelados nao encontrado: {PERFIS_ARQUIVO}")
    if sha256(PERFIS_ARQUIVO) != PERFIS_SHA256:
        raise ValueError("O JSON de parametros difere da versao congelada na Atividade 4.5.")
    conteudo = json.loads(PERFIS_ARQUIVO.read_text(encoding="utf-8-sig"))
    for metodo in METODOS:
        for perfil in PERFIS:
            entrada = conteudo["variantes"][metodo][perfil]
            if not 0 <= float(entrada["alpha"]) <= 1:
                raise ValueError(f"Alpha invalido em {metodo}/{perfil}")
            if int(entrada["iteracoes"]) < 1:
                raise ValueError(f"Iteracoes invalidas em {metodo}/{perfil}")
            if metodo.startswith("ils_") and (entrada["q"] is None or int(entrada["q"]) < 1):
                raise ValueError(f"q invalido em {metodo}/{perfil}")
    return conteudo


def validar_fontes(nome: str) -> None:
    for modulo, esperado in NUCLEO_SHA256.items():
        caminho = RAIZ / "de_ni" / modulo
        if not caminho.is_file() or sha256(caminho) != esperado:
            raise ValueError(
                f"Codigo base divergente: {caminho}. "
                "Preserve as fontes originais e revise antes de executar."
            )
    caminho = arquivo_cenario(nome)
    if not caminho.is_file() or sha256(caminho) != ARQUIVOS_SHA256[nome]:
        raise ValueError(f"Arquivo de entrada nao corresponde a versao auditada: {caminho}")


def validar_cenario(nome: str) -> int:
    validar_fontes(nome)
    cenario = CENARIOS[nome]
    # A interface de experimentos do repositorio utiliza os argumentos posicionais.
    nos, matriz = preparar_cenario(cenario, PASTA_DADOS)
    n = len(nos)
    if n != len(matriz) or any(len(linha) != n for linha in matriz):
        raise ValueError(f"Matriz de cobertura invalida para {nome}")
    if not 1 <= cenario.p <= n:
        raise ValueError(f"Valor de p invalido em {nome}")
    print(f"OK: {nome}, nos={n}, p={cenario.p}, raio={cenario.raio}, matriz={n}x{n}")
    if nome == "pmed1":
        print("NOTA: a leitura de arestas repetidas preserva a ultima ocorrencia, conforme decisao documentada.")
    return n


def informacoes_git() -> tuple[str, str]:
    try:
        branch = subprocess.run(["git", "branch", "--show-current"], cwd=RAIZ,
                                capture_output=True, text=True, timeout=5, check=True).stdout.strip()
        commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=RAIZ,
                                capture_output=True, text=True, timeout=5, check=True).stdout.strip()
        return branch or "indisponivel", commit or "indisponivel"
    except (OSError, subprocess.SubprocessError):
        return "indisponivel", "indisponivel"


def mostrar_opcoes(perfis: dict) -> None:
    print("DE-NI | Instancias disponiveis")
    for nome, c in CENARIOS.items():
        unidade = "m" if c.grupo == "nova_iguacu" else "rede"
        finalidade = "avaliacao final" if nome in INSTANCIAS_FINAIS else "calibracao"
        print(f"  {nome}: p={c.p}; raio={c.raio} {unidade} | {finalidade}")
    print("\nMetodos e parametros congelados:")
    for metodo in METODOS:
        for perfil in PERFIS:
            p = perfis["variantes"][metodo][perfil]
            print(f"  {metodo:13} | {perfil:25} | alpha={p['alpha']} "
                  f"| iteracoes={p['iteracoes']} | q={p['q']}")
    print("\nNenhum algoritmo e executado sem a opcao --executar.")


def executar_uma_vez(nome: str, metodo: str, perfil: str, semente: int, parametros: dict) -> None:
    if semente < 0:
        raise ValueError("A semente deve ser um numero inteiro nao negativo.")
    n = validar_cenario(nome)
    p = parametros["variantes"][metodo][perfil]
    config = Configuracao(metodo, semente, float(p["alpha"]), int(p["iteracoes"]), p["q"])
    cenario = CENARIOS[nome]
    if config.q is not None and config.q > min(cenario.p, n - cenario.p):
        raise ValueError("q incompativel com a cardinalidade do cenario.")

    destino = RAIZ / "resultados" / "execucoes_usuario"
    destino.mkdir(parents=True, exist_ok=True)
    instante = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    nome_base = f"uso_DE_NI_{nome}_{metodo}_{perfil}_s{semente}_{instante}"
    csv_saida = destino / f"{nome_base}.csv"
    txt_saida = destino / f"{nome_base}.txt"
    print(f"\nExecutando {nome} | {metodo} | {perfil} | semente={semente}")
    # Mesma chamada posicional usada pelos executores da avaliacao final.
    executar_lote([cenario], [config], PASTA_DADOS, csv_saida)
    with csv_saida.open("r", encoding="utf-8-sig", newline="") as arq:
        linhas = list(csv.DictReader(arq, delimiter=";"))
    if len(linhas) != 1:
        raise ValueError("CSV gerado com quantidade inesperada de registros.")
    linha = linhas[0]
    print("\nDE-NI | Resultado")
    for titulo, campo in (
        ("Beneficio ponderado", "beneficio"),
        ("Cobertura ponderada (%)", "cobertura_ponderada"),
        ("Cobertura simples (%)", "cobertura_simples"),
        ("Quantidade coberta", "quantidade_coberta"),
        ("Custo de implantacao", "custo_implantacao"),
        ("Tempo (s)", "tempo_segundos"),
        ("Instalacoes selecionadas", "ids_selecionados"),
        ("Demandas cobertas", "ids_cobertos"),
    ):
        print(f"  {titulo}: {linha[campo] or 'nao informado'}")
    branch, commit = informacoes_git()
    txt = (
        "DE-NI | Execucao individual do software\n"
        f"Gerado em: {datetime.now().isoformat(timespec='seconds')}\n"
        f"Instancia: {nome}\nMetodo: {metodo}\nPerfil: {perfil}\nSemente: {semente}\n"
        f"Git branch: {branch}\nGit commit: {commit}\n"
        f"Python: {sys.version.split()[0]}\nSistema: {platform.platform()}\n"
        f"SHA-256 dados: {sha256(arquivo_cenario(nome))}\n"
        f"SHA-256 parametros: {sha256(PERFIS_ARQUIVO)}\n"
        f"SHA-256 CSV: {sha256(csv_saida)}\n"
        "EXECUCAO_CONCLUIDA\n"
    )
    with txt_saida.open("x", encoding="utf-8") as arq:
        arq.write(txt)
    print(f"\nResultado salvo: {csv_saida}")
    print(f"Rastreabilidade: {txt_saida}")


def main() -> int:
    parser = argparse.ArgumentParser(description="DE-NI: interface de terminal para execucao individual.")
    grupo = parser.add_mutually_exclusive_group(required=True)
    grupo.add_argument("--listar", action="store_true", help="Mostra instancias, metodos e parametros.")
    grupo.add_argument("--validar", action="store_true", help="Valida arquivos e cenarios sem rodar heuristicas.")
    grupo.add_argument("--executar", action="store_true", help="Executa uma configuracao congelada e salva resultados.")
    parser.add_argument("--instancia", choices=tuple(CENARIOS))
    parser.add_argument("--metodo", choices=METODOS)
    parser.add_argument("--perfil", choices=PERFIS, default="compromisso_0_5pp")
    parser.add_argument("--semente", type=int)
    args = parser.parse_args()
    try:
        parametros = carregar_parametros()
        if args.listar:
            mostrar_opcoes(parametros)
        elif args.validar:
            # Por padrao, nao exige que todos os arquivos de calibracao estejam instalados.
            nomes = (args.instancia,) if args.instancia else INSTANCIAS_FINAIS
            for nome in nomes:
                validar_cenario(nome)
            print("Validacao concluida sem executar GRASP ou ILS.")
            if args.instancia is None:
                print("Para validar os benchmarks de calibracao, informe --instancia pmed2, pmed6 ou GR100.")
        else:
            if not args.instancia or not args.metodo or args.semente is None:
                parser.error("--executar requer --instancia, --metodo e --semente")
            executar_uma_vez(args.instancia, args.metodo, args.perfil, args.semente, parametros)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"ERRO: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())