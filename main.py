"""
Ferramenta de Processamento de Linguagem Natural (PLN)
Aplicação GUI para tokenização, lematização, etiquetagem POS e análise de sentimento.
Utiliza NLTK e spaCy para processamento de texto em português e inglês.
"""

import wikipediaapi
import re
from tkinter import messagebox, filedialog, simpledialog
import tkinter as tk
import tkinter.font as tkfont
import tkinter.ttk as tk2
from pathlib import Path
import csv
import json
import ttkbootstrap as tb
from modulos import configuracao, recursos
from modulos.utils import *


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

# Idioma dos menus: pt (português brasileiro), en, fr ou es.
idioma = None

TEXTOS_MENU = {
    "pt": {
        "arquivo": "Arquivo",
        "abrir_arquivo": "Abrir Arquivo",
        "sair": "Sair",
        "corpora": "Corpora",
        "selecionar_corpus": "Selecionar Corpus do NLTK",
        "configuracoes": "Configurações",
        "configurar_wikipedia": "Configurar API da Wikipedia",
        "selecionar_modelo_spacy": "Selecionar Modelo SpaCy",
        "tamanho_texto": "Configurar tamanho do texto de exibição",
        "alterar_idioma": "Alterar idioma",
        "ajuda": "Ajuda",
        "etiquetas_pos": "Glossário de funcionalidades",
        "sobre": "Sobre",
    },
    "en": {
        "arquivo": "File",
        "abrir_arquivo": "Open File",
        "sair": "Exit",
        "corpora": "Corpora",
        "selecionar_corpus": "Select NLTK Corpus",
        "configuracoes": "Settings",
        "configurar_wikipedia": "Configure Wikipedia API",
        "selecionar_modelo_spacy": "Select spaCy Model",
        "tamanho_texto": "Configure display text size",
        "alterar_idioma": "Change language",
        "ajuda": "Help",
        "etiquetas_pos": "Feature Glossary",
        "sobre": "About",
    },
    "fr": {
        "arquivo": "Fichier",
        "abrir_arquivo": "Ouvrir un fichier",
        "sair": "Quitter",
        "corpora": "Corpus",
        "selecionar_corpus": "Sélectionner un corpus NLTK",
        "configuracoes": "Paramètres",
        "configurar_wikipedia": "Configurer l’API Wikipédia",
        "selecionar_modelo_spacy": "Sélectionner un modèle spaCy",
        "tamanho_texto": "Configurer la taille du texte affiché",
        "alterar_idioma": "Changer de langue",
        "ajuda": "Aide",
        "etiquetas_pos": "Glossaire des fonctionnalités",
        "sobre": "À propos",
    },
    "es": {
        "arquivo": "Archivo",
        "abrir_arquivo": "Abrir archivo",
        "sair": "Salir",
        "corpora": "Corpus",
        "selecionar_corpus": "Seleccionar corpus de NLTK",
        "configuracoes": "Configuración",
        "configurar_wikipedia": "Configurar API de Wikipedia",
        "selecionar_modelo_spacy": "Seleccionar modelo de spaCy",
        "tamanho_texto": "Configurar tamaño del texto mostrado",
        "alterar_idioma": "Cambiar idioma",
        "ajuda": "Ayuda",
        "etiquetas_pos": "Glosario de funcionalidades",
        "sobre": "Acerca de",
    },
}

TEXTOS_POS_MODAL = {
    "pt": {
        "titulo_janela": "Glossário de funcionalidades",
        "titulo_geral": "Como interpretar os resultados",
        "descricao_geral": "Consulte as abas para entender os campos exibidos no processamento.",
        "abas": ("Token e lema", "POS", "Morfologia", "Entidades"),
        "titulo": "POS Tags Universais do spaCy",
        "descricao": "Etiquetas utilizadas para classificação morfossintática dos tokens:",
        "exemplo": "Exemplo:",
        "fechar": "Fechar",
        "tags": [
            ("Adjetivo", "Palavras que qualificam ou modificam substantivos."),
            ("Advérbio", "Palavras que modificam verbos, adjetivos ou outros advérbios."),
            ("Adposição (Preposição)", "Palavras que estabelecem relações entre termos."),
            ("Verbo Auxiliar", "Verbos que auxiliam outros verbos na formação de tempos compostos."),
            ("Conjunção Coordenativa", "Palavras que conectam elementos de mesma função sintática."),
            ("Determinante", "Palavras que determinam ou especificam substantivos."),
            ("Interjeição", "Palavras que expressam emoções ou reações."),
            ("Substantivo", "Palavras que nomeiam seres, objetos, lugares ou conceitos."),
            ("Numeral", "Palavras que indicam quantidade ou ordem."),
            ("Partícula", "Palavras funcionais que não se encaixam em outras categorias."),
            ("Pronome", "Palavras que substituem ou acompanham substantivos."),
            ("Nome Próprio", "Nomes que designam entidades específicas."),
            ("Pontuação", "Sinais de pontuação."),
            ("Conjunção Subordinativa", "Palavras que introduzem orações subordinadas."),
            ("Símbolo", "Símbolos não alfabéticos."),
            ("Verbo", "Palavras que expressam ações, estados ou processos."),
            ("Outro", "Palavras que não se encaixam nas categorias acima."),
            ("Espaço", "Espaços em branco (geralmente filtrados na tokenização)."),
        ],
    },
    "en": {
        "titulo_janela": "Feature Glossary",
        "titulo_geral": "How to interpret the results",
        "descricao_geral": "Use the tabs to learn about the fields shown in the processing results.",
        "abas": ("Token and lemma", "POS", "Morphology", "Entities"),
        "titulo": "spaCy Universal POS Tags",
        "descricao": "Tags used for the morphosyntactic classification of tokens:",
        "exemplo": "Example:",
        "fechar": "Close",
        "tags": [
            ("Adjective", "Words that qualify or modify nouns."),
            ("Adverb", "Words that modify verbs, adjectives, or other adverbs."),
            ("Adposition", "Words that express relationships between terms."),
            ("Auxiliary Verb", "Verbs that help other verbs form compound tenses."),
            ("Coordinating Conjunction", "Words that connect elements with the same syntactic function."),
            ("Determiner", "Words that determine or specify nouns."),
            ("Interjection", "Words that express emotions or reactions."),
            ("Noun", "Words that name people, objects, places, or concepts."),
            ("Numeral", "Words that indicate quantity or order."),
            ("Particle", "Function words that do not fit into other categories."),
            ("Pronoun", "Words that replace or accompany nouns."),
            ("Proper Noun", "Names that identify specific entities."),
            ("Punctuation", "Punctuation marks."),
            ("Subordinating Conjunction", "Words that introduce subordinate clauses."),
            ("Symbol", "Non-alphabetic symbols."),
            ("Verb", "Words that express actions, states, or processes."),
            ("Other", "Words that do not fit into the categories above."),
            ("Space", "Whitespace (usually filtered during tokenization)."),
        ],
    },
    "fr": {
        "titulo_janela": "Glossaire des fonctionnalités",
        "titulo_geral": "Comment interpréter les résultats",
        "descricao_geral": "Consultez les onglets pour comprendre les champs affichés dans les résultats.",
        "abas": ("Token et lemme", "POS", "Morphologie", "Entités"),
        "titulo": "Étiquettes POS universelles de spaCy",
        "descricao": "Étiquettes utilisées pour la classification morphosyntaxique des tokens :",
        "exemplo": "Exemple :",
        "fechar": "Fermer",
        "tags": [
            ("Adjectif", "Mots qui qualifient ou modifient les noms."),
            ("Adverbe", "Mots qui modifient les verbes, les adjectifs ou d’autres adverbes."),
            ("Adposition", "Mots qui établissent des relations entre les termes."),
            ("Verbe auxiliaire", "Verbes qui aident d’autres verbes à former des temps composés."),
            ("Conjonction de coordination", "Mots qui relient des éléments de même fonction syntaxique."),
            ("Déterminant", "Mots qui déterminent ou précisent les noms."),
            ("Interjection", "Mots qui expriment des émotions ou des réactions."),
            ("Nom", "Mots qui désignent des êtres, des objets, des lieux ou des concepts."),
            ("Numéral", "Mots qui indiquent une quantité ou un ordre."),
            ("Particule", "Mots fonctionnels qui ne relèvent pas des autres catégories."),
            ("Pronom", "Mots qui remplacent ou accompagnent les noms."),
            ("Nom propre", "Noms qui désignent des entités spécifiques."),
            ("Ponctuation", "Signes de ponctuation."),
            ("Conjonction de subordination", "Mots qui introduisent des propositions subordonnées."),
            ("Symbole", "Symboles non alphabétiques."),
            ("Verbe", "Mots qui expriment des actions, des états ou des processus."),
            ("Autre", "Mots qui ne correspondent pas aux catégories ci-dessus."),
            ("Espace", "Espaces blancs (généralement filtrés lors de la tokenisation)."),
        ],
    },
    "es": {
        "titulo_janela": "Glosario de funcionalidades",
        "titulo_geral": "Cómo interpretar los resultados",
        "descricao_geral": "Consulte las pestañas para entender los campos mostrados en el procesamiento.",
        "abas": ("Token y lema", "POS", "Morfología", "Entidades"),
        "titulo": "Etiquetas POS universales de spaCy",
        "descricao": "Etiquetas utilizadas para la clasificación morfosintáctica de los tokens:",
        "exemplo": "Ejemplo:",
        "fechar": "Cerrar",
        "tags": [
            ("Adjetivo", "Palabras que califican o modifican sustantivos."),
            ("Adverbio", "Palabras que modifican verbos, adjetivos u otros adverbios."),
            ("Adposición", "Palabras que establecen relaciones entre términos."),
            ("Verbo auxiliar", "Verbos que ayudan a otros verbos a formar tiempos compuestos."),
            ("Conjunción coordinante", "Palabras que conectan elementos con la misma función sintáctica."),
            ("Determinante", "Palabras que determinan o especifican sustantivos."),
            ("Interjección", "Palabras que expresan emociones o reacciones."),
            ("Sustantivo", "Palabras que nombran seres, objetos, lugares o conceptos."),
            ("Numeral", "Palabras que indican cantidad u orden."),
            ("Partícula", "Palabras funcionales que no encajan en otras categorías."),
            ("Pronombre", "Palabras que sustituyen o acompañan a los sustantivos."),
            ("Nombre propio", "Nombres que designan entidades específicas."),
            ("Puntuación", "Signos de puntuación."),
            ("Conjunción subordinante", "Palabras que introducen oraciones subordinadas."),
            ("Símbolo", "Símbolos no alfabéticos."),
            ("Verbo", "Palabras que expresan acciones, estados o procesos."),
            ("Otro", "Palabras que no encajan en las categorías anteriores."),
            ("Espacio", "Espacios en blanco (generalmente filtrados durante la tokenización)."),
        ],
    },
}

POS_TAGS = [
    ("ADJ", "Adjective"),
    ("ADV", "Adverb"),
    ("ADP", "Adposition"),
    ("AUX", "Auxiliary Verb"),
    ("CCONJ", "Coordinating Conjunction"),
    ("DET", "Determiner"),
    ("INTJ", "Interjection"),
    ("NOUN", "Noun"),
    ("NUM", "Numeral"),
    ("PART", "Particle"),
    ("PRON", "Pronoun"),
    ("PROPN", "Proper Noun"),
    ("PUNCT", "Punctuation"),
    ("SCONJ", "Subordinating Conjunction"),
    ("SYM", "Symbol"),
    ("VERB", "Verb"),
    ("X", "Other"),
    ("SPACE", "Space"),
]

