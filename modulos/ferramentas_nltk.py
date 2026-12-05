"""
Ferramentas de Processamento de Linguagem Natural com NLTK.
Funções para tokenização, remoção de stopwords e seleção de corpora.
"""

import re

import nltk
from nltk.tokenize import word_tokenize, sent_tokenize
from nltk.corpus import europarl_raw, gutenberg, machado, udhr2
import tkinter as tk
import tkinter.ttk as tk2
import ttkbootstrap as tb
from tkinter import messagebox
from . import utils

def tokenizar_texto(texto):
    """
    Tokeniza o texto em palavras usando NLTK.
    
    Args:
        texto: Texto a ser tokenizado
        
    Returns:
        Lista de tokens (palavras)
    """
    try:
        tokens = word_tokenize(texto)
        return tokens
    except Exception as e:
        raise Exception(messagebox.showerror(
            "Erro de Tokenização",
            f"Não foi possível tokenizar o texto:\n{str(e)}"))


def tokenizar_sentencas(texto, idioma='english'):
    """
    Tokeniza o texto em sentenças usando NLTK.
    
    Args:
        texto: Texto a ser tokenizado
        
    Returns:
        Lista de sentenças
    """
    try:
        sentencas = sent_tokenize(texto, language=idioma)
        return sentencas
    except LookupError:
        nltk.download('punkt_tab', quiet=True)
        return sent_tokenize(texto, language=idioma)


def obter_stopwords(idioma='english'):
    """Retorna as stopwords do corpus NLTK para o idioma informado."""
    from nltk.corpus import stopwords

    try:
        return stopwords.words(idioma)
    except LookupError:
        nltk.download('stopwords', quiet=True)
        return stopwords.words(idioma)


def remover_stopwords(tokens, idioma='english'):
    """
    Remove stopwords da lista de tokens.
    
    Args:
        tokens: Lista de tokens
        idioma: 'english' ou 'portuguese'
        
    Returns:
        Lista de tokens sem stopwords
    """
    try:
        palavras_vazias = set(obter_stopwords(idioma))
        return [token for token in tokens if token.lower() not in palavras_vazias]
    except Exception as e:
        raise Exception(f"Erro ao remover stopwords: {str(e)}")


def _chave_type(token, case_sensitive):
    return token if case_sensitive else token.casefold()


def obter_types(tokens, case_sensitive=True):
    """
    Retorna apenas os types (tokens únicos) removendo duplicatas.
    
    Args:
        tokens: Lista de tokens
        case_sensitive: Se False, ignora diferenças entre maiúsculas e minúsculas
        
    Returns:
        Lista de tokens únicos mantendo ordem de ocorrência
    """
    vistos = set()
    types = []
    for token in tokens:
        chave = _chave_type(token, case_sensitive)
        if chave not in vistos:
            vistos.add(chave)
            types.append(token)
    return types


def formatar_tokens_para_exibicao(tokens):
    """
    Formata lista de tokens para exibição em widget Text.
    
    Args:
        tokens: Lista de tokens
        
    Returns:
        String formatada com tokens separados por vírgula
    """
    return ", ".join(tokens)


def verificar_corpora_disponiveis():
    """
    Verifica quais corpora estão disponíveis.
    
    Returns:
        Dicionário com informações dos corpora disponíveis
    """
    info_corpora = {
        'europarl_raw': {'disponivel': False, 'textos': []},
        'gutenberg': {'disponivel': False, 'textos': []},
        'machado': {'disponivel': False, 'textos': []},
        'udhr2': {'disponivel': False, 'textos': []}
    }
    
    idiomas_europarl = {
        'en': 'english',
        'pt': 'portuguese',
        'fr': 'french',
        'es': 'spanish',
    }
    for codigo, nome_idioma in idiomas_europarl.items():
        try:
            arquivos_idioma = getattr(europarl_raw, nome_idioma).fileids()
        except LookupError:
            continue
        info_corpora['europarl_raw']['textos'].extend(
            f'{codigo}/{arquivo}' for arquivo in arquivos_idioma
        )
    info_corpora['europarl_raw']['disponivel'] = bool(
        info_corpora['europarl_raw']['textos']
    )

    try:
        info_corpora['gutenberg']['textos'] = gutenberg.fileids()
        info_corpora['gutenberg']['disponivel'] = True
    except LookupError:
        pass
    
    try:
        info_corpora['machado']['textos'] = machado.fileids()
        info_corpora['machado']['disponivel'] = True
    except LookupError:
        pass

    try:
        info_corpora['udhr2']['textos'] = udhr2.fileids()
        info_corpora['udhr2']['disponivel'] = True
    except LookupError:
        pass
    
    return info_corpora


