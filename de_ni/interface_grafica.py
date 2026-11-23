"""Interface grafica Tkinter para uso individual do DE-NI.

Mantem intactos GRASP, ILS, buscas locais, dados e parametros congelados.
Reutiliza de_ni.principal (validacao) e de_ni.experimentos (execucao).

Na raiz do repositorio:
    py -3.12 -m de_ni.interface_grafica

Dependencias: biblioteca padrao do Python 3.12 (Tkinter/ttk).
"""
from __future__ import annotations

import csv
import platform
import queue
import shutil
import sys
import threading
import traceback
from datetime import datetime
from pathlib import Path
from tkinter import Tk, StringVar, Text, filedialog, messagebox, ttk
import tkinter as tk

from de_ni import principal as servico
from de_ni.experimentos import Configuracao, executar_lote


INSTANCIAS = {
    "nova_iguacu": "Nova Iguaçu (88 pontos)",
    "pmed1": "pmed1 (avaliação final)",
    "GR150": "GR150 (avaliação final)",
    "pmed2": "pmed2 (calibração)",
    "pmed6": "pmed6 (calibração)",
    "GR100": "GR100 (calibração)",
}
METODOS = {
    "grasp_first": "GRASP | First Improvement",
    "grasp_best": "GRASP | Best Improvement",
    "grasp_2swap": "GRASP | 2-Swap",
    "ils_first": "ILS | First Improvement",
    "ils_best": "ILS | Best Improvement",
    "ils_2swap": "ILS | 2-Swap",
}
PERFIS = {
    "compromisso_0_5pp": "Compromisso (0,5 p.p.)",
    "maior_qualidade_observada": "Maior qualidade observada",
}

BG = "#f3f6fa"
PANEL = "#ffffff"
INK = "#152338"
MUTED = "#596a80"
ACCENT = "#1764a3"
SUCCESS = "#176749"


class WriterFila:
    """Encaminha a saida do executor para a janela, sem usar Tk no worker."""

    def __init__(self, fila: queue.Queue):
        self.fila = fila
        self.pendente = ""

    def write(self, trecho: str) -> int:
        self.pendente += str(trecho)
        while "\n" in self.pendente:
            linha, self.pendente = self.pendente.split("\n", 1)
            if linha.strip():
                self.fila.put(("log", linha))
        return len(trecho)

    def flush(self) -> None:
        if self.pendente.strip():
            self.fila.put(("log", self.pendente))
        self.pendente = ""


def executar_individual(
    instancia: str,
    metodo: str,
    perfil: str,
    semente: int,
    parametros: dict,
    fila: queue.Queue,
) -> tuple[dict[str, str], Path, Path]:
    """Orquestracao da interface: delega a otimizacao ao executor existente."""
    escritor = WriterFila(fila)
    # A impressao de diagnostico do nucleo e encaminhada ao painel da interface.
    import contextlib

    with contextlib.redirect_stdout(escritor):
        n = servico.validar_cenario(instancia)
        cenario = servico.CENARIOS[instancia]
        valores = parametros["variantes"][metodo][perfil]
        q = valores["q"]
        if q is not None and not 1 <= int(q) <= min(cenario.p, n - cenario.p):
            raise ValueError("q não é válido para a cardinalidade da instância selecionada.")

        configuracao = Configuracao(
            metodo=metodo,
            semente=semente,
            alpha=float(valores["alpha"]),
            iteracoes=int(valores["iteracoes"]),
            q=None if q is None else int(q),
        )
        destino = servico.RAIZ / "resultados" / "execucoes_usuario"
        destino.mkdir(parents=True, exist_ok=True)
        instante = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        base = f"uso_DE_NI_gui_{instancia}_{metodo}_{perfil}_s{semente}_{instante}"
        csv_saida = destino / f"{base}.csv"
        txt_saida = destino / f"{base}.txt"
        print(f"Executando: {instancia}, {metodo}, {perfil}, semente={semente}")
        executar_lote([cenario], [configuracao], servico.PASTA_DADOS, csv_saida)
        escritor.flush()

    with csv_saida.open("r", newline="", encoding="utf-8-sig") as arq:
        linhas = list(csv.DictReader(arq, delimiter=";"))
    if len(linhas) != 1:
        raise ValueError(f"CSV inesperado: {len(linhas)} linhas de resultados (esperado: 1).")
    linha = linhas[0]

    branch, commit = servico.informacoes_git()
    texto = (
        "DE-NI | Execucao individual pela interface grafica\n"
        f"Gerado em: {datetime.now().isoformat(timespec='seconds')}\n"
        f"Instancia: {instancia}\nMetodo: {metodo}\nPerfil: {perfil}\n"
        f"Semente: {semente}\n"
        f"Alpha: {valores['alpha']}\nIteracoes: {valores['iteracoes']}\nq: {q}\n"
        f"Git branch: {branch}\nGit commit: {commit}\n"
        f"Python: {sys.version.split()[0]}\nSistema: {platform.platform()}\n"
        f"SHA-256 dados: {servico.sha256(servico.arquivo_cenario(instancia))}\n"
        f"SHA-256 parametros: {servico.sha256(servico.PERFIS_ARQUIVO)}\n"
        f"SHA-256 CSV: {servico.sha256(csv_saida)}\n"
        "EXECUCAO_CONCLUIDA\n"
    )
    with txt_saida.open("x", encoding="utf-8") as arq:
        arq.write(texto)
    return linha, csv_saida, txt_saida


