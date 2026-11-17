"""Atividade 4.1: protocolo de calibração da construção do DE-NI."""
from datetime import datetime
from pathlib import Path
import platform
import sys

# nome, grupo, arquivo, quantidade de nós, p, raio
CENARIOS = [
    ("pmed2", "or_library", "pmed2.txt", 100, 10, 50),
    ("pmed6", "or_library", "pmed6.txt", 200, 5, 50),
    ("GR100", "galvao_revelle", "GR100.txt", 100, 8, 65)
]
ALPHAS = [i / 10 for i in range(11)]
SEMENTES = list(range(1001, 1031))


def main():
    # Usar a versão do módulo experimental após a confirmação dos GR.
    from de_ni.experimentos import (
        Cenario, gerar_configuracoes, executar_lote
    )

    raiz = Path(__file__).resolve().parent.parent
    cenarios = [
        Cenario(nome, grupo, arquivo, p, raio)
        for nome, grupo, arquivo, _, p, raio in CENARIOS
    ]
    configuracoes = gerar_configuracoes(
        metodos=["construcao"],
        sementes=SEMENTES,
        alphas=ALPHAS,
        iteracoes=[],
        valores_q=[]
    )

    # Cada lote experimental recebe um arquivo próprio.
    identificador = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    pasta = raiz / "resultados" / "calibracao_alpha"
    pasta.mkdir(parents=True, exist_ok=True)
    saida = pasta / f"alpha_{identificador}.csv"
    ambiente = saida.with_suffix(".txt")
    ambiente.write_text(
        f"Python: {sys.version}\n"
        f"Sistema: {platform.platform()}\n"
        f"Processador (quando informado): {platform.processor()}\n"
        f"Execucoes planejadas: {len(cenarios) * len(configuracoes)}\n"
        "Completar manualmente: modelo da CPU, RAM, commit Git e observacoes.\n",
        encoding="utf-8"
    )

    executar_lote(
        cenarios, configuracoes, raiz / "dados", saida
    )


if __name__ == "__main__":
    main()