def filtrar_textos_por_idioma(nome_corpus, idioma, textos):
    """Filtra os identificadores de arquivo do Europarl e do UDHR2 por idioma."""
    if nome_corpus == 'europarl_raw':
        return [
            texto for texto in textos
            if texto.replace('\\', '/').split('/', 1)[0].casefold() == idioma
        ]

    nomes_idioma = {
        'en': ('en', 'eng', 'english'),
        'pt': ('pt', 'por', 'portuguese', 'portugues', 'português'),
        'es': ('es', 'spa', 'spanish', 'espanol', 'español'),
        'fr': ('fr', 'fra', 'fre', 'french', 'francais', 'français')
    }
    termos = nomes_idioma[idioma]
    return [
        texto for texto in textos
        if any(
            termo in re.findall(r"[^\W_]+", texto.casefold())
            for termo in termos
        )
    ]


def obter_texto_corpus(nome_corpus, arquivo):
    """
    Obtém o texto bruto de um arquivo do corpus.
    
    Args:
        nome_corpus: Nome do corpus ('gutenberg' ou 'machado')
        arquivo: Nome do arquivo dentro do corpus
        
    Returns:
        Texto bruto do arquivo
    """
    try:
        if nome_corpus == 'europarl_raw':
            idioma, arquivo = arquivo.split('/', 1)
            leitores = {
                'en': europarl_raw.english,
                'pt': europarl_raw.portuguese,
                'es': europarl_raw.spanish,
                'fr': europarl_raw.french
            }
            return leitores[idioma].raw(arquivo)
        elif nome_corpus == 'gutenberg':
            return gutenberg.raw(arquivo)
        elif nome_corpus == 'machado':
            return machado.raw(arquivo)
        elif nome_corpus == 'udhr2':
            return udhr2.raw(arquivo)
    except Exception as e:
        raise Exception(f"Erro ao carregar texto: {str(e)}")