class JanelaDENI:
    def __init__(self, raiz: Tk):
        self.raiz = raiz
        self.raiz.title("DE-NI | Otimização de localização")
        self.raiz.geometry("1100x770")
        self.raiz.minsize(880, 650)
        self.raiz.configure(bg=BG)
        self.raiz.protocol("WM_DELETE_WINDOW", self.fechar)
        self.fila: queue.Queue = queue.Queue()
        self.ocupado = False
        self.ultimo_csv: Path | None = None
        self.ultimo_txt: Path | None = None
        self.parametros: dict = {}
        self.instancia = StringVar(value="nova_iguacu")
        self.metodo = StringVar(value="grasp_first")
        self.perfil = StringVar(value="compromisso_0_5pp")
        self.semente = StringVar(value="42")
        self.resumo_cenario = StringVar()
        self.resumo_parametros = StringVar()
        self.status = StringVar(value="Pronto para validar ou executar.")
        self.metricas = {
            "beneficio": StringVar(value="..."),
            "cobertura_ponderada": StringVar(value="..."),
            "cobertura_simples": StringVar(value="..."),
            "quantidade_coberta": StringVar(value="..."),
            "tempo_segundos": StringVar(value="..."),
            "custo_implantacao": StringVar(value="..."),
        }
        self.cobertura = tk.DoubleVar(value=0.0)
        self._estilizar()
        self._montar()
        try:
            self.parametros = servico.carregar_parametros()
        except Exception as exc:
            self._log(f"Falha ao carregar os parâmetros congelados: {exc}")
            self.status.set("Parâmetros congelados indisponíveis. Corrija antes de executar.")
        self._atualizar_preview()
        self.instancia.trace_add("write", self._alterou_opcao)
        self.metodo.trace_add("write", self._alterou_opcao)
        self.perfil.trace_add("write", self._alterou_opcao)

    def _estilizar(self) -> None:
        estilo = ttk.Style(self.raiz)
        if "clam" in estilo.theme_names():
            estilo.theme_use("clam")
        estilo.configure("Base.TFrame", background=BG)
        estilo.configure("Painel.TFrame", background=PANEL)
        estilo.configure("Titulo.TLabel", background=BG, foreground=INK,
                         font=("Segoe UI", 19, "bold"))
        estilo.configure("Subtitulo.TLabel", background=BG, foreground=MUTED,
                         font=("Segoe UI", 10))
        estilo.configure("Secao.TLabel", background=PANEL, foreground=INK,
                         font=("Segoe UI", 12, "bold"))
        estilo.configure("Campo.TLabel", background=PANEL, foreground=MUTED,
                         font=("Segoe UI", 9))
        estilo.configure("Valor.TLabel", background=PANEL, foreground=INK,
                         font=("Segoe UI", 11, "bold"))
        estilo.configure("Info.TLabel", background=PANEL, foreground=MUTED,
                         font=("Segoe UI", 9))
        estilo.configure("Azul.TButton", font=("Segoe UI", 10, "bold"),
                         padding=(12, 9), background=ACCENT, foreground="white")
        estilo.map("Azul.TButton", background=[("active", "#125586"), ("disabled", "#b1bbca")])
        estilo.configure("Padrao.TButton", font=("Segoe UI", 10), padding=(10, 9))
        estilo.configure("TCombobox", padding=6, font=("Segoe UI", 10))
        estilo.configure("TEntry", padding=6)
        estilo.configure("Cobertura.Horizontal.TProgressbar", troughcolor="#e1eaf4",
                         background=SUCCESS, thickness=13)

    def _montar(self) -> None:
        cont = ttk.Frame(self.raiz, style="Base.TFrame", padding=22)
        cont.pack(fill="both", expand=True)
        ttk.Label(cont, text="DE-NI", style="Titulo.TLabel").pack(anchor="w")
        ttk.Label(cont, text="Sistema de otimização da localização de instalações",
                  style="Subtitulo.TLabel").pack(anchor="w", pady=(0, 16))
        corpo = ttk.Frame(cont, style="Base.TFrame")
        corpo.pack(fill="both", expand=True)
        corpo.columnconfigure(0, weight=2, minsize=310)
        corpo.columnconfigure(1, weight=3, minsize=450)
        corpo.rowconfigure(0, weight=1)
        esquerda = ttk.Frame(corpo, style="Painel.TFrame", padding=18)
        esquerda.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        direita = ttk.Frame(corpo, style="Painel.TFrame", padding=18)
        direita.grid(row=0, column=1, sticky="nsew")

        ttk.Label(esquerda, text="Configuração", style="Secao.TLabel").pack(anchor="w", pady=(0, 13))
        self.cmb_instancia = self._combo(esquerda, "Instância", self.instancia, INSTANCIAS)
        self.cmb_metodo = self._combo(esquerda, "Algoritmo", self.metodo, METODOS)
        self.cmb_perfil = self._combo(esquerda, "Perfil congelado", self.perfil, PERFIS)
        ttk.Label(esquerda, text="Semente aleatória", style="Campo.TLabel").pack(anchor="w", pady=(10, 4))
        self.entrada_semente = ttk.Entry(esquerda, textvariable=self.semente)
        self.entrada_semente.pack(fill="x")
        ttk.Separator(esquerda).pack(fill="x", pady=17)
        ttk.Label(esquerda, text="Dados da instância", style="Campo.TLabel").pack(anchor="w")
        ttk.Label(esquerda, textvariable=self.resumo_cenario, style="Valor.TLabel",
                  wraplength=290).pack(anchor="w", pady=(4, 14))
        ttk.Label(esquerda, text="Parâmetros utilizados", style="Campo.TLabel").pack(anchor="w")
        ttk.Label(esquerda, textvariable=self.resumo_parametros, style="Valor.TLabel",
                  wraplength=290).pack(anchor="w", pady=(4, 14))

        self.bt_validar = ttk.Button(esquerda, text="Validar entrada", command=self.validar,
                                    style="Padrao.TButton")
        self.bt_validar.pack(fill="x", pady=(10, 5))
        self.bt_executar = ttk.Button(esquerda, text="Executar otimização", command=self.executar,
                                     style="Azul.TButton")
        self.bt_executar.pack(fill="x", pady=5)
        self.bt_exportar = ttk.Button(esquerda, text="Exportar CSV...", command=self.exportar,
                                     style="Padrao.TButton", state="disabled")
        self.bt_exportar.pack(fill="x", pady=5)
        self.bt_fechar = ttk.Button(esquerda, text="Fechar", command=self.fechar,
                                   style="Padrao.TButton")
        self.bt_fechar.pack(fill="x", pady=5)
        ttk.Label(esquerda,
                  text="CSV e TXT são salvos automaticamente em resultados/execucoes_usuario. "
                       "O botão Exportar CSV salva uma cópia no local escolhido.",
                  style="Info.TLabel", wraplength=300, justify="left").pack(anchor="w", pady=(12, 0))

        ttk.Label(direita, text="Resultado da otimização", style="Secao.TLabel").pack(anchor="w")
        cards = ttk.Frame(direita, style="Painel.TFrame")
        cards.pack(fill="x", pady=(15, 10))
        cards.columnconfigure(0, weight=1)
        cards.columnconfigure(1, weight=1)
        card_specs = [
            ("beneficio", "Benefício ponderado"),
            ("cobertura_ponderada", "Cobertura ponderada (%)"),
            ("cobertura_simples", "Cobertura simples (%)"),
            ("quantidade_coberta", "Demandas cobertas"),
            ("tempo_segundos", "Tempo (s)"),
            ("custo_implantacao", "Custo de implantação"),
        ]
        for i, (chave, titulo) in enumerate(card_specs):
            bloco = ttk.Frame(cards, style="Painel.TFrame", padding=(0, 5, 10, 5))
            bloco.grid(row=i // 2, column=i % 2, sticky="ew")
            ttk.Label(bloco, text=titulo, style="Campo.TLabel").pack(anchor="w")
            ttk.Label(bloco, textvariable=self.metricas[chave],
                      style="Valor.TLabel").pack(anchor="w", pady=(3, 0))
        self.barra_cobertura = ttk.Progressbar(direita, variable=self.cobertura,
                                              maximum=100, style="Cobertura.Horizontal.TProgressbar")
        self.barra_cobertura.pack(fill="x", pady=(1, 15))
        ttk.Label(direita, text="Instalações selecionadas e demandas cobertas",
                  style="Campo.TLabel").pack(anchor="w")
        self.detalhes = Text(direita, height=6, wrap="word", relief="flat",
                            font=("Consolas", 9), background="#f5f7fa", foreground=INK,
                            padx=9, pady=9, state="disabled")
        self.detalhes.pack(fill="both", expand=True, pady=(5, 12))
        ttk.Label(direita, text="Registro da execução", style="Campo.TLabel").pack(anchor="w")
        area_log = ttk.Frame(direita, style="Painel.TFrame")
        area_log.pack(fill="both", expand=True, pady=(5, 3))
        self.log = Text(area_log, height=7, wrap="word", relief="flat",
                        font=("Consolas", 9), background="#f5f7fa", foreground=INK,
                        padx=9, pady=9, state="disabled")
        self.log.pack(side="left", fill="both", expand=True)
        barra = ttk.Scrollbar(area_log, orient="vertical", command=self.log.yview)
        barra.pack(side="right", fill="y")
        self.log.configure(yscrollcommand=barra.set)
        rodape = ttk.Frame(cont, style="Base.TFrame")
        rodape.pack(fill="x", pady=(13, 0))
        self.indicador = ttk.Progressbar(rodape, mode="indeterminate", length=105)
        self.indicador.pack(side="right", padx=(10, 0))
        ttk.Label(rodape, textvariable=self.status, style="Subtitulo.TLabel").pack(side="left")
        self._detalhe("Nenhuma execução realizada nesta sessão.")

    def _combo(self, pai: ttk.Frame, titulo: str, variavel: StringVar, opcoes: dict) -> ttk.Combobox:
        ttk.Label(pai, text=titulo, style="Campo.TLabel").pack(anchor="w", pady=(10, 4))
        widget = ttk.Combobox(pai, state="readonly", textvariable=variavel,
                              values=list(opcoes.keys()))
        widget.pack(fill="x")
        return widget

    def _alterou_opcao(self, *_args: object) -> None:
        self._atualizar_preview()

    def _atualizar_preview(self) -> None:
        nome = self.instancia.get()
        c = servico.CENARIOS.get(nome)
        if c is not None:
            unidade = "m" if nome == "nova_iguacu" else "rede"
            tipo = "Avaliação final" if nome in servico.INSTANCIAS_FINAIS else "Calibração"
            self.resumo_cenario.set(f"{tipo} | p = {c.p} | raio = {c.raio} {unidade}")
        try:
            par = self.parametros["variantes"][self.metodo.get()][self.perfil.get()]
            sufixo = "" if par["q"] is None else f" | q = {par['q']}"
            self.resumo_parametros.set(
                f"alpha = {par['alpha']} | iterações = {par['iteracoes']}{sufixo}"
            )
        except (KeyError, TypeError):
            self.resumo_parametros.set("Parâmetros não carregados")
        self.bt_executar.configure(state="normal" if self.parametros and not self.ocupado else "disabled")
        self.bt_validar.configure(state="normal" if not self.ocupado else "disabled")

    def _log(self, texto: str) -> None:
        # Ajusta apenas a apresentação do registro na janela.
        # Os arquivos CSV/TXT e as mensagens do executor não são modificados.
        if texto.startswith("Beneficio = "):
            texto = "Benefício = " + texto[len("Beneficio = "):]
        elif texto.startswith("Execucoes concluidas:"):
            texto = "Execuções concluídas:" + texto[len("Execucoes concluidas:"):]
        elif texto.startswith("[") and " | iteracoes=" in texto:
            texto = texto.replace(" | iteracoes=", " | iterações=", 1)
        self.log.configure(state="normal")
        self.log.insert("end", texto.rstrip() + "\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    def _detalhe(self, texto: str) -> None:
        self.detalhes.configure(state="normal")
        self.detalhes.delete("1.0", "end")
        self.detalhes.insert("1.0", texto)
        self.detalhes.configure(state="disabled")

    def _ocupacao(self, ligado: bool) -> None:
        self.ocupado = ligado
        for widget in (self.cmb_instancia, self.cmb_metodo, self.cmb_perfil, self.entrada_semente):
            widget.configure(state="disabled" if ligado else ("normal" if widget == self.entrada_semente else "readonly"))
        self.bt_validar.configure(state="disabled" if ligado else "normal")
        self.bt_executar.configure(state="disabled" if ligado or not self.parametros else "normal")
        self.bt_exportar.configure(state="disabled" if ligado or self.ultimo_csv is None else "normal")
        if ligado:
            self.indicador.start(14)
        else:
            self.indicador.stop()

    def _obter_opcoes(self) -> tuple[str, str, str, int]:
        if not self.parametros:
            raise ValueError("Não foi possível validar os parâmetros congelados.")
        raw = self.semente.get().strip()
        if not raw.isdecimal():
            raise ValueError("A semente deve ser um inteiro não negativo.")
        return self.instancia.get(), self.metodo.get(), self.perfil.get(), int(raw)

    def validar(self) -> None:
        try:
            nome, metodo, perfil, semente = self._obter_opcoes()
            # Valida fontes e configuracao. Usa apenas leitura dos arquivos.
            par = self.parametros["variantes"][metodo][perfil]
            c = servico.CENARIOS[nome]
            if par["q"] is not None and not 1 <= int(par["q"]) <= c.p:
                raise ValueError("q inválido para o cenário.")
            servico.validar_fontes(nome)
            self._log(f"Entrada verificada: {nome}, método={metodo}, perfil={perfil}, semente={semente}")
            self.status.set("Fontes e parâmetros congelados conferidos. Pronto para executar.")
            messagebox.showinfo("DE-NI", "Dados e parâmetros conferidos.\nNenhum algoritmo foi executado.")
        except Exception as exc:
            self.status.set("Erro na validação.")
            self._log(f"ERRO na validação: {exc}")
            messagebox.showerror("Falha na validação", str(exc))

    def executar(self) -> None:
        if self.ocupado:
            return
        try:
            nome, metodo, perfil, semente = self._obter_opcoes()
        except ValueError as exc:
            messagebox.showerror("Configuração inválida", str(exc))
            return
        self.ultimo_csv = None
        self.ultimo_txt = None
        for var in self.metricas.values():
            var.set("...")
        self.cobertura.set(0)
        self._detalhe("Executando. Os resultados aparecerão aqui ao concluir.")
        self._ocupacao(True)
        self.status.set("Otimização em andamento. A janela permanecerá responsiva.")
        self._log(f"Iniciando: {nome} | {metodo} | {perfil} | semente {semente}")
        worker = threading.Thread(
            target=self._worker,
            args=(nome, metodo, perfil, semente),
            daemon=True,
            name="de-ni-execucao",
        )
        worker.start()
        self.raiz.after(100, self._processar_fila)

    def _worker(self, nome: str, metodo: str, perfil: str, semente: int) -> None:
        try:
            resultado = executar_individual(nome, metodo, perfil, semente, self.parametros, self.fila)
            self.fila.put(("concluido", resultado))
        except Exception as exc:
            self.fila.put(("erro", (str(exc), traceback.format_exc())))

    def _processar_fila(self) -> None:
        while True:
            try:
                tipo, carga = self.fila.get_nowait()
            except queue.Empty:
                break
            if tipo == "log":
                self._log(str(carga))
            elif tipo == "concluido":
                linha, caminho_csv, caminho_txt = carga
                self.ultimo_csv, self.ultimo_txt = caminho_csv, caminho_txt
                self._mostrar_resultados(linha)
                self._ocupacao(False)
                self.status.set("Execução concluída. CSV e TXT salvos automaticamente.")
                self._log(f"CSV salvo: {caminho_csv}")
                self._log(f"TXT salvo: {caminho_txt}")
            elif tipo == "erro":
                mensagem, detalhes = carga
                self._ocupacao(False)
                self.status.set("Falha na execução. Consulte o registro.")
                self._log(f"ERRO: {mensagem}")
                self._log(detalhes)
                messagebox.showerror("Falha na execução", mensagem)
        if self.ocupado:
            self.raiz.after(120, self._processar_fila)

    def _mostrar_resultados(self, linha: dict[str, str]) -> None:
        for chave in self.metricas:
            texto = linha.get(chave, "") or "Não informado"
            if chave in ("cobertura_ponderada", "cobertura_simples", "tempo_segundos"):
                try:
                    texto = f"{float(texto):.3f}"
                except ValueError:
                    pass
            self.metricas[chave].set(texto)
        try:
            self.cobertura.set(max(0.0, min(100.0, float(linha["cobertura_ponderada"]))))
        except (ValueError, KeyError):
            self.cobertura.set(0.0)
        total = linha.get("total_demandas", "?")
        quantidade = linha.get("quantidade_coberta", "?")
        detalhes = (
            f"Cobertura simples: {quantidade} de {total} demandas\n\n"
            f"Instalações selecionadas:\n{linha.get('ids_selecionados') or 'Não informado'}\n\n"
            f"Demandas cobertas:\n{linha.get('ids_cobertos') or 'Não informado'}"
        )
        self._detalhe(detalhes)

    def exportar(self) -> None:
        origem = self.ultimo_csv
        if origem is None or not origem.is_file():
            messagebox.showwarning("Nenhum resultado", "Execute uma otimização antes de exportar.")
            return
        destino = filedialog.asksaveasfilename(
            title="Exportar cópia do resultado em CSV",
            defaultextension=".csv",
            filetypes=[("Arquivo CSV", "*.csv")],
            initialfile=origem.name,
        )
        if not destino:
            return
        try:
            arquivo_destino = Path(destino)
            if arquivo_destino.resolve() != origem.resolve():
                shutil.copy2(origem, arquivo_destino)
            self.status.set("CSV exportado para o destino escolhido.")
            self._log(f"CSV exportado: {arquivo_destino}")
            messagebox.showinfo("Exportação concluída", f"CSV disponível em:\n{arquivo_destino}")
        except OSError as exc:
            messagebox.showerror("Falha ao exportar", str(exc))

    def fechar(self) -> None:
        if self.ocupado:
            messagebox.showinfo("Execução em andamento",
                                "A otimização ainda está em andamento. "
                                "Aguarde a conclusão antes de fechar para preservar o resultado.")
            return
        self.raiz.destroy()


def main() -> None:
    janela = Tk()
    JanelaDENI(janela)
    janela.mainloop()


if __name__ == "__main__":
    main()