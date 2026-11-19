"""DE-NI | Atividade 4.3.1: analise descritiva do piloto de q do ILS.

Uso:
  py -3.12 -m de_ni.analisar_piloto_ils "CSV_1SWAP" "CSV_BASE" "CSV_2SWAP"

Nao usa metodo exato nem executa novas buscas. Requer os tres lotes completos.
"""

import argparse
import csv
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import mean, stdev
from xml.sax.saxutils import escape

from de_ni.calibrar_alpha import CENARIOS
from de_ni.piloto_ils import (
    ALPHAS, ITERACOES_1SWAP, ITERACOES_2SWAP,
    SEMENTES_1SWAP, SEMENTES_2SWAP,
    VALORES_Q_1SWAP, VALORES_Q_2SWAP,
)

TOLERANCIA = Decimal("0.0000001")
METODOS_1SWAP = ("ils_first", "ils_best")
METODOS_2SWAP = ("ils_2swap",)


def chaves_esperadas():
    """Representa exatamente as 84 execucoes previamente planejadas."""
    esperadas = set()
    for nome, *_ in CENARIOS:
        for metodo in METODOS_1SWAP:
            for semente in SEMENTES_1SWAP:
                for q in VALORES_Q_1SWAP:
                    esperadas.add((nome, metodo, semente, q))
        for semente in SEMENTES_2SWAP:
            for q in VALORES_Q_2SWAP:
                esperadas.add((nome, "ils_2swap", semente, q))
        for metodo in ("grasp_first", "grasp_best"):
            for semente in SEMENTES_1SWAP:
                esperadas.add((nome, metodo, semente, None))
        for semente in SEMENTES_2SWAP:
            esperadas.add((nome, "grasp_2swap", semente, None))
    return esperadas


def carregar_registros(caminhos: list[Path]) -> dict:
    """Le CSVs sem alterar seus dados e verifica integridade do protocolo."""
    cenarios = {
        nome: (grupo, arquivo, n, p, Decimal(str(raio)))
        for nome, grupo, arquivo, n, p, raio in CENARIOS
    }
    esperadas = chaves_esperadas()
    registros = {}

    for caminho in caminhos:
        with caminho.open(encoding="utf-8-sig", newline="") as arquivo_csv:
            leitor = csv.DictReader(arquivo_csv, delimiter=";")
            for linha in leitor:
                nome = linha["instancia"]
                metodo = linha["metodo"]
                semente = int(linha["semente"])
                q = int(linha["q"]) if linha["q"] else None
                chave = (nome, metodo, semente, q)
                if chave not in esperadas or chave in registros:
                    raise ValueError(f"Registro inesperado ou repetido: {chave}")

                grupo, arquivo_instancia, n, p, raio = cenarios[nome]
                buscas_1swap = metodo in METODOS_1SWAP
                busca_2swap = metodo in METODOS_2SWAP
                iteracoes = (
                    ITERACOES_1SWAP if buscas_1swap else
                    ITERACOES_2SWAP if busca_2swap else 1
                )
                if (
                    linha["grupo"] != grupo
                    or linha["arquivo"] != arquivo_instancia
                    or int(linha["total_demandas"]) != n
                    or int(linha["p"]) != p
                    or Decimal(linha["raio"]) != raio
                    or linha["unidade_raio"] != "rede"
                    or Decimal(linha["alpha"]) != Decimal(str(ALPHAS[0]))
                    or int(linha["iteracoes"]) != iteracoes
                    or linha["custo_implantacao"]
                    or linha["leitura_gr_provisoria"] == "sim"
                ):
                    raise ValueError(f"Parametro incompatível: {chave}")

                beneficio = Decimal(linha["beneficio"])
                peso_total = Decimal(linha["peso_total"])
                quantidade_coberta = int(linha["quantidade_coberta"])
                cobertura_simples = Decimal(linha["cobertura_simples"])
                cobertura_ponderada = Decimal(linha["cobertura_ponderada"])
                tempo = Decimal(linha["tempo_segundos"])
                ids_selecionados = tuple(map(int, linha["ids_selecionados"].split()))
                ids_cobertos = tuple(map(int, linha["ids_cobertos"].split()))

                if (
                    not all(x.is_finite() for x in (
                        beneficio, peso_total, cobertura_simples,
                        cobertura_ponderada, tempo
                    ))
                    or peso_total <= 0
                    or not 0 <= beneficio <= peso_total
                    or not 0 <= cobertura_simples <= 100
                    or not 0 <= cobertura_ponderada <= 100
                    or tempo < 0
                    or len(ids_selecionados) != p
                    or len(set(ids_selecionados)) != p
                    or len(ids_cobertos) != quantidade_coberta
                    or len(set(ids_cobertos)) != quantidade_coberta
                    or any(not 1 <= idx <= n for idx in ids_selecionados + ids_cobertos)
                    or abs(beneficio / peso_total * 100 - cobertura_ponderada) > TOLERANCIA
                    or abs(Decimal(quantidade_coberta) / n * 100 - cobertura_simples) > TOLERANCIA
                ):
                    raise ValueError(f"Indicadores inconsistentes: {chave}")

                registros[chave] = {
                    "beneficio": beneficio,
                    "cobertura": cobertura_ponderada,
                    "tempo": tempo,
                    "ids": tuple(sorted(ids_selecionados)),
                }

    if registros.keys() != esperadas:
        faltam = sorted(esperadas - registros.keys(), key=str)
        raise ValueError(
            f"Piloto incompleto: {len(registros)}/{len(esperadas)}. "
            f"Exemplos ausentes: {faltam[:3]}"
        )
    return registros