EXEMPLOS_POS = {
    "pt": {
        "ADJ": "bonito, grande, feliz",
        "ADV": "rapidamente, muito, aqui",
        "ADP": "de, para, com, em",
        "AUX": "ter, haver, ser, estar",
        "CCONJ": "e, ou, mas, porém",
        "DET": "o, a, um, este, meu",
        "INTJ": "ah, oh, ufa, oba",
        "NOUN": "casa, pessoa, amor",
        "NUM": "um, dois, primeiro",
        "PART": "não (em alguns contextos)",
        "PRON": "ele, ela, isso, quem",
        "PROPN": "João, São Paulo, Google",
        "PUNCT": "., !, ?, ;, :",
        "SCONJ": "que, se, quando, porque",
        "SYM": "$, %, @, +",
        "VERB": "correr, ser, pensar",
        "X": "palavras estrangeiras, erros de digitação",
    },
    "en": {
        "ADJ": "beautiful, big, happy",
        "ADV": "quickly, very, here",
        "ADP": "of, to, with, in",
        "AUX": "have, be, will, would",
        "CCONJ": "and, or, but, yet",
        "DET": "the, a, this, my",
        "INTJ": "oh, wow, oops, hey",
        "NOUN": "house, person, love",
        "NUM": "one, two, first",
        "PART": "not, 's, n't",
        "PRON": "he, she, it, who",
        "PROPN": "John, New York, Google",
        "PUNCT": "., !, ?, ;, :",
        "SCONJ": "that, if, when, because",
        "SYM": "$, %, @, +",
        "VERB": "run, be, think",
        "X": "foreign words, typos",
    },
    "fr": {
        "ADJ": "beau, grand, heureux",
        "ADV": "rapidement, très, ici",
        "ADP": "de, à, avec, dans",
        "AUX": "ai, est, était, ont",
        "CCONJ": "et, ou, mais, pourtant",
        "DET": "le, la, un, cette, mon",
        "INTJ": "ah, oh, ouf, bravo",
        "NOUN": "maison, personne, amour",
        "NUM": "un, deux, premier",
        "PART": "ne, pas, -ci",
        "PRON": "il, elle, cela, qui",
        "PROPN": "Marie, Paris, Google",
        "PUNCT": "., !, ?, ;, :",
        "SCONJ": "que, si, quand, parce que",
        "SYM": "$, %, @, +",
        "VERB": "courir, être, penser",
        "X": "mot étranger, faute de frappe",
    },
    "es": {
        "ADJ": "bonito, grande, feliz",
        "ADV": "rápidamente, muy, aquí",
        "ADP": "de, a, con, en",
        "AUX": "he, has, es, había",
        "CCONJ": "y, o, pero, sin embargo",
        "DET": "el, la, un, este, mi",
        "INTJ": "ah, oh, uf, bravo",
        "NOUN": "casa, persona, amor",
        "NUM": "uno, dos, primero",
        "PART": "no, se, -mente",
        "PRON": "él, ella, eso, quién",
        "PROPN": "Juan, Madrid, Google",
        "PUNCT": "., !, ?, ;, :",
        "SCONJ": "que, si, cuando, porque",
        "SYM": "$, %, @, +",
        "VERB": "correr, ser, pensar",
        "X": "palabra extranjera, error tipográfico",
    },
}



def texto_menu(chave):
    return TEXTOS_MENU.get(idioma, TEXTOS_MENU["pt"])[chave]

def alterar_idioma():
    """Abre o modal para selecionar o idioma dos menus."""
    sel_idioma = tk.Toplevel(janela_principal)
    sel_idioma.title("Selecionar Idioma")
    sel_idioma.transient(janela_principal)
    sel_idioma.grab_set()

    

    lbl_idioma = tk2.Label(sel_idioma, text="Selecione o idioma dos menus:")
    lbl_idioma.pack(padx=10, pady=10)

    idiomas_disponiveis = {
        "pt": "Português (Brasil)",
        "en": "English",
        "fr": "Français",
        "es": "Español",
    }
    cmb_idioma = tk2.Combobox(
        sel_idioma,
        values=list(idiomas_disponiveis.values()),
        state="readonly",
        font=("Open Sans", 12),
    )
    cmb_idioma.set(idiomas_disponiveis.get(idioma, idiomas_disponiveis["pt"]))
    cmb_idioma.pack(pady=10)

    def fechar_modal():
        if idioma is None:
            messagebox.showwarning(
                "Seleção necessária",
                "Escolha o idioma da interface para continuar.",
                parent=sel_idioma,
            )
        else:
            sel_idioma.destroy()

    centralizar_modal(sel_idioma)

    sel_idioma.protocol("WM_DELETE_WINDOW", fechar_modal)

    def aplicar_selecao():
        idioma_selecionado = next(
            (codigo for codigo, nome in idiomas_disponiveis.items()
             if nome == cmb_idioma.get()),
            None,
        )
        if idioma_selecionado is None:
            messagebox.showwarning(
                "Seleção necessária",
                "Selecione um idioma antes de aplicar.",
                parent=sel_idioma,
            )
            return

        global idioma
        idioma = idioma_selecionado
        configuracoes_salvas = configuracao.salvar_configuracoes(
            idioma_interface=idioma
        )
        atualizar_menus()
        sel_idioma.destroy()

        if not configuracoes_salvas:
            messagebox.showerror(
                "Erro ao salvar",
                "O idioma foi alterado nesta sessão, mas não foi possível salvar a preferência.",
                parent=janela_principal,
            )

    btn_idioma = tk2.Button(
        sel_idioma,
        text="Aplicar",
        command=aplicar_selecao
    )
    btn_idioma.pack(pady=10)

# Controle do tamanho de exibição

ctrl_tamanho = {
    "Pequeno": 12,
    "Médio": 14,
    "Grande": 16,
    "Muito Grande": 18,
}
tamanho_widgets_salvo = "Médio"
tamanho_texto_salvo = "Médio"

# Variáveis para controle do processamento spaCy
spacy_processado_completo = False
spacy_dados_processados = []


# ===== CLASSE TOOLTIP =====
class Dica:
    """Exibe tooltip ao passar o mouse sobre um widget"""
    
    def __init__(self, widget, texto, atraso=0.5):
        self.widget = widget
        self.texto = texto
        self.atraso = int(atraso * 1000)
        self.janela_dica = None
        self.id_apos = None
        widget.bind("<Enter>", self.agendar)
        widget.bind("<Leave>", self.ocultar_dica)

    def agendar(self, event=None):
        """Agenda exibição da dica após o atraso"""
        self.id_apos = self.widget.after(self.atraso, self.exibir_dica)

    def exibir_dica(self, event=None):
        """Exibe a janela de dica"""
        if self.janela_dica or not self.texto:
            return
        x = self.widget.winfo_rootx() + 20
        y = self.widget.winfo_rooty() + 20
        self.janela_dica = jd = tk.Toplevel(self.widget)
        jd.wm_overrideredirect(True)
        jd.wm_geometry(f"+{x}+{y}")
        etq = tk.Label(
            jd,
            text=self.texto,
            justify="left",
            background="#f8f9fa",
            foreground="#222",
            relief="solid",
            borderwidth=1,
            padx=8, pady=4,
            wraplength=320
        )
        etq.pack(ipadx=1)

    def ocultar_dica(self, event=None):
        """Oculta a janela de dica"""
        if self.id_apos:
            self.widget.after_cancel(self.id_apos)
            self.id_apos = None
        if self.janela_dica:
            self.janela_dica.destroy()
            self.janela_dica = None


# ===== FUNÇÕES UTILITÁRIAS =====
def fechar_programa():
    """Encerra o programa de forma segura"""
    janela_principal.destroy()


def atualizar_config_wiki(agente_usuario, idioma, mostrar_msg=True):
    """Atualiza configurações da Wikipedia API e salva no arquivo"""
    global AGENTE_USUARIO, wiki_idioma, wiki
    
    if idioma:
        wiki_idioma = idioma
    if agente_usuario:
        AGENTE_USUARIO = agente_usuario

    if AGENTE_USUARIO and wiki_idioma:
        wiki = wikipediaapi.Wikipedia(language=wiki_idioma, user_agent=AGENTE_USUARIO)
        configuracao.salvar_configuracoes(wiki_user_agent=AGENTE_USUARIO, wiki_idioma=wiki_idioma)
        if mostrar_msg:
            messagebox.showinfo("Sucesso", f"Configurações atualizadas!\nIdioma: {wiki_idioma}\nUser Agent: {AGENTE_USUARIO}")


def abrir_janela_configurar_wikipedia(
    janela_pai,
    callback_atualizar,
    agente_usuario_atual,
    idioma_atual="pt",
):
    """Abre a janela para configurar o agente de usuário e o idioma da Wikipedia."""
    janela = tk.Toplevel(janela_pai)
    janela.title("Configuração da Wikipedia API")
    janela.transient(janela_pai)
    janela.grab_set()
    janela.lift()
    janela.focus_set()
    centralizar_modal(janela)

    etq_instrucao = tk2.Label(
        janela,
        text="Informe seu agente de usuário para usar a Wikipedia API:\n\nExemplo: Nome (Email)",
        justify="center",
    )
    ent_agente = tk2.Entry(janela, width=30)
    if agente_usuario_atual:
        ent_agente.insert(0, agente_usuario_atual)

    var_idioma = tk.StringVar(value=idioma_atual or "pt")

    def atualizar_idioma():
        callback_atualizar(agente_usuario_atual, var_idioma.get())

    etq_idioma = tk2.Label(janela, text="Selecione o idioma:")
    etq_idioma.pack(padx=10, pady=10)

    etq_agente_atual = tk2.Label(
        janela,
        text=f"Agente de usuário atual: {agente_usuario_atual}",
    )

    frm_rd_idioma = tk2.Frame(janela)
    frm_rd_idioma.pack(padx=10, pady=5)

    for texto, valor in (
        ("Português", "pt"),
        ("Inglês", "en"),
        ("Francês", "fr"),
        ("Espanhol", "es"),
    ):
        tk2.Radiobutton(
            frm_rd_idioma,
            text=texto,
            variable=var_idioma,
            value=valor,
            command=atualizar_idioma,
        ).pack(anchor="w", padx=10, pady=5)

    btn_salvar = tk2.Button(janela, text="Salvar configurações")
    btn_alterar = tk2.Button(janela, text="Alterar agente de usuário")

    def salvar_config():
        agente = ent_agente.get().strip()
        if not agente:
            messagebox.showwarning(
                "Erro",
                "O campo não pode estar vazio!",
                parent=janela,
            )
            return
        if len(agente) < 5:
            messagebox.showwarning(
                "Erro",
                "O campo deve ter no mínimo 5 caracteres!",
                parent=janela,
            )
            return

        callback_atualizar(agente, var_idioma.get())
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

    btn_salvar.config(command=salvar_config)
    btn_alterar.config(command=exibir_entrada_agente)

    if agente_usuario_atual:
        etq_agente_atual.pack(padx=10, pady=5)
        btn_alterar.pack(padx=10, pady=5)
    else:
        etq_instrucao.pack(padx=10, pady=(10, 0))
        ent_agente.pack(padx=10, pady=10)
        btn_salvar.pack(padx=10, pady=10)


def abrir_janela_selecionar_modelo(janela_pai):
    """Abre uma janela para selecionar modelos do ambiente spaCy ou de pastas adicionadas."""
    if not _modulos_nlp_prontos:
        executar_apos_carregamento_nlp(
            lambda: abrir_janela_selecionar_modelo(janela_pai)
        )
        return

    janela = tk.Toplevel(janela_pai)
    janela.title("Selecionar Modelo spaCy")
    janela.transient(janela_pai)
    janela.grab_set()
    janela.lift()
    janela.focus_set()
    centralizar_modal(janela)

    frm_modelos = tk2.Frame(janela)
    frm_modelos.pack(padx=10, pady=10)

    lbl_modelo = tk2.Label(frm_modelos, text="ⓘ", cursor="hand2")
    lbl_modelo.bind(
        "<Button-1>",
        lambda e: messagebox.showinfo(
            "Sobre os modelos",
            "Os modelos são carregados do dispositivo. Para mais informações "
            "sobre os modelos spaCy, consulte a documentação oficial em "
            "spacy.io/models",
            parent=janela,
        ),
    )
    lbl_modelo.pack(side=tk.LEFT, padx=5, pady=5)

    etq_titulo = tk2.Label(frm_modelos, text="Escolha o modelo:")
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
                "Modelo spaCy Transformer",
                "Este modelo termina em 'trf' e usa a arquitetura Transformer, "
                "que costuma processar textos mais lentamente e exigir mais "
                "recursos do que outros modelos spaCy.",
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
                "Seleção vazia",
                "Por favor, selecione um modelo da lista.",
                parent=janela,
            )
            return

        avisar_modelo_transformer()
        modelo_selecionado = identificadores[indice]
        try:
            modelo_carregado = recursos.carregar_modelo_spacy(
                modelo_selecionado
            )
            if not configuracao.salvar_configuracoes(
                spacy_modelo=modelo_selecionado
            ):
                messagebox.showerror(
                    "Erro ao salvar",
                    "O modelo foi carregado, mas não foi possível salvar a seleção.",
                    parent=janela,
                )
                return

            modelo_spacy = modelo_selecionado
            pln_spacy = modelo_carregado
            messagebox.showinfo(
                "Sucesso",
                f"Modelo '{modelos[modelo_selecionado]}' carregado com sucesso!",
                parent=janela,
            )
            janela.destroy()
        except Exception as e:
            messagebox.showerror(
                "Erro",
                f"Não foi possível carregar o modelo "
                f"'{modelos[modelo_selecionado]}':\n{str(e)}",
                parent=janela,
            )

    btn_selecionar = tk2.Button(
        janela,
        text="Selecionar modelo",
        command=selecionar_modelo,
    )
    btn_selecionar.pack(padx=10, pady=10)

    def adicionar_diretorio_modelos():
        global diretorios_modelos_spacy

        selecionado = filedialog.askdirectory(
            parent=janela,
            title="Selecione um diretório com modelos spaCy",
            mustexist=True,
        )
        if not selecionado:
            return

        try:
            caminho = Path(selecionado).expanduser().resolve(strict=True)
        except (OSError, RuntimeError) as erro:
            messagebox.showerror(
                "Diretório inválido",
                f"Não foi possível acessar o diretório selecionado:\n{erro}",
                parent=janela,
            )
            return

        if not caminho.is_dir():
            messagebox.showerror(
                "Diretório inválido",
                "Selecione uma pasta válida.",
                parent=janela,
            )
            return

        caminho_salvo = str(caminho)
        if caminho_salvo in diretorios_modelos_spacy:
            messagebox.showinfo(
                "Diretório já adicionado",
                "Esse diretório já está sendo pesquisado.",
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
                "Erro ao salvar",
                "Não foi possível salvar o diretório no arquivo config.ini.",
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
                "Diretório adicionado",
                "O diretório foi salvo, mas nenhum modelo novo foi encontrado nele.",
                parent=janela,
            )

    btn_adicionar = tk2.Button(
        janela,
        text="Adicionar diretório",
        command=adicionar_diretorio_modelos,
    )
    btn_adicionar.pack(padx=10, pady=10)
    Dica(
        btn_adicionar,
        "Adiciona uma pasta para pesquisar modelos spaCy, inclusive modelos personalizados.",
    )

    atualizar_modelos(modelo_salvo)

