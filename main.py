"""
Ferramenta de Processamento de Linguagem Natural (PLN)
Aplicação GUI para tokenização, lematização, etiquetagem POS e análise de sentimento.
Utiliza NLTK e spaCy para processamento de texto em português, inglês, francês e espanhol.
"""

import csv
import json
import re
from pathlib import Path
import tkinter as tk
import tkinter.font as tkfont
import tkinter.ttk as tk2
from tkinter import filedialog, messagebox
import ttkbootstrap as tb
import wikipediaapi

from modulos import configuracao, idiomas, recursos
from modulos.utils import (
    centralizar_janela_p,
    centralizar_modal,
    dimensionar_modal,
)

ferramentas_nltk = None
ferramentas_spacy = None
_modulos_nlp_prontos = False
_carregamento_nlp_ativo = False
_acoes_apos_carregamento_nlp = []

# ===== CONFIGURAÇÕES GLOBAIS =====
AGENTE_USUARIO = None
wiki_idioma = None
wiki = None
modelo_spacy = None
pln_spacy = None
diretorios_modelos_spacy = []
LIMITE_CARACTERES_SPACY = 1_000_000

# Controle de estado do texto por aba
texto_foi_limpo_entrada = False
texto_foi_limpo_resumo = False
texto_foi_limpo_conteudo = False
estado_transformacoes_texto = {
    "entrada": [],
    "resumo": [],
    "conteudo": [],
}
spacy_scrollbar_x = None
spacy_scrollbar_y = None
spacy_scrollbar_x_overflow = False
spacy_header_font = None

# Idioma ativo da interface: 'pt', 'en', 'fr', 'es' ou None antes da primeira escolha.
idioma = None

# Controle do tamanho de exibição (chaves estáveis internas)
tamanho_widgets_salvo = idiomas.TAMANHO_PADRAO
tamanho_texto_salvo = idiomas.TAMANHO_PADRAO

# Variáveis para controle dos resultados e re-renderização dinâmica de cabeçalhos/contadores
spacy_processado_completo = False
spacy_dados_processados = []
ultimo_resultado_spacy = None
ultimo_total_nltk = None
ultimo_total_spacy = None
ultimo_sentimento = None


def t(chave, **valores):
    """Traduz uma chave do catálogo usando o idioma ativo da interface."""
    return idiomas.traduzir(chave, idioma, **valores)


def carregar_configuracoes_salvas():
    """Carrega as configurações salvas e aplica ao estado global do programa."""
    global AGENTE_USUARIO, wiki_idioma, wiki, idioma
    global tamanho_widgets_salvo, tamanho_texto_salvo
    global modelo_spacy, diretorios_modelos_spacy

    config = configuracao.carregar_configuracoes()

    if config["wiki_user_agent"]:
        AGENTE_USUARIO = config["wiki_user_agent"]
    if config["wiki_idioma"]:
        wiki_idioma = config["wiki_idioma"]

    idioma_salvo = config.get("idioma_interface")
    idioma = (
        None
        if idioma_salvo is None
        else idiomas.normalizar_idioma(idioma_salvo)
    )

    tamanho_widgets_salvo = idiomas.normalizar_chave_tamanho(
        config.get("tamanho_widgets", idiomas.TAMANHO_PADRAO)
    )
    tamanho_texto_salvo = idiomas.normalizar_chave_tamanho(
        config.get("tamanho_texto", idiomas.TAMANHO_PADRAO)
    )

    if AGENTE_USUARIO and wiki_idioma:
        wiki = wikipediaapi.Wikipedia(
            language=wiki_idioma,
            user_agent=AGENTE_USUARIO,
        )

    modelo_spacy = config["spacy_modelo"] or None
    diretorios_modelos_spacy = config.get("spacy_diretorios_modelos", [])


carregar_configuracoes_salvas()


# ===== CLASSE TOOLTIP =====
class Dica:
    """Exibe tooltip traduzido ao passar o mouse sobre um widget."""

    _instancias = []

    def __init__(self, widget, chave_texto, atraso=0.5, **valores):
        self.widget = widget
        self.chave_texto = chave_texto
        self.valores = valores
        self.atraso = int(atraso * 1000)
        self.janela_dica = None
        self.etiqueta = None
        self.id_apos = None
        self._instancias.append(self)
        widget.bind("<Enter>", self.agendar)
        widget.bind("<Leave>", self.ocultar_dica)
        widget.bind("<Destroy>", self._ao_destruir, add="+")

    def _ao_destruir(self, event=None):
        if event is not None and event.widget is not self.widget:
            return
        self.ocultar_dica()
        if self in self._instancias:
            self._instancias.remove(self)

    def definir_chave(self, chave_texto, **valores):
        """Atualiza a chave do catálogo associada à dica."""
        self.chave_texto = chave_texto
        self.valores = valores
        self.atualizar_texto()

    def obter_texto(self):
        if not self.chave_texto:
            return ""
        return t(self.chave_texto, **self.valores)

    def atualizar_texto(self):
        if self.etiqueta is not None and self.etiqueta.winfo_exists():
            self.etiqueta.configure(text=self.obter_texto())

    @classmethod
    def atualizar_todas(cls):
        for instancia in list(cls._instancias):
            instancia.atualizar_texto()

    def agendar(self, event=None):
        """Agenda exibição da dica após o atraso."""
        if self.id_apos:
            self.widget.after_cancel(self.id_apos)
        self.id_apos = self.widget.after(self.atraso, self.exibir_dica)

    def exibir_dica(self, event=None):
        """Exibe a janela de dica."""
        texto_atual = self.obter_texto()
        if self.janela_dica or not texto_atual:
            return
        x = self.widget.winfo_rootx() + 20
        y = self.widget.winfo_rooty() + 20
        self.janela_dica = jd = tk.Toplevel(self.widget)
        jd.wm_overrideredirect(True)
        jd.wm_geometry(f"+{x}+{y}")
        self.etiqueta = tk.Label(
            jd,
            text=texto_atual,
            justify="left",
            background="#f8f9fa",
            foreground="#222",
            relief="solid",
            borderwidth=1,
            padx=8,
            pady=4,
            wraplength=320,
        )
        self.etiqueta.pack(ipadx=1)

    def ocultar_dica(self, event=None):
        """Oculta a janela de dica."""
        if self.id_apos:
            self.widget.after_cancel(self.id_apos)
            self.id_apos = None
        if self.janela_dica:
            self.janela_dica.destroy()
            self.janela_dica = None
            self.etiqueta = None


# ===== FUNÇÕES UTILITÁRIAS E DE CONFIGURAÇÃO =====
def fechar_programa():
    """Encerra o programa de forma segura."""
    janela_principal.destroy()


def exibir_sobre(event=None):
    """Exibe o diálogo informativo Sobre no idioma vigente."""
    messagebox.showinfo(
        t("menu.sobre"),
        t("ajuda.sobre_texto"),
        parent=janela_principal,
    )


def alterar_idioma():
    """Abre o modal para selecionar o idioma de toda a interface."""
    sel_idioma = tk.Toplevel(janela_principal)
    sel_idioma.title(t("dialogo.idioma.titulo"))
    sel_idioma.transient(janela_principal)
    sel_idioma.grab_set()
    sel_idioma.lift()
    sel_idioma.focus_set()

    lbl_idioma = tk2.Label(sel_idioma, text=t("dialogo.idioma.instrucao"))
    lbl_idioma.pack(padx=10, pady=10)

    cmb_idioma = tk2.Combobox(
        sel_idioma,
        values=list(idiomas.IDIOMAS_DISPONIVEIS.values()),
        state="readonly",
        font=("Open Sans", idiomas.TAMANHOS_FONTE[tamanho_texto_salvo]),
    )
    cmb_idioma.set(
        idiomas.IDIOMAS_DISPONIVEIS.get(
            idioma,
            idiomas.IDIOMAS_DISPONIVEIS[idiomas.IDIOMA_PADRAO],
        )
    )
    cmb_idioma.pack(padx=10, pady=10)

    def fechar_modal():
        if idioma is None:
            messagebox.showwarning(
                t("dialogo.selecao_necessaria.titulo"),
                t("dialogo.idioma.escolha_obrigatoria"),
                parent=sel_idioma,
            )
        else:
            sel_idioma.destroy()

    sel_idioma.protocol("WM_DELETE_WINDOW", fechar_modal)

    def aplicar_selecao():
        idioma_selecionado = next(
            (
                codigo
                for codigo, nome in idiomas.IDIOMAS_DISPONIVEIS.items()
                if nome == cmb_idioma.get()
            ),
            None,
        )
        if idioma_selecionado is None:
            messagebox.showwarning(
                t("dialogo.selecao_necessaria.titulo"),
                t("dialogo.idioma.selecione_antes"),
                parent=sel_idioma,
            )
            return

        global idioma
        idioma = idioma_selecionado
        configuracoes_salvas = configuracao.salvar_configuracoes(
            idioma_interface=idioma
        )
        atualizar_idioma_interface()
        sel_idioma.destroy()

        if not configuracoes_salvas:
            messagebox.showerror(
                t("dialogo.erro_salvar.titulo"),
                t("dialogo.idioma.erro_salvar"),
                parent=janela_principal,
            )

    btn_idioma = tk2.Button(
        sel_idioma,
        text=t("botao.aplicar"),
        command=aplicar_selecao,
    )
    btn_idioma.pack(pady=10)

    def atualizar_modal(_novo_idioma=None):
        sel_idioma.title(t("dialogo.idioma.titulo"))
        lbl_idioma.configure(text=t("dialogo.idioma.instrucao"))
        btn_idioma.configure(text=t("botao.aplicar"))

    sel_idioma.atualizar_idioma = atualizar_modal
    centralizar_modal(sel_idioma)
    return sel_idioma


def atualizar_config_wiki(
    agente_usuario,
    novo_wiki_idioma,
    mostrar_msg=True,
    parent=None,
):
    """Atualiza configurações da Wikipedia API e salva no arquivo."""
    global AGENTE_USUARIO, wiki_idioma, wiki

    if novo_wiki_idioma:
        wiki_idioma = novo_wiki_idioma
    if agente_usuario:
        AGENTE_USUARIO = agente_usuario

    janela_alvo = parent or janela_principal

    if AGENTE_USUARIO and wiki_idioma:
        wiki = wikipediaapi.Wikipedia(
            language=wiki_idioma,
            user_agent=AGENTE_USUARIO,
        )
        salvo = configuracao.salvar_configuracoes(
            wiki_user_agent=AGENTE_USUARIO,
            wiki_idioma=wiki_idioma,
        )
        if not salvo:
            messagebox.showerror(
                t("dialogo.erro_salvar.titulo"),
                t("dialogo.wikipedia.erro_salvar"),
                parent=janela_alvo,
            )
            return
        if mostrar_msg:
            nome_idioma_wiki = t(f"idioma.nome.{wiki_idioma}") if wiki_idioma in {"pt", "en", "fr", "es"} else wiki_idioma
            messagebox.showinfo(
                t("dialogo.sucesso.titulo"),
                t(
                    "dialogo.wikipedia.sucesso",
                    language=f"{nome_idioma_wiki} ({wiki_idioma})",
                    agent=AGENTE_USUARIO,
                ),
                parent=janela_alvo,
            )


def abrir_janela_configurar_wikipedia(
    janela_pai,
    callback_atualizar,
    agente_usuario_atual,
    idioma_atual="pt",
):
    """Abre a janela para configurar o agente de usuário e o idioma da Wikipedia."""
    janela = tk.Toplevel(janela_pai)
    janela.title(t("dialogo.wikipedia.titulo"))
    janela.transient(janela_pai)
    janela.grab_set()
    janela.lift()
    janela.focus_set()

    etq_instrucao = tk2.Label(
        janela,
        text=t("dialogo.wikipedia.instrucao_agente"),
        justify="center",
    )
    ent_agente = tk2.Entry(janela, width=30)
    if agente_usuario_atual:
        ent_agente.insert(0, agente_usuario_atual)

    var_idioma = tk.StringVar(value=idioma_atual or "pt")

    def atualizar_idioma_wiki():
        callback_atualizar(
            agente_usuario_atual,
            var_idioma.get(),
            parent=janela,
        )

    etq_idioma = tk2.Label(
        janela,
        text=t("dialogo.wikipedia.selecionar_idioma"),
    )
    etq_idioma.pack(padx=10, pady=10)

    etq_agente_atual = tk2.Label(
        janela,
        text=t("dialogo.wikipedia.agente_atual", agent=agente_usuario_atual),
    )

    frm_rd_idioma = tk2.Frame(janela)
    frm_rd_idioma.pack(padx=10, pady=5)

    radios_wiki = []
    for chave_rotulo, valor in (
        ("idioma.nome.pt", "pt"),
        ("idioma.nome.en", "en"),
        ("idioma.nome.fr", "fr"),
        ("idioma.nome.es", "es"),
    ):
        rb = tk2.Radiobutton(
            frm_rd_idioma,
            text=t(chave_rotulo),
            variable=var_idioma,
            value=valor,
            command=atualizar_idioma_wiki,
        )
        rb.pack(anchor="w", padx=10, pady=5)
        radios_wiki.append((rb, chave_rotulo))

    btn_salvar = tk2.Button(janela, text=t("dialogo.wikipedia.botao_salvar"))
    btn_alterar = tk2.Button(janela, text=t("dialogo.wikipedia.botao_alterar"))

    def salvar_config():
        agente = ent_agente.get().strip()
        if not agente:
            messagebox.showwarning(
                t("dialogo.erro.titulo"),
                t("dialogo.wikipedia.erro_vazio"),
                parent=janela,
            )
            return
        if len(agente) < 5:
            messagebox.showwarning(
                t("dialogo.erro.titulo"),
                t("dialogo.wikipedia.erro_curto"),
                parent=janela,
            )
            return

        callback_atualizar(agente, var_idioma.get(), parent=janela)
        etq_instrucao.pack_forget()
        ent_agente.pack_forget()
        btn_salvar.pack_forget()
        btn_alterar.pack(padx=10, pady=5)
        janela.destroy()

    def exibir_entrada_agente():
        etq_agente_atual.pack_forget()
        etq_instrucao.pack(padx=10, pady=(10, 0))
        ent_agente.pack(padx=10, pady=10)
        btn_salvar.pack(padx=10, pady=10)
        btn_alterar.pack_forget()
        centralizar_modal(janela)

    btn_salvar.configure(command=salvar_config)
    btn_alterar.configure(command=exibir_entrada_agente)

    if agente_usuario_atual:
        etq_agente_atual.pack(padx=10, pady=5)
        btn_alterar.pack(padx=10, pady=5)
    else:
        etq_instrucao.pack(padx=10, pady=(10, 0))
        ent_agente.pack(padx=10, pady=10)
        btn_salvar.pack(padx=10, pady=10)

    def atualizar_modal(_novo_idioma=None):
        janela.title(t("dialogo.wikipedia.titulo"))
        etq_instrucao.configure(text=t("dialogo.wikipedia.instrucao_agente"))
        etq_idioma.configure(text=t("dialogo.wikipedia.selecionar_idioma"))
        etq_agente_atual.configure(
            text=t(
                "dialogo.wikipedia.agente_atual",
                agent=agente_usuario_atual,
            )
        )
        btn_salvar.configure(text=t("dialogo.wikipedia.botao_salvar"))
        btn_alterar.configure(text=t("dialogo.wikipedia.botao_alterar"))
        for rb, chave_rotulo in radios_wiki:
            rb.configure(text=t(chave_rotulo))

    janela.atualizar_idioma = atualizar_modal
    centralizar_modal(janela)
    return janela


