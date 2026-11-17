import argparse ## Permite receber argumentos por meio do terminal.
import hashlib
import platform
import random
import sys
from datetime import datetime
from pathlib import Path

from de_ni.calibrar_alpha import CENARIOS ## Em vez de cadastrar novamente as três instâncias, importamos os cenários definidos na atividade anterior.

ALPHAS = [0.5, 0.8, 0.9]
SEMENTES = [901, 902]
ITERACOES_PILOTO = 1

METODOS_POR_LOTE = {
    "1swap": ["grasp_first", "grasp_best"], ## A variável METODOS_POR_LOTE permite executar separadamente as variantes que utilizam diferentes tamanhos de vizinhança.
    "2swap": ["grasp_2swap"]
}

METODOS = [m for lote in METODOS_POR_LOTE.values() for m in lote]

# Grade candidata, ainda nao aprovada para execucao.
ITERACOES_PLANEJADAS = [10, 25, 50, 100]
SEMENTES_PLANEJADAS = 30


def registrar_ambiente(caminho, raiz, lote, total):
    linhas = [
        f"Data local: {datetime.now().isoformat()}",
        f"Python: {sys.version}",
        f"Sistema: {platform.platform()}",
        f"Processador informado: {platform.processor()}",
        f"Lote: {lote}", f"Execucoes planejadas: {total}",
        f"Alphas: {ALPHAS}", f"Sementes: {SEMENTES}",
        f"Iteracoes por execucao: {ITERACOES_PILOTO}",
        "Completar manualmente: CPU, RAM, commit Git e condicoes de execucao.",
        "SHA-256 dos arquivos usados:"
    ]
    arquivos = sorted((raiz / "de_ni").glob("*.py"))
    for _, grupo, arquivo, _, _, _ in CENARIOS:
        arquivos.append(raiz / "dados" / "benchmarks" / grupo / arquivo)
    for arquivo in arquivos:
        digest = hashlib.sha256(arquivo.read_bytes()).hexdigest()
        linhas.append(f"{digest}  {arquivo.relative_to(raiz)}")
    caminho.write_text("\n".join(linhas) + "\n", encoding="utf-8")


def main():
    from de_ni.experimentos import Cenario, gerar_configuracoes, executar_lote

    parser = argparse.ArgumentParser(description="Executa um lote do piloto GRASP.")
    parser.add_argument("lote", choices=METODOS_POR_LOTE,
                        help="1swap: First e Best; 2swap: 2-Swap")
    args = parser.parse_args()

    raiz = Path(__file__).resolve().parent.parent

    cenarios = [Cenario(nome, grupo, arquivo, p, raio)
                for nome, grupo, arquivo, _, p, raio in CENARIOS]
    
    configuracoes = gerar_configuracoes(
        metodos=METODOS_POR_LOTE[args.lote], sementes=SEMENTES,
        alphas=ALPHAS, iteracoes=[ITERACOES_PILOTO], valores_q=[]
    )

    # Ordem reproduzivel, sem afetar os geradores internos do GRASP.

    random.Random(9402).shuffle(configuracoes)
    pasta = raiz / "resultados" / "calibracao_grasp" / "piloto"
    pasta.mkdir(parents=True, exist_ok=True)
    identificador = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    saida = pasta / f"piloto_grasp_{args.lote}_{identificador}.csv"
    registrar_ambiente(saida.with_suffix(".txt"), raiz, args.lote,
                      len(cenarios) * len(configuracoes))
    
    # Assinatura utilizada depois da confirmacao dos benchmarks GR.
    
    executar_lote(cenarios, configuracoes, raiz / "dados", saida)


if __name__ == "__main__":
    main()