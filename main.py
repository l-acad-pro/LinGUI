"""
Ferramenta de Processamento de Linguagem Natural (PLN)
Aplicação GUI para tokenização, lematização, etiquetagem POS e análise de sentimento.
Utiliza NLTK e spaCy para processamento de texto em português e inglês.
"""

import wikipediaapi
import re
from tkinter import messagebox, filedialog, simpledialog
import tkinter as tk
import tkinter.ttk as tk2
import csv
import json
import ttkbootstrap as tb
from modulos import selecionar_modelo_spacy, configurar_wiki, ferramentas_nltk, ferramentas_spacy, configuracao, recursos, utils

# Configura NLTK para funcionar com PyInstaller
recursos.configurar_nltk_data()

# ===== CONFIGURAÇÕES GLOBAIS =====
AGENTE_USUARIO = None
wiki_idioma = None
wiki = None

# Controle de estado do texto por aba
texto_foi_limpo_entrada = False
texto_foi_limpo_resumo = False
texto_foi_limpo_conteudo = False
texto_antes_limpar_entrada = None
texto_antes_limpar_resumo = None
texto_antes_limpar_conteudo = None
limite_inicio = None
limite_fim = None
texto_original = None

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
        "etiquetas_pos": "Etiquetas morfossintáticas (POS tags)",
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
        "etiquetas_pos": "Morphosyntactic Tags (POS tags)",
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
        "etiquetas_pos": "Étiquettes morphosyntaxiques (étiquettes POS)",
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
        "etiquetas_pos": "Etiquetas morfosintácticas (etiquetas POS)",
        "sobre": "Acerca de",
    },
}