def analisar(registros: dict):
    grupos = defaultdict(list)
    linhas_individuais = []
    for chave, resultado in registros.items():
        nome, metodo, semente, q = chave
        if not metodo.startswith("ils_"):
            continue
        metodo_base = "grasp_" + metodo.removeprefix("ils_")
        inicial = registros[(nome, metodo_base, semente, None)]
        ganho = resultado["beneficio"] - inicial["beneficio"]
        # Com o criterio de aceitacao estrita, o resultado final nao pode piorar.
        if ganho < 0:
            raise ValueError(f"ILS ficou pior do que a solucao inicial: {chave}")
        linha = {
            "instancia": nome, "metodo": metodo, "semente": semente,
            "q": q, "beneficio_inicial": inicial["beneficio"],
            "beneficio_final": resultado["beneficio"],
            "ganho_beneficio": ganho,
            "melhorou_inicial": int(ganho > 0),
            "cobertura_ponderada": resultado["cobertura"],
            "tempo_segundos": resultado["tempo"],
        }
        grupos[(nome, metodo, q)].append(linha)
        linhas_individuais.append(linha)

    resumos = []
    for (nome, metodo, q), linhas in sorted(grupos.items()):
        beneficios = [linha["beneficio_final"] for linha in linhas]
        coberturas = [linha["cobertura_ponderada"] for linha in linhas]
        tempos = [linha["tempo_segundos"] for linha in linhas]
        ganhos = [linha["ganho_beneficio"] for linha in linhas]
        resumos.append({
            "instancia": nome, "metodo": metodo, "q": q,
            "quantidade_execucoes": len(linhas),
            "beneficio_medio": mean(beneficios),
            "desvio_beneficio": stdev(beneficios) if len(linhas) > 1 else "",
            "cobertura_ponderada_media": mean(coberturas),
            "tempo_medio_s": mean(tempos),
            "tempo_minimo_s": min(tempos),
            "tempo_maximo_s": max(tempos),
            "ganho_medio_sobre_inicial": mean(ganhos),
            "execucoes_com_melhoria": sum(x["melhorou_inicial"] for x in linhas),
            "solucoes_distintas": len({registros[(x["instancia"], x["metodo"], x["semente"], x["q"])]["ids"] for x in linhas}),
        })
    return linhas_individuais, resumos


def escrever_csv(caminho: Path, linhas: list[dict]) -> None:
    with caminho.open("w", encoding="utf-8-sig", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=list(linhas[0]), delimiter=";")
        escritor.writeheader()
        escritor.writerows(linhas)