def abrir_janela_selecionar_modelo(janela_pai):
    """Abre uma janela para selecionar modelos do ambiente spaCy ou de pastas adicionadas."""
    if not _modulos_nlp_prontos:
        executar_apos_carregamento_nlp(
            lambda: abrir_janela_selecionar_modelo(janela_pai)
        )
        return None

    janela = tk.Toplevel(janela_pai)
    janela.title(t("dialogo.modelo.titulo"))
    janela.transient(janela_pai)
    janela.grab_set()
    janela.lift()
    janela.focus_set()

    frm_modelos = tk2.Frame(janela)
    frm_modelos.pack(padx=10, pady=10)

    lbl_modelo = tk2.Label(frm_modelos, text="ⓘ", cursor="hand2")
    lbl_modelo.bind(
        "<Button-1>",
        lambda e: messagebox.showinfo(
            t("dialogo.modelo.sobre_titulo"),
            t("dialogo.modelo.sobre_mensagem"),
            parent=janela,
        ),
    )
    lbl_modelo.pack(side=tk.LEFT, padx=5, pady=5)

    etq_titulo = tk2.Label(frm_modelos, text=t("dialogo.modelo.escolha"))
    etq_titulo.pack(side=tk.LEFT, padx=5, pady=5)

    modelos = {}
    combo_modelos = tk2.Combobox(janela, state="readonly")
    combo_modelos.pack(padx=10, pady=10)

    def atualizar_modelos(modelo_preferido=None):
        nonlocal modelos
        modelos = recursos.listar_modelos_spacy_disponiveis(
            diretorios_modelos_spacy
        )
        identificadores = list(modelos)
        combo_modelos.configure(values=list(modelos.values()))
        if modelo_preferido in modelos:
            combo_modelos.current(identificadores.index(modelo_preferido))
        elif identificadores:
            combo_modelos.current(0)
        else:
            combo_modelos.set("")
        btn_selecionar.configure(
            state="normal" if identificadores else "disabled"
        )

    ultimo_modelo_com_aviso = None

    def avisar_modelo_transformer(event=None):
        nonlocal ultimo_modelo_com_aviso
        identificadores = list(modelos)
        indice = combo_modelos.current()
        if indice < 0 or indice >= len(identificadores):
            return

        identificador = identificadores[indice]
        nome_diretorio = Path(identificador).name
        nome_modelo = f"{modelos[identificador]} {nome_diretorio}"
        eh_transformer = re.search(
            r"(?:^|[_-])trf(?:$|[\s(-])",
            nome_modelo.casefold(),
        )
        if eh_transformer and identificador != ultimo_modelo_com_aviso:
            messagebox.showwarning(
                t("dialogo.modelo.transformer_titulo"),
                t("dialogo.modelo.transformer_mensagem"),
                parent=janela,
            )
        ultimo_modelo_com_aviso = identificador

    combo_modelos.bind("<<ComboboxSelected>>", avisar_modelo_transformer)

    modelo_salvo = modelo_spacy or configuracao.carregar_configuracoes().get(
        "spacy_modelo"
    )

    def selecionar_modelo():
        global modelo_spacy, pln_spacy
        identificadores = list(modelos)
        indice = combo_modelos.current()
        if indice < 0 or indice >= len(identificadores):
            messagebox.showwarning(
                t("dialogo.selecao_vazia.titulo"),
                t("dialogo.modelo.selecao_vazia"),
                parent=janela,
            )
            return

        avisar_modelo_transformer()
        modelo_selecionado = identificadores[indice]
        rotulo_modelo = modelos[modelo_selecionado]
        try:
            modelo_carregado = recursos.carregar_modelo_spacy(
                modelo_selecionado
            )
            if not configuracao.salvar_configuracoes(
                spacy_modelo=modelo_selecionado
            ):
                messagebox.showerror(
                    t("dialogo.erro_salvar.titulo"),
                    t("dialogo.modelo.erro_salvar"),
                    parent=janela,
                )
                return

            modelo_spacy = modelo_selecionado
            pln_spacy = modelo_carregado
            messagebox.showinfo(
                t("dialogo.sucesso.titulo"),
                t("dialogo.modelo.sucesso", model=rotulo_modelo),
                parent=janela,
            )
            janela.destroy()
        except Exception as e:
            messagebox.showerror(
                t("dialogo.erro.titulo"),
                t(
                    "dialogo.modelo.erro_carregar",
                    model=rotulo_modelo,
                    error=str(e),
                ),
                parent=janela,
            )

    btn_selecionar = tk2.Button(
        janela,
        text=t("dialogo.modelo.botao_selecionar"),
        command=selecionar_modelo,
    )
    btn_selecionar.pack(padx=10, pady=10)

    def adicionar_diretorio_modelos():
        global diretorios_modelos_spacy

        selecionado = filedialog.askdirectory(
            parent=janela,
            title=t("dialogo.modelo.escolher_diretorio"),
            mustexist=True,
        )
        if not selecionado:
            return

        try:
            caminho = Path(selecionado).expanduser().resolve(strict=True)
        except (OSError, RuntimeError) as erro:
            messagebox.showerror(
                t("dialogo.modelo.diretorio_invalido_titulo"),
                t("dialogo.modelo.erro_acessar_diretorio", error=erro),
                parent=janela,
            )
            return

        if not caminho.is_dir():
            messagebox.showerror(
                t("dialogo.modelo.diretorio_invalido_titulo"),
                t("dialogo.modelo.pasta_invalida"),
                parent=janela,
            )
            return

        caminho_salvo = str(caminho)
        if caminho_salvo in diretorios_modelos_spacy:
            messagebox.showinfo(
                t("dialogo.modelo.diretorio_existente_titulo"),
                t("dialogo.modelo.diretorio_existente_mensagem"),
                parent=janela,
            )
            return

        diretorios_atualizados = [
            *diretorios_modelos_spacy,
            caminho_salvo,
        ]
        if not configuracao.salvar_configuracoes(
            spacy_diretorios_modelos=diretorios_atualizados
        ):
            messagebox.showerror(
                t("dialogo.erro_salvar.titulo"),
                t("dialogo.modelo.erro_salvar_diretorio"),
                parent=janela,
            )
            return

        identificadores_atuais = list(modelos)
        indice_atual = combo_modelos.current()
        modelo_atual = (
            identificadores_atuais[indice_atual]
            if 0 <= indice_atual < len(identificadores_atuais)
            else modelo_salvo
        )
        modelos_anteriores = set(modelos)
        diretorios_modelos_spacy = diretorios_atualizados
        atualizar_modelos(modelo_atual)
        modelos_novos = set(modelos) - modelos_anteriores
        if not modelos_novos:
            messagebox.showinfo(
                t("dialogo.modelo.diretorio_adicionado_titulo"),
                t("dialogo.modelo.nenhum_modelo_novo"),
                parent=janela,
            )

    btn_adicionar = tk2.Button(
        janela,
        text=t("dialogo.modelo.botao_adicionar_diretorio"),
        command=adicionar_diretorio_modelos,
    )
    btn_adicionar.pack(padx=10, pady=10)
    Dica(btn_adicionar, "dica.modelo.adicionar_diretorio")

    def atualizar_modal(_novo_idioma=None):
        janela.title(t("dialogo.modelo.titulo"))
        etq_titulo.configure(text=t("dialogo.modelo.escolha"))
        btn_selecionar.configure(text=t("dialogo.modelo.botao_selecionar"))
        btn_adicionar.configure(
            text=t("dialogo.modelo.botao_adicionar_diretorio")
        )

    janela.atualizar_idioma = atualizar_modal
    atualizar_modelos(modelo_salvo)
    centralizar_modal(janela)
    return janela


def _atualizar_texto_sentimento():
    """Atualiza os rótulos de sentimento respeitando o idioma e o separador decimal."""
    try:
        if ultimo_sentimento is None:
            mc_etq_polaridade.configure(text=t("sentimento.polaridade_vazia"))
            mc_etq_subjetividade.configure(
                text=t("sentimento.subjetividade_vazia")
            )
            return

        polaridade, subjetividade = ultimo_sentimento
        valor_pol = idiomas.formatar_decimal(polaridade, idioma, casas=1)
        valor_sub = idiomas.formatar_decimal(subjetividade, idioma, casas=1)

        if polaridade > 0.1:
            chave_pol = "sentimento.polaridade_positivo"
        elif polaridade < -0.1:
            chave_pol = "sentimento.polaridade_negativo"
        else:
            chave_pol = "sentimento.polaridade_neutro"

        mc_etq_polaridade.configure(text=t(chave_pol, value=valor_pol))
        mc_etq_subjetividade.configure(
            text=t("sentimento.subjetividade", value=valor_sub)
        )
    except NameError:
        pass


def ocultar_etqs_sentimento():
    """Oculta os labels de análise de sentimento."""
    global ultimo_sentimento
    ultimo_sentimento = None
    try:
        _atualizar_texto_sentimento()
        mc_etq_polaridade.pack_forget()
        mc_etq_subjetividade.pack_forget()
    except NameError:
        pass


def resetar_estado_texto(aba="entrada"):
    """Reseta as transformações para uma aba específica ou para todas."""
    alvos = ("entrada", "resumo", "conteudo") if aba == "todas" else (aba,)
    for alvo in alvos:
        if alvo in estado_transformacoes_texto:
            estado_transformacoes_texto[alvo].clear()

    try:
        for alvo in alvos:
            if alvo in {"entrada", "resumo", "conteudo"}:
                _atualizar_botoes_transformacao(alvo)
    except NameError:
        pass

    atualizar_estado_rd_frases()


def atualizar_estado_rd_frases(event=None):
    """Atualiza o estado do radiobutton 'Tokenizar em frases' baseado na aba/sub-aba ativa."""
    try:
        aba_atual = texto_notebook.select()
        if aba_atual == str(tab_entrada):
            if texto_foi_limpo_entrada:
                mc_rd_frases.configure(state="disabled")
                if tipo_tokenizacao.get() == 2:
                    tipo_tokenizacao.set(1)
                    atualizar_estado_checkbuttons()
            else:
                mc_rd_frases.configure(state="normal")
        else:
            sub_aba = wiki_sub_notebook.select()
            if sub_aba == str(tab_resumo):
                if texto_foi_limpo_resumo:
                    mc_rd_frases.configure(state="disabled")
                    if tipo_tokenizacao.get() == 2:
                        tipo_tokenizacao.set(1)
                        atualizar_estado_checkbuttons()
                else:
                    mc_rd_frases.configure(state="normal")
            else:
                if texto_foi_limpo_conteudo:
                    mc_rd_frases.configure(state="disabled")
                    if tipo_tokenizacao.get() == 2:
                        tipo_tokenizacao.set(1)
                        atualizar_estado_checkbuttons()
                else:
                    mc_rd_frases.configure(state="normal")
    except NameError:
        pass


def _atualizar_texto_contador_entrada():
    conteudo = frame_texto.get("1.0", tk.END)
    total_chars = max(len(conteudo) - 1, 0)
    texto_etq_contador.configure(
        text=t("contador.caracteres", count=total_chars)
    )
    if total_chars > 0:
        if texto_etq_contador.winfo_manager() != "pack":
            texto_etq_contador.pack(
                side=tk.BOTTOM,
                padx=5,
                pady=2,
                before=frame_texto,
            )
    else:
        texto_etq_contador.pack_forget()


def atualizar_contador_texto(event=None):
    """Atualiza o contador de caracteres da aba Entrada."""
    ocultar_etqs_sentimento()
    _atualizar_texto_contador_entrada()

    if event and event.type.name == "KeyRelease":
        resetar_estado_texto("entrada")


def _widget_para_alvo_texto(alvo):
    if alvo == "entrada":
        return frame_texto
    if alvo == "resumo":
        return wk_text_resumo
    return wk_text_conteudo


def _alvo_texto_ativo():
    if texto_notebook.select() == str(tab_entrada):
        return "entrada", frame_texto
    if wiki_sub_notebook.select() == str(tab_resumo):
        return "resumo", wk_text_resumo
    return "conteudo", wk_text_conteudo


def _ler_texto_widget(widget):
    return widget.get("1.0", "end-1c")


def _avisar_limite_spacy(texto):
    if len(texto) <= LIMITE_CARACTERES_SPACY:
        return False

    limite_formatado = idiomas.formatar_inteiro(
        LIMITE_CARACTERES_SPACY,
        idioma,
    )
    total_caracteres = idiomas.formatar_inteiro(len(texto), idioma)
    messagebox.showwarning(
        t("processamento.limite_spacy.titulo"),
        t(
            "processamento.limite_spacy.mensagem",
            limit=limite_formatado,
            count=total_caracteres,
        ),
        parent=janela_principal,
    )
    return True


def _escrever_texto_widget(widget, conteudo):
    estava_desabilitado = widget.cget("state") == "disabled"
    if estava_desabilitado:
        widget.configure(state="normal")
    widget.delete("1.0", tk.END)
    widget.insert("1.0", conteudo)
    if estava_desabilitado:
        widget.configure(state="disabled")


def _atualizar_botoes_transformacao(alvo):
    operacoes = [tipo for tipo, _ in estado_transformacoes_texto[alvo]]
    limpeza_ativa = "limpeza" in operacoes
    limite_ativo = "limite" in operacoes
    botoes = {
        "entrada": (texto_btn_limpar, texto_btn_limitar),
        "resumo": (wk_btn_limpar_resumo, wk_btn_limitar_resumo),
        "conteudo": (wk_btn_limpar_conteudo, wk_btn_limitar_conteudo),
    }
    botao_limpeza, botao_limite = botoes[alvo]
    botao_limpeza.configure(
        text=(
            t("botao.remover_limpeza")
            if limpeza_ativa
            else t("botao.limpar_texto")
        ),
        command=(
            (lambda alvo=alvo: restaurar_texto(alvo))
            if limpeza_ativa
            else limpar_texto
        ),
    )
    botao_limite.configure(
        text=(
            t("botao.texto_original")
            if limite_ativo
            else t("botao.limitar_caracteres")
        ),
        command=(
            (lambda alvo=alvo: resetar_limites(alvo))
            if limite_ativo
            else definir_limites_caracteres
        ),
    )

    global texto_foi_limpo_entrada, texto_foi_limpo_resumo, texto_foi_limpo_conteudo
    if alvo == "entrada":
        texto_foi_limpo_entrada = limpeza_ativa
    elif alvo == "resumo":
        texto_foi_limpo_resumo = limpeza_ativa
    else:
        texto_foi_limpo_conteudo = limpeza_ativa


def _restaurar_transformacao(alvo, tipo):
    operacoes = estado_transformacoes_texto[alvo]
    indice = next(
        (
            i
            for i in range(len(operacoes) - 1, -1, -1)
            if operacoes[i][0] == tipo
        ),
        None,
    )
    if indice is None:
        return

    conteudo_anterior = operacoes[indice][1]
    del operacoes[indice:]
    _escrever_texto_widget(_widget_para_alvo_texto(alvo), conteudo_anterior)
    _atualizar_botoes_transformacao(alvo)
    if alvo == "entrada":
        atualizar_contador_texto()
    else:
        atualizar_contador_wk()
    atualizar_estado_rd_frases()


