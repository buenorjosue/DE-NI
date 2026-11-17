import argparse
import csv
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import mean, median, stdev
from xml.sax.saxutils import escape

from de_ni.piloto_grasp import (
    CENARIOS, ALPHAS, SEMENTES, METODOS, ITERACOES_PILOTO,
    ITERACOES_PLANEJADAS, SEMENTES_PLANEJADAS
)

ALPHAS_D = [Decimal(str(a)) for a in ALPHAS]
TOL = Decimal("0.00000001")


def ler_resultados(caminhos):
    cenarios = {nome: (grupo, arquivo, n, p, raio)
                for nome, grupo, arquivo, n, p, raio in CENARIOS}
    esperados = {(nome, metodo, alpha, semente)
                 for nome in cenarios for metodo in METODOS
                 for alpha in ALPHAS_D for semente in SEMENTES}
    vistos = set()
    grupos = defaultdict(list)
    pesos = {}
    for caminho in caminhos:
        with caminho.open(encoding="utf-8-sig", newline="") as arquivo:
            for linha in csv.DictReader(arquivo, delimiter=";"):
                nome = linha["instancia"]
                metodo = linha["metodo"]
                alpha = Decimal(linha["alpha"])
                semente = int(linha["semente"])
                chave = nome, metodo, alpha, semente
                if chave not in esperados or chave in vistos:
                    raise ValueError(f"Registro inesperado ou duplicado: {chave}")
                grupo, nome_arquivo, n, p, raio = cenarios[nome]
                if (linha["grupo"] != grupo or linha["arquivo"] != nome_arquivo
                    or int(linha["total_demandas"]) != n or int(linha["p"]) != p
                    or Decimal(linha["raio"]) != Decimal(raio)
                    or linha["unidade_raio"] != "rede"
                    or int(linha["iteracoes"]) != ITERACOES_PILOTO
                    or linha["q"] or linha["custo_implantacao"]
                    or (grupo == "galvao_revelle"
                        and linha["leitura_gr_provisoria"] != "nao")):
                    raise ValueError(f"Configuracao fora do protocolo: {chave}")
                beneficio = Decimal(linha["beneficio"])
                peso = Decimal(linha["peso_total"])
                cobertura = Decimal(linha["cobertura_ponderada"])
                simples = Decimal(linha["cobertura_simples"])
                tempo = Decimal(linha["tempo_segundos"])
                ids = tuple(sorted(map(int, linha["ids_selecionados"].split())))
                cobertos = tuple(map(int, linha["ids_cobertos"].split()))
                quantidade = int(linha["quantidade_coberta"])
                if (not all(x.is_finite() for x in (beneficio, peso, cobertura, simples, tempo))
                    or peso <= 0 or not 0 <= beneficio <= peso or tempo < 0
                    or not 0 <= cobertura <= 100 or not 0 <= simples <= 100
                    or len(ids) != p or len(set(ids)) != p
                    or len(cobertos) != quantidade or len(set(cobertos)) != quantidade
                    or any(not 1 <= i <= n for i in ids + cobertos)
                    or abs(cobertura - beneficio / peso * 100) > TOL
                    or abs(simples - Decimal(quantidade) / n * 100) > TOL):
                    raise ValueError(f"Metricas ou IDs inconsistentes: {chave}")
                if nome in pesos and pesos[nome] != peso:
                    raise ValueError(f"Peso total inconsistente: {nome}")
                pesos[nome] = peso
                vistos.add(chave)
                grupos[nome, metodo, alpha].append((beneficio, cobertura, tempo, ids))
    if vistos != esperados:
        raise ValueError(f"Piloto incompleto: {len(vistos)}/{len(esperados)} registros.")
    return grupos


def resumir(grupos):
    linhas = []
    for nome, *_ in CENARIOS:
        for metodo in METODOS:
            for alpha in ALPHAS_D:
                beneficios, coberturas, tempos, solucoes = zip(*grupos[nome, metodo, alpha])
                linhas.append({
                    "instancia": nome, "metodo": metodo, "alpha": alpha,
                    "execucoes": len(tempos), "beneficio_minimo": min(beneficios),
                    "beneficio_medio": mean(beneficios), "beneficio_maximo": max(beneficios),
                    "desvio_padrao_beneficio": stdev(beneficios),
                    "cobertura_ponderada_media": mean(coberturas),
                    "tempo_minimo_s": min(tempos), "tempo_medio_s": mean(tempos),
                    "tempo_mediano_s": median(tempos), "tempo_maximo_s": max(tempos),
                    "solucoes_distintas": len(set(solucoes))
                })
    return linhas


