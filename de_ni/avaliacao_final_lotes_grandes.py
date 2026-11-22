"""DE-NI | Orquestrador retomavel da avaliacao final, sem recalibracao.

Executar na raiz do repositorio com Python 3.12:

    py -3.12 -m de_ni.avaliacao_final_lotes_grandes --plano
    py -3.12 -m de_ni.avaliacao_final_lotes_grandes --validar
    py -3.12 -m de_ni.avaliacao_final_lotes_grandes --grupo rapidos --max-lotes 2
    py -3.12 -m de_ni.avaliacao_final_lotes_grandes --grupo rapidos
    py -3.12 -m de_ni.avaliacao_final_lotes_grandes --grupo pesados

O pmed1 fica BLOQUEADO para novas execucoes ate a decisao metodologica
sobre as arestas duplicadas. Para libera-lo apos a decisao registrada:

    py -3.12 -m de_ni.avaliacao_final_lotes_grandes --grupo pmed1_rapidos --autorizar-pmed1
    py -3.12 -m de_ni.avaliacao_final_lotes_grandes --grupo pmed1_pesados --autorizar-pmed1

O modulo nao altera de_ni.experimentos, GRASP, ILS ou parametros.
Executa sublotes automaticamente e reconhece resultados ja gravados.
Se houver interrupcao, CSVs parciais sao preservados e somente as chaves
faltantes sao executadas no proximo comando.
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
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Iterable

from de_ni.experimentos import Cenario, Configuracao, executar_lote, preparar_cenario

SHA_PERFIS = "afe6ef0f781963eeb92c7ecbc96ff432444ee661deca6032e6fde39857286901"
# Fixados a partir dos TXT originais das 80 execucoes ja concluidas.
# Impedem misturar resultados de implementacoes diferentes inadvertidamente.
SHA_NUCLEO = {
    "benchmarks.py": "c7578c5e7fef841bc77d2c7e4c259b316de277dbc25665cf267fe14bb94b7dcd",
    "experimentos.py": "90375c55dd1a77f1c9f22d3a7bc354b16874013751734ddaed31a4f8581cfda1",
    "grasp.py": "a68bd6ea6ed3695f83fd91612ab833256afbefc3b4365e7ef89b04648908dbc5",
    "ils.py": "8fa37403a053e6a1e35530b341d360bd63382b68299e26c491e9ec57fa74eb9d",
    "busca_local.py": "be9125438fe7092d7bccbdf49acd6223de3b45a9ea12b27ead59d0dd4060bb21",
    "construcao.py": "08a7d6e4cdab4bc1aebc73cfb92a517507b158c75136ea8ffdc5edc3d7c33f6b",
    "redes.py": "4d269cd9fd5de90d115735dbf301e19222279472e4a19d0b92b693fc1f6b5035",
    "cobertura.py": "4676184a0d39be749ce307aeca9edf18c0db1eb25b331e4e9c21fb8eca158fb8",
}
SHA_DADOS = {
    "pmed1": "31d18cd12703580dad2429ab91ba640f6197e3af0fac366240884e76b33edf3a",
    "GR150": "c073b03b9281aff834f11868fd39a2f7b757710155b326734aaa3642bfd7281d",
    "nova_iguacu": "d1547f94652b327c6b6823c2fbf85d1805c9bc641b2eee56695673e7ac1817ce",
}
CENARIOS = {
    "pmed1": Cenario("pmed1", "or_library", "pmed1.txt", 5, 50),
    "GR150": Cenario("GR150", "galvao_revelle", "GR150.txt", 8, 80),
    "nova_iguacu": Cenario("nova_iguacu", "nova_iguacu", "dataset_deni.csv", 10, 500),
}
FASES = {
    "A_10_sementes_comuns": tuple(range(2101, 2111)),
    "B_20_sementes_adicionais_first_best": tuple(range(2111, 2131)),
}
PERFIS = ("compromisso_0_5pp", "maior_qualidade_observada")
METODOS = ("grasp_first", "grasp_best", "grasp_2swap", "ils_first", "ils_best", "ils_2swap")
GRUPOS = ("rapidos", "pesados", "pmed1_rapidos", "pmed1_pesados")


@dataclass(frozen=True)
class Item:
    fase: str
    instancia: str
    metodo: str
    perfil: str
    semente: int
    alpha: Decimal
    iteracoes: int
    q: int | None

    @property
    def resultado_key(self) -> tuple[str, str, int, Decimal, int, int | None]:
        return (self.instancia, self.metodo, self.semente, self.alpha, self.iteracoes, self.q)

    def configuracao(self) -> Configuracao:
        return Configuracao(self.metodo, self.semente, float(self.alpha), self.iteracoes, self.q)


def sha256(arquivo: Path) -> str:
    h = hashlib.sha256()
    with arquivo.open("rb") as f:
        for bloco in iter(lambda: f.read(1024 * 1024), b""):
            h.update(bloco)
    return h.hexdigest()


def git_info(raiz: Path, *opcoes: str) -> str:
    try:
        cp = subprocess.run(["git", *opcoes], cwd=raiz, capture_output=True, text=True,
                            timeout=5, check=True)
        return cp.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return "indisponivel"


def caminho_entrada(raiz: Path, nome: str) -> Path:
    c = CENARIOS[nome]
    if c.grupo == "nova_iguacu":
        return raiz / "dados" / c.arquivo
    return raiz / "dados" / "benchmarks" / c.grupo / c.arquivo


def verificar_arquivos(raiz: Path) -> tuple[Path, Path, dict]:
    pasta = raiz / "resultados" / "avaliacao_final" / "planejamento"
    json_path = pasta / "perfis_parametros_45_congelados.json"
    grade_path = pasta / "matriz_execucoes_planejadas_840.csv"
    for caminho in (json_path, grade_path):
        if not caminho.is_file():
            raise FileNotFoundError(f"Planejamento ausente: {caminho}")
    if sha256(json_path) != SHA_PERFIS:
        raise ValueError("Hash do JSON congelado diverge do aprovado na Atividade 4.5")
    dados = json.loads(json_path.read_text(encoding="utf-8-sig"))
    for modulo, hash_esperado in SHA_NUCLEO.items():
        arquivo_modulo = raiz / "de_ni" / modulo
        if not arquivo_modulo.is_file() or sha256(arquivo_modulo) != hash_esperado:
            raise ValueError(
                f"Modulo principal {modulo} difere das execucoes anteriores. "
                "Nao misture resultados de versoes de codigo distintas."
            )
    for nome in CENARIOS:
        caminho = caminho_entrada(raiz, nome)
        if not caminho.is_file() or sha256(caminho) != SHA_DADOS[nome]:
            raise ValueError(
                f"Entrada {nome} ausente ou divergente do hash auditado: {caminho}. "
                "Nao substitua o arquivo silenciosamente."
            )
    return json_path, grade_path, dados


def carregar_grade(grade: Path, perfis: dict) -> list[Item]:
    with grade.open("r", encoding="utf-8-sig", newline="") as f:
        linhas = list(csv.DictReader(f, delimiter=";"))
    if len(linhas) != 840:
        raise ValueError(f"Grade esperada 840 linhas, encontrada {len(linhas)}")
    itens: list[Item] = []
    chaves = set()
    for i, r in enumerate(linhas, start=2):
        nome, fase, metodo, perfil = r["instancia"], r["fase"], r["metodo"], r["perfil"]
        if nome not in CENARIOS or fase not in FASES or metodo not in METODOS or perfil not in PERFIS:
            raise ValueError(f"Identificador inesperado na linha {i}: {nome}/{fase}/{metodo}/{perfil}")
        c = CENARIOS[nome]
        # A matriz pre-registrada continha um marcador provisório para Nova Iguaçu.
        # O responsavel confirmou o dataset oficial de 88 pontos antes das execucoes.
        # Resolvemos apenas o caminho de entrada, sem modificar a matriz congelada.
        arquivo_grade = r["arquivo"]
        fontes_aceitas = ("A_CONFIRMAR_dataset_deni.csv", "dataset_deni.csv") if nome == "nova_iguacu" else (c.arquivo,)
        if r["grupo"] != c.grupo or arquivo_grade not in fontes_aceitas:
            raise ValueError(f"Origem inesperada para {nome} na linha {i}")
        if int(r["p_preliminar"]) != c.p or Decimal(r["raio_preliminar"]) != Decimal(str(c.raio)):
            raise ValueError(f"Cenario p/raio diverge do congelamento na linha {i}")
        if r["estado"] != "PLANEJADO_NAO_EXECUTADO" or r["sha256_perfil_congelado"] != SHA_PERFIS:
            raise ValueError(f"Matriz ou estado nao corresponde ao protocolo na linha {i}")
        semente = int(r["semente"])
        if semente not in FASES[fase]:
            raise ValueError(f"Semente fora da fase na linha {i}")
        if fase.startswith("B_") and metodo.endswith("2swap"):
            raise ValueError("2-Swap nao integra a Fase B")
        p = perfis["variantes"][metodo][perfil]
        q = None if r["q"] == "" else int(r["q"])
        q_esperado = p["q"]
        alpha, it = Decimal(r["alpha"]), int(r["iteracoes"])
        if q != q_esperado or alpha != Decimal(str(p["alpha"])) or it != p["iteracoes"]:
            raise ValueError(f"Parametros divergentes na linha {i}")
        if q is not None and not (1 <= q <= min(c.p, ({"pmed1":100,"GR150":150,"nova_iguacu":88}[nome])-c.p)):
            raise ValueError(f"q invalido na linha {i}")
        item = Item(fase, nome, metodo, perfil, semente, alpha, it, q)
        chave = (fase, nome, metodo, perfil, semente)
        if chave in chaves:
            raise ValueError(f"Chave duplicada na grade: {chave}")
        itens.append(item)
        chaves.add(chave)
    if len(chaves) != 840 or len({it.resultado_key for it in itens}) != 840:
        raise ValueError("Grade nao contem 840 chaves unicas executaveis")
    return itens


def leitura_resultados(pasta: Path, catalogo: dict) -> tuple[set, Counter]:
    concluidos: dict[tuple, str] = {}
    parciais: Counter = Counter()
    if not pasta.is_dir():
        return set(), parciais
    for arquivo in sorted(pasta.glob("avaliacao_final_*.csv")):
        with arquivo.open("r", encoding="utf-8-sig", newline="") as f:
            leitor = csv.DictReader(f, delimiter=";")
            exigidos = {"instancia", "metodo", "semente", "alpha", "iteracoes", "q", "p", "raio", "beneficio", "ids_selecionados", "ids_cobertos"}
            if not exigidos.issubset(leitor.fieldnames or []):
                raise ValueError(f"CSV no diretorio de brutos sem colunas esperadas: {arquivo}")
            for indice, r in enumerate(leitor, start=2):
                try:
                    chave = (r["instancia"], r["metodo"], int(r["semente"]),
                             Decimal(r["alpha"]), int(r["iteracoes"]),
                             int(r["q"]) if r["q"] else None)
                    esperado = catalogo[chave]
                    c = CENARIOS[esperado.instancia]
                    ids = [int(x) for x in r["ids_selecionados"].split()]
                    Decimal(r["beneficio"])
                    if int(r["p"]) != c.p or Decimal(r["raio"]) != Decimal(str(c.raio)):
                        raise ValueError("p/raio do resultado nao corresponde ao protocolo")
                    if len(set(ids)) != c.p or len(ids) != c.p:
                        raise ValueError("Cardinalidade das instalacoes invalida")
                except (KeyError, InvalidOperation, ValueError, TypeError) as exc:
                    raise ValueError(f"Registro invalido em {arquivo}, linha {indice}: {exc}") from exc
                if chave in concluidos:
                    raise ValueError(
                        "Resultado duplicado em arquivos diferentes. Interrompa e revise: "
                        f"{concluidos[chave]} e {arquivo}"
                    )
                concluidos[chave] = str(arquivo)
        txt = arquivo.with_suffix(".txt")
        if txt.exists():
            conteudo = txt.read_text(encoding="utf-8-sig")
            hashes = [linha.split(":",1)[1].strip() for linha in conteudo.splitlines()
                      if linha.startswith("CSV_SHA256:")]
            if hashes and hashes[-1] != sha256(arquivo):
                raise ValueError(f"CSV difere do hash no TXT: {arquivo}")
            if "EXECUCAO_CONCLUIDA" not in conteudo.splitlines():
                parciais[arquivo.name] = 1
        else:
            parciais[arquivo.name] = 1
    return set(concluidos), parciais


def selecionado(it: Item, grupo: str) -> bool:
    pesado = it.metodo.endswith("2swap")
    if grupo == "rapidos":
        return it.instancia != "pmed1" and not pesado
    if grupo == "pesados":
        return it.instancia != "pmed1" and pesado
    if grupo == "pmed1_rapidos":
        return it.instancia == "pmed1" and not pesado
    if grupo == "pmed1_pesados":
        return it.instancia == "pmed1" and pesado
    raise ValueError("Grupo desconhecido")


def preparar_lotes(pendentes: Iterable[Item]) -> list[tuple[tuple, list[Item]]]:
    grupos: dict[tuple, list[Item]] = defaultdict(list)
    for item in pendentes:
        chave = (item.fase, item.instancia, item.metodo, item.perfil)
        grupos[chave].append(item)
    ordenacao = {"pmed1": 0, "GR150": 1, "nova_iguacu": 2}
    retorno = []
    for chave, grupo in sorted(grupos.items(), key=lambda item: (item[0][0], ordenacao[item[0][1]], item[0][2], item[0][3])):
        # A ordem dos resultados nao afeta a semente de cada algoritmo.
        grupo.sort(key=lambda r: r.semente)
        random.Random(20261122).shuffle(grupo)
        retorno.append((chave, grupo))
    return retorno


def auditoria_entradas(raiz: Path, grupo: str) -> None:
    for nome in sorted({nome for nome in CENARIOS if (nome == "pmed1") == grupo.startswith("pmed1")}):
        c = CENARIOS[nome]
        nos, matriz = preparar_cenario(c, raiz / "dados")
        esperado = {"pmed1": 100, "GR150": 150, "nova_iguacu": 88}[nome]
        if len(nos) != esperado or len(matriz) != esperado or any(len(linha) != esperado for linha in matriz):
            raise ValueError(f"Matriz de cobertura inesperada para {nome}")
        print(f"Entrada OK: {nome}, {esperado} nos, p={c.p}, raio={c.raio}, hash={SHA_DADOS[nome]}")


def registrar_txt(arquivo: Path, raiz: Path, chave: tuple, itens: list[Item], fonte: Path,
                   perfil: Path, grade: Path, antes: int) -> None:
    fase, nome, metodo, perfil_nome = chave
    codigos = [raiz / "de_ni" / arq for arq in ("experimentos.py", "grasp.py", "ils.py", "construcao.py", "busca_local.py", "avaliacao.py", "metricas.py", "benchmarks.py", "redes.py", "cobertura.py", "dados.py", "avaliacao_final_lotes_grandes.py")]
    linhas = [
        "DE-NI | AVALIACAO FINAL | orquestrador retomavel",
        f"Iniciado em: {datetime.now().isoformat(timespec='seconds')}",
        f"Sublote: fase={fase}; instancia={nome}; metodo={metodo}; perfil={perfil_nome}",
        f"Novas execucoes previstas: {len(itens)}; anteriores reconhecidas no inicio do grupo: {antes}",
        f"Sementes: {','.join(str(x.semente) for x in itens)}",
        f"Python: {sys.version}", f"Sistema: {platform.platform()}",
        f"Processador: {platform.processor()}",
        f"Git commit: {git_info(raiz,'rev-parse','HEAD')}",
        f"Git branch: {git_info(raiz,'branch','--show-current')}",
        "Sem alteracoes em algoritmos, parametros ou matriz planejada.",
        "SHA-256 de fontes:",
    ]
    for caminho in sorted([fonte, perfil, grade] + [x for x in codigos if x.is_file()]):
        linhas.append(f"{sha256(caminho)}  {caminho.relative_to(raiz)}")
    linhas.append("ATENCAO: a ausencia de EXECUCAO_CONCLUIDA indica sublote incompleto.")
    arquivo.write_text("\n".join(linhas)+"\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    mx = parser.add_mutually_exclusive_group(required=True)
    mx.add_argument("--plano", action="store_true", help="Mostra pendencias sem alterar dados")
    mx.add_argument("--validar", action="store_true", help="Audita entradas e resultados sem executar heuristicas")
    mx.add_argument("--grupo", choices=GRUPOS, help="Executa automaticamente todos os sublotes pendentes do grupo")
    parser.add_argument("--max-lotes", type=int, default=0,
                        help="Opcional: executar no maximo N sublotes nesta chamada (N>=1)")
    parser.add_argument("--autorizar-pmed1", action="store_true",
                        help="Usar somente APOS decisao formal sobre arestas duplicadas")
    args = parser.parse_args()
    if args.max_lotes < 0:
        parser.error("--max-lotes nao pode ser negativo")
    if args.max_lotes and not args.grupo:
        parser.error("--max-lotes so pode ser usado com --grupo")
    if args.grupo and args.grupo.startswith("pmed1") and not args.autorizar_pmed1:
        parser.error("pmed1 bloqueado ate decisao formal. Nao use --autorizar-pmed1 antes dessa decisao.")

    raiz = Path(__file__).resolve().parent.parent
    json_path, grade_path, perfis = verificar_arquivos(raiz)
    itens = carregar_grade(grade_path, perfis)
    catalogo = {x.resultado_key: x for x in itens}
    pasta_saida = raiz / "resultados" / "avaliacao_final" / "brutos"
    executadas, parciais = leitura_resultados(pasta_saida, catalogo)
    print(f"Matriz congelada: {len(itens)} execucoes | ja registradas: {len(executadas)} | pendentes: {840-len(executadas)}")
    if parciais:
        print(f"Observacao: {len(parciais)} arquivo(s) sem marcador de conclusao; registros completos preservados.")
    for grupo in GRUPOS:
        grupo_itens = [x for x in itens if selecionado(x,grupo)]
        faltam = [x for x in grupo_itens if x.resultado_key not in executadas]
        print(f"  {grupo:15s} total={len(grupo_itens):3d} feitos={len(grupo_itens)-len(faltam):3d} faltam={len(faltam):3d} sublotes_pendentes={len(preparar_lotes(faltam))}")

    if args.plano:
        print("Nenhum algoritmo executado. Nenhum arquivo alterado.")
        return
    if args.validar:
        for grupo in ("rapidos", "pmed1_rapidos"):
            auditoria_entradas(raiz, grupo)
        print("Validacao concluida sem executar GRASP ou ILS.")
        return

    assert args.grupo
    auditoria_entradas(raiz, args.grupo)
    faltam = [x for x in itens if selecionado(x,args.grupo) and x.resultado_key not in executadas]
    lotes = preparar_lotes(faltam)
    if not lotes:
        print("Nada a executar neste grupo. Todas as chaves ja foram registradas.")
        return
    pasta_saida.mkdir(parents=True, exist_ok=True)
    previstos = len(lotes)
    limite = min(previstos, args.max_lotes or previstos)
    print(f"Iniciando {limite}/{previstos} sublotes pendentes, cada um salvo separadamente.")
    for numero, (chave, pendentes) in enumerate(lotes[:limite], start=1):
        fase, nome, metodo, perfil_nome = chave
        tag = "faseA" if fase.startswith("A_") else "faseB"
        carimbo = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        nome_arquivo = f"avaliacao_final_auto_{tag}_{nome}_{metodo}_{perfil_nome}_{carimbo}.csv"
        arquivo_csv = pasta_saida / nome_arquivo
        arquivo_txt = arquivo_csv.with_suffix(".txt")
        cenario = CENARIOS[nome]
        print(f"\n[{numero}/{limite}] {nome} | {tag} | {metodo} | {perfil_nome} | pendentes={len(pendentes)}", flush=True)
        registrar_txt(arquivo_txt, raiz, chave, pendentes, caminho_entrada(raiz,nome),
                      json_path, grade_path, len(executadas))
        # A API existente cria o CSV em modo exclusivo e grava uma linha por execucao.
        # Em caso de interrupcao, as linhas ja gravadas ficam preservadas.
        executar_lote([cenario], [x.configuracao() for x in pendentes],
                      raiz / "dados", arquivo_csv)
        with arquivo_csv.open("r", encoding="utf-8-sig", newline="") as f:
            feitos = list(csv.DictReader(f, delimiter=";"))
        if len(feitos) != len(pendentes):
            raise RuntimeError(f"CSV parcial: {arquivo_csv}; {len(feitos)}/{len(pendentes)}")
        with arquivo_txt.open("a", encoding="utf-8") as f:
            f.write("EXECUCAO_CONCLUIDA\n")
            f.write(f"Terminado em: {datetime.now().isoformat(timespec='seconds')}\n")
            f.write(f"CSV_SHA256: {sha256(arquivo_csv)}\n")
            f.write(f"Registros: {len(feitos)}\n")
        print(f"Sublote concluido: {len(feitos)} resultados em {arquivo_csv}", flush=True)
        executadas.update(x.resultado_key for x in pendentes)
    print("\nCheckpoint final: execute --plano para ver totais e --validar para auditar arquivos.")
    print("Caso tenha interrompido, repita o MESMO comando. Resultados concluídos serao reconhecidos.")


if __name__ == "__main__":
    main()