def ocultar_etqs_sentimento():
    """Oculta os labels de análise de sentimento"""
    try:
        mc_etq_polaridade.pack_forget()
        mc_etq_subjetividade.pack_forget()
    except NameError:
        pass

def resetar_estado_texto(aba="entrada"):
    """Reseta as transformações para uma aba específica ou para todas."""
    global texto_foi_limpo_entrada, texto_foi_limpo_resumo, texto_foi_limpo_conteudo

    alvos = ("entrada", "resumo", "conteudo") if aba == "todas" else (aba,)
    for alvo in alvos:
        if alvo in estado_transformacoes_texto:
            estado_transformacoes_texto[alvo].clear()

    try:
        if "entrada" in alvos:
            texto_foi_limpo_entrada = False
            texto_btn_limpar.config(text="Limpar Texto", command=limpar_texto)
            texto_btn_limitar.config(text="Limitar Caracteres", command=definir_limites_caracteres)
        if "resumo" in alvos:
            texto_foi_limpo_resumo = False
            wk_btn_limpar_resumo.config(text="Limpar Texto", command=limpar_texto)
            wk_btn_limitar_resumo.config(text="Limitar Caracteres", command=definir_limites_caracteres)
        if "conteudo" in alvos:
            texto_foi_limpo_conteudo = False
            wk_btn_limpar_conteudo.config(text="Limpar Texto", command=limpar_texto)
            wk_btn_limitar_conteudo.config(text="Limitar Caracteres", command=definir_limites_caracteres)
    except NameError:
        pass
    
    # Atualiza estado do radiobutton baseado na aba atual
    atualizar_estado_rd_frases()


def atualizar_estado_rd_frases(event=None):
    """Atualiza o estado do radiobutton 'Tokenizar em frases' baseado na aba/sub-aba ativa"""
    try:
        aba_atual = texto_notebook.select()
        if aba_atual == str(tab_entrada):
            # Aba Entrada
            if texto_foi_limpo_entrada:
                mc_rd_frases.config(state='disabled')
                if tipo_tokenizacao.get() == 2:
                    tipo_tokenizacao.set(1)
                    atualizar_estado_checkbuttons()
            else:
                mc_rd_frases.config(state='normal')
        else:
            # Aba Wikipedia
            sub_aba = wiki_sub_notebook.select()
            if sub_aba == str(tab_resumo):
                if texto_foi_limpo_resumo:
                    mc_rd_frases.config(state='disabled')
                    if tipo_tokenizacao.get() == 2:
                        tipo_tokenizacao.set(1)
                        atualizar_estado_checkbuttons()
                else:
                    mc_rd_frases.config(state='normal')
            else:
                if texto_foi_limpo_conteudo:
                    mc_rd_frases.config(state='disabled')
                    if tipo_tokenizacao.get() == 2:
                        tipo_tokenizacao.set(1)
                        atualizar_estado_checkbuttons()
                else:
                    mc_rd_frases.config(state='normal')
    except NameError:
        pass


def atualizar_contador_texto(event=None):
    """Atualiza o contador de caracteres da aba Entrada"""
    ocultar_etqs_sentimento()
    conteudo = frame_texto.get("1.0", tk.END)
    total_chars = len(conteudo) - 1
    if total_chars > 0:
        texto_etq_contador.config(text=f"Caracteres: {total_chars}")
        if texto_etq_contador.winfo_manager() != "pack":
            texto_etq_contador.pack(side=tk.BOTTOM, padx=5, pady=2)
    else:
        texto_etq_contador.pack_forget()
    
    # Reseta os botões quando o texto é alterado pelo usuário (via KeyRelease)
    if event and event.type.name == 'KeyRelease':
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

    total_caracteres = f"{len(texto):,}".replace(",", ".")
    messagebox.showwarning(
        "Limite de caracteres do spaCy",
        "O spaCy tem um limite padrão de 1.000.000 de caracteres por texto. "
        f"O texto atual contém {total_caracteres} caracteres; reduza o texto "
        "para continuar.",
        parent=janela_principal,
    )
    return True


def _escrever_texto_widget(widget, conteudo):
    estava_desabilitado = widget.cget("state") == "disabled"
    if estava_desabilitado:
        widget.config(state="normal")
    widget.delete("1.0", tk.END)
    widget.insert("1.0", conteudo)
    if estava_desabilitado:
        widget.config(state="disabled")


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
    botao_limpeza.config(
        text="Remover Limpeza" if limpeza_ativa else "Limpar Texto",
        command=(
            (lambda alvo=alvo: restaurar_texto(alvo))
            if limpeza_ativa
            else limpar_texto
        ),
    )
    botao_limite.config(
        text="Texto Original" if limite_ativo else "Limitar Caracteres",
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
        (i for i in range(len(operacoes) - 1, -1, -1) if operacoes[i][0] == tipo),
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
            "Texto vazio",
            "Não há texto para definir limites.",
            parent=janela_principal,
        )
        return

    modal = tk.Toplevel(janela_principal)
    modal.title("Limitar Caracteres")
    modal.transient(janela_principal)
    modal.grab_set()

    total_caracteres = len(conteudo)
    tk2.Label(
        modal,
        text=f"Caractere inicial (1 a {total_caracteres}; vazio = início):",
    ).pack(anchor="w", padx=12, pady=(12, 4))
    entrada_inicio = tk2.Entry(modal)
    entrada_inicio.pack(fill="x", padx=12)

    tk2.Label(
        modal,
        text=f"Caractere final (1 a {total_caracteres}; vazio = fim):",
    ).pack(anchor="w", padx=12, pady=(10, 4))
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
                "Valor inválido",
                "Informe números inteiros ou deixe o campo vazio.",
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
                "Intervalo inválido",
                f"Informe um intervalo válido entre 1 e {total_caracteres}.",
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

    tk2.Button(botoes, text="Aplicar", command=aplicar_limites).pack(
        side="left", padx=(0, 6)
    )
    tk2.Button(botoes, text="Cancelar", command=modal.destroy).pack(side="left")
    centralizar_modal(modal)


def resetar_limites(alvo=None):
    """Restaura o conteúdo anterior à limitação de caracteres."""
    if alvo is None:
        alvo, _ = _alvo_texto_ativo()
    _restaurar_transformacao(alvo, "limite")


def atualizar_contador_wk(event=None):
    """Atualiza o contador de caracteres da sub-aba ativa da Wikipedia."""
    ocultar_etqs_sentimento()
    nome = wiki_sub_notebook.tab(wiki_sub_notebook.select(), "text")

    if nome == "Resumo":
        conteudo = wk_text_resumo.get("1.0", "end-1c")
    elif nome == "Conteúdo":
        conteudo = wk_text_conteudo.get("1.0", "end-1c")
    else:
        wk_etq_contador.pack_forget()
        return

    total_chars = len(conteudo)
    if total_chars > 0:
        wk_etq_contador.config(text=f"Caracteres: {total_chars}")
        wk_etq_contador.pack(padx=5, pady=2)
    else:
        wk_etq_contador.pack_forget()