TEXTOS_POS_MODAL = {
    "pt": {
        "titulo_janela": "Etiquetas Morfossintáticas (POS Tags)",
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
        "titulo_janela": "Morphosyntactic Tags (POS Tags)",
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
        "titulo_janela": "Étiquettes morphosyntaxiques (POS Tags)",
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
        "titulo_janela": "Etiquetas morfosintácticas (POS Tags)",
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
    sel_idioma.geometry("300x200")
    sel_idioma.transient(janela_principal)
    sel_idioma.grab_set()

    lbl_idioma = tk2.Label(sel_idioma, text="Selecione o idioma dos menus:", font=("Open Sans", 12))
    lbl_idioma.pack(pady=20)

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
    "Médio": 16,
    "Grande": 20,
    "Muito Grande": 24,
}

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


def ocultar_etqs_sentimento():
    """Oculta os labels de análise de sentimento"""
    try:
        mc_etq_polaridade.pack_forget()
        mc_etq_subjetividade.pack_forget()
    except NameError:
        pass

def resetar_estado_texto(aba="entrada"):
    """Reseta o estado de limpeza e limites de texto para uma aba específica ou todas"""
    global texto_foi_limpo_entrada, texto_foi_limpo_resumo, texto_foi_limpo_conteudo
    global texto_antes_limpar_entrada, texto_antes_limpar_resumo, texto_antes_limpar_conteudo
    global limite_inicio, limite_fim, texto_original
    
    limite_inicio = None
    limite_fim = None
    texto_original = None
    
    try:
        if aba == "entrada" or aba == "todas":
            texto_foi_limpo_entrada = False
            texto_antes_limpar_entrada = None
            texto_btn_limpar.config(text="Limpar Texto", command=limpar_texto)
            texto_btn_limitar.config(text="Limitar Caracteres", command=definir_limites_caracteres)
        if aba == "resumo" or aba == "todas":
            texto_foi_limpo_resumo = False
            texto_antes_limpar_resumo = None
            wk_btn_limpar_resumo.config(text="Limpar Texto", command=limpar_texto)
            wk_btn_limitar_resumo.config(text="Limitar Caracteres", command=definir_limites_caracteres)
        if aba == "conteudo" or aba == "todas":
            texto_foi_limpo_conteudo = False
            texto_antes_limpar_conteudo = None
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
        if aba_atual == str(frame_texto):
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
    conteudo = texto_text.get("1.0", tk.END)
    total_chars = len(conteudo) - 1
    if total_chars > 0:
        texto_etq_contador.config(text=f"Caracteres: {total_chars}")
    else:
        texto_etq_contador.pack_forget()
    
    # Reseta os botões quando o texto é alterado pelo usuário (via KeyRelease)
    if event and event.type.name == 'KeyRelease':
        resetar_estado_texto("entrada")


def definir_limites_caracteres():
    """Abre diálogo para definir limites de caracteres para processamento"""
    global limite_inicio, limite_fim, texto_original
    
    aba_atual = texto_notebook.select()
    if aba_atual == str(frame_texto):
        conteudo = texto_text.get("1.0", tk.END).strip()
    else:
        sub_aba = wiki_sub_notebook.select()
        if sub_aba == str(tab_resumo):
            conteudo = wk_text_resumo.get("1.0", tk.END).strip()
        else:
            conteudo = wk_text_conteudo.get("1.0", tk.END).strip()
    
    if not conteudo:
        messagebox.showwarning("Texto vazio", "Não há texto para definir limites.", parent=janela_principal)
        return
    
    texto_original = conteudo
    total_chars = len(conteudo)
    
    inicio = simpledialog.askinteger(
        "Limitador de Caracteres",
        f"Texto possui {total_chars} caracteres.\n\nEm qual caractere o texto deve COMEÇAR?\n(Digite 0 ou 1 para começar do início)",
        parent=janela_principal,
        minvalue=0,
        maxvalue=total_chars
    )
    
    if inicio is None:
        return
    
    inicio = max(0, inicio - 1) if inicio > 0 else 0
    
    fim = simpledialog.askinteger(
        "Limitador de Caracteres",
        f"Em qual caractere o texto deve TERMINAR?\n(Digite {total_chars} para ir até o final)",
        parent=janela_principal,
        minvalue=inicio + 1,
        maxvalue=total_chars
    )
    
    if fim is None:
        return
    
    limite_inicio = inicio
    limite_fim = fim
    fragmento = conteudo[inicio:fim]
    
    if aba_atual == str(frame_texto):
        texto_text.delete("1.0", tk.END)
        texto_text.insert(tk.END, fragmento)
        atualizar_contador_texto()
    else:
        sub_aba = wiki_sub_notebook.select()
        if sub_aba == str(tab_resumo):
            wk_text_resumo.config(state='normal')
            wk_text_resumo.delete("1.0", tk.END)
            wk_text_resumo.insert(tk.END, fragmento)
            wk_text_resumo.config(state='disabled')
            atualizar_contador_wk()
        else:
            wk_text_conteudo.config(state='normal')
            wk_text_conteudo.delete("1.0", tk.END)
            wk_text_conteudo.insert(tk.END, fragmento)
            wk_text_conteudo.config(state='disabled')
            atualizar_contador_wk()
    
    texto_btn_limitar.config(text="Remover Limites", command=resetar_limites)
    wk_btn_limitar_resumo.config(text="Remover Limites", command=resetar_limites)
    wk_btn_limitar_conteudo.config(text="Remover Limites", command=resetar_limites)
    
    messagebox.showinfo(
        "Limites Aplicados",
        f"O texto foi limitado:\n\nInício: caractere {inicio + 1}\nFim: caractere {fim}\nTotal: {fim - inicio} caracteres",
        parent=janela_principal
    )


def resetar_limites():
    """Remove os limites de caracteres e restaura o texto original"""
    global limite_inicio, limite_fim, texto_original
    
    if texto_original is None:
        messagebox.showwarning("Sem texto original", "Não há texto original para restaurar.", parent=janela_principal)
        return
    
    aba_atual = texto_notebook.select()
    if aba_atual == str(frame_texto):
        texto_text.delete("1.0", tk.END)
        texto_text.insert(tk.END, texto_original)
        atualizar_contador_texto()
    else:
        sub_aba = wiki_sub_notebook.select()
        if sub_aba == str(tab_resumo):
            wk_text_resumo.config(state='normal')
            wk_text_resumo.delete("1.0", tk.END)
            wk_text_resumo.insert(tk.END, texto_original)
            wk_text_resumo.config(state='disabled')
            atualizar_contador_wk()
        else:
            wk_text_conteudo.config(state='normal')
            wk_text_conteudo.delete("1.0", tk.END)
            wk_text_conteudo.insert(tk.END, texto_original)
            wk_text_conteudo.config(state='disabled')
            atualizar_contador_wk()
    
    limite_inicio = None
    limite_fim = None
    texto_original = None
    
    texto_btn_limitar.config(text="Limitar Caracteres", command=definir_limites_caracteres)
    wk_btn_limitar_resumo.config(text="Limitar Caracteres", command=definir_limites_caracteres)
    wk_btn_limitar_conteudo.config(text="Limitar Caracteres", command=definir_limites_caracteres)
    
    messagebox.showinfo("Limites Removidos", "Os limites de caracteres foram removidos.\nO texto completo será processado.", parent=janela_principal)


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

    texto_notebook.select(frame_texto)
    texto_text.delete("1.0", tk.END)
    texto_text.insert(tk.END, conteudo)
    atualizar_contador_texto()


def processar_tokenizacao(forcar_tokenizacao_simples=False):
    """Tokeniza o texto com NLTK e spaCy, exibindo os resultados
    
    Args:
        forcar_tokenizacao_simples: Se True, ignora checkboxes de lematização/etiquetagem no spaCy
    """
    global limite_inicio, limite_fim, spacy_processado_completo, spacy_dados_processados
    
    if not hasattr(selecionar_modelo_spacy, 'pln') or selecionar_modelo_spacy.pln is None:
        messagebox.showwarning(
            "Modelo não carregado",
            "É necessário selecionar um modelo spaCy no menu Configurações antes de tokenizar.",
            parent=janela_principal
        )
        return
    
    aba_atual = texto_notebook.select()
    
    if aba_atual == str(frame_texto):
        texto = texto_text.get("1.0", tk.END).strip()
    else:
        sub_aba = wiki_sub_notebook.select()
        if sub_aba == str(tab_resumo):
            texto = wk_text_resumo.get("1.0", tk.END).strip()
        else:
            texto = wk_text_conteudo.get("1.0", tk.END).strip()
    
    if not texto:
        messagebox.showwarning("Texto vazio", "Não há texto para processar. Insira um texto ou busque na Wikipedia.", parent=janela_principal)
        return
    
    if limite_inicio is not None and limite_fim is not None:
        texto = texto[limite_inicio:limite_fim]
    
    erros = []
    total_nltk = 0
    total_spacy = 0
    
    # Processamento com NLTK
    try:
        if tipo_tokenizacao.get() == 2:
            tokens_nltk = ferramentas_nltk.tokenizar_sentencas(texto)
        else:
            tokens_nltk = ferramentas_nltk.tokenizar_texto(texto)
            
            if incluir_stopwords.get():
                tokens_nltk = ferramentas_nltk.remover_stopwords(tokens_nltk, idioma_stopwords.get())
            
            if tokenizar_types.get():
                tokens_nltk = ferramentas_nltk.obter_types(tokens_nltk)
        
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
        nltk_etq_total.pack(padx=5, pady=5)
        
    except Exception as e:
        erros.append(f"NLTK: {str(e)}")
    
    # Define variáveis de controle para lematização/etiquetagem
    usar_lematizacao = lematizar_spacy.get() and not forcar_tokenizacao_simples
    usar_etiquetagem = etiquetar_spacy.get() and not forcar_tokenizacao_simples
    
    # Processamento com spaCy
    try:
        pln = selecionar_modelo_spacy.pln
        modelo_nome = selecionar_modelo_spacy.modelo if hasattr(selecionar_modelo_spacy, 'modelo') else "Desconhecido"
        
        if usar_lematizacao or usar_etiquetagem:
            spacy_processado_completo = True
            dados = ferramentas_spacy.processar_completo(
                texto, pln,
                lematizar=usar_lematizacao,
                etiquetar=usar_etiquetagem
            )
            # Armazena dados estruturados para salvar em CSV/JSON
            # dados é uma lista de tuplas: (token,) ou (token, lema) ou (token, pos) ou (token, lema, pos)
            spacy_dados_processados = []
            for item in dados:
                dado = {"token": item[0]}
                idx = 1
                if usar_lematizacao:
                    dado["lema"] = item[idx]
                    idx += 1
                if usar_etiquetagem:
                    dado["POS tag"] = item[idx]
                spacy_dados_processados.append(dado)
            
            resultado_spacy = ferramentas_spacy.formatar_processamento_completo(
                dados,
                lematizar=usar_lematizacao,
                etiquetar=usar_etiquetagem
            )
            total_spacy = len(dados)
        else:
            spacy_processado_completo = False
            spacy_dados_processados = []
            tokens_spacy = ferramentas_spacy.tokenizar_texto(texto, pln)
            
            if incluir_stopwords.get():
                tokens_spacy = ferramentas_spacy.remover_stopwords(tokens_spacy, idioma_stopwords.get())
            
            if tokenizar_types.get():
                tokens_spacy = ferramentas_spacy.obter_types(tokens_spacy)
            
            # Formata tokens: por linha ou separados por vírgula
            if tokenizar_linhas.get():
                resultado_spacy = "\n".join(tokens_spacy)
            else:
                resultado_spacy = ferramentas_spacy.formatar_tokens_para_exibicao(tokens_spacy)
            total_spacy = len(tokens_spacy)
        
        spacy_text.config(state='normal')
        spacy_text.delete("1.0", tk.END)
        spacy_text.insert(tk.END, resultado_spacy)
        spacy_text.config(state='disabled')
        
        spacy_etq_total.config(text=f"Total de tokens: {total_spacy}")
        spacy_etq_total.pack(padx=5, pady=5)
        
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
                operacoes.append("etiquetagem morfossintática")
            if operacoes:
                msg = f"Processamento realizado com sucesso!\n\nOperações: {', '.join(operacoes)}"
            else:
                msg = "Tokenização realizada com sucesso em NLTK e spaCy!"
        messagebox.showinfo("Sucesso", msg, parent=janela_principal)


def analisar_sentimento():
    """Analisa o sentimento do texto usando spacytextblob"""
    if not hasattr(selecionar_modelo_spacy, 'pln') or selecionar_modelo_spacy.pln is None:
        messagebox.showwarning(
            "Modelo não carregado",
            "É necessário selecionar um modelo spaCy no menu Configurações antes de analisar sentimento.",
            parent=janela_principal
        )
        return
    
    aba_atual = texto_notebook.select()
    
    if aba_atual == str(frame_texto):
        texto = texto_text.get("1.0", tk.END).strip()
    else:
        sub_aba = wiki_sub_notebook.select()
        if sub_aba == str(tab_resumo):
            texto = wk_text_resumo.get("1.0", tk.END).strip()
        else:
            texto = wk_text_conteudo.get("1.0", tk.END).strip()
    
    if not texto:
        messagebox.showwarning("Texto vazio", "Não há texto para analisar. Insira um texto ou busque na Wikipedia.", parent=janela_principal)
        return
    
    try:
        pln = selecionar_modelo_spacy.pln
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
    texto_notebook.select(frame_texto)
    texto_text.delete("1.0", tk.END)
    texto_text.insert(tk.END, texto)
    atualizar_contador_texto()
    
    messagebox.showinfo("Corpus carregado", f"Texto carregado com sucesso!\n\nCorpus: {corpus_nome}\nArquivo: {arquivo}", parent=janela_principal)


def exibir_pos_tags():
    """Exibe as POS tags do spaCy no idioma selecionado."""
    idioma_pos = idioma if idioma in TEXTOS_POS_MODAL else "pt"
    textos = TEXTOS_POS_MODAL[idioma_pos]
    exemplos = EXEMPLOS_POS[idioma_pos]
    janela_tags = tk.Toplevel(janela_principal)
    janela_tags.title(textos["titulo_janela"])
    
    # Calcula metade do tamanho da janela principal
    largura = janela_principal.winfo_width() // 2
    altura = janela_principal.winfo_height() // 2
    
    janela_tags.geometry(f"{largura}x{altura}")
    janela_tags.transient(janela_principal)
    janela_tags.grab_set()
    janela_tags.lift()
    janela_tags.focus_set()
    
    # Centraliza a janela
    janela_tags.update_idletasks()
    x = janela_principal.winfo_x() + (janela_principal.winfo_width() // 2) - (largura // 2)
    y = janela_principal.winfo_y() + (janela_principal.winfo_height() // 2) - (altura // 2)
    janela_tags.geometry(f"+{x}+{y}")
    
    # Frame principal
    frame = tk2.Frame(janela_tags)
    frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    # Título
    titulo = tk2.Label(frame, text=textos["titulo"], font=("Open Sans", 12, "bold"))
    titulo.pack(pady=(0, 10))
    
    # Descrição
    descricao = tk2.Label(frame, text=textos["descricao"], font=("Open Sans", 10))
    descricao.pack(pady=(0, 10))
    
    # Frame com scrollbar
    frame_scroll = tk2.Frame(frame)
    frame_scroll.pack(fill=tk.BOTH, expand=True)
    
    scrollbar = tk2.Scrollbar(frame_scroll)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    texto_tags = tk.Text(frame_scroll, wrap=tk.WORD, yscrollcommand=scrollbar.set, state='normal', font=("Open Sans", 10))
    texto_tags.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    scrollbar.config(command=texto_tags.yview)
    
    # Configura tag para texto em negrito
    texto_tags.tag_configure("bold", font=("Open Sans", 10, "bold"))
    
    # Insere as tags com formatação
    for (tag, nome_en), (nome_tag, descricao_tag) in zip(
        POS_TAGS, textos["tags"]
    ):
        texto_tags.insert(tk.END, f"{tag}: ", "bold")
        nome_exibido = nome_tag if idioma == "en" else f"{nome_tag} ({nome_en})"
        texto_tags.insert(tk.END, f"{nome_exibido}\n")
        texto_tags.insert(tk.END, f"    {descricao_tag}\n")
        if tag in exemplos:
            texto_tags.insert(
                tk.END,
                f"    {textos['exemplo']} {exemplos[tag]}\n",
            )
        texto_tags.insert(tk.END, "\n")
    
    texto_tags.config(state='disabled')
    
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

utils.centralizar_janela_p(janela_principal, 0.8)

def carregar_configuracoes_salvas():
    """Carrega as configurações salvas e aplica ao programa"""
    global AGENTE_USUARIO, wiki_idioma, wiki, idioma
    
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
    
    if AGENTE_USUARIO and wiki_idioma:
        wiki = wikipediaapi.Wikipedia(language=wiki_idioma, user_agent=AGENTE_USUARIO)
    
    if config['spacy_modelo']:
        try:
            # Usa carregamento compatível com PyInstaller
            selecionar_modelo_spacy.pln = recursos.carregar_modelo_spacy(config['spacy_modelo'])
            selecionar_modelo_spacy.modelo = config['spacy_modelo']
        except Exception as e:
            print(f"Erro ao carregar modelo spaCy salvo: {e}")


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

def brlg_x_y(elemento=None):
    barra_rlg_y = tk2.Scrollbar(elemento.master, orient="vertical", command=elemento.yview)
    barra_rlg_x = tk2.Scrollbar(elemento.master, orient="horizontal", command=elemento.xview)

    def atualizar_y(first, last):
        barra_rlg_y.set(first, last)

        if float(first) == 0.0 and float(last) == 1.0:
            barra_rlg_y.pack_forget()
        else:
            barra_rlg_y.pack(side=tk.RIGHT, fill=tk.Y, before=elemento)

    def atualizar_x(first, last):
        barra_rlg_x.set(first, last)

        if float(first) == 0.0 and float(last) == 1.0:
            barra_rlg_x.pack_forget()
        else:
            barra_rlg_x.pack(side=tk.BOTTOM, fill=tk.X, before=elemento)

    elemento.configure(
        yscrollcommand=atualizar_y,
        xscrollcommand=atualizar_x
    )

    elemento.bind("<Configure>", lambda e: (
        atualizar_y(*elemento.yview()),
        atualizar_x(*elemento.xview())
    ))

    return barra_rlg_y, barra_rlg_x

def modal_tamanho ():
    """Exibe janela modal para configurar tamanho do texto de exibição"""

    def aplicar_tamanho():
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

        # Aplica aos widgets ttk que usam a fonte padrão do tema.
        estilo.configure(".", font=("", tamanho_widgets))

        # Aplica aos widgets Text da janela principal.
        for widget_texto in (
            texto_text,
            nltk_text,
            spacy_text,
            wk_text_resumo,
            wk_text_conteudo,
        ):
            widget_texto.configure(font=("", tamanho_texto))

        cb_tmn_txt.set("")

        janela_modal.destroy()

    janela_modal = tk.Toplevel(janela_principal)
    janela_modal.title("Configurar Tamanho do Texto de Exibição")
    janela_modal.transient(janela_principal)
    janela_modal.grab_set()
    janela_modal.focus_set()

    lbl_tamanho = tk2.Label(janela_modal, text="Selecione o tamanho dos elementos deexibição:")
    lbl_tamanho.pack(padx=10, pady=10)

    cb_tmn_wdgts = tk2.Combobox(janela_modal, values=list(ctrl_tamanho.keys()), state="readonly")
    cb_tmn_wdgts.pack(padx=10, pady=10)

    lbl_tmn_txt = tk2.Label(janela_modal, text="Selecione o tamanho do texto de exibição:")
    lbl_tmn_txt.pack(padx=10, pady=10)

    cb_tmn_txt = tk2.Combobox(janela_modal, values=list(ctrl_tamanho.keys()), state="readonly")
    cb_tmn_txt.pack(padx=10, pady=10)
    #
    btn_aplicar = tk2.Button(janela_modal, text="Aplicar", command=aplicar_tamanho)
    btn_aplicar.pack(pady=10)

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
menu_corpora.add_command(label=texto_menu("selecionar_corpus"), accelerator="Alt+C", command=lambda: ferramentas_nltk.janela_selecionar_corpora(janela_principal, carregar_texto_corpus))
janela_principal.bind("<Alt-c>", lambda event: ferramentas_nltk.janela_selecionar_corpora(janela_principal, carregar_texto_corpus))
barra_menu.add_cascade(label=texto_menu("corpora"), menu=menu_corpora, underline=0)

menu_config = tk.Menu(barra_menu, tearoff=0)
menu_config.add_command(label=texto_menu("configurar_wikipedia"), command=lambda: configurar_wiki.janela_wkcfg(janela_principal, atualizar_config_wiki, AGENTE_USUARIO))
menu_config.add_command(label=texto_menu("selecionar_modelo_spacy"), command=lambda: selecionar_modelo_spacy.abrir_janela_selecionar_modelo(janela_principal))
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

# Notebook esquerdo: Entrada e Wikipedia
texto_container = tk2.Frame(container_principal)
texto_container.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))

texto_notebook = tk2.Notebook(texto_container)
texto_notebook.pack(fill=tk.BOTH, expand=True)

# Menu central para botões
menu_central = tk2.Frame(container_principal)
menu_central.pack(side=tk.LEFT, padx=5, expand=True)

# === VARIÁVEIS DE CONTROLE ===
tipo_tokenizacao = tk.IntVar(value=1)
incluir_stopwords = tk.BooleanVar(value=False)
tokenizar_types = tk.BooleanVar(value=False)
tokenizar_linhas = tk.BooleanVar(value=False)
idioma_stopwords = tk.StringVar(value='portuguese')
lematizar_spacy = tk.BooleanVar(value=False)
etiquetar_spacy = tk.BooleanVar(value=False)


def atualizar_estado_btn_processar():
    """Ativa/desativa o botão Processar baseado nos checkboxes do spaCy"""
    try:
        if lematizar_spacy.get() or etiquetar_spacy.get():
            spacy_btn_processar.config(state='normal')
        else:
            spacy_btn_processar.config(state='disabled')
    except NameError:
        pass


def atualizar_estado_checkbuttons():
    """Bloqueia checkbuttons quando tokenizar em frases está selecionado"""
    if tipo_tokenizacao.get() == 2:
        mc_check_stopwords.config(state='disabled')
        mc_check_types.config(state='disabled')
        mc_rd_portugues.pack_forget()
        mc_rd_ingles.pack_forget()
        mc_rd_personalizadas.pack_forget()
        try:
            spacy_frame_opcoes.pack_forget()
        except NameError:
            pass
    else:
        mc_check_stopwords.config(state='normal')
        mc_check_types.config(state='normal')
        atualizar_visibilidade_idioma()
        try:
            if not spacy_frame_opcoes.winfo_ismapped():
                spacy_frame_opcoes.pack(padx=5, pady=5, after=spacy_etq_titulo)
        except (NameError, tk.TclError):
            pass


def atualizar_visibilidade_idioma():
    """Mostra/oculta radiobuttons de idioma baseado no checkbox de stopwords"""
    if incluir_stopwords.get():
        mc_check_types.pack_forget()
        mc_rd_portugues.pack(anchor='w', padx=20, pady=2)
        mc_rd_ingles.pack(anchor='w', padx=20, pady=2)
        mc_rd_personalizadas.pack(anchor='w', padx=20, pady=2)
        mc_check_types.pack(anchor='w', padx=10, pady=5)
    else:
        mc_rd_portugues.pack_forget()
        mc_rd_ingles.pack_forget()
        mc_rd_personalizadas.pack_forget()

def janela_stopwords_personalizadas():
    def ao_fechar_stopwords():
        """Callback para fechar a janela de stopwords personalizadas"""
        conteudo = js_text.get("1.0", "end").strip()
        if conteudo:
            idioma_stopwords.set("personalizadas")
        else:
            idioma_stopwords.set(False)
        janela_stopwords.destroy()

    """Abre uma janela para inclusão de stopwords personalizadas"""
    janela_stopwords = tk.Toplevel(janela_principal)
    janela_stopwords.title("Incluir Stopwords Personalizadas")
    janela_stopwords.geometry("400x300")
    js_etq = tk2.Label(janela_stopwords, text="Digite suas stopwords personalizadas separadas por \nvírgula, espaço ou nova linha:", justify="center")
    js_etq.pack(pady=10, padx=10)
    js_btn_arquivo = tk2.Button(janela_stopwords, text="Carregar de arquivo", command=lambda: ferramentas_nltk.carregar_stopwords_personalizadas_arquivo(js_text, janela_stopwords))
    js_btn_arquivo.pack(pady=5)
    js_text = tk.Text(janela_stopwords, wrap=tk.WORD)
    js_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    js_barra_rlg = tk.Scrollbar(js_text, command=js_text.yview, width=15)
    js_barra_rlg.pack(side=tk.RIGHT, fill=tk.Y)
    js_text.config(yscrollcommand=js_barra_rlg.set)
    janela_stopwords.protocol("WM_DELETE_WINDOW", ao_fechar_stopwords)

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

mc_frame_tokenizacao = tk2.LabelFrame(menu_central, text="Escolha o tipo de tokenização:")
mc_frame_tokenizacao.pack(pady=10)

mc_rd_palavras = tk2.Radiobutton(mc_frame_tokenizacao, text="Tokenizar em palavras", variable=tipo_tokenizacao, value=1, command=atualizar_estado_checkbuttons)
mc_rd_palavras.pack(anchor='w', padx=10, pady=5)

mc_rd_frases = tk2.Radiobutton(mc_frame_tokenizacao, text="Tokenizar em frases", variable=tipo_tokenizacao, value=2, command=lambda: [verificar_disponibilidade_frases(), atualizar_estado_checkbuttons()])
mc_rd_frases.pack(anchor='w', padx=10, pady=5)

mc_check_linha = tk2.Checkbutton(mc_frame_tokenizacao, text="Token por linha", variable=tokenizar_linhas)
mc_check_linha.pack(anchor='w', padx=10, pady=5)
Dica(mc_check_linha, "Exibe cada token em uma linha separada ao invés de separados por vírgula")

mc_check_stopwords = tk2.Checkbutton(mc_frame_tokenizacao, text="Incluir stopwords", variable=incluir_stopwords, command=atualizar_visibilidade_idioma)
mc_check_stopwords.pack(anchor='w', padx=10, pady=5)
Dica(mc_check_stopwords, "Stopwords são palavras de alta frequência sem muito conteúdo semântico")

mc_rd_portugues = tk2.Radiobutton(mc_frame_tokenizacao, text="Do português", variable=idioma_stopwords, value='portuguese')
mc_rd_ingles = tk2.Radiobutton(mc_frame_tokenizacao, text="Do inglês", variable=idioma_stopwords, value='english')
mc_rd_personalizadas = tk2.Radiobutton(mc_frame_tokenizacao, text="Personalizadas", variable=idioma_stopwords, value='personalizadas', command=janela_stopwords_personalizadas)

mc_check_types = tk2.Checkbutton(mc_frame_tokenizacao, text="Tokenizar types", variable=tokenizar_types)
Dica(mc_check_types, "Type é uma forma lexical distinta (cada palavra única)")
mc_check_types.pack(anchor='w', padx=10, pady=5)

mc_btn_tokenizar = tk2.Button(menu_central, text="Tokenizar", command=lambda: processar_tokenizacao(forcar_tokenizacao_simples=True))
mc_btn_tokenizar.pack(pady=10)
Dica(mc_btn_tokenizar, "Tokenizar é transformar um texto contínuo em partes manipuláveis")

# === NOTEBOOK DE RESULTADOS (NLTK e spaCy) ===
pln_container = tk2.Frame(container_principal, style="Frame.TFrame")
pln_container.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(5, 0))