def definir_limites_caracteres():
    """Abre um modal para selecionar o intervalo de caracteres do texto."""
    alvo, widget = _alvo_texto_ativo()
    conteudo = _ler_texto_widget(widget)
    if not conteudo:
        messagebox.showwarning(
            t("dialogo.texto_vazio.titulo"),
            t("dialogo.limites.texto_vazio"),
            parent=janela_principal,
        )
        return None

    modal = tk.Toplevel(janela_principal)
    modal.title(t("dialogo.limites.titulo"))
    modal.transient(janela_principal)
    modal.grab_set()
    modal.lift()
    modal.focus_set()

    total_caracteres = len(conteudo)
    etq_inicio = tk2.Label(
        modal,
        text=t("dialogo.limites.caractere_inicial", max=total_caracteres),
    )
    etq_inicio.pack(anchor="w", padx=12, pady=(12, 4))
    entrada_inicio = tk2.Entry(modal)
    entrada_inicio.pack(fill="x", padx=12)

    etq_fim = tk2.Label(
        modal,
        text=t("dialogo.limites.caractere_final", max=total_caracteres),
    )
    etq_fim.pack(anchor="w", padx=12, pady=(10, 4))
    entrada_fim = tk2.Entry(modal)
    entrada_fim.pack(fill="x", padx=12)

    botoes = tk2.Frame(modal)
    botoes.pack(padx=12, pady=12)

    def aplicar_limites():
        inicio_informado = entrada_inicio.get().strip()
        fim_informado = entrada_fim.get().strip()
        try:
            inicio_valor = 1 if not inicio_informado else int(inicio_informado)
            inicio = inicio_valor - 1
            fim = total_caracteres if not fim_informado else int(fim_informado)
        except ValueError:
            messagebox.showerror(
                t("dialogo.limites.valor_invalido_titulo"),
                t("dialogo.limites.valor_invalido_mensagem"),
                parent=modal,
            )
            return

        if (
            inicio_valor < 1
            or inicio_valor > total_caracteres
            or inicio >= total_caracteres
            or fim < 1
            or fim > total_caracteres
            or inicio >= fim
        ):
            messagebox.showerror(
                t("dialogo.limites.intervalo_invalido_titulo"),
                t(
                    "dialogo.limites.intervalo_invalido_mensagem",
                    max=total_caracteres,
                ),
                parent=modal,
            )
            return

        estado_transformacoes_texto[alvo].append(("limite", conteudo))
        _escrever_texto_widget(widget, conteudo[inicio:fim])
        _atualizar_botoes_transformacao(alvo)
        if alvo == "entrada":
            atualizar_contador_texto()
        else:
            atualizar_contador_wk()
        modal.destroy()

    btn_aplicar = tk2.Button(
        botoes,
        text=t("botao.aplicar"),
        command=aplicar_limites,
    )
    btn_aplicar.pack(side="left", padx=(0, 6))
    btn_cancelar = tk2.Button(
        botoes,
        text=t("botao.cancelar"),
        command=modal.destroy,
    )
    btn_cancelar.pack(side="left")

    def atualizar_modal(_novo_idioma=None):
        modal.title(t("dialogo.limites.titulo"))
        etq_inicio.configure(
            text=t("dialogo.limites.caractere_inicial", max=total_caracteres)
        )
        etq_fim.configure(
            text=t("dialogo.limites.caractere_final", max=total_caracteres)
        )
        btn_aplicar.configure(text=t("botao.aplicar"))
        btn_cancelar.configure(text=t("botao.cancelar"))

    modal.atualizar_idioma = atualizar_modal
    centralizar_modal(modal)
    return modal


def resetar_limites(alvo=None):
    """Restaura o conteúdo anterior à limitação de caracteres."""
    if alvo is None:
        alvo, _ = _alvo_texto_ativo()
    _restaurar_transformacao(alvo, "limite")


def _atualizar_texto_contador_wk():
    sub_aba = wiki_sub_notebook.select()
    if sub_aba == str(tab_resumo):
        conteudo = wk_text_resumo.get("1.0", "end-1c")
    elif sub_aba == str(tab_conteudo):
        conteudo = wk_text_conteudo.get("1.0", "end-1c")
    else:
        wk_etq_contador.pack_forget()
        return

    total_chars = len(conteudo)
    wk_etq_contador.configure(
        text=t("contador.caracteres", count=total_chars)
    )
    if total_chars > 0:
        if wk_etq_contador.winfo_manager() != "pack":
            wk_etq_contador.pack(padx=5, pady=2)
    else:
        wk_etq_contador.pack_forget()


def atualizar_contador_wk(event=None):
    """Atualiza o contador de caracteres da sub-aba ativa da Wikipedia."""
    ocultar_etqs_sentimento()
    _atualizar_texto_contador_wk()


def abrir_arquivo():
    """Abre arquivo de texto e carrega na aba Entrada."""
    caminho = filedialog.askopenfilename(
        title=t("arquivo.abrir.titulo"),
        filetypes=[(t("arquivo.filtro.txt"), "*.txt")],
        parent=janela_principal,
    )
    if not caminho:
        return
    try:
        with open(caminho, "r", encoding="utf-8") as f:
            conteudo = f.read()
    except UnicodeDecodeError:
        with open(caminho, "r", encoding="latin-1") as f:
            conteudo = f.read()
    except Exception as e:
        messagebox.showerror(
            t("arquivo.abrir.erro_titulo"),
            t("arquivo.abrir.erro_mensagem", error=e),
            parent=janela_principal,
        )
        return

    texto_notebook.select(tab_entrada)
    resetar_estado_texto("entrada")
    frame_texto.delete("1.0", tk.END)
    frame_texto.insert(tk.END, conteudo)
    atualizar_contador_texto()


def configurar_tabs_spacy(conteudo, tem_coluna_ner=False):
    """Alinha colunas do Text spaCy à maior célula, com 90p entre colunas."""
    linhas = [linha.split("\t") for linha in conteudo.splitlines()]
    quantidade_colunas = max((len(linha) for linha in linhas), default=0)
    fonte = tkfont.Font(font=spacy_text.cget("font"))

    if quantidade_colunas < 2:
        spacy_text.configure(tabs="90p")
        largura = max((fonte.measure(linha[0]) for linha in linhas), default=0)
        return conteudo, largura

    larguras_colunas = []
    for indice in range(quantidade_colunas):
        largura = max(
            (
                fonte.measure(linha[indice])
                for linha in linhas
                if len(linha) > indice
            ),
            default=0,
        )
        larguras_colunas.append(largura)

    intervalo = spacy_text.winfo_fpixels("90p")
    posicao = 0
    tabs = []
    for largura in larguras_colunas[:-1]:
        posicao += largura + intervalo
        tabs.append(round(posicao))

    if tem_coluna_ner:
        posicao_final = round(posicao + larguras_colunas[-1] + 1)
        tabs.append(posicao_final)
        conteudo = "\n".join("\t".join(linha) + "\t" for linha in linhas)

    spacy_text.configure(tabs=tuple(tabs))
    largura_conteudo = (
        posicao_final if tem_coluna_ner else posicao + larguras_colunas[-1]
    )
    return conteudo, largura_conteudo


def atualizar_scrollbar_y_spacy(first, last):
    if spacy_scrollbar_y is None:
        return

    spacy_scrollbar_y.set(first, last)
    if float(first) == 0.0 and float(last) == 1.0:
        if spacy_scrollbar_y.winfo_manager() == "pack":
            spacy_scrollbar_y.pack_forget()
    elif spacy_scrollbar_y.winfo_manager() != "pack":
        spacy_scrollbar_y.pack(
            side=tk.RIGHT,
            fill=tk.Y,
            before=spacy_text,
        )


def atualizar_scrollbar_x_spacy(first, last):
    if spacy_scrollbar_x is None:
        return

    if not spacy_scrollbar_x_overflow:
        spacy_scrollbar_x.set(0, 1)
        return

    spacy_scrollbar_x.set(first, last)


def configurar_scrollbars_spacy(ativa, largura_conteudo):
    global spacy_scrollbar_x, spacy_scrollbar_y
    global spacy_scrollbar_x_overflow

    if spacy_scrollbar_y is None:
        spacy_scrollbar_y = tk2.Scrollbar(
            spacy_resultado_frame,
            orient=tk.VERTICAL,
            command=spacy_text.yview,
        )
    if ativa and spacy_scrollbar_x is None:
        spacy_scrollbar_x = tk2.Scrollbar(
            spacy_resultado_frame,
            orient=tk.HORIZONTAL,
            command=spacy_text.xview,
        )

    spacy_text.configure(
        yscrollcommand=atualizar_scrollbar_y_spacy,
        xscrollcommand=atualizar_scrollbar_x_spacy if ativa else "",
    )
    atualizar_scrollbar_y_spacy(*spacy_text.yview())

    if not ativa:
        spacy_scrollbar_x_overflow = False
        if (
            spacy_scrollbar_x is not None
            and spacy_scrollbar_x.winfo_manager() == "pack"
        ):
            spacy_scrollbar_x.pack_forget()
        return

    def mostrar_scrollbar_horizontal():
        global spacy_scrollbar_x_overflow

        largura_visivel = max(spacy_text.winfo_width(), 1)
        spacy_scrollbar_x_overflow = largura_conteudo > largura_visivel
        if spacy_scrollbar_x_overflow:
            if spacy_scrollbar_x.winfo_manager() != "pack":
                spacy_scrollbar_x.pack(
                    side=tk.BOTTOM,
                    fill=tk.X,
                    before=spacy_text,
                )
            atualizar_scrollbar_x_spacy(*spacy_text.xview())
        elif spacy_scrollbar_x.winfo_manager() == "pack":
            spacy_scrollbar_x.pack_forget()

    spacy_text.after_idle(mostrar_scrollbar_horizontal)


def _atualizar_contadores_resultados():
    if ultimo_total_nltk is not None:
        modo_frases_nltk, total_nltk = ultimo_total_nltk
        chave_nltk = (
            "resultado.total_frases"
            if modo_frases_nltk
            else "resultado.total_tokens"
        )
        nltk_etq_total.configure(text=t(chave_nltk, count=total_nltk))

    if ultimo_total_spacy is not None:
        modo_frases_spacy, total_spacy = ultimo_total_spacy
        chave_spacy = (
            "resultado.total_frases"
            if modo_frases_spacy
            else "resultado.total_tokens"
        )
        spacy_etq_total.configure(text=t(chave_spacy, count=total_spacy))


def _renderizar_resultado_estruturado_spacy():
    """Renderiza ou atualiza cabeçalhos e rótulos estruturados do resultado spaCy no idioma ativo."""
    global spacy_dados_processados

    if ultimo_resultado_spacy is None:
        return

    modo = ultimo_resultado_spacy["modo"]
    if modo == "frases_entidades":
        dados_sentencas = ultimo_resultado_spacy["dados"]
        rotulo_frase = t("resultado.rotulo.frase")
        rotulo_entidades = t("resultado.rotulo.entidades_nomeadas")
        nenhuma_entidade = t("resultado.entidades_nenhuma")
        cabecalho_frase = t("resultado.cabecalho.frase")
        cabecalho_entidades = t("resultado.cabecalho.entidades_nomeadas")

        spacy_dados_processados = [
            {
                cabecalho_frase: dado["sentenca"],
                cabecalho_entidades: dado["entidades_nomeadas"],
            }
            for dado in dados_sentencas
        ]

        linhas = []
        for dado in dados_sentencas:
            entidades = dado["entidades_nomeadas"] or nenhuma_entidade
            linhas.extend(
                (
                    f"{rotulo_frase} {dado['sentenca']}",
                    f"{rotulo_entidades} {entidades}",
                    "",
                )
            )
        resultado_spacy = "\n".join(linhas).rstrip()
        permitir_expansao_horizontal = False
        tem_coluna_ner = False
    elif modo == "tabela":
        assert ferramentas_spacy is not None
        dados = ultimo_resultado_spacy["dados"]
        (
            usar_lematizacao,
            usar_etiquetagem,
            usar_morfologia,
            usar_entidades_nomeadas,
        ) = ultimo_resultado_spacy["opcoes"]

        cabecalhos = ferramentas_spacy.obter_cabecalhos_processamento(
            lematizar=usar_lematizacao,
            etiquetar=usar_etiquetagem,
            morfologia=usar_morfologia,
            entidades_nomeadas=usar_entidades_nomeadas,
            idioma_interface=idioma,
        )
        spacy_dados_processados = [
            dict(zip(cabecalhos, item))
            for item in dados
        ]
        resultado_spacy = ferramentas_spacy.formatar_processamento_completo(
            dados,
            lematizar=usar_lematizacao,
            etiquetar=usar_etiquetagem,
            morfologia=usar_morfologia,
            entidades_nomeadas=usar_entidades_nomeadas,
            idioma_interface=idioma,
        )
        permitir_expansao_horizontal = True
        tem_coluna_ner = usar_entidades_nomeadas
    else:
        return

    spacy_text.configure(
        wrap=tk.NONE if permitir_expansao_horizontal else tk.WORD
    )
    resultado_spacy, largura_conteudo = configurar_tabs_spacy(
        resultado_spacy,
        tem_coluna_ner=tem_coluna_ner,
    )
    spacy_text.configure(state="normal")
    spacy_text.delete("1.0", tk.END)
    spacy_text.insert(tk.END, resultado_spacy)

    if modo == "tabela" and resultado_spacy:
        spacy_text.tag_add("spacy_header", "1.0", "1.end")
    elif modo == "frases_entidades":
        rotulos_negrito = (
            t("resultado.rotulo.frase"),
            t("resultado.rotulo.entidades_nomeadas"),
        )
        for numero_linha, linha in enumerate(
            resultado_spacy.splitlines(),
            start=1,
        ):
            for rotulo in rotulos_negrito:
                if linha.startswith(rotulo):
                    spacy_text.tag_add(
                        "spacy_header",
                        f"{numero_linha}.0",
                        f"{numero_linha}.{len(rotulo)}",
                    )
                    break

    spacy_text.configure(state="disabled")
    configurar_scrollbars_spacy(permitir_expansao_horizontal, largura_conteudo)
    spacy_text.xview_moveto(0)