def abrir_arquivo():
    """Abre arquivo de texto e carrega na aba Entrada"""
    caminho = filedialog.askopenfilename(
        title="Selecione um arquivo de texto",
        filetypes=[("Arquivo de texto", "*.txt")],
        parent=janela_principal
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
        messagebox.showerror("Erro ao abrir", f"Não foi possível abrir o arquivo:\n{e}")
        return

    texto_notebook.select(tab_entrada)
    resetar_estado_texto("entrada")
    frame_texto.delete("1.0", tk.END)
    frame_texto.insert(tk.END, conteudo)
    atualizar_contador_texto()


def configurar_tabs_spacy(conteudo):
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

    tem_coluna_ner = linhas[0][-1] == "Entidade nomeada (IOB)"

    intervalo = spacy_text.winfo_fpixels("90p")
    posicao = 0
    tabs = []
    for largura in larguras_colunas[:-1]:
        posicao += largura + intervalo
        tabs.append(round(posicao))

    if tem_coluna_ner:
        posicao_final = round(posicao + larguras_colunas[-1] + 1)
        tabs.append(posicao_final)
        conteudo = "\n".join(
            "\t".join(linha) + "\t" for linha in linhas
        )

    spacy_text.configure(tabs=tuple(tabs))
    largura_conteudo = (
        posicao_final
        if tem_coluna_ner
        else posicao + larguras_colunas[-1]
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
            side=tk.RIGHT, fill=tk.Y, before=spacy_text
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
        xscrollcommand=(
            atualizar_scrollbar_x_spacy if ativa else ""
        ),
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
                    side=tk.BOTTOM, fill=tk.X, before=spacy_text
                )
            atualizar_scrollbar_x_spacy(*spacy_text.xview())
        elif spacy_scrollbar_x.winfo_manager() == "pack":
            spacy_scrollbar_x.pack_forget()

    spacy_text.after_idle(mostrar_scrollbar_horizontal)


def processar_tokenizacao(forcar_tokenizacao_simples=False):
    """Tokeniza o texto com NLTK e spaCy, exibindo os resultados
    
    Args:
        forcar_tokenizacao_simples: Se True, ignora opções avançadas do spaCy
    """
    global spacy_processado_completo, spacy_dados_processados

    if not _modulos_nlp_prontos:
        executar_apos_carregamento_nlp(
            lambda: processar_tokenizacao(forcar_tokenizacao_simples)
        )
        return

    assert ferramentas_nltk is not None
    assert ferramentas_spacy is not None
    if forcar_tokenizacao_simples and (
        spacy_text.cget("wrap") == tk.NONE
        or spacy_scrollbar_x_overflow
    ):
        spacy_text.configure(wrap=tk.WORD)
        spacy_text.xview_moveto(0)
    
    if pln_spacy is None:
        messagebox.showwarning(
            "Modelo não carregado",
            "É necessário selecionar um modelo spaCy no menu Configurações antes de tokenizar.",
            parent=janela_principal
        )
        return
    
    _, widget_texto = _alvo_texto_ativo()
    texto = widget_texto.get("1.0", tk.END).strip()
    
    if not texto:
        messagebox.showwarning("Texto vazio", "Não há texto para processar. Insira um texto ou busque na Wikipedia.", parent=janela_principal)
        return

    if _avisar_limite_spacy(texto):
        return
    
    erros = []
    total_nltk = 0
    total_spacy = 0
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
        if tipo_tokenizacao.get() == 2:
            idioma_nltk = idioma_stopwords.get()
            if idioma_nltk not in {'english', 'portuguese', 'french', 'spanish'}:
                idioma_nltk = 'portuguese'
            tokens_nltk = ferramentas_nltk.tokenizar_sentencas(texto, idioma_nltk)
        else:
            tokens_nltk = ferramentas_nltk.tokenizar_texto(texto)
            
            if incluir_stopwords.get():
                tokens_nltk = ferramentas_spacy.remover_stopwords(
                    tokens_nltk,
                    idioma_stopwords.get(),
                    pln,
                    stopwords_personalizadas,
                )
            
            if tokenizar_types.get():
                tokens_nltk = ferramentas_nltk.obter_types(
                    tokens_nltk,
                    case_sensitive=types_case_sensitive.get(),
                )
        
        # Formata tokens: por linha ou separados por vírgula
        if tokenizar_linhas.get():
            resultado_nltk = "\n".join(tokens_nltk)
        else:
            resultado_nltk = ferramentas_nltk.formatar_tokens_para_exibicao(tokens_nltk)
        total_nltk = len(tokens_nltk)
        
        nltk_text.config(state='normal')
        nltk_text.delete("1.0", tk.END)
        nltk_text.insert(tk.END, resultado_nltk)
        nltk_text.config(state='disabled')
        
        nltk_etq_total.config(text=f"Total de tokens: {total_nltk}")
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

    # Processamento com spaCy
    try:
        if modo_frases and usar_entidades_nomeadas:
            dados_sentencas = ferramentas_spacy.processar_sentencas_com_entidades(
                texto, pln
            )
            spacy_processado_completo = True
            spacy_dados_processados = dados_sentencas
            linhas = []
            for dado in dados_sentencas:
                entidades = dado["entidades_nomeadas"] or "Nenhuma"
                linhas.extend((
                    f"Frase: {dado['sentenca']}",
                    f"Entidades nomeadas: {entidades}",
                    "",
                ))
            resultado_spacy = "\n".join(linhas).rstrip()
            total_spacy = len(dados_sentencas)
        elif any((
            usar_lematizacao,
            usar_etiquetagem,
            usar_morfologia,
            usar_entidades_nomeadas,
        )):
            spacy_processado_completo = True
            dados = ferramentas_spacy.processar_completo(
                texto, pln,
                lematizar=usar_lematizacao,
                etiquetar=usar_etiquetagem,
                morfologia=usar_morfologia,
                entidades_nomeadas=usar_entidades_nomeadas,
            )
            if incluir_stopwords.get():
                palavras_vazias = ferramentas_spacy.obter_stopwords(
                    idioma_stopwords.get(),
                    pln,
                    stopwords_personalizadas,
                )
                dados = [
                    item for item in dados
                    if item[0].casefold() not in palavras_vazias
                ]
            if tokenizar_types.get():
                dados = ferramentas_spacy.obter_types_processados(
                    dados,
                    case_sensitive=types_case_sensitive.get(),
                )

            # Armazena dados estruturados para salvar em CSV/JSON
            spacy_dados_processados = []
            for item in dados:
                dado = {"token": item[0]}
                idx = 1
                if usar_lematizacao:
                    dado["lema"] = item[idx]
                    idx += 1
                if usar_etiquetagem:
                    dado["POS tag"] = item[idx]
                    idx += 1
                if usar_morfologia:
                    dado["Morfologia"] = item[idx]
                    idx += 1
                if usar_entidades_nomeadas:
                    dado["Entidade nomeada (IOB)"] = item[idx]
                spacy_dados_processados.append(dado)
            
            resultado_spacy = ferramentas_spacy.formatar_processamento_completo(
                dados,
                lematizar=usar_lematizacao,
                etiquetar=usar_etiquetagem,
                morfologia=usar_morfologia,
                entidades_nomeadas=usar_entidades_nomeadas,
            )
            total_spacy = len(dados)
        else:
            spacy_processado_completo = False
            spacy_dados_processados = []
            if modo_frases:
                tokens_spacy = ferramentas_spacy.tokenizar_sentencas(texto, pln)
            else:
                tokens_spacy = ferramentas_spacy.tokenizar_texto(texto, pln)

                if incluir_stopwords.get():
                    tokens_spacy = ferramentas_spacy.remover_stopwords(
                        tokens_spacy,
                        idioma_stopwords.get(),
                        pln,
                        stopwords_personalizadas,
                    )

                if tokenizar_types.get():
                    tokens_spacy = ferramentas_spacy.obter_types(
                        tokens_spacy,
                        case_sensitive=types_case_sensitive.get(),
                    )
            
            # Formata tokens: por linha ou separados por vírgula
            if tokenizar_linhas.get():
                resultado_spacy = "\n".join(tokens_spacy)
            else:
                resultado_spacy = ferramentas_spacy.formatar_tokens_para_exibicao(tokens_spacy)
            total_spacy = len(tokens_spacy)
        
        opcoes_spacy_ativas = opcoes_spacy_selecionadas()
        permitir_expansao_horizontal = (
            opcoes_spacy_ativas
            and not modo_frases
            and not forcar_tokenizacao_simples
        )
        spacy_text.config(
            wrap=(
                tk.NONE
                if permitir_expansao_horizontal
                else tk.WORD
            )
        )
        resultado_spacy, largura_conteudo = configurar_tabs_spacy(
            resultado_spacy
        )
        spacy_text.config(state='normal')
        spacy_text.delete("1.0", tk.END)
        spacy_text.insert(tk.END, resultado_spacy)
        for numero_linha, linha in enumerate(
            resultado_spacy.splitlines(), start=1
        ):
            if linha.startswith("Token\t"):
                spacy_text.tag_add(
                    "spacy_header",
                    f"{numero_linha}.0",
                    f"{numero_linha}.end",
                )
            else:
                for rotulo in (
                    "Frase:",
                    "Entidades nomeadas:",
                ):
                    if linha.startswith(rotulo):
                        spacy_text.tag_add(
                            "spacy_header",
                            f"{numero_linha}.0",
                            f"{numero_linha}.{len(rotulo)}",
                        )
                        break
        spacy_text.config(state='disabled')
        configurar_scrollbars_spacy(
            permitir_expansao_horizontal,
            largura_conteudo,
        )
        spacy_text.xview_moveto(0)
        
        total_label = "frases" if modo_frases else "tokens"
        spacy_etq_total.config(text=f"Total de {total_label}: {total_spacy}")
        spacy_etq_total.pack(
            side=tk.BOTTOM,
            padx=5,
            pady=5,
            before=spacy_resultado_frame,
        )
        
    except Exception as e:
        erros.append(f"spaCy: {str(e)}")
    
    if erros:
        messagebox.showwarning("Aviso", "Erros durante o processamento:\n" + "\n".join(erros), parent=janela_principal)
    else:
        # Monta mensagem baseada nas opções usadas
        if forcar_tokenizacao_simples:
            msg = "Tokenização realizada com sucesso em NLTK e spaCy!"
        else:
            operacoes = []
            if usar_lematizacao:
                operacoes.append("lematização")
            if usar_etiquetagem:
                operacoes.append(
                    "etiquetagem morfossintática por frase"
                    if modo_frases
                    else "etiquetagem morfossintática"
                )
            if usar_morfologia:
                operacoes.append("morfologia")
            if usar_entidades_nomeadas:
                operacoes.append(
                    "entidades nomeadas por frase"
                    if modo_frases
                    else "entidades nomeadas"
                )
            if operacoes:
                msg = f"Processamento realizado com sucesso!\n\nOperações: {', '.join(operacoes)}"
            else:
                msg = "Tokenização realizada com sucesso em NLTK e spaCy!"
        messagebox.showinfo("Sucesso", msg, parent=janela_principal)


def analisar_sentimento():
    """Analisa o sentimento do texto usando spacytextblob"""
    if not _modulos_nlp_prontos:
        executar_apos_carregamento_nlp(analisar_sentimento)
        return

    assert ferramentas_spacy is not None

    if pln_spacy is None:
        messagebox.showwarning(
            "Modelo não carregado",
            "É necessário selecionar um modelo spaCy no menu Configurações antes de analisar sentimento.",
            parent=janela_principal
        )
        return
    
    _, widget_texto = _alvo_texto_ativo()
    texto = widget_texto.get("1.0", tk.END).strip()
    
    if not texto:
        messagebox.showwarning("Texto vazio", "Não há texto para analisar. Insira um texto ou busque na Wikipedia.", parent=janela_principal)
        return

    if _avisar_limite_spacy(texto):
        return
    
    try:
        pln = pln_spacy
        resultado = ferramentas_spacy.analisar_sentimento(texto, pln)
        polaridade = resultado['polaridade']
        subjetividade = resultado['subjetividade']
        
        mc_etq_polaridade.config(text=f"Polaridade: {polaridade} {'(Positivo)' if polaridade > 0.1 else '(Negativo)' if polaridade < -0.1 else '(Neutro)'}")
        mc_etq_subjetividade.config(text=f"Subjetividade: {subjetividade}")
        
        mc_frame_tokenizacao.pack_forget()
        mc_btn_tokenizar.pack_forget()
        mc_etq_polaridade.pack(padx=5, pady=5)
        mc_etq_subjetividade.pack(padx=5, pady=5)
        mc_frame_tokenizacao.pack(pady=10)
        mc_btn_tokenizar.pack(pady=10)

    except Exception as e:
        messagebox.showerror("Erro", f"Erro na análise de sentimento: {str(e)}", parent=janela_principal)


def carregar_texto_corpus(texto, corpus_nome, arquivo):
    """Callback para carregar texto de corpus no widget Text"""
    texto_notebook.select(tab_entrada)
    resetar_estado_texto("entrada")
    frame_texto.delete("1.0", tk.END)
    frame_texto.insert(tk.END, texto)
    atualizar_contador_texto()
    
    messagebox.showinfo("Corpus carregado", f"Texto carregado com sucesso!\n\nCorpus: {corpus_nome}\nArquivo: {arquivo}", parent=janela_principal)


def abrir_seletor_corpora(event=None):
    if not _modulos_nlp_prontos:
        executar_apos_carregamento_nlp(abrir_seletor_corpora)
        return

    assert ferramentas_nltk is not None
    ferramentas_nltk.janela_selecionar_corpora(
        janela_principal,
        carregar_texto_corpus,
        ctrl_tamanho[tamanho_widgets_salvo],
        ctrl_tamanho[tamanho_texto_salvo],
    )



def exibir_pos_tags():
    """Exibe abas explicativas dos campos produzidos pelo spaCy."""
    idioma_pos = idioma if idioma in TEXTOS_POS_MODAL else "pt"
    textos = TEXTOS_POS_MODAL[idioma_pos]
    exemplos = EXEMPLOS_POS[idioma_pos]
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
    janela_tags.title(textos["titulo_janela"])

    dimensionar_modal(janela_tags)
    janela_tags.transient(janela_tags.master)
    janela_tags.grab_set()
    janela_tags.lift()
    janela_tags.focus_set()
    centralizar_modal(janela_tags)

    # Frame principal
    frame = tk2.Frame(janela_tags)
    frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    # Título
    titulo = tk2.Label(
        frame,
        text=textos["titulo_geral"],
        font=("Open Sans", ctrl_tamanho[tamanho_widgets_salvo], "bold")
    )
    titulo.pack(pady=(0, 10))
    
    descricao = tk2.Label(
        frame,
        text=textos["descricao_geral"],
        font=("Open Sans", ctrl_tamanho[tamanho_widgets_salvo])
    )
    descricao.pack(pady=(0, 10))

    notebook = tk2.Notebook(frame)
    notebook.pack(fill=tk.BOTH, expand=True)

    def criar_aba_texto(rotulo):
        aba = tk2.Frame(notebook)
        notebook.add(aba, text=rotulo)
        frame_scroll = tk2.Frame(aba)
        frame_scroll.pack(fill=tk.BOTH, expand=True)
        scrollbar = tk2.Scrollbar(frame_scroll)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        area_texto = tk.Text(
            frame_scroll,
            wrap=tk.WORD,
            yscrollcommand=scrollbar.set,
            font=("Open Sans", ctrl_tamanho[tamanho_texto_salvo]),
        )
        area_texto.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=area_texto.yview)
        area_texto.tag_configure(
            "bold",
            font=("Open Sans", ctrl_tamanho[tamanho_texto_salvo], "bold"),
        )
        return area_texto

    texto_token_lema = criar_aba_texto(textos["abas"][0])
    texto_token_lema.insert(
        tk.END,
        "Token: unidade identificada pelo tokenizador; pode ser uma palavra, "
        "parte de palavra ou sinal de pontuação. Os espaços não aparecem na "
        "tabela de processamento completo.\n\n"
        "Lema: forma-base atribuída pelo modelo. Por exemplo, formas como "
        "\"trabalha\" podem ser reduzidas a \"trabalhar\". A análise depende "
        "do idioma e do modelo selecionado.\n\n",
    )
    texto_token_lema.insert(tk.END, "Exemplo produzido pelo modelo ativo\n", "bold")
    if pln is None:
        texto_token_lema.insert(
            tk.END,
            "Nenhum modelo spaCy está carregado. Exemplo ilustrativo: "
            "\"Casas bonitas!\" pode ser tokenizado como \"Casas\", "
            "\"bonitas\" e \"!\", com lemas \"casa\", \"bonito\" e \"!\".\n",
        )
    else:
        texto_token_lema.insert(tk.END, f"Modelo: {nome_modelo}\n")
        texto_token_lema.insert(
            tk.END,
            "Token | Lema | POS | Morph | Entidade nomeada (IOB)\n",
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
                f"{token.pos_ or '(vazio)'} | "
                f"{str(token.morph) or '(vazio)'} | {entidade}\n"
            )
            texto_token_lema.insert(tk.END, linha)

    texto_pos = criar_aba_texto(textos["abas"][1])
    texto_pos.insert(tk.END, textos["titulo"] + "\n", "bold")
    texto_pos.insert(tk.END, textos["descricao"] + "\n\n")
    texto_pos.insert(
        tk.END,
        "As categorias abaixo são as etiquetas universais POS. Um modelo "
        "pode não atribuir todas elas; SPACE é listado, mas espaços são "
        "ignorados na tabela de processamento completo.\n\n",
    )
    for (tag, nome_en), (nome_tag, descricao_tag) in zip(
        POS_TAGS, textos["tags"]
    ):
        texto_pos.insert(tk.END, f"{tag}: ", "bold")
        nome_exibido = nome_tag if idioma == "en" else f"{nome_tag} ({nome_en})"
        texto_pos.insert(tk.END, f"{nome_exibido}\n")
        texto_pos.insert(tk.END, f"    {descricao_tag}\n")
        if tag in exemplos:
            texto_pos.insert(
                tk.END,
                f"    {textos['exemplo']} {exemplos[tag]}\n",
            )
        texto_pos.insert(tk.END, "\n")

    descricoes_morfologia = {
        "AdvType": "tipo de advérbio",
        "Case": "caso gramatical",
        "Definite": "definição (definido ou indefinido)",
        "Degree": "grau de comparação",
        "Foreign": "indicação de palavra estrangeira",
        "Gender": "gênero gramatical",
        "Mood": "modo verbal",
        "NumForm": "forma de representação do número",
        "NumType": "tipo de numeral",
        "Number": "número gramatical",
        "Number[psor]": "número gramatical do possuidor",
        "Person": "pessoa gramatical",
        "Polarity": "polaridade, como afirmação ou negação",
        "Polite": "forma de tratamento polida",
        "Poss": "indicação de posse",
        "PrepCase": "forma/caso da preposição",
        "PronType": "tipo de pronome ou determinante",
        "PunctSide": "posição de abertura ou fechamento da pontuação",
        "PunctType": "tipo de sinal de pontuação",
        "Reflex": "indicação de forma reflexiva",
        "Tense": "tempo verbal",
        "Typo": "indicação de forma reconhecida como erro tipográfico",
        "VerbForm": "forma verbal",
        "Voice": "voz verbal",
    }
    texto_morfologia = criar_aba_texto(textos["abas"][2])
    texto_morfologia.insert(
        tk.END,
        "Morph é uma lista de atributos morfossintáticos no formato "
        "atributo=valor, separados por |. Por exemplo, "
        "Gender=Fem|Number=Sing indica gênero feminino e número singular. "
        "Um campo vazio significa que o modelo não forneceu atributos para "
        "aquele token.\n\n",
    )
    if nome_modelo:
        texto_morfologia.insert(tk.END, f"Valores disponíveis em {nome_modelo}:\n\n", "bold")
    if valores_morfologia:
        for nome, valores in sorted(valores_morfologia.items()):
            descricao_atributo = descricoes_morfologia.get(
                nome,
                "atributo morfológico definido pelo modelo",
            )
            texto_morfologia.insert(tk.END, f"{nome}: ", "bold")
            texto_morfologia.insert(
                tk.END,
                f"{descricao_atributo}. Valores: {', '.join(sorted(valores))}.\n",
            )
    elif pln is None:
        texto_morfologia.insert(
            tk.END,
            "Carregue um modelo para consultar os atributos e valores "
            "específicos dele. Exemplos comuns são Gender=Fem, Number=Sing, "
            "Tense=Pres e VerbForm=Fin.\n",
        )
    else:
        texto_morfologia.insert(
            tk.END,
            "O modelo ativo não disponibiliza um inventário de atributos "
            "morfológicos.\n",
        )

    descricoes_entidades = {
        "CARDINAL": ("número cardinal", "three"),
        "DATE": ("data ou período", "Monday"),
        "EVENT": ("evento", "Olympics"),
        "FAC": ("instalação ou estrutura", "Golden Gate Bridge"),
        "GPE": ("localidade geopolítica", "New York"),
        "LANGUAGE": ("idioma", "English"),
        "LAW": ("lei ou documento jurídico", "Civil Rights Act"),
        "LOC": ("localização", "Brasília"),
        "MISC": ("categoria diversa definida pelo modelo", "rótulo do modelo"),
        "MONEY": ("valor monetário", "$5"),
        "NORP": ("nacionalidade, grupo religioso ou político", "Canadians"),
        "ORDINAL": ("número ordinal", "first"),
        "ORG": ("organização", "Microsoft"),
        "PERCENT": ("porcentagem", "10%"),
        "PER": ("pessoa", "Maria Silva"),
        "PERSON": ("pessoa", "Barack Obama"),
        "PRODUCT": ("produto", "iPhone"),
        "QUANTITY": ("quantidade ou medida", "5 km"),
        "TIME": ("horário ou período de tempo", "8 pm"),
        "WORK_OF_ART": ("obra artística", "Hamlet"),
    }
    texto_entidades = criar_aba_texto(textos["abas"][3])
    texto_entidades.insert(
        tk.END,
        "Tipos de entidade são as categorias que o modelo atribui às "
        "entidades nomeadas, como PER (pessoa), ORG (organização) e LOC "
        "(local). A lista abaixo mostra os tipos reconhecidos pelo modelo "
        "ativo e exemplos ilustrativos.\n\n",
    )
    if rotulos_entidades:
        for rotulo in sorted(rotulos_entidades):
            descricao_rotulo, exemplo_rotulo = descricoes_entidades.get(
                rotulo,
                ("categoria definida pelo modelo", "exemplo depende do texto"),
            )
            texto_entidades.insert(tk.END, f"{rotulo}: ", "bold")
            texto_entidades.insert(
                tk.END,
                f"{descricao_rotulo}; exemplo: {exemplo_rotulo}.\n",
            )
    elif pln is None:
        texto_entidades.insert(
            tk.END,
            "Nenhum modelo está carregado para listar seus rótulos. Exemplos "
            "comuns são PER/PERSON (pessoa), ORG (organização), LOC (local) "
            "e GPE (localidade geopolítica).\n",
        )
    else:
        texto_entidades.insert(
            tk.END,
            "O modelo ativo não disponibiliza rótulos de entidades nomeadas.\n",
        )
    texto_entidades.insert(
        tk.END,
        "\nIOB marca a posição de cada token na entidade:\n"
        "B = primeiro token da entidade (ex.: B-PER);\n"
        "I = token seguinte da mesma entidade (ex.: I-PER);\n"
        "O = token fora de uma entidade reconhecida.\n\n"
        "Na coluna, a marca IOB aparece junto ao tipo de entidade: B-PER "
        "indica o primeiro token de uma entidade do tipo pessoa; I-ORG "
        "indica um token que dá continuidade a uma entidade do tipo "
        "organização; O indica que o token não pertence a uma entidade "
        "reconhecida.",
    )

    for area_texto in (
        texto_token_lema,
        texto_pos,
        texto_morfologia,
        texto_entidades,
    ):
        area_texto.config(state="disabled")
    
    # Botão fechar
    btn_fechar = tk2.Button(frame, text=textos["fechar"], command=janela_tags.destroy)
    btn_fechar.pack(pady=10)