pln_notebook = tk2.Notebook(pln_container)
pln_notebook.pack(fill=tk.BOTH, expand=True)


def equalizar_larguras(event=None):
    """Mantém os notebooks com larguras iguais ao redimensionar"""
    largura_total = container_principal.winfo_width()
    largura_toolbar = menu_central.winfo_width()
    largura_util = max(largura_total - largura_toolbar - 10, 100)
    metade = max(largura_util // 2, 100)
    texto_notebook.configure(width=metade)
    pln_notebook.configure(width=metade)


container_principal.bind("<Configure>", equalizar_larguras)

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

spacy_frame_opcoes = tk2.Frame(tab_spacy)
spacy_frame_opcoes.pack(padx=5, pady=5)

spacy_check_lematizar = tk2.Checkbutton(spacy_frame_opcoes, text="Lematizar", variable=lematizar_spacy, command=atualizar_estado_btn_processar)
spacy_check_lematizar.pack(side=tk.LEFT, padx=5)
Dica(spacy_check_lematizar, "Lematização reduz tokens à sua forma base")

spacy_check_etiquetar = tk2.Checkbutton(spacy_frame_opcoes, text="Etiquetar", variable=etiquetar_spacy, command=atualizar_estado_btn_processar)
spacy_check_etiquetar.pack(side=tk.LEFT, padx=5)
Dica(spacy_check_etiquetar, "Etiquetar (POS tag) atribui categorias gramaticais aos tokens")

spacy_btn_processar = tk2.Button(spacy_frame_opcoes, text="Processar", state='disabled', command=processar_tokenizacao)
spacy_btn_processar.pack(side=tk.LEFT, padx=5)

spacy_text = tk.Text(tab_spacy, state='disabled', tabs="90p", takefocus=False)
spacy_text.pack(fill=tk.BOTH, expand=False, padx=5, pady=5)
brlg_x_y(spacy_text)
spacy_etq_total = tk2.Label(tab_spacy, text="")

pln_notebook.add(tab_nltk, text="NLTK")
pln_notebook.add(tab_spacy, text="spaCy")

# Variável para controlar se o processamento spaCy foi feito com lematização/etiquetagem
spacy_processado_completo = False
spacy_dados_processados = []  # Armazena os dados estruturados do spaCy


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
        conteudo = spacy_text.get("1.0", tk.END).strip()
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
                    with open(caminho, "w", encoding="utf-8", newline='') as f:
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
    global janela_principal, estilo
    if modo_noturno.cget("text") == "☽":
        # Mudar para modo escuro
        janela_principal.style.theme_use("darkly")
        estilo.configure(".", font=("", 20))
        modo_noturno.config(text="☀")
    else:
        # Mudar para modo claro
        janela_principal.style.theme_use("cosmo")
        modo_noturno.config(text="☽")
        
# Frame de botões para salvar resultados
pln_frame_botoes = tk2.Frame(pln_container)
pln_frame_botoes.pack(side="bottom", pady=5, fill="x")

# Modo noturno
modo_noturno = tk2.Label(pln_frame_botoes, text="☽", font=('', 30), cursor="hand2")
modo_noturno.pack(side="right")
dicar_modo_noturno = Dica(modo_noturno, "Alternar entre modo claro e escuro")
modo_noturno.bind("<Button-1>", alternar_modo_noturno)

pln_btn_salvar = tk2.Button(pln_frame_botoes, text="Salvar", command=salvar_resultado)
pln_btn_salvar.pack(anchor="center", padx=10, pady=5)
dica_salvar = Dica(pln_btn_salvar, "Salvar texto em .txt")



# Vincula evento de troca de aba para atualizar a dica
pln_notebook.bind("<<NotebookTabChanged>>", atualizar_dica_salvar)

# === ABA ENTRADA ===
tab_texto = tk2.Frame(texto_notebook)
texto_etq_instrucao = tk2.Label(tab_texto, text="Insira o texto ou importe um txt:")
texto_text = tk.Text(tab_texto, wrap=tk.WORD)
texto_frame_botoes = tk2.Frame(texto_container)
texto_etq_contador = tk2.Label(texto_container, text="Caracteres: 0")


def limpar_texto():
    """Remove pontuação e converte para minúsculas"""
    global texto_foi_limpo_entrada, texto_foi_limpo_resumo, texto_foi_limpo_conteudo
    global texto_antes_limpar_entrada, texto_antes_limpar_resumo, texto_antes_limpar_conteudo
    
    aba_atual = texto_notebook.select()
    if aba_atual == str(frame_texto):
        widget_texto = texto_text
        conteudo = widget_texto.get("1.0", tk.END).strip()
    else:
        sub_aba = wiki_sub_notebook.select()
        if sub_aba == str(tab_resumo):
            widget_texto = wk_text_resumo
        else:
            widget_texto = wk_text_conteudo
        widget_texto.config(state='normal')
        conteudo = widget_texto.get("1.0", tk.END).strip()
    
    if not conteudo:
        if aba_atual != str(frame_texto):
            widget_texto.config(state='disabled')
        messagebox.showwarning("Texto vazio", "Não há texto para limpar.", parent=janela_principal)
        return
    
    confirmar = messagebox.askyesno(
        "Confirmar limpeza",
        "A limpeza removerá todos os sinais de pontuação e deixará todas as letras em minúsculas.\n\nDeseja continuar?",
        parent=janela_principal
    )
    if not confirmar:
        if aba_atual != str(frame_texto):
            widget_texto.config(state='disabled')
        return
    
    texto_antes_limpar_atual = conteudo
    sem_pontuacao = re.sub(r"[^\w\s]", "", conteudo)
    resultado = sem_pontuacao.lower()
    widget_texto.delete("1.0", tk.END)
    widget_texto.insert(tk.END, resultado)

    if aba_atual != str(frame_texto):
        widget_texto.config(state='disabled')
    
    if aba_atual == str(frame_texto):
        texto_foi_limpo_entrada = True
        texto_antes_limpar_entrada = texto_antes_limpar_atual
        atualizar_contador_texto()
        texto_btn_limpar.config(text="Restaurar Texto", command=restaurar_texto)
    else:
        sub_aba = wiki_sub_notebook.select()
        if sub_aba == str(tab_resumo):
            texto_foi_limpo_resumo = True
            texto_antes_limpar_resumo = texto_antes_limpar_atual
            atualizar_contador_resumo()
            wk_btn_limpar_resumo.config(text="Restaurar Texto", command=restaurar_texto)
        else:
            texto_foi_limpo_conteudo = True
            texto_antes_limpar_conteudo = texto_antes_limpar_atual
            atualizar_contador_conteudo()
            wk_btn_limpar_conteudo.config(text="Restaurar Texto", command=restaurar_texto)
    
    atualizar_estado_rd_frases()


def restaurar_texto():
    """Restaura o texto antes da limpeza"""
    global texto_foi_limpo_entrada, texto_foi_limpo_resumo, texto_foi_limpo_conteudo
    global texto_antes_limpar_entrada, texto_antes_limpar_resumo, texto_antes_limpar_conteudo
    
    aba_atual = texto_notebook.select()
    if aba_atual == str(frame_texto):
        if texto_antes_limpar_entrada is None:
            messagebox.showwarning("Sem texto original", "Não há texto original para restaurar.", parent=janela_principal)
            return
        texto_text.delete("1.0", tk.END)
        texto_text.insert(tk.END, texto_antes_limpar_entrada)
        atualizar_contador_texto()
        texto_foi_limpo_entrada = False
        texto_antes_limpar_entrada = None
        texto_btn_limpar.config(text="Limpar Texto", command=limpar_texto)
    else:
        sub_aba = wiki_sub_notebook.select()
        if sub_aba == str(tab_resumo):
            if texto_antes_limpar_resumo is None:
                messagebox.showwarning("Sem texto original", "Não há texto original para restaurar.", parent=janela_principal)
                return
            wk_text_resumo.config(state='normal')
            wk_text_resumo.delete("1.0", tk.END)
            wk_text_resumo.insert(tk.END, texto_antes_limpar_resumo)
            wk_text_resumo.config(state='disabled')
            atualizar_contador_resumo()
            texto_foi_limpo_resumo = False
            texto_antes_limpar_resumo = None
            wk_btn_limpar_resumo.config(text="Limpar Texto", command=limpar_texto)
        else:
            if texto_antes_limpar_conteudo is None:
                messagebox.showwarning("Sem texto original", "Não há texto original para restaurar.", parent=janela_principal)
                return
            wk_text_conteudo.config(state='normal')
            wk_text_conteudo.delete("1.0", tk.END)
            wk_text_conteudo.insert(tk.END, texto_antes_limpar_conteudo)
            wk_text_conteudo.config(state='disabled')
            atualizar_contador_conteudo()
            texto_foi_limpo_conteudo = False
            texto_antes_limpar_conteudo = None
            wk_btn_limpar_conteudo.config(text="Limpar Texto", command=limpar_texto)
    
    atualizar_estado_rd_frases()


# Botões da aba Entrada
texto_btn_limpar = tk2.Button(texto_frame_botoes, text="Limpar Texto", command=limpar_texto)
texto_btn_limitar = tk2.Button(texto_frame_botoes, text="Limitar Caracteres", command=definir_limites_caracteres)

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
resumo_header = tk2.Frame(tab_resumo)
wk_etq_resumo = tk2.Label(resumo_header, text="Resumo da página:")
wk_btn_limpar_resumo = tk2.Button(resumo_header, text="Limpar Texto", command=limpar_texto)
wk_btn_limitar_resumo = tk2.Button(resumo_header, text="Limitar Caracteres", command=definir_limites_caracteres)

wk_etq_resumo.pack(side=tk.LEFT)
wk_btn_limitar_resumo.pack(side=tk.RIGHT, padx=2)
wk_btn_limpar_resumo.pack(side=tk.RIGHT, padx=2)
resumo_header.pack(fill=tk.X, padx=5, pady=(5, 2))

wk_text_resumo = tk.Text(tab_resumo, state='disabled', takefocus=False, font=("", 20))
wk_text_resumo.pack(fill=tk.BOTH, expand=True, padx=5, pady=2)
brlg_y(wk_text_resumo)
wk_etq_contador = tk2.Label(wk_rdp_contador, text="Caracteres: 0")

# Aba Conteúdo
tab_conteudo = tk2.Frame(wiki_sub_notebook)
conteudo_header = tk2.Frame(tab_conteudo)
wk_etq_conteudo = tk2.Label(conteudo_header, text="Conteúdo completo:")
wk_btn_limpar_conteudo = tk2.Button(conteudo_header, text="Limpar Texto", command=limpar_texto)
wk_btn_limitar_conteudo = tk2.Button(conteudo_header, text="Limitar Caracteres", command=definir_limites_caracteres)

wk_etq_conteudo.pack(side=tk.LEFT)
wk_btn_limitar_conteudo.pack(side=tk.RIGHT, padx=2)
wk_btn_limpar_conteudo.pack(side=tk.RIGHT, padx=2)
conteudo_header.pack(fill=tk.X, padx=5, pady=(5, 2))

wk_text_conteudo = tk.Text(tab_conteudo, state='disabled', takefocus=False, font=("", 20))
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
texto_notebook.add(tab_texto, text="Entrada")
texto_notebook.add(tab_wiki, text="Wikipedia")

# Layout da aba Entrada
texto_frame_botoes.pack(side=tk.BOTTOM, pady=5)
texto_btn_limpar.pack(side=tk.LEFT, padx=5)
texto_btn_limitar.pack(side=tk.LEFT, padx=5)
texto_etq_contador.pack(side=tk.BOTTOM, padx=5, pady=2)
texto_etq_instrucao.pack(padx=5, pady=5)
texto_text.pack(padx=5, pady=5, fill=tk.BOTH, expand=True)
brlg_y(texto_text)


# Vincula eventos de atualização
texto_text.bind("<KeyRelease>", atualizar_contador_texto)
texto_text.bind("<<Modified>>", atualizar_contador_texto)

# Vincula eventos de troca de aba para atualizar estado do radiobutton "Tokenizar em frases"
texto_notebook.bind("<<NotebookTabChanged>>", atualizar_estado_rd_frases)
wiki_sub_notebook.bind("<<NotebookTabChanged>>", atualizar_estado_rd_frases)

# Equaliza larguras após a janela ser renderizada
janela_principal.after(100, equalizar_larguras)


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

if idioma is None:
    janela_principal.after(0, alterar_idioma)

janela_principal.mainloop()