def processar_tokenizacao(forcar_tokenizacao_simples=False):
    """Tokeniza o texto com NLTK e spaCy, exibindo os resultados."""
    global spacy_processado_completo, spacy_dados_processados
    global ultimo_resultado_spacy, ultimo_total_nltk, ultimo_total_spacy

    if not _modulos_nlp_prontos:
        executar_apos_carregamento_nlp(
            lambda: processar_tokenizacao(forcar_tokenizacao_simples)
        )
        return

    assert ferramentas_nltk is not None
    assert ferramentas_spacy is not None
    if forcar_tokenizacao_simples and (
        spacy_text.cget("wrap") == tk.NONE or spacy_scrollbar_x_overflow
    ):
        spacy_text.configure(wrap=tk.WORD)
        spacy_text.xview_moveto(0)

    if pln_spacy is None:
        messagebox.showwarning(
            t("processamento.sem_modelo.titulo"),
            t("processamento.sem_modelo.tokenizar"),
            parent=janela_principal,
        )
        return

    _, widget_texto = _alvo_texto_ativo()
    texto = widget_texto.get("1.0", tk.END).strip()

    if not texto:
        messagebox.showwarning(
            t("dialogo.texto_vazio.titulo"),
            t("processamento.texto_vazio.processar"),
            parent=janela_principal,
        )
        return

    if _avisar_limite_spacy(texto):
        return

    erros = []
    pln = pln_spacy
    modo_frases = tipo_tokenizacao.get() == 2
    usar_lematizacao = (
        lematizar_spacy.get()
        and not forcar_tokenizacao_simples
        and not modo_frases
    )
    usar_etiquetagem = (
        etiquetar_spacy.get()
        and not forcar_tokenizacao_simples
        and not modo_frases
    )
    usar_morfologia = (
        morfologia_spacy.get()
        and not forcar_tokenizacao_simples
        and not modo_frases
    )
    usar_entidades_nomeadas = (
        entidades_nomeadas_spacy.get() and not forcar_tokenizacao_simples
    )

    # Processamento com NLTK
    try:
        if modo_frases:
            idioma_nltk = idioma_stopwords.get()
            if idioma_nltk not in {
                "english",
                "portuguese",
                "french",
                "spanish",
            }:
                idioma_nltk = "portuguese"
            tokens_nltk = ferramentas_nltk.tokenizar_sentencas(
                texto,
                idioma_nltk,
            )
        else:
            tokens_nltk = ferramentas_nltk.tokenizar_texto(
                texto,
                idioma_interface=idioma,
            )

            if incluir_stopwords.get():
                tokens_nltk = ferramentas_spacy.remover_stopwords(
                    tokens_nltk,
                    idioma_stopwords.get(),
                    pln,
                    stopwords_personalizadas,
                    idioma_interface=idioma,
                )

            if tokenizar_types.get():
                tokens_nltk = ferramentas_nltk.obter_types(
                    tokens_nltk,
                    case_sensitive=types_case_sensitive.get(),
                )

        if tokenizar_linhas.get():
            resultado_nltk = "\n".join(tokens_nltk)
        else:
            resultado_nltk = ferramentas_nltk.formatar_tokens_para_exibicao(
                tokens_nltk
            )
        total_nltk = len(tokens_nltk)
        ultimo_total_nltk = (modo_frases, total_nltk)

        nltk_text.configure(state="normal")
        nltk_text.delete("1.0", tk.END)
        nltk_text.insert(tk.END, resultado_nltk)
        nltk_text.configure(state="disabled")

        _atualizar_contadores_resultados()
        if nltk_etq_total.winfo_manager() != "pack":
            nltk_etq_total.pack(
                side=tk.BOTTOM,
                padx=5,
                pady=5,
                before=nltk_text,
            )

    except Exception as e:
        erros.append(f"NLTK: {str(e)}")

    spacy_processado_completo = False
    spacy_dados_processados = []
    ultimo_resultado_spacy = None

    # Processamento com spaCy
    try:
        if modo_frases and usar_entidades_nomeadas:
            dados_sentencas = (
                ferramentas_spacy.processar_sentencas_com_entidades(
                    texto,
                    pln,
                    idioma_interface=idioma,
                )
            )
            spacy_processado_completo = True
            ultimo_resultado_spacy = {
                "modo": "frases_entidades",
                "dados": dados_sentencas,
            }
            _renderizar_resultado_estruturado_spacy()
            total_spacy = len(dados_sentencas)
        elif any(
            (
                usar_lematizacao,
                usar_etiquetagem,
                usar_morfologia,
                usar_entidades_nomeadas,
            )
        ):
            spacy_processado_completo = True
            dados = ferramentas_spacy.processar_completo(
                texto,
                pln,
                lematizar=usar_lematizacao,
                etiquetar=usar_etiquetagem,
                morfologia=usar_morfologia,
                entidades_nomeadas=usar_entidades_nomeadas,
                idioma_interface=idioma,
            )
            if incluir_stopwords.get():
                palavras_vazias = ferramentas_spacy.obter_stopwords(
                    idioma_stopwords.get(),
                    pln,
                    stopwords_personalizadas,
                    idioma_interface=idioma,
                )
                dados = [
                    item
                    for item in dados
                    if item[0].casefold() not in palavras_vazias
                ]
            if tokenizar_types.get():
                dados = ferramentas_spacy.obter_types_processados(
                    dados,
                    case_sensitive=types_case_sensitive.get(),
                )

            ultimo_resultado_spacy = {
                "modo": "tabela",
                "dados": dados,
                "opcoes": (
                    usar_lematizacao,
                    usar_etiquetagem,
                    usar_morfologia,
                    usar_entidades_nomeadas,
                ),
            }
            _renderizar_resultado_estruturado_spacy()
            total_spacy = len(dados)
        else:
            spacy_processado_completo = False
            spacy_dados_processados = []
            ultimo_resultado_spacy = {"modo": "simples"}
            if modo_frases:
                tokens_spacy = ferramentas_spacy.tokenizar_sentencas(
                    texto,
                    pln,
                    idioma_interface=idioma,
                )
            else:
                tokens_spacy = ferramentas_spacy.tokenizar_texto(
                    texto,
                    pln,
                    idioma_interface=idioma,
                )

                if incluir_stopwords.get():
                    tokens_spacy = ferramentas_spacy.remover_stopwords(
                        tokens_spacy,
                        idioma_stopwords.get(),
                        pln,
                        stopwords_personalizadas,
                        idioma_interface=idioma,
                    )

                if tokenizar_types.get():
                    tokens_spacy = ferramentas_spacy.obter_types(
                        tokens_spacy,
                        case_sensitive=types_case_sensitive.get(),
                    )

            if tokenizar_linhas.get():
                resultado_spacy = "\n".join(tokens_spacy)
            else:
                resultado_spacy = (
                    ferramentas_spacy.formatar_tokens_para_exibicao(
                        tokens_spacy
                    )
                )
            total_spacy = len(tokens_spacy)

            spacy_text.configure(wrap=tk.WORD)
            resultado_spacy, largura_conteudo = configurar_tabs_spacy(
                resultado_spacy,
                tem_coluna_ner=False,
            )
            spacy_text.configure(state="normal")
            spacy_text.delete("1.0", tk.END)
            spacy_text.insert(tk.END, resultado_spacy)
            spacy_text.configure(state="disabled")
            configurar_scrollbars_spacy(False, largura_conteudo)
            spacy_text.xview_moveto(0)

        ultimo_total_spacy = (modo_frases, total_spacy)
        _atualizar_contadores_resultados()
        if spacy_etq_total.winfo_manager() != "pack":
            spacy_etq_total.pack(
                side=tk.BOTTOM,
                padx=5,
                pady=5,
                before=spacy_resultado_frame,
            )

    except Exception as e:
        erros.append(f"spaCy: {str(e)}")

    if erros:
        messagebox.showwarning(
            t("dialogo.aviso.titulo"),
            t("processamento.erros", errors="\n".join(erros)),
            parent=janela_principal,
        )
    else:
        if forcar_tokenizacao_simples:
            msg = t("processamento.sucesso.tokenizacao")
        else:
            operacoes = []
            if usar_lematizacao:
                operacoes.append(t("processamento.operacao.lematizacao"))
            if usar_etiquetagem:
                operacoes.append(
                    t("processamento.operacao.pos_frases")
                    if modo_frases
                    else t("processamento.operacao.pos")
                )
            if usar_morfologia:
                operacoes.append(t("processamento.operacao.morfologia"))
            if usar_entidades_nomeadas:
                operacoes.append(
                    t("processamento.operacao.entidades_frases")
                    if modo_frases
                    else t("processamento.operacao.entidades")
                )
            if operacoes:
                msg = t(
                    "processamento.sucesso.completo",
                    operations=", ".join(operacoes),
                )
            else:
                msg = t("processamento.sucesso.tokenizacao")
        messagebox.showinfo(
            t("dialogo.sucesso.titulo"),
            msg,
            parent=janela_principal,
        )


def analisar_sentimento():
    """Analisa o sentimento do texto usando spacytextblob."""
    global ultimo_sentimento

    if not _modulos_nlp_prontos:
        executar_apos_carregamento_nlp(analisar_sentimento)
        return

    assert ferramentas_spacy is not None

    if pln_spacy is None:
        messagebox.showwarning(
            t("processamento.sem_modelo.titulo"),
            t("processamento.sem_modelo.sentimento"),
            parent=janela_principal,
        )
        return

    _, widget_texto = _alvo_texto_ativo()
    texto = widget_texto.get("1.0", tk.END).strip()

    if not texto:
        messagebox.showwarning(
            t("dialogo.texto_vazio.titulo"),
            t("processamento.texto_vazio.analisar"),
            parent=janela_principal,
        )
        return

    if _avisar_limite_spacy(texto):
        return

    try:
        resultado = ferramentas_spacy.analisar_sentimento(
            texto,
            pln_spacy,
            idioma_interface=idioma,
        )
        ultimo_sentimento = (
            resultado["polaridade"],
            resultado["subjetividade"],
        )
        _atualizar_texto_sentimento()

        mc_frame_tokenizacao.pack_forget()
        mc_btn_tokenizar.pack_forget()
        mc_etq_polaridade.pack(padx=5, pady=5)
        mc_etq_subjetividade.pack(padx=5, pady=5)
        mc_frame_tokenizacao.pack(pady=10)
        mc_btn_tokenizar.pack(pady=10)

    except Exception as e:
        messagebox.showerror(
            t("dialogo.erro.titulo"),
            str(e),
            parent=janela_principal,
        )


def carregar_texto_corpus(texto, corpus_nome, arquivo):
    """Callback para carregar texto de corpus no widget Text."""
    texto_notebook.select(tab_entrada)
    resetar_estado_texto("entrada")
    frame_texto.delete("1.0", tk.END)
    frame_texto.insert(tk.END, texto)
    atualizar_contador_texto()

    messagebox.showinfo(
        t("corpus.sucesso.titulo"),
        t("corpus.sucesso.mensagem", corpus=corpus_nome, file=arquivo),
        parent=janela_principal,
    )


def abrir_seletor_corpora(event=None):
    if not _modulos_nlp_prontos:
        executar_apos_carregamento_nlp(abrir_seletor_corpora)
        return None

    assert ferramentas_nltk is not None
    return ferramentas_nltk.janela_selecionar_corpora(
        janela_principal,
        carregar_texto_corpus,
        idiomas.TAMANHOS_FONTE[tamanho_widgets_salvo],
        idiomas.TAMANHOS_FONTE[tamanho_texto_salvo],
        idioma_interface=idioma,
    )


def exibir_pos_tags():
    """Exibe abas explicativas dos campos produzidos pelo spaCy no idioma vigente."""
    pln = pln_spacy
    nome_modelo = modelo_spacy
    if pln is not None and not nome_modelo:
        nome_modelo = pln.meta.get("name", pln.lang)

    amostras_modelo = {
        "pt": "Maria Silva trabalha na Universidade de Brasília.",
        "en": "Barack Obama works at Microsoft in New York.",
        "fr": "Marie Curie travaille à Paris pour Google.",
        "es": "María García trabaja en Madrid para Google.",
    }
    texto_amostra = amostras_modelo.get(
        getattr(pln, "lang", "pt"),
        "Alice visited Paris.",
    )

    valores_morfologia = {}
    rotulos_entidades = set()
    if pln is not None:
        if pln.has_pipe("morphologizer"):
            rotulos_morfologia = pln.get_pipe("morphologizer").labels
        elif pln.has_pipe("attribute_ruler"):
            rotulos_morfologia = (
                padrao.get("attrs", {}).get("MORPH", "")
                for padrao in pln.get_pipe("attribute_ruler").patterns
            )
        else:
            rotulos_morfologia = ()

        for rotulo in rotulos_morfologia:
            for atributo in str(rotulo).split("|"):
                if "=" not in atributo:
                    continue
                nome, valor = atributo.split("=", 1)
                if nome != "POS":
                    valores_morfologia.setdefault(nome, set()).add(valor)

        for componente in ("ner", "entity_ruler"):
            if pln.has_pipe(componente):
                rotulos_entidades.update(pln.get_pipe(componente).labels)

    janela_tags = tk.Toplevel(janela_principal)
    janela_tags.title(t("glossario.janela.titulo"))

    dimensionar_modal(janela_tags)
    janela_tags.transient(janela_tags.master)
    janela_tags.grab_set()
    janela_tags.lift()
    janela_tags.focus_set()

    frame = tk2.Frame(janela_tags)
    frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    titulo = tk2.Label(
        frame,
        text=t("glossario.titulo_geral"),
        font=(
            "Open Sans",
            idiomas.TAMANHOS_FONTE[tamanho_widgets_salvo],
            "bold",
        ),
    )
    titulo.pack(pady=(0, 10))

    descricao = tk2.Label(
        frame,
        text=t("glossario.descricao_geral"),
        font=("Open Sans", idiomas.TAMANHOS_FONTE[tamanho_widgets_salvo]),
    )
    descricao.pack(pady=(0, 10))

    notebook = tk2.Notebook(frame)
    notebook.pack(fill=tk.BOTH, expand=True)

    def criar_aba_texto(chave_rotulo):
        aba = tk2.Frame(notebook)
        notebook.add(aba, text=t(chave_rotulo))
        frame_scroll = tk2.Frame(aba)
        frame_scroll.pack(fill=tk.BOTH, expand=True)
        scrollbar = tk2.Scrollbar(frame_scroll)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        area_texto = tk.Text(
            frame_scroll,
            wrap=tk.WORD,
            yscrollcommand=scrollbar.set,
            font=("Open Sans", idiomas.TAMANHOS_FONTE[tamanho_texto_salvo]),
        )
        area_texto.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.configure(command=area_texto.yview)
        area_texto.tag_configure(
            "bold",
            font=(
                "Open Sans",
                idiomas.TAMANHOS_FONTE[tamanho_texto_salvo],
                "bold",
            ),
        )
        return aba, area_texto

    aba_token_lema, texto_token_lema = criar_aba_texto(
        "glossario.aba.token_lema"
    )
    aba_pos, texto_pos = criar_aba_texto("glossario.aba.pos")
    aba_morfologia, texto_morfologia = criar_aba_texto(
        "glossario.aba.morfologia"
    )
    aba_entidades, texto_entidades = criar_aba_texto("glossario.aba.entidades")

    btn_fechar = tk2.Button(
        frame,
        text=t("botao.fechar"),
        command=janela_tags.destroy,
    )
    btn_fechar.pack(pady=10)

    def preencher_conteudo_glossario():
        idioma_pos = idiomas.normalizar_idioma(idioma)
        tags_pos = idiomas.GLOSSARIO_TAGS_POS[idioma_pos]
        exemplos = idiomas.EXEMPLOS_POS[idioma_pos]
        descricoes_morf = idiomas.DESCRICOES_MORFOLOGIA[idioma_pos]
        descricoes_ent = idiomas.DESCRICOES_ENTIDADES[idioma_pos]
        valor_vazio = t("glossario.valor_vazio")

        for area in (
            texto_token_lema,
            texto_pos,
            texto_morfologia,
            texto_entidades,
        ):
            area.configure(state="normal")
            area.delete("1.0", tk.END)

        texto_token_lema.insert(tk.END, t("glossario.token_lema.explicacao"))
        texto_token_lema.insert(
            tk.END,
            t("glossario.token_lema.titulo_exemplo"),
            "bold",
        )
        if pln is None:
            texto_token_lema.insert(
                tk.END,
                t("glossario.token_lema.sem_modelo"),
            )
        else:
            texto_token_lema.insert(
                tk.END,
                t("glossario.token_lema.modelo_ativo", model=nome_modelo),
            )
            texto_token_lema.insert(
                tk.END,
                t("glossario.token_lema.cabecalho_exemplo"),
                "bold",
            )
            for token in pln(texto_amostra):
                if token.is_space:
                    continue
                entidade = (
                    f"{token.ent_iob_}-{token.ent_type_}"
                    if token.ent_type_
                    else token.ent_iob_
                )
                linha = (
                    f"{token.text!r} | {token.lemma_!r} | "
                    f"{token.pos_ or valor_vazio} | "
                    f"{str(token.morph) or valor_vazio} | {entidade}\n"
                )
                texto_token_lema.insert(tk.END, linha)

        texto_pos.insert(tk.END, t("glossario.pos.titulo") + "\n", "bold")
        texto_pos.insert(tk.END, t("glossario.pos.descricao") + "\n\n")
        texto_pos.insert(tk.END, t("glossario.pos.observacao"))
        for tag, nome_en in idiomas.POS_TAGS:
            nome_tag, descricao_tag = tags_pos[tag]
            texto_pos.insert(tk.END, f"{tag}: ", "bold")
            nome_exibido = (
                nome_tag if idioma_pos == "en" else f"{nome_tag} ({nome_en})"
            )
            texto_pos.insert(tk.END, f"{nome_exibido}\n")
            texto_pos.insert(tk.END, f"    {descricao_tag}\n")
            if tag in exemplos:
                texto_pos.insert(
                    tk.END,
                    f"    {t('glossario.pos.exemplo_rotulo')} {exemplos[tag]}\n",
                )
            texto_pos.insert(tk.END, "\n")

        texto_morfologia.insert(tk.END, t("glossario.morfologia.introducao"))
        if nome_modelo:
            texto_morfologia.insert(
                tk.END,
                t("glossario.morfologia.valores_modelo", model=nome_modelo),
                "bold",
            )
        if valores_morfologia:
            for nome, valores in sorted(valores_morfologia.items()):
                descricao_atributo = descricoes_morf.get(
                    nome,
                    t("glossario.morfologia.atributo_padrao"),
                )
                texto_morfologia.insert(tk.END, f"{nome}: ", "bold")
                texto_morfologia.insert(
                    tk.END,
                    t(
                        "glossario.morfologia.linha_atributo",
                        description=descricao_atributo,
                        values=", ".join(sorted(valores)),
                    ),
                )
        elif pln is None:
            texto_morfologia.insert(
                tk.END,
                t("glossario.morfologia.sem_modelo"),
            )
        else:
            texto_morfologia.insert(
                tk.END,
                t("glossario.morfologia.sem_inventario"),
            )

        texto_entidades.insert(tk.END, t("glossario.entidades.introducao"))
        if rotulos_entidades:
            for rotulo in sorted(rotulos_entidades):
                descricao_rotulo, exemplo_rotulo = descricoes_ent.get(
                    rotulo,
                    (
                        t("glossario.entidades.categoria_padrao"),
                        t("glossario.entidades.exemplo_padrao"),
                    ),
                )
                texto_entidades.insert(tk.END, f"{rotulo}: ", "bold")
                texto_entidades.insert(
                    tk.END,
                    t(
                        "glossario.entidades.linha_rotulo",
                        description=descricao_rotulo,
                        example=exemplo_rotulo,
                    ),
                )
        elif pln is None:
            texto_entidades.insert(
                tk.END,
                t("glossario.entidades.sem_modelo"),
            )
        else:
            texto_entidades.insert(
                tk.END,
                t("glossario.entidades.sem_rotulos"),
            )
        texto_entidades.insert(tk.END, t("glossario.entidades.explicacao_iob"))

        for area in (
            texto_token_lema,
            texto_pos,
            texto_morfologia,
            texto_entidades,
        ):
            area.configure(state="disabled")

    def atualizar_modal(_novo_idioma=None):
        janela_tags.title(t("glossario.janela.titulo"))
        titulo.configure(text=t("glossario.titulo_geral"))
        descricao.configure(text=t("glossario.descricao_geral"))
        notebook.tab(aba_token_lema, text=t("glossario.aba.token_lema"))
        notebook.tab(aba_pos, text=t("glossario.aba.pos"))
        notebook.tab(aba_morfologia, text=t("glossario.aba.morfologia"))
        notebook.tab(aba_entidades, text=t("glossario.aba.entidades"))
        btn_fechar.configure(text=t("botao.fechar"))
        preencher_conteudo_glossario()

    preencher_conteudo_glossario()
    janela_tags.atualizar_idioma = atualizar_modal
    centralizar_modal(janela_tags)
    return janela_tags