def wk_buscar():
    """Busca página na Wikipedia e exibe resumo e conteúdo"""
    global AGENTE_USUARIO, wiki_idioma
    
    if not AGENTE_USUARIO or not wiki_idioma:
        messagebox.showwarning("Configuração necessária", "É preciso configurar a API da Wikipedia no menu Configurações!")
        return
    
    if not wk_ent_busca.get().strip():
        messagebox.showwarning("Campo vazio", "Por favor, digite o título da página da Wikipedia!")
        return
    
    try:
        page = wiki.page(wk_ent_busca.get())
        
        if not page.exists():
            messagebox.showwarning("Página não encontrada", f"A página '{wk_ent_busca.get()}' não foi encontrada na Wikipedia!")
            return
        
        wk_text_resumo.config(state='normal')
        wk_text_resumo.delete('1.0', tk.END)
        wk_text_resumo.insert(tk.END, page.summary)
        wk_text_resumo.config(state='disabled')
        wk_ent_fonte.config(state='normal')
        wk_ent_fonte.delete(0, tk.END)
        wk_ent_fonte.insert(tk.END, page.fullurl)
        wk_ent_fonte.config(state='readonly')
        
        wk_text_conteudo.config(state='normal')
        wk_text_conteudo.delete('1.0', tk.END)
        wk_text_conteudo.insert(tk.END, page.text)
        wk_text_conteudo.config(state='disabled')
        
        atualizar_contador_wk()
        
        # Reseta os botões da Wikipedia ao buscar novo conteúdo
        resetar_estado_texto("resumo")
        resetar_estado_texto("conteudo")
    except Exception as e:
        messagebox.showerror("Erro", f"Ocorreu um erro ao buscar a página:\n{str(e)}")


# === INICIALIZAÇÃO DA JANELA PRINCIPAL ===
try:
    janela_principal = tb.Window(themename="cosmo")
except Exception:
    janela_principal = tk.Tk()
    messagebox.showinfo("Aviso", "O tema não pode ser carregado. Verifique se possui o pacote 'ttkbootstrap' instalado.\n\n Inicializando com o tkinter padrão")

janela_principal.title("LinGUI")
estilo = tk2.Style(janela_principal)
estilo.configure(".")
centralizar_janela_p(janela_principal, 0.8)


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
        janela_principal.title("LinGUI")
        messagebox.showerror(
            "Erro ao carregar recursos de PLN",
            f"Não foi possível carregar os módulos de processamento:\n{erro}",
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
                "Erro ao carregar modelo spaCy",
                f"Não foi possível carregar o modelo '{modelo_spacy}':\n{erro}",
                parent=janela_principal,
            )

    _carregamento_nlp_ativo = False
    janela_principal.title("LinGUI")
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
    janela_principal.title("LinGUI - carregando recursos de PLN...")
    janela_principal.after_idle(_carregar_modulos_nlp)


def carregar_configuracoes_salvas():
    """Carrega as configurações salvas e aplica ao programa"""
    global AGENTE_USUARIO, wiki_idioma, wiki, idioma
    global tamanho_widgets_salvo, tamanho_texto_salvo
    global modelo_spacy, pln_spacy
    global diretorios_modelos_spacy
    
    config = configuracao.carregar_configuracoes()
    
    if config['wiki_user_agent']:
        AGENTE_USUARIO = config['wiki_user_agent']
    if config['wiki_idioma']:
        wiki_idioma = config['wiki_idioma']
    idioma_salvo = config.get('idioma_interface')
    idioma = (
        idioma_salvo
        if idioma_salvo is None or idioma_salvo in TEXTOS_MENU
        else "pt"
    )
    tamanho_widgets_salvo = config.get('tamanho_widgets', 'Médio')
    if tamanho_widgets_salvo not in ctrl_tamanho:
        tamanho_widgets_salvo = 'Médio'
    tamanho_texto_salvo = config.get('tamanho_texto', 'Médio')
    if tamanho_texto_salvo not in ctrl_tamanho:
        tamanho_texto_salvo = 'Médio'
    
    if AGENTE_USUARIO and wiki_idioma:
        wiki = wikipediaapi.Wikipedia(language=wiki_idioma, user_agent=AGENTE_USUARIO)
    
    modelo_spacy = config['spacy_modelo'] or None
    diretorios_modelos_spacy = config.get(
        'spacy_diretorios_modelos',
        [],
    )


carregar_configuracoes_salvas()