def projetar(linhas):
    projecoes = []
    # Alternativa apenas para dimensionamento: mesma grade para os tres metodos.
    for grade in (ITERACOES_PLANEJADAS, [5, 10, 25]):
        for metodo in METODOS:
            grupos = [d for d in linhas if d["metodo"] == metodo]
            fator = Decimal(SEMENTES_PLANEJADAS * sum(grade)) / ITERACOES_PILOTO
            segundos = sum(d["tempo_medio_s"] for d in grupos) * fator
            segundos_max = sum(d["tempo_maximo_s"] for d in grupos) * fator
            projecoes.append({
                "grade_iteracoes": " ".join(map(str, grade)), "metodo": metodo,
                "sementes": SEMENTES_PLANEJADAS,
                "execucoes_previstas": len(grupos) * len(grade) * SEMENTES_PLANEJADAS,
                "iteracoes_previstas": len(grupos) * sum(grade) * SEMENTES_PLANEJADAS,
                "tempo_medio_uma_iteracao_s": mean(d["tempo_medio_s"] for d in grupos) / ITERACOES_PILOTO,
                "projecao_horas_media": segundos / 3600,
                "projecao_horas_maximo_observado": segundos_max / 3600
            })
    return projecoes


def salvar_csv(caminho, linhas):
    with caminho.open("w", encoding="utf-8-sig", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=list(linhas[0]), delimiter=";")
        escritor.writeheader()
        escritor.writerows(linhas)


def grafico_svg(caminho, projecoes):
    linhas = projecoes[:len(METODOS)]
    maximo = max(float(d["projecao_horas_media"]) for d in linhas) or 1
    partes = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="850" height="300" viewBox="0 0 850 300">',
        '<rect width="100%" height="100%" fill="white"/>',
        '<g font-family="Arial, sans-serif" fill="#253142">',
        '<text x="24" y="32" font-size="20" font-weight="bold">Projeção de tempo da grade candidata (horas)</text>',
        '<text x="24" y="56" font-size="13">30 sementes, limites 10 / 25 / 50 / 100; extrapolação do piloto.</text>'
    ]
    for i, linha in enumerate(linhas):
        y = 87 + i * 61
        horas = float(linha["projecao_horas_media"])
        largura = 515 * horas / maximo
        numero = f"{horas:.3g}".replace(".", ",")
        partes.extend([
            f'<text x="24" y="{y+20}" font-size="14">{escape(linha["metodo"])}</text>',
            f'<rect x="160" y="{y}" width="{largura:.4f}" height="28" rx="2" fill="#27689e"/>',
            f'<text x="{170+largura:.4f}" y="{y+19}" font-size="14">{numero} h</text>'
        ])
    partes.append('<text x="24" y="282" font-size="12">Estimativa linear, não é prazo garantido nem resultado definitivo.</text></g></svg>')
    caminho.write_text("\n".join(partes), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Analisa o piloto completo de 54 execucoes.")
    parser.add_argument("csv", nargs="+", type=Path, help="CSV dos lotes 1swap e 2swap")
    args = parser.parse_args()
    grupos = ler_resultados(args.csv)
    linhas = resumir(grupos)
    projecoes = projetar(linhas)
    pasta = args.csv[0].parent / (args.csv[0].stem + "_analise")
    pasta.mkdir(exist_ok=True)
    salvar_csv(pasta / "resumo_piloto.csv", linhas)
    salvar_csv(pasta / "projecao_piloto.csv", projecoes)
    grafico_svg(pasta / "projecao_tempo.svg", projecoes)
    texto = ["Piloto completo: 54 registros em 27 grupos (2 sementes por grupo).",
             "Projecoes de custo, nao resultados definitivos nem limites de tempo."]
    for grade in dict.fromkeys(d["grade_iteracoes"] for d in projecoes):
        grupo = [d for d in projecoes if d["grade_iteracoes"] == grade]
        texto.append(f"\nGrade: {grade}")
        for d in grupo:
            texto.append(f"{d['metodo']}: {d['projecao_horas_media']:.3f} h (media), "
                         f"{d['projecao_horas_maximo_observado']:.3f} h (maximo piloto por grupo)")
        texto.append(f"Total: {sum(d['projecao_horas_media'] for d in grupo):.3f} h (estimativa media)")
    texto.append("Nao usar o piloto para selecionar alpha nem declarar superioridade de um metodo.")
    texto = "\n".join(texto) + "\n"
    (pasta / "relatorio_piloto.txt").write_text(texto, encoding="utf-8")
    print(texto)
    print(f"Analise salva em: {pasta}")


if __name__ == "__main__":
    main()