def wk_buscar():
    """Busca página na Wikipedia e exibe resumo e conteúdo."""
    if not AGENTE_USUARIO or not wiki_idioma:
        messagebox.showwarning(
            t("wikipedia.erro.config_necessaria_titulo"),
            t("wikipedia.erro.config_necessaria_mensagem"),
            parent=janela_principal,
        )
        return

    termo_busca = wk_ent_busca.get().strip()
    if not termo_busca:
        messagebox.showwarning(
            t("wikipedia.erro.campo_vazio_titulo"),
            t("wikipedia.erro.campo_vazio_mensagem"),
            parent=janela_principal,
        )
        return

    try:
        page = wiki.page(wk_ent_busca.get())

        if not page.exists():
            messagebox.showwarning(
                t("wikipedia.erro.nao_encontrada_titulo"),
                t("wikipedia.erro.nao_encontrada_mensagem", page=wk_ent_busca.get()),
                parent=janela_principal,
            )
            return

        wk_text_resumo.configure(state="normal")
        wk_text_resumo.delete("1.0", tk.END)
        wk_text_resumo.insert(tk.END, page.summary)
        wk_text_resumo.configure(state="disabled")

        wk_ent_fonte.configure(state="normal")
        wk_ent_fonte.delete(0, tk.END)
        wk_ent_fonte.insert(tk.END, page.fullurl)
        wk_ent_fonte.configure(state="readonly")

        wk_text_conteudo.configure(state="normal")
        wk_text_conteudo.delete("1.0", tk.END)
        wk_text_conteudo.insert(tk.END, page.text)
        wk_text_conteudo.configure(state="disabled")

        atualizar_contador_wk()

        resetar_estado_texto("resumo")
        resetar_estado_texto("conteudo")
    except Exception as e:
        messagebox.showerror(
            t("dialogo.erro.titulo"),
            t("wikipedia.erro.busca", error=str(e)),
            parent=janela_principal,
        )


# === INICIALIZAÇÃO DA JANELA PRINCIPAL ===
try:
    janela_principal = tb.Window(themename="cosmo")
except Exception:
    janela_principal = tk.Tk()
    messagebox.showinfo(
        t("dialogo.aviso.titulo"),
        t("janela.aviso_tema"),
    )

janela_principal.title(t("janela.titulo"))
estilo = tk2.Style(janela_principal)
estilo.configure(".")
centralizar_janela_p(janela_principal, 0.8)


def _atualizar_titulo_janela_principal():
    janela_principal.title(
        t("janela.titulo_carregando")
        if _carregamento_nlp_ativo
        else t("janela.titulo")
    )


def _carregar_modulos_nlp():
    global ferramentas_nltk, ferramentas_spacy, _modulos_nlp_prontos
    global _carregamento_nlp_ativo, pln_spacy

    try:
        recursos.configurar_nltk_data()
        from modulos import ferramentas_nltk as modulo_nltk
        from modulos import ferramentas_spacy as modulo_spacy
    except Exception as erro:
        _carregamento_nlp_ativo = False
        _acoes_apos_carregamento_nlp.clear()
        _atualizar_titulo_janela_principal()
        messagebox.showerror(
            t("erro.nlp.carregar_modulos_titulo"),
            t("erro.nlp.carregar_modulos_mensagem", error=erro),
            parent=janela_principal,
        )
        return

    ferramentas_nltk = modulo_nltk
    ferramentas_spacy = modulo_spacy
    _modulos_nlp_prontos = True

    if modelo_spacy:
        try:
            pln_spacy = recursos.carregar_modelo_spacy(modelo_spacy)
        except Exception as erro:
            messagebox.showerror(
                t("erro.nlp.carregar_modelo_titulo"),
                t(
                    "erro.nlp.carregar_modelo_mensagem",
                    model=modelo_spacy,
                    error=erro,
                ),
                parent=janela_principal,
            )

    _carregamento_nlp_ativo = False
    _atualizar_titulo_janela_principal()
    acoes_pendentes = _acoes_apos_carregamento_nlp.copy()
    _acoes_apos_carregamento_nlp.clear()
    for acao in acoes_pendentes:
        acao()


def executar_apos_carregamento_nlp(acao):
    global _carregamento_nlp_ativo

    if _modulos_nlp_prontos:
        acao()
        return

    _acoes_apos_carregamento_nlp.append(acao)
    if _carregamento_nlp_ativo:
        return

    _carregamento_nlp_ativo = True
    _atualizar_titulo_janela_principal()
    janela_principal.after_idle(_carregar_modulos_nlp)


def brlg_y(elemento=None):
    barra_rlg = tk2.Scrollbar(
        elemento.master,
        orient="vertical",
        command=elemento.yview,
    )

    def atualizar(first, last):
        barra_rlg.set(first, last)

        if float(first) == 0.0 and float(last) == 1.0:
            barra_rlg.pack_forget()
        else:
            barra_rlg.pack(side=tk.RIGHT, fill=tk.Y, before=elemento)

    elemento.configure(yscrollcommand=atualizar)
    elemento.bind("<Configure>", lambda e: atualizar(*elemento.yview()))

    return barra_rlg


def aplicar_tamanhos_fontes(tamanho_widgets, tamanho_texto):
    """Aplica fontes aos widgets gerais e aos campos de texto/entrada."""
    global spacy_header_font

    estilo.configure(".", font=("Open Sans", tamanho_widgets))
    estilo.configure("TEntry", font=("Open Sans", tamanho_texto))
    estilo.configure("TCombobox", font=("Open Sans", tamanho_texto))

    for fonte_nome in ("TkDefaultFont", "TkMenuFont"):
        tkfont.nametofont(fonte_nome).configure(
            family="Open Sans",
            size=tamanho_widgets,
        )
    for fonte_nome in ("TkTextFont", "TkFixedFont"):
        tkfont.nametofont(fonte_nome).configure(
            family="Open Sans",
            size=tamanho_texto,
        )

    widgets_texto = (tk.Text, tk.Entry, tk2.Entry, tk2.Combobox)

    def aplicar_recursivamente(pai):
        for widget in pai.winfo_children():
            if isinstance(widget, widgets_texto):
                widget.configure(font=("Open Sans", tamanho_texto))
            elif widget is not modo_noturno and "font" in widget.keys():
                widget.configure(font=("Open Sans", tamanho_widgets))
            aplicar_recursivamente(widget)

    aplicar_recursivamente(janela_principal)
    if spacy_header_font is None:
        spacy_header_font = tkfont.Font()
    spacy_header_font.configure(
        family="Open Sans",
        size=tamanho_texto,
        weight="bold",
    )
    spacy_text.tag_configure("spacy_header", font=spacy_header_font)


def modal_tamanho():
    """Exibe janela modal para configurar tamanho do texto de exibição."""
    opcoes_tamanho = idiomas.obter_opcoes_tamanho(idioma)
    rotulo_para_chave = {rotulo: chave for chave, rotulo in opcoes_tamanho}
    chave_para_rotulo = {chave: rotulo for chave, rotulo in opcoes_tamanho}

    def aplicar_tamanho():
        global tamanho_widgets_salvo, tamanho_texto_salvo

        rotulo_widgets = cb_tmn_wdgts.get()
        rotulo_texto = cb_tmn_txt.get()

        chave_widgets = rotulo_para_chave.get(rotulo_widgets)
        chave_texto = rotulo_para_chave.get(rotulo_texto)

        if not chave_widgets or not chave_texto:
            messagebox.showwarning(
                t("dialogo.selecao_necessaria.titulo"),
                t("dialogo.tamanho.selecione_ambos"),
                parent=janela_modal,
            )
            return

        tamanho_widgets_salvo = chave_widgets
        tamanho_texto_salvo = chave_texto
        aplicar_tamanhos_fontes(
            idiomas.TAMANHOS_FONTE[tamanho_widgets_salvo],
            idiomas.TAMANHOS_FONTE[tamanho_texto_salvo],
        )

        configuracoes_salvas = configuracao.salvar_configuracoes(
            tamanho_widgets=tamanho_widgets_salvo,
            tamanho_texto=tamanho_texto_salvo,
        )
        if not configuracoes_salvas:
            messagebox.showerror(
                t("dialogo.erro_salvar.titulo"),
                t("dialogo.tamanho.erro_salvar"),
                parent=janela_modal,
            )

        janela_modal.destroy()

    janela_modal = tk.Toplevel(janela_principal)
    janela_modal.title(t("dialogo.tamanho.titulo"))
    janela_modal.transient(janela_principal)
    janela_modal.grab_set()
    janela_modal.lift()
    janela_modal.focus_set()

    lbl_tamanho = tk2.Label(
        janela_modal,
        text=t("dialogo.tamanho.instrucao_widgets"),
    )
    lbl_tamanho.pack(padx=10, pady=10)

    cb_tmn_wdgts = tk2.Combobox(
        janela_modal,
        values=list(rotulo_para_chave.keys()),
        state="readonly",
    )
    cb_tmn_wdgts.pack(padx=10, pady=10)
    cb_tmn_wdgts.set(chave_para_rotulo[tamanho_widgets_salvo])

    lbl_tmn_txt = tk2.Label(
        janela_modal,
        text=t("dialogo.tamanho.instrucao_texto"),
    )
    lbl_tmn_txt.pack(padx=10, pady=10)

    cb_tmn_txt = tk2.Combobox(
        janela_modal,
        values=list(rotulo_para_chave.keys()),
        state="readonly",
    )
    cb_tmn_txt.pack(padx=10, pady=10)
    cb_tmn_txt.set(chave_para_rotulo[tamanho_texto_salvo])

    btn_aplicar = tk2.Button(
        janela_modal,
        text=t("botao.aplicar"),
        command=aplicar_tamanho,
    )
    btn_aplicar.pack(pady=10)

    def atualizar_modal(_novo_idioma=None):
        nonlocal opcoes_tamanho, rotulo_para_chave, chave_para_rotulo
        chave_atual_w = rotulo_para_chave.get(
            cb_tmn_wdgts.get(),
            tamanho_widgets_salvo,
        )
        chave_atual_t = rotulo_para_chave.get(
            cb_tmn_txt.get(),
            tamanho_texto_salvo,
        )
        opcoes_tamanho = idiomas.obter_opcoes_tamanho(idioma)
        rotulo_para_chave = {rotulo: chave for chave, rotulo in opcoes_tamanho}
        chave_para_rotulo = {chave: rotulo for chave, rotulo in opcoes_tamanho}
        valores_rotulos = list(rotulo_para_chave.keys())

        janela_modal.title(t("dialogo.tamanho.titulo"))
        lbl_tamanho.configure(text=t("dialogo.tamanho.instrucao_widgets"))
        lbl_tmn_txt.configure(text=t("dialogo.tamanho.instrucao_texto"))
        cb_tmn_wdgts.configure(values=valores_rotulos)
        cb_tmn_wdgts.set(chave_para_rotulo[chave_atual_w])
        cb_tmn_txt.configure(values=valores_rotulos)
        cb_tmn_txt.set(chave_para_rotulo[chave_atual_t])
        btn_aplicar.configure(text=t("botao.aplicar"))

    janela_modal.atualizar_idioma = atualizar_modal
    centralizar_modal(janela_modal)
    return janela_modal


# === BARRA DE MENU ===
barra_menu = tk.Menu(janela_principal)
janela_principal.configure(menu=barra_menu)


def atualizar_menus():
    """Atualiza todos os rótulos e sublinhados dos menus via entryconfigure."""
    idioma_ativo = idiomas.normalizar_idioma(idioma)
    sublinhados = idiomas.SUBLINHADO_MENU[idioma_ativo]

    barra_menu.entryconfigure(
        0,
        label=t("menu.arquivo"),
        underline=sublinhados[0],
    )
    barra_menu.entryconfigure(
        1,
        label=t("menu.corpora"),
        underline=sublinhados[1],
    )
    barra_menu.entryconfigure(
        2,
        label=t("menu.configuracoes"),
        underline=sublinhados[2],
    )
    barra_menu.entryconfigure(
        3,
        label=t("menu.ajuda"),
        underline=sublinhados[3],
    )

    menu_arquivo.entryconfigure(0, label=t("menu.abrir_arquivo"))
    menu_arquivo.entryconfigure(2, label=t("menu.sair"))
    menu_corpora.entryconfigure(0, label=t("menu.selecionar_corpus"))
    menu_config.entryconfigure(0, label=t("menu.configurar_wikipedia"))
    menu_config.entryconfigure(1, label=t("menu.selecionar_modelo_spacy"))
    menu_config.entryconfigure(2, label=t("menu.tamanho_texto"))
    menu_config.entryconfigure(3, label=t("menu.alterar_idioma"))
    menu_ajuda.entryconfigure(0, label=t("menu.glossario"))
    menu_ajuda.entryconfigure(1, label=t("menu.sobre"))


_sublinhados_iniciais = idiomas.SUBLINHADO_MENU[
    idiomas.normalizar_idioma(idioma)
]

menu_arquivo = tk.Menu(barra_menu, tearoff=0)
menu_arquivo.add_command(
    label=t("menu.abrir_arquivo"),
    accelerator="Ctrl+O",
    command=abrir_arquivo,
)
janela_principal.bind("<Control-o>", lambda event: abrir_arquivo())
menu_arquivo.add_separator()
menu_arquivo.add_command(
    label=t("menu.sair"),
    accelerator="Alt+F4",
    command=fechar_programa,
)
barra_menu.add_cascade(
    label=t("menu.arquivo"),
    menu=menu_arquivo,
    underline=_sublinhados_iniciais[0],
)

menu_corpora = tk.Menu(barra_menu, tearoff=0)
menu_corpora.add_command(
    label=t("menu.selecionar_corpus"),
    accelerator="Alt+C",
    command=abrir_seletor_corpora,
)
janela_principal.bind("<Alt-c>", abrir_seletor_corpora)
barra_menu.add_cascade(
    label=t("menu.corpora"),
    menu=menu_corpora,
    underline=_sublinhados_iniciais[1],
)