def brlg_y(elemento=None):
    barra_rlg = tk2.Scrollbar(elemento.master, orient="vertical", command=elemento.yview)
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
            size=tamanho_widgets
        )
    for fonte_nome in ("TkTextFont", "TkFixedFont"):
        tkfont.nametofont(fonte_nome).configure(
            family="Open Sans",
            size=tamanho_texto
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


def modal_tamanho ():
    """Exibe janela modal para configurar tamanho do texto de exibição"""

    def aplicar_tamanho():
        global tamanho_widgets_salvo, tamanho_texto_salvo

        opcao_widgets = cb_tmn_wdgts.get()
        opcao_texto = cb_tmn_txt.get()

        if not opcao_widgets or not opcao_texto:
            messagebox.showwarning(
                "Seleção necessária",
                "Selecione os dois tamanhos antes de aplicar.",
                parent=janela_modal,
            )
            return

        tamanho_widgets = ctrl_tamanho[opcao_widgets]
        tamanho_texto = ctrl_tamanho[opcao_texto]
        tamanho_widgets_salvo = opcao_widgets
        tamanho_texto_salvo = opcao_texto
        aplicar_tamanhos_fontes(tamanho_widgets, tamanho_texto)

        configuracoes_salvas = configuracao.salvar_configuracoes(
            tamanho_widgets=opcao_widgets,
            tamanho_texto=opcao_texto,
        )
        if not configuracoes_salvas:
            messagebox.showerror(
                "Erro ao salvar",
                "Os tamanhos foram aplicados nesta sessão, mas não foi possível salvar as preferências.",
                parent=janela_modal,
            )

        janela_modal.destroy()

    janela_modal = tk.Toplevel(janela_principal)
    janela_modal.title("Configurar Tamanho do Texto de Exibição")
    janela_modal.transient(janela_principal)
    janela_modal.grab_set()
    janela_modal.focus_set()

    lbl_tamanho = tk2.Label(janela_modal, text="Selecione o tamanho dos elementos de exibição:")
    lbl_tamanho.pack(padx=10, pady=10)

    cb_tmn_wdgts = tk2.Combobox(janela_modal, values=list(ctrl_tamanho.keys()), state="readonly")
    cb_tmn_wdgts.pack(padx=10, pady=10)
    cb_tmn_wdgts.set(tamanho_widgets_salvo)

    lbl_tmn_txt = tk2.Label(janela_modal, text="Selecione o tamanho do texto de exibição:")
    lbl_tmn_txt.pack(padx=10, pady=10)

    cb_tmn_txt = tk2.Combobox(janela_modal, values=list(ctrl_tamanho.keys()), state="readonly")
    cb_tmn_txt.pack(padx=10, pady=10)
    cb_tmn_txt.set(tamanho_texto_salvo)
    #
    btn_aplicar = tk2.Button(janela_modal, text="Aplicar", command=aplicar_tamanho)
    btn_aplicar.pack(pady=10)

    centralizar_modal(janela_modal)

# === BARRA DE MENU ===
barra_menu = tk.Menu(janela_principal)
janela_principal.config(menu=barra_menu)

def atualizar_menus():
    barra_menu.entryconfigure(0, label=texto_menu("arquivo"))
    barra_menu.entryconfigure(1, label=texto_menu("corpora"))
    barra_menu.entryconfigure(2, label=texto_menu("configuracoes"))
    barra_menu.entryconfigure(3, label=texto_menu("ajuda"))

    menu_arquivo.entryconfigure(0, label=texto_menu("abrir_arquivo"))
    menu_arquivo.entryconfigure(2, label=texto_menu("sair"))
    menu_corpora.entryconfigure(0, label=texto_menu("selecionar_corpus"))
    menu_config.entryconfigure(0, label=texto_menu("configurar_wikipedia"))
    menu_config.entryconfigure(1, label=texto_menu("selecionar_modelo_spacy"))
    menu_config.entryconfigure(2, label=texto_menu("tamanho_texto"))
    menu_config.entryconfigure(3, label=texto_menu("alterar_idioma"))
    menu_ajuda.entryconfigure(0, label=texto_menu("etiquetas_pos"))
    menu_ajuda.entryconfigure(1, label=texto_menu("sobre"))

menu_arquivo = tk.Menu(barra_menu, tearoff=0)
menu_arquivo.add_command(label=texto_menu("abrir_arquivo"), accelerator="Ctrl+O", command=abrir_arquivo)
janela_principal.bind("<Control-o>", lambda event: abrir_arquivo())
menu_arquivo.add_separator()
menu_arquivo.add_command(label=texto_menu("sair"), accelerator="Alt+F4", command=fechar_programa)
barra_menu.add_cascade(label=texto_menu("arquivo"), menu=menu_arquivo, underline=0)

menu_corpora = tk.Menu(barra_menu, tearoff=0)
menu_corpora.add_command(
    label=texto_menu("selecionar_corpus"),
    accelerator="Alt+C",
    command=abrir_seletor_corpora,
)
janela_principal.bind("<Alt-c>", abrir_seletor_corpora)
barra_menu.add_cascade(label=texto_menu("corpora"), menu=menu_corpora, underline=0)

menu_config = tk.Menu(barra_menu, tearoff=0)
menu_config.add_command(
    label=texto_menu("configurar_wikipedia"),
    command=lambda: abrir_janela_configurar_wikipedia(
        janela_principal,
        atualizar_config_wiki,
        AGENTE_USUARIO,
        wiki_idioma
    )
)
menu_config.add_command(
    label=texto_menu("selecionar_modelo_spacy"),
    command=lambda: abrir_janela_selecionar_modelo(janela_principal),
)
menu_config.add_command(label=texto_menu("tamanho_texto"), command=modal_tamanho)
barra_menu.add_cascade(label=texto_menu("configuracoes"), menu=menu_config, underline=1)
menu_config.add_command(label=texto_menu("alterar_idioma"), command=alterar_idioma)

menu_ajuda = tk.Menu(barra_menu, tearoff=0)
menu_ajuda.add_command(label=texto_menu("etiquetas_pos"), accelerator="Alt+P", command=exibir_pos_tags)
janela_principal.bind("<Alt-p>", lambda event: exibir_pos_tags())
menu_ajuda.add_command(label=texto_menu("sobre"), accelerator="F1", command=lambda: messagebox.showinfo(texto_menu("sobre"), "Software criado seguindo a filosofia de Software Livre do Robert Stallman."))
janela_principal.bind("<F1>", lambda event: messagebox.showinfo("Sobre", "Software criado seguindo a filosofia de Software Livre do Robert Stallman."))
barra_menu.add_cascade(label=texto_menu("ajuda"), menu=menu_ajuda, underline=1)

estilo_frame = tk2.Style()
estilo_frame.configure("Frame.TFrame", borderwidth=20, relief="solid")  # Cor de fundo padrão para frames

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
idioma_stopwords = tk.StringVar(value='portuguese')
lematizar_spacy = tk.BooleanVar(value=False)
etiquetar_spacy = tk.BooleanVar(value=False)
morfologia_spacy = tk.BooleanVar(value=False)
entidades_nomeadas_spacy = tk.BooleanVar(value=False)
stopwords_personalizadas = set()
stopwords_personalizadas_texto = ""


def opcoes_spacy_selecionadas():
    if tipo_tokenizacao.get() == 2:
        return entidades_nomeadas_spacy.get()
    return any((
        lematizar_spacy.get(),
        etiquetar_spacy.get(),
        morfologia_spacy.get(),
        entidades_nomeadas_spacy.get(),
    ))


def atualizar_estado_btn_processar():
    """Ativa o processamento quando há uma operação spaCy selecionada."""
    try:
        opcoes_ativas = opcoes_spacy_selecionadas()
        spacy_btn_processar.config(
            state='normal' if opcoes_ativas else 'disabled'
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
        mc_check_stopwords.config(state='disabled')
        mc_check_types.config(state='disabled')
        frm_types_sensibilidade.pack_forget()
        frm_stop_pt.pack_forget()
        frm_stop_en.pack_forget()
        frm_stop_fr.pack_forget()
        frm_stop_es.pack_forget()
        frm_stop_personalizadas.pack_forget()
        try:
            spacy_frame_opcoes1.pack_forget()
            spacy_check_morfologia.pack_forget()
            spacy_check_lematizar.config(state='disabled')
            spacy_check_etiquetar.config(state='disabled')
            spacy_check_morfologia.config(state='disabled')
            spacy_check_entidades_nomeadas.config(state='normal')
        except NameError:
            pass
    else:
        mc_check_stopwords.config(state='normal')
        mc_check_types.config(state='normal')
        atualizar_visibilidade_idioma()
        try:
            spacy_check_lematizar.config(state='normal')
            spacy_check_etiquetar.config(state='normal')
            spacy_check_morfologia.config(state='normal')
            spacy_check_entidades_nomeadas.config(state='normal')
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
                    anchor='w',
                    padx=5,
                    before=spacy_check_entidades_nomeadas,
                )
        except (NameError, tk.TclError):
            pass
    atualizar_estado_btn_processar()
    atualizar_visibilidade_types()


def atualizar_visibilidade_types():
    if tokenizar_types.get() and tipo_tokenizacao.get() != 2:
        frm_types_sensibilidade.pack(anchor='w', padx=20, pady=2)
    else:
        frm_types_sensibilidade.pack_forget()


def atualizar_visibilidade_idioma():
    """Mostra/oculta radiobuttons de idioma baseado no checkbox de stopwords"""
    if incluir_stopwords.get():
        mc_check_types.pack_forget()
        frm_types_sensibilidade.pack_forget()
        frm_stop_pt.pack(anchor='w', padx=20, pady=2)
        frm_stop_en.pack(anchor='w', padx=20, pady=2)
        frm_stop_fr.pack(anchor='w', padx=20, pady=2)
        frm_stop_es.pack(anchor='w', padx=20, pady=2)
        frm_stop_personalizadas.pack(anchor='w', padx=20, pady=2)
        mc_check_types.pack(anchor='w', padx=10, pady=5)
    else:
        frm_stop_pt.pack_forget()
        frm_stop_en.pack_forget()
        frm_stop_fr.pack_forget()
        frm_stop_es.pack_forget()
        frm_stop_personalizadas.pack_forget()
    atualizar_visibilidade_types()

def janela_stopwords_personalizadas():
    def carregar_arquivo_stopwords():
        caminho = filedialog.askopenfilename(
            title="Selecionar arquivo de stopwords",
            filetypes=[("Arquivos de texto", "*.txt")],
            parent=janela_stopwords,
        )
        if not caminho:
            return

        try:
            with open(caminho, "r", encoding="utf-8") as arquivo:
                conteudo = arquivo.read()
        except (OSError, UnicodeError) as erro:
            messagebox.showerror(
                "Erro ao carregar arquivo",
                f"Não foi possível ler o arquivo:\n{erro}",
                parent=janela_stopwords,
            )
            return

        js_text.delete("1.0", tk.END)
        js_text.insert("1.0", conteudo)

    def ao_fechar_stopwords():
        """Callback para fechar a janela de stopwords personalizadas"""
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
            idioma_stopwords.set(False)
        janela_stopwords.destroy()

    """Abre uma janela para inclusão de stopwords personalizadas"""
    janela_stopwords = tk.Toplevel(janela_principal)
    janela_stopwords.title("Incluir Stopwords Personalizadas")

    js_etq = tk2.Label(janela_stopwords, text="Digite suas stopwords personalizadas separadas por \nvírgula, espaço ou quebra de linha:", justify="center")
    js_etq.pack(pady=10, padx=10)
    js_btn_arquivo = tk2.Button(
        janela_stopwords,
        text="Carregar de arquivo",
        command=carregar_arquivo_stopwords,
    )
    js_btn_arquivo.pack(pady=5)
    js_btn_adcnr = tk2.Button(janela_stopwords, text="Adicionar Stopwords", command=ao_fechar_stopwords)
    js_btn_adcnr.pack(side=tk.BOTTOM, padx=10, pady=5)
    js_text = tk.Text(janela_stopwords, wrap=tk.WORD)
    js_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    if stopwords_personalizadas_texto:
        js_text.insert("1.0", stopwords_personalizadas_texto)
    brlg_y(js_text)

    janela_stopwords.protocol("WM_DELETE_WINDOW", ao_fechar_stopwords)
    dimensionar_modal(janela_stopwords, 0.5)
    centralizar_modal(janela_stopwords)

def lista_stopwords(idioma):
    if not _modulos_nlp_prontos:
        executar_apos_carregamento_nlp(lambda: lista_stopwords(idioma))
        return

    assert ferramentas_nltk is not None

    modelos_spacy = {
        "portuguese": "pt_core_news_sm",
        "english": "en_core_web_sm",
        "french": "fr_core_news_sm",
        "spanish": "es_core_news_sm",
    }
    nomes_idiomas = {
        "portuguese": "Português",
        "english": "Inglês",
        "french": "Francês",
        "spanish": "Espanhol",
    }
    nome_idioma = nomes_idiomas.get(idioma, idioma)

    janela = tk.Toplevel(janela_principal)
    janela.title(f"Stopwords - {nome_idioma}")
    janela.transient(janela_principal)
    janela.grab_set()

    info_aba = tk2.Label(janela)
    info_aba.pack(pady=5)
    qtd_stopwords = tk2.Label(janela, text="Total de stopwords: --")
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
        texto.insert("1.0", conteudo)
        texto.config(state=tk.DISABLED)

    aba_nltk, texto_nltk = criar_aba("NLTK")
    totais_stopwords = {str(aba_nltk): None}
    try:
        palavras_nltk = ferramentas_nltk.obter_stopwords(idioma)
        totais_stopwords[str(aba_nltk)] = len(palavras_nltk)
        preencher_texto(
            texto_nltk,
            "\n".join(sorted(palavras_nltk, key=str.casefold))
        )
    except LookupError as erro:
        preencher_texto(
            texto_nltk,
            f"Não foi possível carregar as stopwords do NLTK:\n{erro}"
        )

    nome_modelo = modelos_spacy.get(idioma)
    titulo_spacy = f"spaCy ({nome_modelo})" if nome_modelo else "spaCy"
    aba_spacy, texto_spacy = criar_aba(titulo_spacy)
    totais_stopwords[str(aba_spacy)] = None

    if nome_modelo is None:
        preencher_texto(
            texto_spacy,
            f"Não há modelo spaCy configurado para {nome_idioma}."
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
                    preencher_texto(
                        texto_spacy,
                        f"O modelo spaCy '{nome_modelo}' não está instalado."
                    )
                else:
                    pln = recursos.carregar_modelo_spacy(nome_modelo)

            if pln is not None:
                palavras_spacy = pln.Defaults.stop_words
                totais_stopwords[str(aba_spacy)] = len(palavras_spacy)
                preencher_texto(
                    texto_spacy,
                    "\n".join(sorted(palavras_spacy, key=str.casefold))
                )
        except (ImportError, OSError, RuntimeError, ValueError) as erro:
            preencher_texto(
                texto_spacy,
                f"Não foi possível carregar o modelo spaCy '{nome_modelo}':\n{erro}"
            )

    def atualizar_contador(event=None):
        aba_ativa = notebook.select()
        titulo_aba = notebook.tab(aba_ativa, "text")
        total = totais_stopwords[aba_ativa]
        info_aba.config(text=f"Lista de stopwords de {nome_idioma} — {titulo_aba}")
        if total is None:
            qtd_stopwords.config(text="Total de stopwords: indisponível")
        else:
            qtd_stopwords.config(text=f"Total de stopwords: {total}")

    notebook.bind("<<NotebookTabChanged>>", atualizar_contador)
    atualizar_contador()

    dimensionar_modal(janela, 0.6)
    centralizar_modal(janela)

def verificar_disponibilidade_frases():
    """Verifica se tokenizar em frases pode ser selecionado"""
    atualizar_estado_rd_frases()


# === WIDGETS DO MENU CENTRAL ===
mc_btn_sentimento = tk2.Button(menu_central, text="Análise de Sentimentos", command=analisar_sentimento)
mc_btn_sentimento.pack(pady=10)
Dica(mc_btn_sentimento, "Analisa a polaridade e subjetividade do texto")

mc_etq_polaridade = tk2.Label(menu_central, text="Polaridade: --", foreground="blue")
mc_etq_subjetividade = tk2.Label(menu_central, text="Subjetividade: --", foreground="blue")
mc_etq_polaridade.pack_forget()
mc_etq_subjetividade.pack_forget()
Dica(mc_etq_polaridade, "Polaridade indica se o texto é positivo, negativo ou neutro")
Dica(mc_etq_subjetividade, "A subjetividade indica se o texto expressa opinião (maior valor) ou fato (menor valor)")

mc_frame_tokenizacao = tk2.Labelframe(menu_central, text="Escolha o tipo de tokenização:")
mc_frame_tokenizacao.pack(pady=10)

mc_rd_palavras = tk2.Radiobutton(mc_frame_tokenizacao, text="Tokenizar em palavras", variable=tipo_tokenizacao, value=1, command=atualizar_estado_checkbuttons)
mc_rd_palavras.pack(anchor='w', padx=10, pady=5)

mc_rd_frases = tk2.Radiobutton(mc_frame_tokenizacao, text="Tokenizar em frases", variable=tipo_tokenizacao, value=2, command=lambda: [verificar_disponibilidade_frases(), atualizar_estado_checkbuttons()])
mc_rd_frases.pack(anchor='w', padx=10, pady=5)

mc_check_linha = tk2.Checkbutton(mc_frame_tokenizacao, text="Token por linha", variable=tokenizar_linhas)
mc_check_linha.pack(anchor='w', padx=10, pady=5)
Dica(mc_check_linha, "Exibe cada token em uma linha separada ao invés de separados por vírgula")

mc_check_stopwords = tk2.Checkbutton(mc_frame_tokenizacao, text="Remover stopwords", variable=incluir_stopwords, command=atualizar_visibilidade_idioma)
mc_check_stopwords.pack(anchor='w', padx=10, pady=5)
Dica(mc_check_stopwords, "Remove palavras de alta frequência usando a lista spaCy selecionada")

frm_stop_pt = tk2.Frame(mc_frame_tokenizacao)
mc_rd_portugues = tk2.Radiobutton(frm_stop_pt, text="Do português", variable=idioma_stopwords, value='portuguese')
ls_rd_portugues = tk2.Label(frm_stop_pt, text="☰", cursor="hand2")
Dica(ls_rd_portugues, "Clique para ver a lista de stopwords do português")
ls_rd_portugues.bind("<Button-1>", lambda e: lista_stopwords('portuguese'))

frm_stop_en = tk2.Frame(mc_frame_tokenizacao)
mc_rd_ingles = tk2.Radiobutton(frm_stop_en, text="Do inglês", variable=idioma_stopwords, value='english')
ls_rd_ingles = tk2.Label(frm_stop_en, text="☰", cursor="hand2")
Dica(ls_rd_ingles, "Lista de stopwords do inglês")
ls_rd_ingles.bind("<Button-1>", lambda e: lista_stopwords('english'))

frm_stop_fr = tk2.Frame(mc_frame_tokenizacao)
mc_rd_frances = tk2.Radiobutton(frm_stop_fr, text="Do francês", variable=idioma_stopwords, value='french')
ls_rd_frances = tk2.Label(frm_stop_fr, text="☰", cursor="hand2")
Dica(ls_rd_frances, "Lista de stopwords do francês")
ls_rd_frances.bind("<Button-1>", lambda e: lista_stopwords('french'))

frm_stop_es = tk2.Frame(mc_frame_tokenizacao)
mc_rd_espanhol = tk2.Radiobutton(frm_stop_es, text="Do espanhol", variable=idioma_stopwords, value='spanish')
ls_rd_espanhol = tk2.Label(frm_stop_es, text="☰", cursor="hand2")
Dica(ls_rd_espanhol, "Lista de stopwords do espanhol")
ls_rd_espanhol.bind("<Button-1>", lambda e: lista_stopwords('spanish'))

frm_stop_personalizadas = tk2.Frame(mc_frame_tokenizacao)
mc_rd_personalizadas = tk2.Radiobutton(frm_stop_personalizadas, text="Personalizadas", variable=idioma_stopwords, value='personalizadas', command=janela_stopwords_personalizadas)
ls_rd_personalizadas = tk2.Label(frm_stop_personalizadas, text="☰", cursor="hand2")
Dica(ls_rd_personalizadas, "Lista de stopwords personalizadas")
ls_rd_personalizadas.bind("<Button-1>", lambda e: janela_stopwords_personalizadas())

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
    text="Tokenizar types",
    variable=tokenizar_types,
    command=atualizar_visibilidade_types,
)
Dica(mc_check_types, "Type é uma forma lexical distinta (cada palavra única)")
mc_check_types.pack(anchor='w', padx=10, pady=5)
frm_types_sensibilidade = tk2.Frame(mc_frame_tokenizacao)
tk2.Radiobutton(
    frm_types_sensibilidade,
    text="Case-sensitive",
    variable=types_case_sensitive,
    value=True,
).pack(anchor='w', pady=5)
tk2.Radiobutton(
    frm_types_sensibilidade,
    text="Case-insensitive",
    variable=types_case_sensitive,
    value=False,
).pack(anchor='w', pady=5)

mc_btn_tokenizar = tk2.Button(menu_central, text="Tokenizar", command=lambda: processar_tokenizacao(forcar_tokenizacao_simples=True))
mc_btn_tokenizar.pack(pady=10)
Dica(mc_btn_tokenizar, "Tokenizar é transformar um texto contínuo em partes manipuláveis")

# === NOTEBOOK DE RESULTADOS (NLTK e spaCy) ===
pln_container = tk2.Frame(container_principal, style="Frame.TFrame")
pln_container.grid(row=0, column=2, sticky="nsew", padx=5)

pln_notebook = tk2.Notebook(pln_container)

# Aba NLTK
tab_nltk = tk2.Frame(pln_notebook)
nltk_etq_titulo = tk2.Label(tab_nltk, text="Processamento com NLTK")
nltk_etq_titulo.pack(padx=5, pady=5)
nltk_text = tk.Text(tab_nltk, state='disabled', takefocus=False)
nltk_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
brlg_y(nltk_text)
nltk_etq_total = tk2.Label(tab_nltk, text="")

# Aba spaCy
tab_spacy = tk2.Frame(pln_notebook)
spacy_etq_titulo = tk2.Label(tab_spacy, text="Processar com spaCy")
spacy_etq_titulo.pack(padx=5, pady=5)

spacy_frame_maior = tk2.Frame(tab_spacy)
spacy_frame_maior.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

spacy_frame_opcoes1 = tk2.Frame(spacy_frame_maior)
spacy_frame_opcoes1.pack(side=tk.LEFT, padx=5, pady=5)

spacy_frame_opcoes2 = tk2.Frame(spacy_frame_maior)
spacy_frame_opcoes2.pack(side=tk.LEFT, padx=5, pady=5)

spacy_check_lematizar = tk2.Checkbutton(spacy_frame_opcoes1, text="Lematizar", variable=lematizar_spacy, command=atualizar_estado_btn_processar)
spacy_check_lematizar.pack(anchor='w', padx=5)
Dica(spacy_check_lematizar, "Lematização reduz tokens à sua forma base")

spacy_check_etiquetar = tk2.Checkbutton(spacy_frame_opcoes1, text="Etiquetar", variable=etiquetar_spacy, command=atualizar_estado_btn_processar)
spacy_check_etiquetar.pack(anchor='w', padx=5)
Dica(spacy_check_etiquetar, "Etiquetar (POS tag) atribui categorias gramaticais aos tokens")

spacy_check_morfologia = tk2.Checkbutton(spacy_frame_opcoes2, text="Morfologia", variable=morfologia_spacy, command=atualizar_estado_btn_processar)
spacy_check_morfologia.pack(anchor='w', padx=5)
Dica(spacy_check_morfologia, "Exibe os atributos morfológicos atribuídos pelo modelo spaCy")

spacy_check_entidades_nomeadas = tk2.Checkbutton(spacy_frame_opcoes2, text="Reconhecer entidades", variable=entidades_nomeadas_spacy, command=atualizar_estado_btn_processar)
spacy_check_entidades_nomeadas.pack(anchor='w', padx=5)
Dica(spacy_check_entidades_nomeadas, "Identifica entidades nomeadas nos tokens ou em cada frase")

spacy_btn_processar = tk2.Button(tab_spacy, text="Processar", state='disabled', command=processar_tokenizacao)
spacy_btn_processar.pack(pady=5, padx=5)

def salvar_resultado():
    """Salva o resultado da aba em destaque (NLTK ou spaCy)"""
    aba_atual = pln_notebook.select()
    
    if aba_atual == str(tab_nltk):
        # Aba NLTK - salvar em .txt
        conteudo = nltk_text.get("1.0", tk.END).strip()
        if not conteudo:
            messagebox.showwarning("Texto vazio", "Não há resultado para salvar.", parent=janela_principal)
            return
        
        caminho = filedialog.asksaveasfilename(
            title="Salvar resultado NLTK",
            defaultextension=".txt",
            filetypes=[("Arquivo de texto", "*.txt")],
            parent=janela_principal
        )
        if not caminho:
            return
        
        try:
            with open(caminho, "w", encoding="utf-8") as f:
                f.write(conteudo)
            messagebox.showinfo("Sucesso", f"Arquivo salvo em:\n{caminho}", parent=janela_principal)
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao salvar arquivo:\n{e}", parent=janela_principal)
    
    else:
        # Aba spaCy
        conteudo = "\n".join(
            linha.rstrip()
            for linha in spacy_text.get("1.0", tk.END).splitlines()
        ).strip()
        if not conteudo:
            messagebox.showwarning("Texto vazio", "Não há resultado para salvar.", parent=janela_principal)
            return
        
        if spacy_processado_completo and spacy_dados_processados:
            # Processamento com lematização/etiquetagem - salvar em .txt, .csv ou .json
            caminho = filedialog.asksaveasfilename(
                title="Salvar resultado spaCy",
                defaultextension=".txt",
                filetypes=[("Arquivo de texto", "*.txt"), ("Arquivo CSV", "*.csv"), ("Arquivo JSON", "*.json")],
                parent=janela_principal
            )
            if not caminho:
                return

            try:
                if caminho.endswith(".json"):
                    with open(caminho, "w", encoding="utf-8") as f:
                        json.dump(spacy_dados_processados, f, ensure_ascii=False, indent=2)
                elif caminho.endswith(".csv"):
                    # CSV com cabeçalhos baseados nos dados disponíveis
                    with open(caminho, "w", encoding="utf-8-sig", newline='') as f:
                        if spacy_dados_processados:
                            cabecalhos = list(spacy_dados_processados[0].keys())
                            escritor = csv.DictWriter(f, fieldnames=cabecalhos)
                            escritor.writeheader()
                            escritor.writerows(spacy_dados_processados)
                else:
                    # Salvar como .txt
                    with open(caminho, "w", encoding="utf-8") as f:
                        f.write(conteudo)
                
                messagebox.showinfo("Sucesso", f"Arquivo salvo em:\n{caminho}", parent=janela_principal)
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao salvar arquivo:\n{e}", parent=janela_principal)
        else:
            # Tokenização simples - salvar em .txt
            caminho = filedialog.asksaveasfilename(
                title="Salvar resultado spaCy",
                defaultextension=".txt",
                filetypes=[("Arquivo de texto", "*.txt")],
                parent=janela_principal
            )
            if not caminho:
                return
            
            try:
                with open(caminho, "w", encoding="utf-8") as f:
                    f.write(conteudo)
                messagebox.showinfo("Sucesso", f"Arquivo salvo em:\n{caminho}", parent=janela_principal)
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao salvar arquivo:\n{e}", parent=janela_principal)


def atualizar_dica_salvar(event=None):
    """Atualiza a dica do botão Salvar baseado na aba em destaque"""
    aba_atual = pln_notebook.select()
    if aba_atual == str(tab_nltk):
        dica_salvar.texto = "Salvar texto em .txt"
    else:
        dica_salvar.texto = "Salvar texto em .txt, .csv ou .json"


def alternar_modo_noturno(event=None):
    """Alterna entre modo claro e escuro"""
    if modo_noturno.cget("text") == "☽":
        # Mudar para modo escuro
        janela_principal.style.theme_use("bootstrap-dark")
        modo_noturno.config(text="☀")
    else:
        # Mudar para modo claro
        janela_principal.style.theme_use("bootstrap-light")
        modo_noturno.config(text="☽")

    aplicar_tamanhos_fontes(
        ctrl_tamanho[tamanho_widgets_salvo],
        ctrl_tamanho[tamanho_texto_salvo],
    )

# Frame de botões para salvar resultados
pln_frame_botoes = tk2.Frame(pln_container)
pln_frame_botoes.pack(side=tk.BOTTOM, pady=5, fill="x")

# Modo noturno
modo_noturno = tk2.Label(
    pln_frame_botoes,
    text="☽",
    font=("Open Sans", 30),
    cursor="hand2"
)
modo_noturno.pack(side="right")
dicar_modo_noturno = Dica(modo_noturno, "Alternar entre modo claro e escuro")
modo_noturno.bind("<Button-1>", alternar_modo_noturno)

pln_btn_salvar = tk2.Button(pln_frame_botoes, text="Salvar", command=salvar_resultado)
pln_btn_salvar.pack(anchor="center", padx=10, pady=5)
dica_salvar = Dica(pln_btn_salvar, "Salvar texto em .txt")

spacy_resultado_frame = tk2.Frame(tab_spacy)
spacy_resultado_frame.pack(fill=tk.BOTH, expand=False, padx=5, pady=5)
spacy_text = tk.Text(
    spacy_resultado_frame,
    state='disabled',
    tabs="90p",
    wrap=tk.WORD,
    takefocus=False,
)
spacy_text.pack(fill=tk.BOTH, expand=True)
spacy_etq_total = tk2.Label(tab_spacy, text="")

pln_notebook.add(tab_nltk, text="NLTK")
pln_notebook.add(tab_spacy, text="spaCy")
pln_notebook.pack(fill=tk.BOTH, expand=True)

# Variável para controlar se o processamento spaCy foi feito com lematização/etiquetagem
spacy_processado_completo = False
spacy_dados_processados = []  # Armazena os dados estruturados do spaCy



# Vincula evento de troca de aba para atualizar a dica
pln_notebook.bind("<<NotebookTabChanged>>", atualizar_dica_salvar)

# === ABA ENTRADA ===
tab_entrada = tk2.Frame(texto_notebook)
entd_etq_instrucao = tk2.Label(tab_entrada, text="Insira o texto ou importe um txt:")
frame_texto = tk.Text(tab_entrada, wrap=tk.WORD)
texto_frame_botoes = tk2.Frame(tab_entrada)
texto_etq_contador = tk2.Label(tab_entrada, text="Caracteres: 0")


def limpar_texto():
    """Abre opções para limpar o texto da aba ativa."""
    alvo, widget = _alvo_texto_ativo()
    if not _ler_texto_widget(widget).strip():
        messagebox.showwarning(
            "Texto vazio",
            "Não há texto para limpar.",
            parent=janela_principal,
        )
        return

    modal = tk.Toplevel(janela_principal)
    modal.title("Limpar Texto")
    modal.transient(janela_principal)
    modal.grab_set()

    remover_pontuacao = tk.BooleanVar(value=False)
    converter_minusculas = tk.BooleanVar(value=False)
    tk2.Checkbutton(
        modal,
        text="Remover sinais de pontuação",
        variable=remover_pontuacao,
    ).pack(anchor="w", padx=12, pady=(12, 4))
    tk2.Checkbutton(
        modal,
        text="Deixar todo o texto em letras minúsculas",
        variable=converter_minusculas,
    ).pack(anchor="w", padx=12, pady=4)

    botoes = tk2.Frame(modal)
    botoes.pack(padx=12, pady=12)

    def aplicar_limpeza():
        if not remover_pontuacao.get() and not converter_minusculas.get():
            messagebox.showwarning(
                "Nenhuma opção selecionada",
                "Selecione ao menos uma opção para aplicar.",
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

        estado_transformacoes_texto[alvo].append(("limpeza", conteudo_original))
        _escrever_texto_widget(widget, resultado)
        _atualizar_botoes_transformacao(alvo)
        if alvo == "entrada":
            atualizar_contador_texto()
        else:
            atualizar_contador_wk()
        atualizar_estado_rd_frases()
        modal.destroy()

    tk2.Button(botoes, text="Aplicar", command=aplicar_limpeza).pack(
        side="left", padx=(0, 6)
    )
    tk2.Button(botoes, text="Cancelar", command=modal.destroy).pack(side="left")
    centralizar_modal(modal)


def restaurar_texto(alvo=None):
    """Restaura o conteúdo anterior à limpeza."""
    if alvo is None:
        alvo, _ = _alvo_texto_ativo()
    _restaurar_transformacao(alvo, "limpeza")


# Botões da aba Entrada
texto_btn_limitar = tk2.Button(texto_frame_botoes, text="Limitar Caracteres", command=definir_limites_caracteres)
texto_btn_limpar = tk2.Button(texto_frame_botoes, text="Limpar Texto", command=limpar_texto)


# === ABA WIKIPEDIA ===
tab_wiki = tk2.Frame(texto_notebook)

wk_psq_frame = tk2.Frame(tab_wiki)
wk_psq_frame.pack(fill=tk.X, padx=5, pady=5)

wk_etq_busca = tk2.Label(wk_psq_frame, text="Digite o título da página da Wikipedia:", justify="center")
wk_ent_busca = tk2.Entry(wk_psq_frame, width=30)
wk_ent_busca.bind("<Return>", lambda event: wk_buscar())
wk_btn_buscar = tk2.Button(wk_psq_frame, text="Buscar", command=wk_buscar)
wk_etq_busca.pack(padx=5, pady=(5, 2))
wk_ent_busca.pack(padx=5, pady=2)
wk_btn_buscar.pack(padx=5, pady=2)
Dica(wk_btn_buscar, "Certifique-se de incluir inicial maiúscula e acentuação correta.")

# Sub-notebook para Resumo e Conteúdo

wk_rdp_fonte = tk2.Frame(tab_wiki)
wk_rdp_fonte.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=(2, 5))
wk_rdp_contador = tk2.Frame(tab_wiki)
wk_rdp_contador.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=(2, 5))
wiki_sub_notebook = tk2.Notebook(tab_wiki)
wiki_sub_notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

