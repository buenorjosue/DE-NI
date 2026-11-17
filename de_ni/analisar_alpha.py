"""Análise descritiva do lote de calibração de alpha. Biblioteca padrão."""
import argparse
import csv
from collections import defaultdict ## O defaultdict facilita o agrupamento das execuções por instância e alpha.
from decimal import Decimal
from pathlib import Path
from statistics import mean, median, stdev
from xml.sax.saxutils import escape

from de_ni.calibrar_alpha import CENARIOS, ALPHAS, SEMENTES


ALPHAS_DECIMAIS = [Decimal(str(a)) for a in ALPHAS]
TOLERANCIA = Decimal("1")  # ponto percentual


def ler_resultados(caminho):
    # Cada combinação cenário, alpha e semente deve aparecer uma única vez.
    esperados = {
        (nome, alpha, semente)
        for nome, *_ in CENARIOS
        for alpha in ALPHAS_DECIMAIS
        for semente in SEMENTES
    }
    cenarios = {
        nome: (grupo, arquivo, n, p, raio)
        for nome, grupo, arquivo, n, p, raio in CENARIOS
    }
    grupos = defaultdict(list)
    vistos = set()
    pesos_totais = {}

    with caminho.open(encoding="utf-8-sig", newline="") as arquivo:
        leitor = csv.DictReader(arquivo, delimiter=";")
        for linha in leitor:
            nome = linha["instancia"]
            alpha = Decimal(linha["alpha"])
            semente = int(linha["semente"])
            chave = (nome, alpha, semente)

            if chave not in esperados or chave in vistos:
                raise ValueError(f"Registro inesperado ou duplicado: {chave}")
            grupo, nome_arquivo, n, p, raio = cenarios[nome]
            if (linha["metodo"] != "construcao"
                or linha["grupo"] != grupo
                or linha["arquivo"] != nome_arquivo
                or int(linha["total_demandas"]) != n
                or int(linha["p"]) != p
                or Decimal(linha["raio"]) != Decimal(raio)
                or linha["unidade_raio"] != "rede"
                or linha["iteracoes"] or linha["q"]
                or linha["custo_implantacao"]):
                raise ValueError(f"Configuracao diferente do protocolo: {chave}")
            if grupo == "galvao_revelle" and linha["leitura_gr_provisoria"] != "nao":
                raise ValueError("Use o leitor GR confirmado na Etapa 3.")

            beneficio = Decimal(linha["beneficio"])
            peso_total = Decimal(linha["peso_total"])
            cobertura = Decimal(linha["cobertura_ponderada"])
            cobertura_simples = Decimal(linha["cobertura_simples"])
            quantidade_coberta = int(linha["quantidade_coberta"])
            tempo = Decimal(linha["tempo_segundos"])
            ids = tuple(sorted(map(int, linha["ids_selecionados"].split())))
            if (not all(v.is_finite() for v in (beneficio, peso_total, cobertura, cobertura_simples, tempo))
                or peso_total <= 0 or not 0 <= beneficio <= peso_total
                or not 0 <= cobertura <= 100 or tempo < 0
                or not 0 <= quantidade_coberta <= n
                or not 0 <= cobertura_simples <= 100
                or len(ids) != p or len(set(ids)) != p
                or any(not 1 <= i <= n for i in ids)):
                raise ValueError(f"Metricas ou IDs invalidos: {chave}")
            if nome in pesos_totais and pesos_totais[nome] != peso_total:
                raise ValueError(f"Peso total inconsistente em {nome}.")
            pesos_totais[nome] = peso_total
            if abs(cobertura - beneficio / peso_total * 100) > Decimal("0.00000001"):
                raise ValueError(f"Cobertura ponderada inconsistente: {chave}")

            if abs(cobertura_simples - Decimal(quantidade_coberta) / n * 100) > Decimal("0.00000001"):
                raise ValueError(f"Cobertura simples inconsistente: {chave}")

            grupos[nome, alpha].append((beneficio, cobertura, cobertura_simples, tempo, ids))
            vistos.add(chave)

    if vistos != esperados:
        raise ValueError(
            f"Lote incompleto: {len(vistos)}/{len(esperados)} registros. "
            "Nao utilize um lote parcial para escolher alpha."
        )
    return grupos