menu_config = tk.Menu(barra_menu, tearoff=0)
menu_config.add_command(
    label=t("menu.configurar_wikipedia"),
    command=lambda: abrir_janela_configurar_wikipedia(
        janela_principal,
        atualizar_config_wiki,
        AGENTE_USUARIO,
        wiki_idioma,
    ),
)
menu_config.add_command(
    label=t("menu.selecionar_modelo_spacy"),
    command=lambda: abrir_janela_selecionar_modelo(janela_principal),
)
menu_config.add_command(label=t("menu.tamanho_texto"), command=modal_tamanho)
menu_config.add_command(
    label=t("menu.alterar_idioma"),
    command=alterar_idioma,
)
barra_menu.add_cascade(
    label=t("menu.configuracoes"),
    menu=menu_config,
    underline=_sublinhados_iniciais[2],
)

menu_ajuda = tk.Menu(barra_menu, tearoff=0)
menu_ajuda.add_command(
    label=t("menu.glossario"),
    accelerator="Alt+P",
    command=exibir_pos_tags,
)
janela_principal.bind("<Alt-p>", lambda event: exibir_pos_tags())
menu_ajuda.add_command(
    label=t("menu.sobre"),
    accelerator="F1",
    command=exibir_sobre,
)
janela_principal.bind("<F1>", exibir_sobre)
barra_menu.add_cascade(
    label=t("menu.ajuda"),
    menu=menu_ajuda,
    underline=_sublinhados_iniciais[3],
)

estilo_frame = tk2.Style()
estilo_frame.configure("Frame.TFrame", borderwidth=20, relief="solid")

# === CONTAINER PRINCIPAL ===
container_principal = tk2.Frame(janela_principal)
container_principal.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
container_principal.grid_columnconfigure(0, weight=35, uniform="colunas")
container_principal.grid_columnconfigure(1, weight=30, uniform="colunas")
container_principal.grid_columnconfigure(2, weight=35, uniform="colunas")
container_principal.grid_rowconfigure(0, weight=1)

# Notebook esquerdo: Entrada e Wikipedia
texto_container = tk2.Frame(container_principal)
texto_container.grid(row=0, column=0, sticky="nsew", padx=5)

texto_notebook = tk2.Notebook(texto_container)
texto_notebook.pack(fill=tk.BOTH, expand=True)

# Menu central para botões
menu_central = tk2.Frame(container_principal)
menu_central.grid(row=0, column=1, padx=5)

# === VARIÁVEIS DE CONTROLE ===
tipo_tokenizacao = tk.IntVar(value=1)
incluir_stopwords = tk.BooleanVar(value=False)
tokenizar_types = tk.BooleanVar(value=False)
types_case_sensitive = tk.BooleanVar(value=True)
tokenizar_linhas = tk.BooleanVar(value=False)
idioma_stopwords = tk.StringVar(value="portuguese")
lematizar_spacy = tk.BooleanVar(value=False)
etiquetar_spacy = tk.BooleanVar(value=False)
morfologia_spacy = tk.BooleanVar(value=False)
entidades_nomeadas_spacy = tk.BooleanVar(value=False)
stopwords_personalizadas = set()
stopwords_personalizadas_texto = ""


def opcoes_spacy_selecionadas():
    if tipo_tokenizacao.get() == 2:
        return entidades_nomeadas_spacy.get()
    return any(
        (
            lematizar_spacy.get(),
            etiquetar_spacy.get(),
            morfologia_spacy.get(),
            entidades_nomeadas_spacy.get(),
        )
    )


def atualizar_estado_btn_processar():
    """Ativa o processamento quando há uma operação spaCy selecionada."""
    try:
        opcoes_ativas = opcoes_spacy_selecionadas()
        spacy_btn_processar.configure(
            state="normal" if opcoes_ativas else "disabled"
        )
        try:
            spacy_text.pack_configure(expand=opcoes_ativas)
        except NameError:
            pass
    except NameError:
        pass


def atualizar_estado_checkbuttons():
    """Adapta as opções de processamento ao modo de tokenização selecionado."""
    if tipo_tokenizacao.get() == 2:
        mc_check_stopwords.configure(state="disabled")
        mc_check_types.configure(state="disabled")
        frm_types_sensibilidade.pack_forget()
        frm_stop_pt.pack_forget()
        frm_stop_en.pack_forget()
        frm_stop_fr.pack_forget()
        frm_stop_es.pack_forget()
        frm_stop_personalizadas.pack_forget()
        try:
            spacy_frame_opcoes1.pack_forget()
            spacy_check_morfologia.pack_forget()
            spacy_check_lematizar.configure(state="disabled")
            spacy_check_etiquetar.configure(state="disabled")
            spacy_check_morfologia.configure(state="disabled")
            spacy_check_entidades_nomeadas.configure(state="normal")
        except NameError:
            pass
    else:
        mc_check_stopwords.configure(state="normal")
        mc_check_types.configure(state="normal")
        atualizar_visibilidade_idioma()
        try:
            spacy_check_lematizar.configure(state="normal")
            spacy_check_etiquetar.configure(state="normal")
            spacy_check_morfologia.configure(state="normal")
            spacy_check_entidades_nomeadas.configure(state="normal")
            if not spacy_frame_opcoes2.winfo_ismapped():
                spacy_frame_opcoes2.pack(
                    side=tk.LEFT,
                    padx=5,
                    pady=5,
                )
            if not spacy_frame_opcoes1.winfo_ismapped():
                spacy_frame_opcoes1.pack(
                    side=tk.LEFT,
                    padx=5,
                    pady=5,
                    before=spacy_frame_opcoes2,
                )
            if not spacy_check_morfologia.winfo_ismapped():
                spacy_check_morfologia.pack(
                    anchor="w",
                    padx=5,
                    before=spacy_check_entidades_nomeadas,
                )
        except (NameError, tk.TclError):
            pass
    atualizar_estado_btn_processar()
    atualizar_visibilidade_types()


def atualizar_visibilidade_types():
    if tokenizar_types.get() and tipo_tokenizacao.get() != 2:
        frm_types_sensibilidade.pack(anchor="w", padx=20, pady=2)
    else:
        frm_types_sensibilidade.pack_forget()


def atualizar_visibilidade_idioma():
    """Mostra/oculta radiobuttons de idioma baseado no checkbox de stopwords."""
    if incluir_stopwords.get():
        mc_check_types.pack_forget()
        frm_types_sensibilidade.pack_forget()
        frm_stop_pt.pack(anchor="w", padx=20, pady=2)
        frm_stop_en.pack(anchor="w", padx=20, pady=2)
        frm_stop_fr.pack(anchor="w", padx=20, pady=2)
        frm_stop_es.pack(anchor="w", padx=20, pady=2)
        frm_stop_personalizadas.pack(anchor="w", padx=20, pady=2)
        mc_check_types.pack(anchor="w", padx=10, pady=5)
    else:
        frm_stop_pt.pack_forget()
        frm_stop_en.pack_forget()
        frm_stop_fr.pack_forget()
        frm_stop_es.pack_forget()
        frm_stop_personalizadas.pack_forget()
    atualizar_visibilidade_types()


def janela_stopwords_personalizadas():
    """Abre uma janela para inclusão de stopwords personalizadas."""

    def carregar_arquivo_stopwords():
        caminho = filedialog.askopenfilename(
            title=t("dialogo.stopwords_personalizadas.abrir_titulo"),
            filetypes=[(t("arquivo.filtro.txt"), "*.txt")],
            parent=janela_stopwords,
        )
        if not caminho:
            return

        try:
            with open(caminho, "r", encoding="utf-8") as arquivo:
                conteudo = arquivo.read()
        except UnicodeDecodeError:
            try:
                with open(caminho, "r", encoding="latin-1") as arquivo:
                    conteudo = arquivo.read()
            except OSError as erro:
                messagebox.showerror(
                    t("dialogo.stopwords_personalizadas.erro_arquivo_titulo"),
                    t(
                        "dialogo.stopwords_personalizadas.erro_arquivo_mensagem",
                        error=erro,
                    ),
                    parent=janela_stopwords,
                )
                return
        except (OSError, UnicodeError) as erro:
            messagebox.showerror(
                t("dialogo.stopwords_personalizadas.erro_arquivo_titulo"),
                t(
                    "dialogo.stopwords_personalizadas.erro_arquivo_mensagem",
                    error=erro,
                ),
                parent=janela_stopwords,
            )
            return

        js_text.delete("1.0", tk.END)
        js_text.insert("1.0", conteudo)

    def ao_fechar_stopwords():
        """Callback para fechar a janela de stopwords personalizadas."""
        global stopwords_personalizadas, stopwords_personalizadas_texto

        conteudo = js_text.get("1.0", "end-1c")
        stopwords_personalizadas_texto = conteudo
        if conteudo.strip():
            stopwords_personalizadas = {
                palavra.casefold()
                for palavra in conteudo.replace(",", " ").split()
            }
            idioma_stopwords.set("personalizadas")
        else:
            stopwords_personalizadas = set()
            idioma_stopwords.set("")
        janela_stopwords.destroy()

    janela_stopwords = tk.Toplevel(janela_principal)
    janela_stopwords.title(t("dialogo.stopwords_personalizadas.titulo"))
    janela_stopwords.transient(janela_principal)
    janela_stopwords.grab_set()
    janela_stopwords.lift()
    janela_stopwords.focus_set()

    js_etq = tk2.Label(
        janela_stopwords,
        text=t("dialogo.stopwords_personalizadas.instrucao"),
        justify="center",
    )
    js_etq.pack(pady=10, padx=10)
    js_btn_arquivo = tk2.Button(
        janela_stopwords,
        text=t("dialogo.stopwords_personalizadas.botao_arquivo"),
        command=carregar_arquivo_stopwords,
    )
    js_btn_arquivo.pack(pady=5)
    js_btn_adcnr = tk2.Button(
        janela_stopwords,
        text=t("dialogo.stopwords_personalizadas.botao_adicionar"),
        command=ao_fechar_stopwords,
    )
    js_btn_adcnr.pack(side=tk.BOTTOM, padx=10, pady=5)
    js_text = tk.Text(janela_stopwords, wrap=tk.WORD)
    js_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    if stopwords_personalizadas_texto:
        js_text.insert("1.0", stopwords_personalizadas_texto)
    brlg_y(js_text)

    def atualizar_modal(_novo_idioma=None):
        janela_stopwords.title(t("dialogo.stopwords_personalizadas.titulo"))
        js_etq.configure(text=t("dialogo.stopwords_personalizadas.instrucao"))
        js_btn_arquivo.configure(
            text=t("dialogo.stopwords_personalizadas.botao_arquivo")
        )
        js_btn_adcnr.configure(
            text=t("dialogo.stopwords_personalizadas.botao_adicionar")
        )

    janela_stopwords.atualizar_idioma = atualizar_modal
    janela_stopwords.protocol("WM_DELETE_WINDOW", ao_fechar_stopwords)
    dimensionar_modal(janela_stopwords, 0.5)
    centralizar_modal(janela_stopwords)
    return janela_stopwords


def lista_stopwords(idioma_lista):
    """Exibe a janela de consulta de stopwords do NLTK e do spaCy para `idioma_lista`."""
    if not _modulos_nlp_prontos:
        executar_apos_carregamento_nlp(lambda: lista_stopwords(idioma_lista))
        return None

    assert ferramentas_nltk is not None

    modelos_spacy = {
        "portuguese": "pt_core_news_sm",
        "english": "en_core_web_sm",
        "french": "fr_core_news_sm",
        "spanish": "es_core_news_sm",
    }
    chaves_nomes_idiomas = {
        "portuguese": "idioma.nome.pt",
        "english": "idioma.nome.en",
        "french": "idioma.nome.fr",
        "spanish": "idioma.nome.es",
    }

    def obter_nome_idioma_lista():
        chave = chaves_nomes_idiomas.get(idioma_lista)
        return t(chave) if chave else idioma_lista

    nome_idioma = obter_nome_idioma_lista()

    janela = tk.Toplevel(janela_principal)
    janela.title(t("dialogo.lista_stopwords.titulo", language=nome_idioma))
    janela.transient(janela_principal)
    janela.grab_set()
    janela.lift()
    janela.focus_set()

    info_aba = tk2.Label(janela)
    info_aba.pack(pady=5)
    qtd_stopwords = tk2.Label(
        janela,
        text=t("dialogo.lista_stopwords.total_indisponivel"),
    )
    qtd_stopwords.pack(side=tk.BOTTOM, pady=5)

    notebook = tk2.Notebook(janela)
    notebook.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

    def criar_aba(titulo):
        aba = tk2.Frame(notebook)
        notebook.add(aba, text=titulo)
        texto = tk.Text(aba, wrap=tk.WORD)
        texto.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        brlg_y(texto)
        return aba, texto

    def preencher_texto(texto, conteudo):
        texto.configure(state=tk.NORMAL)
        texto.delete("1.0", tk.END)
        texto.insert("1.0", conteudo)
        texto.configure(state=tk.DISABLED)

    aba_nltk, texto_nltk = criar_aba("NLTK")
    totais_stopwords = {str(aba_nltk): None}
    erro_nltk_msg = None
    try:
        palavras_nltk = ferramentas_nltk.obter_stopwords(idioma_lista)
        totais_stopwords[str(aba_nltk)] = len(palavras_nltk)
        preencher_texto(
            texto_nltk,
            "\n".join(sorted(palavras_nltk, key=str.casefold)),
        )
    except LookupError as erro:
        erro_nltk_msg = str(erro)
        preencher_texto(
            texto_nltk,
            t("dialogo.lista_stopwords.erro_nltk", error=erro_nltk_msg),
        )

    nome_modelo = modelos_spacy.get(idioma_lista)
    titulo_spacy = f"spaCy ({nome_modelo})" if nome_modelo else "spaCy"
    aba_spacy, texto_spacy = criar_aba(titulo_spacy)
    totais_stopwords[str(aba_spacy)] = None
    estado_erro_spacy = None

    if nome_modelo is None:
        estado_erro_spacy = ("sem_modelo", None)
        preencher_texto(
            texto_spacy,
            t(
                "dialogo.lista_stopwords.sem_modelo_spacy",
                language=nome_idioma,
            ),
        )
    else:
        modelo_carregado = modelo_spacy
        pln = pln_spacy

        try:
            if pln is None or modelo_carregado != nome_modelo:
                pln = None
                modelos_instalados = recursos.listar_modelos_spacy_disponiveis(
                    diretorios_modelos_spacy
                )
                if nome_modelo not in modelos_instalados:
                    estado_erro_spacy = ("nao_instalado", nome_modelo)
                    preencher_texto(
                        texto_spacy,
                        t(
                            "dialogo.lista_stopwords.modelo_nao_instalado",
                            model=nome_modelo,
                        ),
                    )
                else:
                    pln = recursos.carregar_modelo_spacy(nome_modelo)

            if pln is not None:
                palavras_spacy = pln.Defaults.stop_words
                totais_stopwords[str(aba_spacy)] = len(palavras_spacy)
                preencher_texto(
                    texto_spacy,
                    "\n".join(sorted(palavras_spacy, key=str.casefold)),
                )
        except (ImportError, OSError, RuntimeError, ValueError) as erro:
            estado_erro_spacy = ("erro_carregar", str(erro))
            preencher_texto(
                texto_spacy,
                t(
                    "dialogo.lista_stopwords.erro_carregar_spacy",
                    model=nome_modelo,
                    error=erro,
                ),
            )

    def atualizar_contador(event=None):
        aba_ativa = notebook.select()
        titulo_aba = notebook.tab(aba_ativa, "text")
        total = totais_stopwords[aba_ativa]
        nome_atual = obter_nome_idioma_lista()
        info_aba.configure(
            text=t(
                "dialogo.lista_stopwords.cabecalho_aba",
                language=nome_atual,
                source=titulo_aba,
            )
        )
        if total is None:
            qtd_stopwords.configure(
                text=t("dialogo.lista_stopwords.total_indisponivel")
            )
        else:
            qtd_stopwords.configure(
                text=t("dialogo.lista_stopwords.total", count=total)
            )

    def atualizar_modal(_novo_idioma=None):
        nome_atual = obter_nome_idioma_lista()
        janela.title(
            t("dialogo.lista_stopwords.titulo", language=nome_atual)
        )
        if erro_nltk_msg is not None:
            preencher_texto(
                texto_nltk,
                t("dialogo.lista_stopwords.erro_nltk", error=erro_nltk_msg),
            )
        if estado_erro_spacy is not None:
            tipo_erro, detalhe = estado_erro_spacy
            if tipo_erro == "sem_modelo":
                preencher_texto(
                    texto_spacy,
                    t(
                        "dialogo.lista_stopwords.sem_modelo_spacy",
                        language=nome_atual,
                    ),
                )
            elif tipo_erro == "nao_instalado":
                preencher_texto(
                    texto_spacy,
                    t(
                        "dialogo.lista_stopwords.modelo_nao_instalado",
                        model=detalhe,
                    ),
                )
            elif tipo_erro == "erro_carregar":
                preencher_texto(
                    texto_spacy,
                    t(
                        "dialogo.lista_stopwords.erro_carregar_spacy",
                        model=nome_modelo,
                        error=detalhe,
                    ),
                )
        atualizar_contador()

    notebook.bind("<<NotebookTabChanged>>", atualizar_contador)
    atualizar_contador()
    janela.atualizar_idioma = atualizar_modal

    dimensionar_modal(janela, 0.6)
    centralizar_modal(janela)
    return janela