# Aba Resumo
tab_resumo = tk2.Frame(wiki_sub_notebook)
wk_etq_resumo = tk2.Label(tab_resumo, text="Resumo da página:")
wk_frame_resumo_botoes = tk2.Frame(tab_resumo)
wk_btn_limitar_resumo = tk2.Button(wk_frame_resumo_botoes, text="Limitar Caracteres", command=definir_limites_caracteres)
wk_btn_limpar_resumo = tk2.Button(wk_frame_resumo_botoes, text="Limpar Texto", command=limpar_texto)

wk_etq_resumo.pack(pady=5, padx=5)

wk_frame_resumo_botoes.pack(side=tk.BOTTOM, pady=5)
wk_btn_limitar_resumo.pack(side="left", pady=5, padx=5)
wk_btn_limpar_resumo.pack(side="left", pady=5, padx=5)

wk_text_resumo = tk.Text(tab_resumo, state='disabled', takefocus=False, wrap=tk.WORD)
wk_text_resumo.pack(fill=tk.BOTH, expand=True, padx=5, pady=2)
brlg_y(wk_text_resumo)
wk_etq_contador = tk2.Label(wk_rdp_contador, text="Caracteres: 0")

# Aba Conteúdo
tab_conteudo = tk2.Frame(wiki_sub_notebook)
wk_etq_conteudo = tk2.Label(tab_conteudo, text="Conteúdo completo:")
wk_frame_conteudo_botoes = tk2.Frame(tab_conteudo)
wk_btn_limitar_conteudo = tk2.Button(wk_frame_conteudo_botoes, text="Limitar Caracteres", command=definir_limites_caracteres)
wk_btn_limpar_conteudo = tk2.Button(wk_frame_conteudo_botoes, text="Limpar Texto", command=limpar_texto)