def janela_selecionar_corpora(
    janela_pai,
    callback_carregar_texto,
    tamanho_widgets=10,
    tamanho_texto=9,
):
    """
    Abre uma janela para selecionar textos organizados por idioma.
    
    Args:
        janela_pai: Janela principal da aplicação
        callback_carregar_texto: Função para carregar texto selecionado
        tamanho_widgets: Tamanho configurado para elementos da interface
        tamanho_texto: Tamanho configurado para o texto exibido
    """
    janela = tk.Toplevel(janela_pai)
    janela.title("Selecionar Corpus NLTK")
    janela.transient(janela_pai)
    janela.grab_set()
    janela.lift()

    fonte_widget = ("Open Sans", tamanho_widgets)
    fonte_widget_negrito = ("Open Sans", tamanho_widgets, "bold")
    fonte_texto = ("Open Sans", tamanho_texto)
    estilo = tk2.Style()
    estilo.configure("SeletorCorpus.TButton", font=fonte_widget)
    
    # Frame superior com instruções
    frame_info = tk2.Frame(janela)
    frame_info.pack(fill=tk.X, padx=10, pady=10)
    
    tk2.Label(
        frame_info,
        text="Selecione um texto para carregá-lo na área de entrada:",
        font=fonte_widget_negrito,
    ).pack(anchor='w')
    
    # Cada aba reúne os corpora disponíveis para um idioma.
    notebook = tk2.Notebook(janela)
    notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
    
    info_corpora = verificar_corpora_disponiveis()
    selecao = {'corpus': None, 'arquivo': None}

    corpora_por_idioma = (
        (
            "pt",
            "Português",
            (
                ("machado", "Machado de Assis", None),
                ("europarl_raw", "Europarl", "pt"),
                ("udhr2", "UDHR2", "pt"),
            ),
        ),
        (
            "en",
            "Inglês",
            (
                ("gutenberg", "Gutenberg", None),
                ("europarl_raw", "Europarl", "en"),
                ("udhr2", "UDHR2", "en"),
            ),
        ),
        (
            "es",
            "Espanhol",
            (
                ("europarl_raw", "Europarl", "es"),
                ("udhr2", "UDHR2", "es"),
            ),
        ),
        (
            "fr",
            "Francês",
            (
                ("europarl_raw", "Europarl", "fr"),
                ("udhr2", "UDHR2", "fr"),
            ),
        ),
    )

    def criar_aba_idioma(nome_exibido, fontes):
        frame = tk2.Frame(notebook)
        itens = []
        fontes_indisponiveis = []

        for nome_corpus, titulo_corpus, codigo_idioma in fontes:
            info = info_corpora[nome_corpus]
            if not info['disponivel']:
                fontes_indisponiveis.append(nome_corpus)
                continue

            textos = info['textos']
            if codigo_idioma:
                textos = filtrar_textos_por_idioma(
                    nome_corpus,
                    codigo_idioma,
                    textos,
                )
            itens.extend(
                (f"{titulo_corpus} - {texto}", nome_corpus, texto)
                for texto in textos
            )

        texto_status = f"Total: {len(itens)} texto(s) disponível(is)"
        if fontes_indisponiveis:
            texto_status += (
                "\nIndisponíveis: "
                + ", ".join(sorted(set(fontes_indisponiveis)))
            )
        tk2.Label(
            frame,
            text=texto_status,
            font=fonte_widget,
            foreground="gray",
            wraplength=560,
        ).pack(side=tk.BOTTOM, pady=5)

        if itens:
            frame_lista = tk2.Frame(frame)
            frame_lista.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

            scrollbar = tk2.Scrollbar(frame_lista)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

            listbox = tk.Listbox(
                frame_lista,
                yscrollcommand=scrollbar.set,
                selectmode=tk.SINGLE,
                font=fonte_texto,
            )
            listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.config(command=listbox.yview)

            for rotulo, _, _ in itens:
                listbox.insert(tk.END, rotulo)

            def ao_selecionar(event):
                if listbox.curselection():
                    indice = listbox.curselection()[0]
                    _, selecao['corpus'], selecao['arquivo'] = itens[indice]

            listbox.bind('<<ListboxSelect>>', ao_selecionar)
            listbox.bind(
                '<Double-Button-1>',
                lambda event: carregar_e_fechar(),
            )
        elif fontes_indisponiveis:
            frame_msg = tk2.Frame(frame)
            frame_msg.pack(expand=True)
            for nome_corpus in sorted(set(fontes_indisponiveis)):
                tk2.Label(
                    frame_msg,
                    text=f"Corpus '{nome_corpus}' não disponível.",
                    font=fonte_widget_negrito,
                    foreground='red',
                ).pack(pady=5)
                tk2.Label(
                    frame_msg,
                    text=f"Baixe com: nltk.download('{nome_corpus}')",
                    font=fonte_texto,
                ).pack()
        else:
            tk2.Label(
                frame,
                text=f"Nenhum texto disponível em {nome_exibido}.",
                font=fonte_widget,
            ).pack(expand=True)

        return frame

    for _, nome_idioma, fontes in corpora_por_idioma:
        notebook.add(
            criar_aba_idioma(nome_idioma, fontes),
            text=nome_idioma,
        )
    
    # Frame de botões
    frame_botoes = tk2.Frame(janela)
    frame_botoes.pack(side=tk.BOTTOM, padx=10, pady=10)
    
    def carregar_e_fechar():
        """Carrega o texto selecionado e fecha a janela"""
        if not selecao['corpus'] or not selecao['arquivo']:
            messagebox.showwarning(
                "Seleção vazia",
                "Por favor, selecione um texto da lista.",
                parent=janela
            )
            return
        
        try:
            texto = obter_texto_corpus(selecao['corpus'], selecao['arquivo'])
            callback_carregar_texto(texto, selecao['corpus'], selecao['arquivo'])
            janela.destroy()
        except Exception as e:
            messagebox.showerror(
                "Erro ao carregar",
                f"Não foi possível carregar o texto:\n{str(e)}",
                parent=janela
            )
    
    btn_carregar = tk2.Button(
        frame_botoes,
        text="Carregar Texto",
        command=carregar_e_fechar,
        style="SeletorCorpus.TButton",
    )
    btn_carregar.pack(side=tk.LEFT, padx=5)

    btn_cancelar = tk2.Button(
        frame_botoes,
        text="Cancelar",
        command=janela.destroy,
        style="SeletorCorpus.TButton",
    )
    btn_cancelar.pack(side=tk.LEFT, padx=5)

    utils.centralizar_modal(janela)
    janela.focus_set()