def verificar_disponibilidade_frases():
    """Verifica se tokenizar em frases pode ser selecionado."""
    atualizar_estado_rd_frases()


# === WIDGETS DO MENU CENTRAL ===
mc_btn_sentimento = tk2.Button(
    menu_central,
    text=t("sentimento.botao"),
    command=analisar_sentimento,
)
mc_btn_sentimento.pack(pady=10)
Dica(mc_btn_sentimento, "dica.sentimento.botao")

mc_etq_polaridade = tk2.Label(
    menu_central,
    text=t("sentimento.polaridade_vazia"),
    foreground="blue",
)
mc_etq_subjetividade = tk2.Label(
    menu_central,
    text=t("sentimento.subjetividade_vazia"),
    foreground="blue",
)
mc_etq_polaridade.pack_forget()
mc_etq_subjetividade.pack_forget()
Dica(mc_etq_polaridade, "dica.sentimento.polaridade")
Dica(mc_etq_subjetividade, "dica.sentimento.subjetividade")

mc_frame_tokenizacao = tk2.Labelframe(
    menu_central,
    text=t("tokenizacao.grupo_titulo"),
)
mc_frame_tokenizacao.pack(pady=10)

mc_rd_palavras = tk2.Radiobutton(
    mc_frame_tokenizacao,
    text=t("tokenizacao.palavras"),
    variable=tipo_tokenizacao,
    value=1,
    command=atualizar_estado_checkbuttons,
)
mc_rd_palavras.pack(anchor="w", padx=10, pady=5)

mc_rd_frases = tk2.Radiobutton(
    mc_frame_tokenizacao,
    text=t("tokenizacao.frases"),
    variable=tipo_tokenizacao,
    value=2,
    command=lambda: [
        verificar_disponibilidade_frases(),
        atualizar_estado_checkbuttons(),
    ],
)
mc_rd_frases.pack(anchor="w", padx=10, pady=5)

mc_check_linha = tk2.Checkbutton(
    mc_frame_tokenizacao,
    text=t("tokenizacao.por_linha"),
    variable=tokenizar_linhas,
)
mc_check_linha.pack(anchor="w", padx=10, pady=5)
Dica(mc_check_linha, "dica.tokenizacao.por_linha")

mc_check_stopwords = tk2.Checkbutton(
    mc_frame_tokenizacao,
    text=t("tokenizacao.remover_stopwords"),
    variable=incluir_stopwords,
    command=atualizar_visibilidade_idioma,
)
mc_check_stopwords.pack(anchor="w", padx=10, pady=5)
Dica(mc_check_stopwords, "dica.tokenizacao.remover_stopwords")

frm_stop_pt = tk2.Frame(mc_frame_tokenizacao)
mc_rd_portugues = tk2.Radiobutton(
    frm_stop_pt,
    text=t("stopwords.do_portugues"),
    variable=idioma_stopwords,
    value="portuguese",
)
ls_rd_portugues = tk2.Label(frm_stop_pt, text="☰", cursor="hand2")
Dica(ls_rd_portugues, "dica.stopwords.portugues")
ls_rd_portugues.bind("<Button-1>", lambda e: lista_stopwords("portuguese"))

frm_stop_en = tk2.Frame(mc_frame_tokenizacao)
mc_rd_ingles = tk2.Radiobutton(
    frm_stop_en,
    text=t("stopwords.do_ingles"),
    variable=idioma_stopwords,
    value="english",
)
ls_rd_ingles = tk2.Label(frm_stop_en, text="☰", cursor="hand2")
Dica(ls_rd_ingles, "dica.stopwords.ingles")
ls_rd_ingles.bind("<Button-1>", lambda e: lista_stopwords("english"))

frm_stop_fr = tk2.Frame(mc_frame_tokenizacao)
mc_rd_frances = tk2.Radiobutton(
    frm_stop_fr,
    text=t("stopwords.do_frances"),
    variable=idioma_stopwords,
    value="french",
)
ls_rd_frances = tk2.Label(frm_stop_fr, text="☰", cursor="hand2")
Dica(ls_rd_frances, "dica.stopwords.frances")
ls_rd_frances.bind("<Button-1>", lambda e: lista_stopwords("french"))

frm_stop_es = tk2.Frame(mc_frame_tokenizacao)
mc_rd_espanhol = tk2.Radiobutton(
    frm_stop_es,
    text=t("stopwords.do_espanhol"),
    variable=idioma_stopwords,
    value="spanish",
)
ls_rd_espanhol = tk2.Label(frm_stop_es, text="☰", cursor="hand2")
Dica(ls_rd_espanhol, "dica.stopwords.espanhol")
ls_rd_espanhol.bind("<Button-1>", lambda e: lista_stopwords("spanish"))

frm_stop_personalizadas = tk2.Frame(mc_frame_tokenizacao)
mc_rd_personalizadas = tk2.Radiobutton(
    frm_stop_personalizadas,
    text=t("stopwords.personalizadas"),
    variable=idioma_stopwords,
    value="personalizadas",
    command=janela_stopwords_personalizadas,
)
ls_rd_personalizadas = tk2.Label(
    frm_stop_personalizadas,
    text="☰",
    cursor="hand2",
)
Dica(ls_rd_personalizadas, "dica.stopwords.personalizadas")
ls_rd_personalizadas.bind(
    "<Button-1>",
    lambda e: janela_stopwords_personalizadas(),
)

mc_rd_portugues.pack(side=tk.LEFT, padx=2, pady=2)
ls_rd_portugues.pack(side=tk.LEFT, padx=2, pady=2)

mc_rd_ingles.pack(side=tk.LEFT, padx=2, pady=2)
ls_rd_ingles.pack(side=tk.LEFT, padx=2, pady=2)

mc_rd_frances.pack(side=tk.LEFT, padx=2, pady=2)
ls_rd_frances.pack(side=tk.LEFT, padx=2, pady=2)

mc_rd_espanhol.pack(side=tk.LEFT, padx=2, pady=2)
ls_rd_espanhol.pack(side=tk.LEFT, padx=2, pady=2)

mc_rd_personalizadas.pack(side=tk.LEFT, padx=2, pady=2)
ls_rd_personalizadas.pack(side=tk.LEFT, padx=2, pady=2)

mc_check_types = tk2.Checkbutton(
    mc_frame_tokenizacao,
    text=t("tokenizacao.types"),
    variable=tokenizar_types,
    command=atualizar_visibilidade_types,
)
Dica(mc_check_types, "dica.tokenizacao.types")
mc_check_types.pack(anchor="w", padx=10, pady=5)

frm_types_sensibilidade = tk2.Frame(mc_frame_tokenizacao)
mc_rd_case_sensitive = tk2.Radiobutton(
    frm_types_sensibilidade,
    text=t("tokenizacao.case_sensitive"),
    variable=types_case_sensitive,
    value=True,
)
mc_rd_case_sensitive.pack(anchor="w", pady=5)
mc_rd_case_insensitive = tk2.Radiobutton(
    frm_types_sensibilidade,
    text=t("tokenizacao.case_insensitive"),
    variable=types_case_sensitive,
    value=False,
)
mc_rd_case_insensitive.pack(anchor="w", pady=5)

mc_btn_tokenizar = tk2.Button(
    menu_central,
    text=t("tokenizacao.botao_tokenizar"),
    command=lambda: processar_tokenizacao(forcar_tokenizacao_simples=True),
)
mc_btn_tokenizar.pack(pady=10)
Dica(mc_btn_tokenizar, "dica.tokenizacao.botao")

# === NOTEBOOK DE RESULTADOS (NLTK e spaCy) ===
pln_container = tk2.Frame(container_principal, style="Frame.TFrame")
pln_container.grid(row=0, column=2, sticky="nsew", padx=5)

pln_notebook = tk2.Notebook(pln_container)

# Aba NLTK
tab_nltk = tk2.Frame(pln_notebook)
nltk_etq_titulo = tk2.Label(tab_nltk, text=t("resultado.nltk.titulo"))
nltk_etq_titulo.pack(padx=5, pady=5)
nltk_text = tk.Text(tab_nltk, state="disabled", takefocus=False)
nltk_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
brlg_y(nltk_text)
nltk_etq_total = tk2.Label(tab_nltk, text="")

# Aba spaCy
tab_spacy = tk2.Frame(pln_notebook)
spacy_etq_titulo = tk2.Label(tab_spacy, text=t("resultado.spacy.titulo"))
spacy_etq_titulo.pack(padx=5, pady=5)

spacy_frame_maior = tk2.Frame(tab_spacy)
spacy_frame_maior.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

spacy_frame_opcoes1 = tk2.Frame(spacy_frame_maior)
spacy_frame_opcoes1.pack(side=tk.LEFT, padx=5, pady=5)

spacy_frame_opcoes2 = tk2.Frame(spacy_frame_maior)
spacy_frame_opcoes2.pack(side=tk.LEFT, padx=5, pady=5)

spacy_check_lematizar = tk2.Checkbutton(
    spacy_frame_opcoes1,
    text=t("spacy.opcao.lematizar"),
    variable=lematizar_spacy,
    command=atualizar_estado_btn_processar,
)
spacy_check_lematizar.pack(anchor="w", padx=5)
Dica(spacy_check_lematizar, "dica.spacy.lematizar")

spacy_check_etiquetar = tk2.Checkbutton(
    spacy_frame_opcoes1,
    text=t("spacy.opcao.etiquetar"),
    variable=etiquetar_spacy,
    command=atualizar_estado_btn_processar,
)
spacy_check_etiquetar.pack(anchor="w", padx=5)
Dica(spacy_check_etiquetar, "dica.spacy.etiquetar")

spacy_check_morfologia = tk2.Checkbutton(
    spacy_frame_opcoes2,
    text=t("spacy.opcao.morfologia"),
    variable=morfologia_spacy,
    command=atualizar_estado_btn_processar,
)
spacy_check_morfologia.pack(anchor="w", padx=5)
Dica(spacy_check_morfologia, "dica.spacy.morfologia")

spacy_check_entidades_nomeadas = tk2.Checkbutton(
    spacy_frame_opcoes2,
    text=t("spacy.opcao.entidades"),
    variable=entidades_nomeadas_spacy,
    command=atualizar_estado_btn_processar,
)
spacy_check_entidades_nomeadas.pack(anchor="w", padx=5)
Dica(spacy_check_entidades_nomeadas, "dica.spacy.entidades")

spacy_btn_processar = tk2.Button(
    tab_spacy,
    text=t("spacy.botao_processar"),
    state="disabled",
    command=processar_tokenizacao,
)
spacy_btn_processar.pack(pady=5, padx=5)


def salvar_resultado():
    """Salva o resultado da aba em destaque (NLTK ou spaCy)."""
    aba_atual = pln_notebook.select()

    if aba_atual == str(tab_nltk):
        conteudo = nltk_text.get("1.0", tk.END).strip()
        if not conteudo:
            messagebox.showwarning(
                t("dialogo.texto_vazio.titulo"),
                t("salvar.erro.vazio"),
                parent=janela_principal,
            )
            return

        caminho = filedialog.asksaveasfilename(
            title=t("salvar.nltk.titulo"),
            defaultextension=".txt",
            filetypes=[(t("arquivo.filtro.txt"), "*.txt")],
            parent=janela_principal,
        )
        if not caminho:
            return

        try:
            with open(caminho, "w", encoding="utf-8") as f:
                f.write(conteudo)
            messagebox.showinfo(
                t("dialogo.sucesso.titulo"),
                t("salvar.sucesso", path=caminho),
                parent=janela_principal,
            )
        except Exception as e:
            messagebox.showerror(
                t("dialogo.erro.titulo"),
                t("salvar.erro.falha", error=e),
                parent=janela_principal,
            )

    else:
        conteudo = "\n".join(
            linha.rstrip()
            for linha in spacy_text.get("1.0", tk.END).splitlines()
        ).strip()
        if not conteudo:
            messagebox.showwarning(
                t("dialogo.texto_vazio.titulo"),
                t("salvar.erro.vazio"),
                parent=janela_principal,
            )
            return

        if spacy_processado_completo and spacy_dados_processados:
            caminho = filedialog.asksaveasfilename(
                title=t("salvar.spacy.titulo"),
                defaultextension=".txt",
                filetypes=[
                    (t("arquivo.filtro.txt"), "*.txt"),
                    (t("arquivo.filtro.csv"), "*.csv"),
                    (t("arquivo.filtro.json"), "*.json"),
                ],
                parent=janela_principal,
            )
            if not caminho:
                return

            try:
                if caminho.endswith(".json"):
                    with open(caminho, "w", encoding="utf-8") as f:
                        json.dump(
                            spacy_dados_processados,
                            f,
                            ensure_ascii=False,
                            indent=2,
                        )
                elif caminho.endswith(".csv"):
                    with open(
                        caminho,
                        "w",
                        encoding="utf-8-sig",
                        newline="",
                    ) as f:
                        if spacy_dados_processados:
                            cabecalhos = list(
                                spacy_dados_processados[0].keys()
                            )
                            escritor = csv.DictWriter(
                                f,
                                fieldnames=cabecalhos,
                            )
                            escritor.writeheader()
                            escritor.writerows(spacy_dados_processados)
                else:
                    with open(caminho, "w", encoding="utf-8") as f:
                        f.write(conteudo)

                messagebox.showinfo(
                    t("dialogo.sucesso.titulo"),
                    t("salvar.sucesso", path=caminho),
                    parent=janela_principal,
                )
            except Exception as e:
                messagebox.showerror(
                    t("dialogo.erro.titulo"),
                    t("salvar.erro.falha", error=e),
                    parent=janela_principal,
                )
        else:
            caminho = filedialog.asksaveasfilename(
                title=t("salvar.spacy.titulo"),
                defaultextension=".txt",
                filetypes=[(t("arquivo.filtro.txt"), "*.txt")],
                parent=janela_principal,
            )
            if not caminho:
                return

            try:
                with open(caminho, "w", encoding="utf-8") as f:
                    f.write(conteudo)
                messagebox.showinfo(
                    t("dialogo.sucesso.titulo"),
                    t("salvar.sucesso", path=caminho),
                    parent=janela_principal,
                )
            except Exception as e:
                messagebox.showerror(
                    t("dialogo.erro.titulo"),
                    t("salvar.erro.falha", error=e),
                    parent=janela_principal,
                )


def atualizar_dica_salvar(event=None):
    """Atualiza a dica do botão Salvar baseado na aba em destaque."""
    aba_atual = pln_notebook.select()
    if aba_atual == str(tab_nltk):
        dica_salvar.definir_chave("dica.salvar.nltk")
    else:
        dica_salvar.definir_chave("dica.salvar.spacy")