wk_etq_conteudo.pack(pady=5, padx=5)
wk_frame_conteudo_botoes.pack(side=tk.BOTTOM, pady=5)
wk_btn_limitar_conteudo.pack(side="left", pady=5, padx=5)
wk_btn_limpar_conteudo.pack(side="left", pady=5, padx=5)

wk_text_conteudo = tk.Text(tab_conteudo, state='disabled', takefocus=False, wrap=tk.WORD)
wk_text_conteudo.pack(fill=tk.BOTH, expand=True, padx=5, pady=2)
brlg_y(wk_text_conteudo)

wiki_sub_notebook.add(tab_resumo, text="Resumo")
wiki_sub_notebook.add(tab_conteudo, text="Conteúdo")

wiki_sub_notebook.bind(
    "<<NotebookTabChanged>>",
    lambda event: wiki_sub_notebook.after_idle(atualizar_contador_wk)
)
wiki_sub_notebook.bind(
    "<Expose>",
    lambda event: wiki_sub_notebook.after_idle(atualizar_contador_wk)
)

# Fonte da Wikipedia
wk_etq_fonte = tk2.Label(wk_rdp_fonte, text="Fonte:")
wk_ent_fonte = tk2.Entry(wk_rdp_fonte, state='readonly', takefocus=False)
wk_etq_fonte.pack(side=tk.LEFT, pady=(5, 2))
wk_ent_fonte.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5, pady=2)

# Adiciona abas ao notebook principal
texto_notebook.add(tab_entrada, text="Entrada")
texto_notebook.add(tab_wiki, text="Wikipedia")

# Layout da aba Entrada
texto_frame_botoes.pack(side=tk.BOTTOM, pady=5)
texto_btn_limitar.pack(side=tk.LEFT, padx=5)
texto_btn_limpar.pack(side=tk.LEFT, padx=5)
texto_etq_contador.pack(side=tk.BOTTOM, padx=5, pady=2)
entd_etq_instrucao.pack(padx=5, pady=5)
frame_texto.pack(padx=5, pady=5, fill=tk.BOTH, expand=True)
brlg_y(frame_texto)


# Vincula eventos de atualização
frame_texto.bind("<KeyRelease>", atualizar_contador_texto)
frame_texto.bind("<<Modified>>", atualizar_contador_texto)

# Vincula eventos de troca de aba para atualizar estado do radiobutton "Tokenizar em frases"
texto_notebook.bind("<<NotebookTabChanged>>", atualizar_estado_rd_frases)
wiki_sub_notebook.bind("<<NotebookTabChanged>>", atualizar_estado_rd_frases)


nomes = {
    id(obj): nome
    for nome, obj in globals().copy().items()
    if isinstance(obj, tk.Widget)
}

# def listar_foco():
#     widget = janela_principal
#     vistos = {str(widget)}

#     while True:
#         widget = widget.tk_focusNext()
#         if widget is None or str(widget) in vistos:
#             break
#         vistos.add(str(widget))
#         print(nomes.get(id(widget), str(widget)), widget.winfo_class())

# janela_principal.after(500, listar_foco)

aplicar_tamanhos_fontes(
    ctrl_tamanho[tamanho_widgets_salvo],
    ctrl_tamanho[tamanho_texto_salvo],
)

if idioma is None:
    janela_principal.after(0, alterar_idioma)

janela_principal.mainloop()