import platform
import random
import sys
from datetime import datetime
from pathlib import Path

from de_ni.calibrar_alpha import CENARIOS
from de_ni.experimentos import Cenario, executar_lote, gerar_configuracoes


def main() -> None:
    raiz = Path(__file__).resolve().parent.parent

    cenarios = [
        Cenario(nome, grupo, arquivo, p, raio)
        for nome, grupo, arquivo, _, p, raio in CENARIOS
    ]

    configuracoes = gerar_configuracoes(
        metodos=["grasp_2swap"],
        sementes=[901, 902],
        alphas=[0.8],
        iteracoes=[3],
        valores_q=[]
    )

    # Muda somente a ordem das execucoes, nao o sorteio interno do GRASP.
    random.Random(9402).shuffle(configuracoes)

    pasta = raiz / "resultados" / "calibracao_grasp" / "piloto"
    pasta.mkdir(parents=True, exist_ok=True)

    identificador = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    saida = pasta / f"conferencia_2swap_3iter_{identificador}.csv"

    ambiente = saida.with_suffix(".txt")
    ambiente.write_text(
        f"Data local: {datetime.now().isoformat()}\n"
        f"Python: {sys.version}\n"
        f"Sistema: {platform.platform()}\n"
        f"Processador: {platform.processor()}\n"
        "Metodo: grasp_2swap\n"
        "Instancias: pmed2, pmed6, GR100\n"
        "Alpha: 0.8\n"
        "Sementes: 901, 902\n"
        "Iteracoes por execucao: 3\n"
        f"Execucoes planejadas: {len(cenarios) * len(configuracoes)}\n"
        "Completar manualmente: modelo da CPU, RAM e commit Git.\n",
        encoding="utf-8"
    )

    executar_lote(cenarios, configuracoes, raiz / "dados", saida)


if __name__ == "__main__":
    main()