def resumir(grupos):
    detalhes = []
    for nome, *_ in CENARIOS:
        for alpha in ALPHAS_DECIMAIS:
            registros = grupos[nome, alpha]
            beneficios, coberturas, coberturas_simples, tempos, solucoes = zip(*registros)
            detalhes.append({
                "instancia": nome,
                "alpha": alpha,
                "execucoes": len(registros),
                "beneficio_minimo": min(beneficios),
                "beneficio_medio": mean(beneficios),
                "beneficio_maximo": max(beneficios),
                "desvio_padrao_beneficio": stdev(beneficios),
                "cobertura_simples_media": mean(coberturas_simples),
                "cobertura_ponderada_media": mean(coberturas),
                "desvio_padrao_cobertura": stdev(coberturas),
                "tempo_minimo_s": min(tempos),
                "tempo_medio_s": mean(tempos),
                "tempo_mediano_s": median(tempos),
                "tempo_maximo_s": max(tempos),
                "tempo_desvio_padrao_s": stdev(tempos),
                "solucoes_distintas": len(set(solucoes))
            })

    geral = []
    for alpha in ALPHAS_DECIMAIS:
        linhas = [d for d in detalhes if d["alpha"] == alpha]
        geral.append({
            "alpha": alpha,
            "cobertura_media_entre_instancias": mean(
                d["cobertura_ponderada_media"] for d in linhas
            ),
            "tempo_medio_s": mean(d["tempo_medio_s"] for d in linhas),
            "diversidade_media_percentual": mean(
                Decimal(d["solucoes_distintas"]) / d["execucoes"] * 100
                for d in linhas
            )
        })
    return detalhes, geral


def selecionar(geral):
    melhor = max(geral, key=lambda d: (
        d["cobertura_media_entre_instancias"], -d["alpha"] ## Primeiramente, buscamos a maior cobertura média entre as instâncias.
    )) ## Depois, buscamos o menor alpha que respeite a tolerância de um ponto percentual em relação ao resultado de maior qualidade.
    limite = melhor["cobertura_media_entre_instancias"] - TOLERANCIA
    compromisso = min(
        (d for d in geral if d["cobertura_media_entre_instancias"] >= limite),
        key=lambda d: d["alpha"]
    )
    return melhor, compromisso


def salvar_csv(caminho, linhas):
    with caminho.open("w", encoding="utf-8-sig", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=list(linhas[0]), delimiter=";")
        escritor.writeheader()
        escritor.writerows(linhas)