def alternar_modo_noturno(event=None):
    """Alterna entre modo claro e escuro."""
    if modo_noturno.cget("text") == "☽":
        janela_principal.style.theme_use("darkly")
        modo_noturno.configure(text="☀")
    else:
        janela_principal.style.theme_use("cosmo")
        modo_noturno.configure(text="☽")

    aplicar_tamanhos_fontes(
        idiomas.TAMANHOS_FONTE[tamanho_widgets_salvo],
        idiomas.TAMANHOS_FONTE[tamanho_texto_salvo],
    )


# Frame de botões para salvar resultados
pln_frame_botoes = tk2.Frame(pln_container)
pln_frame_botoes.pack(side=tk.BOTTOM, pady=5, fill="x")

# Modo noturno
modo_noturno = tk2.Label(
    pln_frame_botoes,
    text="☽",
    font=("Open Sans", 30),
    cursor="hand2",
)
modo_noturno.pack(side="right")
dicar_modo_noturno = Dica(modo_noturno, "dica.modo_noturno")
modo_noturno.bind("<Button-1>", alternar_modo_noturno)

pln_btn_salvar = tk2.Button(
    pln_frame_botoes,
    text=t("resultado.botao_salvar"),
    command=salvar_resultado,
)
pln_btn_salvar.pack(anchor="center", padx=10, pady=5)
dica_salvar = Dica(pln_btn_salvar, "dica.salvar.nltk")

spacy_resultado_frame = tk2.Frame(tab_spacy)
spacy_resultado_frame.pack(fill=tk.BOTH, expand=False, padx=5, pady=5)
spacy_text = tk.Text(
    spacy_resultado_frame,
    state="disabled",
    tabs="90p",
    wrap=tk.WORD,
    takefocus=False,
)
spacy_text.pack(fill=tk.BOTH, expand=True)
spacy_etq_total = tk2.Label(tab_spacy, text="")

pln_notebook.add(tab_nltk, text="NLTK")
pln_notebook.add(tab_spacy, text="spaCy")
pln_notebook.pack(fill=tk.BOTH, expand=True)

# Vincula evento de troca de aba para atualizar a dica
pln_notebook.bind("<<NotebookTabChanged>>", atualizar_dica_salvar)

# === ABA ENTRADA ===
tab_entrada = tk2.Frame(texto_notebook)
entd_etq_instrucao = tk2.Label(tab_entrada, text=t("entrada.instrucao"))
frame_texto = tk.Text(tab_entrada, wrap=tk.WORD)
texto_frame_botoes = tk2.Frame(tab_entrada)
texto_etq_contador = tk2.Label(
    tab_entrada,
    text=t("contador.caracteres", count=0),
)


def limpar_texto():
    """Abre opções para limpar o texto da aba ativa."""
    alvo, widget = _alvo_texto_ativo()
    if not _ler_texto_widget(widget).strip():
        messagebox.showwarning(
            t("dialogo.texto_vazio.titulo"),
            t("dialogo.limpar.texto_vazio"),
            parent=janela_principal,
        )
        return None

    modal = tk.Toplevel(janela_principal)
    modal.title(t("dialogo.limpar.titulo"))
    modal.transient(janela_principal)
    modal.grab_set()
    modal.lift()
    modal.focus_set()

    remover_pontuacao = tk.BooleanVar(value=False)
    converter_minusculas = tk.BooleanVar(value=False)
    chk_pontuacao = tk2.Checkbutton(
        modal,
        text=t("dialogo.limpar.remover_pontuacao"),
        variable=remover_pontuacao,
    )
    chk_pontuacao.pack(anchor="w", padx=12, pady=(12, 4))
    chk_minusculas = tk2.Checkbutton(
        modal,
        text=t("dialogo.limpar.converter_minusculas"),
        variable=converter_minusculas,
    )
    chk_minusculas.pack(anchor="w", padx=12, pady=4)

    botoes = tk2.Frame(modal)
    botoes.pack(padx=12, pady=12)

    def aplicar_limpeza():
        if not remover_pontuacao.get() and not converter_minusculas.get():
            messagebox.showwarning(
                t("dialogo.limpar.nenhuma_opcao_titulo"),
                t("dialogo.limpar.nenhuma_opcao_mensagem"),
                parent=modal,
            )
            return

        conteudo_original = _ler_texto_widget(widget)
        conteudo = conteudo_original.strip()
        resultado = conteudo
        if remover_pontuacao.get():
            resultado = recursos.remover_pontuacao_multilingue(resultado)
        if converter_minusculas.get():
            resultado = resultado.lower()

        estado_transformacoes_texto[alvo].append(
            ("limpeza", conteudo_original)
        )
        _escrever_texto_widget(widget, resultado)
        _atualizar_botoes_transformacao(alvo)
        if alvo == "entrada":
            atualizar_contador_texto()
        else:
            atualizar_contador_wk()
        atualizar_estado_rd_frases()
        modal.destroy()

    btn_aplicar = tk2.Button(
        botoes,
        text=t("botao.aplicar"),
        command=aplicar_limpeza,
    )
    btn_aplicar.pack(side="left", padx=(0, 6))
    btn_cancelar = tk2.Button(
        botoes,
        text=t("botao.cancelar"),
        command=modal.destroy,
    )
    btn_cancelar.pack(side="left")

    def atualizar_modal(_novo_idioma=None):
        modal.title(t("dialogo.limpar.titulo"))
        chk_pontuacao.configure(text=t("dialogo.limpar.remover_pontuacao"))
        chk_minusculas.configure(
            text=t("dialogo.limpar.converter_minusculas")
        )
        btn_aplicar.configure(text=t("botao.aplicar"))
        btn_cancelar.configure(text=t("botao.cancelar"))

    modal.atualizar_idioma = atualizar_modal
    centralizar_modal(modal)
    return modal


def restaurar_texto(alvo=None):
    """Restaura o conteúdo anterior à limpeza."""
    if alvo is None:
        alvo, _ = _alvo_texto_ativo()
    _restaurar_transformacao(alvo, "limpeza")


# Botões da aba Entrada
texto_btn_limitar = tk2.Button(
    texto_frame_botoes,
    text=t("botao.limitar_caracteres"),
    command=definir_limites_caracteres,
)
texto_btn_limpar = tk2.Button(
    texto_frame_botoes,
    text=t("botao.limpar_texto"),
    command=limpar_texto,
)


# === ABA WIKIPEDIA ===
tab_wiki = tk2.Frame(texto_notebook)

wk_psq_frame = tk2.Frame(tab_wiki)
wk_psq_frame.pack(fill=tk.X, padx=5, pady=5)

wk_etq_busca = tk2.Label(
    wk_psq_frame,
    text=t("wikipedia.instrucao_busca"),
    justify="center",
)
wk_ent_busca = tk2.Entry(wk_psq_frame, width=30)
wk_ent_busca.bind("<Return>", lambda event: wk_buscar())
wk_btn_buscar = tk2.Button(
    wk_psq_frame,
    text=t("wikipedia.botao_buscar"),
    command=wk_buscar,
)
wk_etq_busca.pack(padx=5, pady=(5, 2))
wk_ent_busca.pack(padx=5, pady=2)
wk_btn_buscar.pack(padx=5, pady=2)
Dica(wk_btn_buscar, "dica.wikipedia.buscar")

# Sub-notebook para Resumo e Conteúdo
wk_rdp_fonte = tk2.Frame(tab_wiki)
wk_rdp_fonte.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=(2, 5))
wk_rdp_contador = tk2.Frame(tab_wiki)
wk_rdp_contador.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=(2, 5))
wiki_sub_notebook = tk2.Notebook(tab_wiki)
wiki_sub_notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

# Aba Resumo
tab_resumo = tk2.Frame(wiki_sub_notebook)
wk_etq_resumo = tk2.Label(tab_resumo, text=t("wikipedia.rotulo_resumo"))
wk_frame_resumo_botoes = tk2.Frame(tab_resumo)
wk_btn_limitar_resumo = tk2.Button(
    wk_frame_resumo_botoes,
    text=t("botao.limitar_caracteres"),
    command=definir_limites_caracteres,
)
wk_btn_limpar_resumo = tk2.Button(
    wk_frame_resumo_botoes,
    text=t("botao.limpar_texto"),
    command=limpar_texto,
)

wk_etq_resumo.pack(pady=5, padx=5)
wk_frame_resumo_botoes.pack(side=tk.BOTTOM, pady=5)
wk_btn_limitar_resumo.pack(side="left", pady=5, padx=5)
wk_btn_limpar_resumo.pack(side="left", pady=5, padx=5)

wk_text_resumo = tk.Text(
    tab_resumo,
    state="disabled",
    takefocus=False,
    wrap=tk.WORD,
)
wk_text_resumo.pack(fill=tk.BOTH, expand=True, padx=5, pady=2)
brlg_y(wk_text_resumo)
wk_etq_contador = tk2.Label(
    wk_rdp_contador,
    text=t("contador.caracteres", count=0),
)

# Aba Conteúdo
tab_conteudo = tk2.Frame(wiki_sub_notebook)
wk_etq_conteudo = tk2.Label(tab_conteudo, text=t("wikipedia.rotulo_conteudo"))
wk_frame_conteudo_botoes = tk2.Frame(tab_conteudo)
wk_btn_limitar_conteudo = tk2.Button(
    wk_frame_conteudo_botoes,
    text=t("botao.limitar_caracteres"),
    command=definir_limites_caracteres,
)
wk_btn_limpar_conteudo = tk2.Button(
    wk_frame_conteudo_botoes,
    text=t("botao.limpar_texto"),
    command=limpar_texto,
)

wk_etq_conteudo.pack(pady=5, padx=5)
wk_frame_conteudo_botoes.pack(side=tk.BOTTOM, pady=5)
wk_btn_limitar_conteudo.pack(side="left", pady=5, padx=5)
wk_btn_limpar_conteudo.pack(side="left", pady=5, padx=5)

wk_text_conteudo = tk.Text(
    tab_conteudo,
    state="disabled",
    takefocus=False,
    wrap=tk.WORD,
)
wk_text_conteudo.pack(fill=tk.BOTH, expand=True, padx=5, pady=2)
brlg_y(wk_text_conteudo)

wiki_sub_notebook.add(tab_resumo, text=t("aba.resumo"))
wiki_sub_notebook.add(tab_conteudo, text=t("aba.conteudo"))

wiki_sub_notebook.bind(
    "<<NotebookTabChanged>>",
    lambda event: wiki_sub_notebook.after_idle(atualizar_contador_wk),
)
wiki_sub_notebook.bind(
    "<Expose>",
    lambda event: wiki_sub_notebook.after_idle(atualizar_contador_wk),
)

# Fonte da Wikipedia
wk_etq_fonte = tk2.Label(wk_rdp_fonte, text=t("wikipedia.rotulo_fonte"))
wk_ent_fonte = tk2.Entry(wk_rdp_fonte, state="readonly", takefocus=False)
wk_etq_fonte.pack(side=tk.LEFT, pady=(5, 2))
wk_ent_fonte.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5, pady=2)

# Adiciona abas ao notebook principal
texto_notebook.add(tab_entrada, text=t("aba.entrada"))
texto_notebook.add(tab_wiki, text=t("aba.wikipedia"))

# Layout da aba Entrada
texto_frame_botoes.pack(side=tk.BOTTOM, pady=5)
texto_btn_limitar.pack(side=tk.LEFT, padx=5)
texto_btn_limpar.pack(side=tk.LEFT, padx=5)
entd_etq_instrucao.pack(padx=5, pady=5)
frame_texto.pack(padx=5, pady=5, fill=tk.BOTH, expand=True)
texto_etq_contador.pack(
    side=tk.BOTTOM,
    padx=5,
    pady=2,
    before=frame_texto,
)
brlg_y(frame_texto)

# Vincula eventos de atualização
frame_texto.bind("<KeyRelease>", atualizar_contador_texto)
frame_texto.bind("<<Modified>>", atualizar_contador_texto)

# Vincula eventos de troca de aba para atualizar estado do radiobutton "Tokenizar em frases"
texto_notebook.bind(
    "<<NotebookTabChanged>>",
    atualizar_estado_rd_frases,
    add="+",
)
wiki_sub_notebook.bind(
    "<<NotebookTabChanged>>",
    atualizar_estado_rd_frases,
    add="+",
)

# Registro centralizado de widgets estáticos atualizáveis via .configure(text=...)
_WIDGETS_TRADUZIVEIS = (
    (entd_etq_instrucao, "entrada.instrucao"),
    (wk_etq_busca, "wikipedia.instrucao_busca"),
    (wk_btn_buscar, "wikipedia.botao_buscar"),
    (wk_etq_resumo, "wikipedia.rotulo_resumo"),
    (wk_etq_conteudo, "wikipedia.rotulo_conteudo"),
    (wk_etq_fonte, "wikipedia.rotulo_fonte"),
    (mc_btn_sentimento, "sentimento.botao"),
    (mc_frame_tokenizacao, "tokenizacao.grupo_titulo"),
    (mc_rd_palavras, "tokenizacao.palavras"),
    (mc_rd_frases, "tokenizacao.frases"),
    (mc_check_linha, "tokenizacao.por_linha"),
    (mc_check_stopwords, "tokenizacao.remover_stopwords"),
    (mc_rd_portugues, "stopwords.do_portugues"),
    (mc_rd_ingles, "stopwords.do_ingles"),
    (mc_rd_frances, "stopwords.do_frances"),
    (mc_rd_espanhol, "stopwords.do_espanhol"),
    (mc_rd_personalizadas, "stopwords.personalizadas"),
    (mc_check_types, "tokenizacao.types"),
    (mc_rd_case_sensitive, "tokenizacao.case_sensitive"),
    (mc_rd_case_insensitive, "tokenizacao.case_insensitive"),
    (mc_btn_tokenizar, "tokenizacao.botao_tokenizar"),
    (nltk_etq_titulo, "resultado.nltk.titulo"),
    (spacy_etq_titulo, "resultado.spacy.titulo"),
    (spacy_check_lematizar, "spacy.opcao.lematizar"),
    (spacy_check_etiquetar, "spacy.opcao.etiquetar"),
    (spacy_check_morfologia, "spacy.opcao.morfologia"),
    (spacy_check_entidades_nomeadas, "spacy.opcao.entidades"),
    (spacy_btn_processar, "spacy.botao_processar"),
    (pln_btn_salvar, "resultado.botao_salvar"),
)


def atualizar_idioma_interface():
    """
    Atualiza em tempo real todos os elementos visíveis da interface
    usando .configure(...), .entryconfigure(...) e .tab(...), preservando
    todo o estado de texto, opções e resultados.
    """
    _atualizar_titulo_janela_principal()
    atualizar_menus()

    texto_notebook.tab(tab_entrada, text=t("aba.entrada"))
    texto_notebook.tab(tab_wiki, text=t("aba.wikipedia"))
    wiki_sub_notebook.tab(tab_resumo, text=t("aba.resumo"))
    wiki_sub_notebook.tab(tab_conteudo, text=t("aba.conteudo"))

    for widget, chave in _WIDGETS_TRADUZIVEIS:
        widget.configure(text=t(chave))

    for alvo in ("entrada", "resumo", "conteudo"):
        _atualizar_botoes_transformacao(alvo)

    _atualizar_texto_contador_entrada()
    _atualizar_texto_contador_wk()
    _atualizar_texto_sentimento()
    _atualizar_contadores_resultados()
    _renderizar_resultado_estruturado_spacy()

    atualizar_dica_salvar()
    Dica.atualizar_todas()

    for filho in janela_principal.winfo_children():
        if isinstance(filho, tk.Toplevel) and filho.winfo_exists():
            atualizar_modal = getattr(filho, "atualizar_idioma", None)
            if callable(atualizar_modal):
                atualizar_modal(idioma)


nomes = {
    id(obj): nome
    for nome, obj in globals().copy().items()
    if isinstance(obj, tk.Widget)
}

aplicar_tamanhos_fontes(
    idiomas.TAMANHOS_FONTE[tamanho_widgets_salvo],
    idiomas.TAMANHOS_FONTE[tamanho_texto_salvo],
)

if __name__ == "__main__":
    if idioma is None:
        janela_principal.after(0, alterar_idioma)
    janela_principal.mainloop()