def grafico_svg(caminho: Path, resumos: list[dict], campo: str, titulo: str) -> None:
    """Cria grafico SVG com tres paineis e uma linha por instancia."""
    nomes = [item[0] for item in CENARIOS]
    metodos = ["ils_first", "ils_best", "ils_2swap"]
    cores = {"pmed2": "#2563eb", "pmed6": "#16845d", "GR100": "#d97706"}
    largura = 960
    altura = 355
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" viewBox="0 0 {largura} {altura}">',
        '<rect width="100%" height="100%" fill="white"/>',
        f'<text x="20" y="30" font-size="18" fill="#172033" font-family="Arial" font-weight="bold">{escape(titulo)}</text>',
        '<text x="20" y="49" font-size="12" fill="#334155" font-family="Arial">Piloto: 1-Swap (2 sementes, 3 it.) | 2-Swap (1 semente, 1 it.)</text>',
    ]
    for indice, metodo in enumerate(metodos):
        x0 = 30 + indice * 315
        esquerda = x0 + 36
        direita = x0 + 285
        cima = 90
        baixo = 278
        parte = [linha for linha in resumos if linha["metodo"] == metodo]
        minimo = min(float(linha[campo]) for linha in parte)
        maximo = max(float(linha[campo]) for linha in parte)
        amplitude = max(maximo - minimo, maximo * 0.1, 0.01)
        minimo = max(0, minimo - amplitude * 0.15)
        maximo = maximo + amplitude * 0.15
        partes.extend([
            f'<text x="{x0+147}" y="74" text-anchor="middle" font-family="Arial" font-size="14" fill="#172033">{escape(metodo)}</text>',
            f'<line x1="{esquerda}" y1="{baixo}" x2="{direita}" y2="{baixo}" stroke="#64748b"/>',
            f'<line x1="{esquerda}" y1="{cima}" x2="{esquerda}" y2="{baixo}" stroke="#64748b"/>',
            f'<text x="{esquerda-4}" y="{cima}" text-anchor="end" font-family="Arial" font-size="10" fill="#64748b">{maximo:.2f}</text>',
            f'<text x="{esquerda-4}" y="{baixo}" text-anchor="end" font-family="Arial" font-size="10" fill="#64748b">{minimo:.2f}</text>',
        ])
        for q in range(1, 6):
            x = esquerda + (q-1) * (direita-esquerda)/4
            partes.append(f'<text x="{x:.2f}" y="294" text-anchor="middle" font-family="Arial" font-size="11" fill="#334155">{q}</text>')
        for nome in nomes:
            pontos = sorted((linha for linha in parte if linha["instancia"] == nome), key=lambda linha: linha["q"])
            coords = []
            for linha in pontos:
                x = esquerda + (linha["q"]-1)*(direita-esquerda)/4
                y = baixo - (float(linha[campo])-minimo) / (maximo-minimo) * (baixo-cima)
                coords.append((x, y))
            if len(coords) >= 2:
                texto_pontos = " ".join(f"{x:.2f},{y:.2f}" for x,y in coords)
                partes.append(f'<polyline points="{texto_pontos}" fill="none" stroke="{cores[nome]}" stroke-width="2"/>')
            for x, y in coords:
                partes.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="3.5" fill="{cores[nome]}"/>')
    for indice, nome in enumerate(nomes):
        x = 260 + indice * 150
        partes.append(f'<circle cx="{x}" cy="327" r="5" fill="{cores[nome]}"/>')
        partes.append(f'<text x="{x+10}" y="331" font-family="Arial" font-size="12" fill="#334155">{escape(nome)}</text>')
    partes.append('</svg>')
    caminho.write_text("\n".join(partes), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Analisa os 84 registros do piloto de q do ILS.")
    parser.add_argument("csv_1swap", type=Path)
    parser.add_argument("csv_base", type=Path)
    parser.add_argument("csv_2swap", type=Path)
    args = parser.parse_args()

    registros = carregar_registros([args.csv_1swap, args.csv_base, args.csv_2swap])
    individuais, resumos = analisar(registros)
    pasta = args.csv_1swap.parent / "analise_piloto_ils"
    pasta.mkdir(parents=True, exist_ok=True)
    escrever_csv(pasta / "comparacao_com_solucao_inicial.csv", individuais)
    escrever_csv(pasta / "resumo_piloto_ils.csv", resumos)
    grafico_svg(pasta / "cobertura_por_q.svg", resumos, "cobertura_ponderada_media", "Cobertura ponderada media por q (%)")
    grafico_svg(pasta / "tempo_por_q.svg", resumos, "tempo_medio_s", "Tempo medio de execucao por q (s)")

    texto = [
        f"Registros completos: {len(registros)}/{len(chaves_esperadas())}.",
        f"Execucoes ILS avaliadas: {len(individuais)}.",
        "Alpha = 0.8. Os limites de iteracoes diferem entre 1-Swap e 2-Swap.",
        "Melhorou inicial = beneficio final do ILS estritamente maior do que o beneficio inicial melhorado.",
        "Nao equivale a contar cada perturbacao aceita.",
        "Piloto exploratorio; NAO selecionar q definitivo nem comparar variantes como esforcos equivalentes.",
        "Desvio padrao vazio quando ha apenas uma semente.",
    ]
    for metodo in ("ils_first", "ils_best", "ils_2swap"):
        grupo = [d for d in resumos if d["metodo"] == metodo]
        media_tempo = mean(d["tempo_medio_s"] for d in grupo)
        texto.append(f"{metodo}: tempo medio entre grupos = {media_tempo:.6f} segundos")
    caminho_relatorio = pasta / "relatorio_piloto_ils.txt"
    caminho_relatorio.write_text("\n".join(texto) + "\n", encoding="utf-8")
    print("\n".join(texto))
    print(f"Analise salva em: {pasta}")


if __name__ == "__main__":
    main()