def grafico_svg(caminho, titulo, eixo_y, series, maximo): ## O módulo utiliza o formato SVG, que permite produzir gráficos vetoriais sem instalar Matplotlib ou outras bibliotecas externas.
    # SVG vetorial: nao exige bibliotecas de graficos.
    largura, altura = 840, 510
    x0, y0, w, h = 86, 65, 720, 350
    maximo = max(float(maximo), 1e-12)
    cores = ["#1769aa", "#c44e22", "#16845d", "#3e3e47"]
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" viewBox="0 0 {largura} {altura}">',
        '<rect width="100%" height="100%" fill="white"/>',
        '<g font-family="Arial, sans-serif" fill="#202631">',
        f'<text x="{largura/2}" y="32" text-anchor="middle" font-size="20" font-weight="bold">{escape(titulo)}</text>',
        f'<text transform="translate(20 {y0+h/2}) rotate(-90)" text-anchor="middle" font-size="13">{escape(eixo_y)}</text>'
    ]
    for i in range(6):
        y = y0 + h - h * i / 5
        rotulo = f"{maximo*i/5:.4g}".replace(".", ",")
        partes.append(f'<line x1="{x0}" y1="{y}" x2="{x0+w}" y2="{y}" stroke="#dce1e8"/>')
        partes.append(f'<text x="{x0-10}" y="{y+4}" text-anchor="end" font-size="12">{rotulo}</text>')
    partes.append(f'<path d="M{x0} {y0} V{y0+h} H{x0+w}" fill="none" stroke="#5e6775"/>')
    for i in range(11):
        x = x0 + w*i/10
        rotulo = f"{i/10:.1f}".replace(".", ",")
        partes.append(f'<text x="{x}" y="{y0+h+20}" text-anchor="middle" font-size="12">{rotulo}</text>')
    partes.append(f'<text x="{x0+w/2}" y="{y0+h+40}" text-anchor="middle" font-size="13">Alpha</text>')
    for idx, (nome, valores) in enumerate(series.items()):
        cor = cores[idx]
        pontos = [(x0+w*i/10, y0+h-h*float(v)/maximo) for i,v in enumerate(valores)]
        coordenadas = " ".join(f"{x:.3f},{y:.3f}" for x,y in pontos)
        partes.append(f'<polyline points="{coordenadas}" fill="none" stroke="{cor}" stroke-width="2.5"/>')
        for x,y in pontos:
            partes.append(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="3.5" fill="{cor}"/>')
        lx = 115 + 175*idx
        partes.append(f'<line x1="{lx}" y1="480" x2="{lx+22}" y2="480" stroke="{cor}" stroke-width="3"/>')
        partes.append(f'<text x="{lx+28}" y="484" font-size="12">{escape(nome)}</text>')
    partes.append('</g></svg>')
    caminho.write_text("\n".join(partes), encoding="utf-8")


def gerar_graficos(pasta, detalhes, geral):
    def series_por_instancia(campo):
        return {
            nome: [d[campo] for d in detalhes if d["instancia"] == nome]
            for nome, *_ in CENARIOS
        }

    cobertura = series_por_instancia("cobertura_ponderada_media")
    cobertura["Media geral"] = [d["cobertura_media_entre_instancias"] for d in geral]
    grafico_svg(pasta / "cobertura_alpha.svg", "Cobertura ponderada média por alpha", "Cobertura (%)", cobertura, 100)
    diversidade = series_por_instancia("solucoes_distintas")
    grafico_svg(pasta / "diversidade_alpha.svg", "Diversidade das soluções construídas", "Soluções distintas", diversidade, len(SEMENTES))
    tempos = series_por_instancia("tempo_medio_s")
    maximo = max(v for valores in tempos.values() for v in valores)
    grafico_svg(pasta / "tempo_alpha.svg", "Tempo computacional médio por alpha", "Tempo (s)", tempos, maximo*Decimal("1.1"))


def main():
    parser = argparse.ArgumentParser(description="Analisa o CSV da Atividade 4.1.")
    parser.add_argument("csv", type=Path, help="Caminho do lote completo de calibracao.")
    args = parser.parse_args()
    grupos = ler_resultados(args.csv)
    detalhes, geral = resumir(grupos)
    melhor, compromisso = selecionar(geral)

    pasta = args.csv.parent / (args.csv.stem + "_analise")
    pasta.mkdir(exist_ok=True)
    salvar_csv(pasta / "resumo_por_instancia.csv", detalhes)
    salvar_csv(pasta / "resumo_geral.csv", geral)
    gerar_graficos(pasta, detalhes, geral)

    texto = (
        f"Alpha de maior qualidade: {melhor['alpha']} | "
        f"Cobertura media: {melhor['cobertura_media_entre_instancias']:.6f}%\n"
        f"Alpha de compromisso: {compromisso['alpha']} | "
        f"Cobertura media: {compromisso['cobertura_media_entre_instancias']:.6f}%\n"
        f"Tolerancia: {TOLERANCIA} ponto percentual.\n"
        "Candidatos para as proximas atividades; nao sao parametros definitivos.\n"
    )
    (pasta / "selecao_alpha.txt").write_text(texto, encoding="utf-8")
    print(texto)
    print(f"Analise salva em: {pasta}")


if __name__ == "__main__":
    main()