# -*- mode: python ; coding: utf-8 -*-
"""
Arquivo de especificação do PyInstaller para o LinGUI no Linux (Ubuntu / GNOME).
Execute no Ubuntu com: pyinstaller LinGUI_linux.spec --clean
"""

import importlib.util
import os
import sys
from PyInstaller.utils.hooks import (
    collect_data_files,
    collect_submodules,
    copy_metadata,
)

SPEC_DIR = os.path.abspath(
    globals().get("SPECPATH") or os.getcwd()
)
if SPEC_DIR not in sys.path:
    sys.path.insert(0, SPEC_DIR)

block_cipher = None
datas = []
hiddenimports = []


def _pacote_instalado(nome_pacote):
    """Verifica se um pacote Python está disponível no ambiente de build."""
    try:
        return importlib.util.find_spec(nome_pacote) is not None
    except (ImportError, ModuleNotFoundError, ValueError):
        return False


def _adicionar_dados_pacote(nome_pacote, incluir_metadados=False):
    """Coleta arquivos de dados (e metadados opcionais) se o pacote existir."""
    if not _pacote_instalado(nome_pacote):
        print(f"⚠ Pacote '{nome_pacote}' não encontrado no ambiente")
        return False

    try:
        datas.extend(collect_data_files(nome_pacote))
    except Exception as erro:
        print(f"⚠ Erro ao coletar dados de '{nome_pacote}': {erro}")

    if incluir_metadados:
        try:
            datas.extend(copy_metadata(nome_pacote))
        except Exception:
            pass
    return True


def _adicionar_submodulos(nome_pacote):
    """Coleta todos os submódulos de um pacote se ele estiver instalado."""
    if not _pacote_instalado(nome_pacote):
        return
    try:
        hiddenimports.extend(collect_submodules(nome_pacote))
    except Exception as erro:
        print(f"⚠ Erro ao coletar submódulos de '{nome_pacote}': {erro}")


# 1. Módulos internos da aplicação (inclui importações tardias de PLN e idiomas)
_adicionar_submodulos("modulos")

# 2. Modelos spaCy dos quatro idiomas suportados
modelos_spacy = (
    "pt_core_news_sm",
    "en_core_web_sm",
    "fr_core_news_sm",
    "es_core_news_sm",
)
for modelo in modelos_spacy:
    if _adicionar_dados_pacote(modelo, incluir_metadados=True):
        hiddenimports.append(modelo)
        print(f"✓ Modelo spaCy '{modelo}' incluído")

# 3. Dados e metadados do ecossistema spaCy, TextBlob (sentimento) e ttkbootstrap
_adicionar_dados_pacote("spacy", incluir_metadados=True)
_adicionar_dados_pacote("spacy_lookups_data", incluir_metadados=True)
_adicionar_dados_pacote("thinc", incluir_metadados=True)
_adicionar_dados_pacote("spacytextblob", incluir_metadados=True)
_adicionar_dados_pacote("textblob", incluir_metadados=True)
_adicionar_dados_pacote("ttkbootstrap", incluir_metadados=True)

# 4. Recursos do NLTK pesquisados em todos os diretórios configurados em nltk.data.path
recursos_nltk = (
    "tokenizers/punkt",
    "tokenizers/punkt_tab",
    "corpora/stopwords",
    "corpora/machado",
    "corpora/gutenberg",
    "corpora/europarl_raw",
    "corpora/udhr2",
)
try:
    import nltk
    from modulos import recursos as recursos_app

    recursos_app.configurar_nltk_data()
    caminhos_nltk = list(
        dict.fromkeys(
            caminho
            for caminho in nltk.data.path
            if isinstance(caminho, str) and os.path.isdir(caminho)
        )
    )
    for recurso in recursos_nltk:
        recurso_relativo = os.path.normpath(recurso)
        incluido = False
        for base_nltk in caminhos_nltk:
            caminho_dir = os.path.join(base_nltk, recurso_relativo)
            caminho_zip = f"{caminho_dir}.zip"
            if os.path.isdir(caminho_dir):
                datas.append(
                    (caminho_dir, os.path.join("nltk_data", recurso_relativo))
                )
                print(f"✓ NLTK recurso '{recurso}' incluído de {base_nltk}")
                incluido = True
                break
            if os.path.isfile(caminho_zip):
                pasta_destino = os.path.join(
                    "nltk_data",
                    os.path.dirname(recurso_relativo),
                )
                datas.append((caminho_zip, pasta_destino))
                print(
                    f"✓ NLTK recurso compactado '{recurso}.zip' incluído de "
                    f"{base_nltk}"
                )
                incluido = True
                break
        if not incluido:
            print(f"⚠ NLTK recurso '{recurso}' não encontrado em nltk.data.path")
except Exception as erro:
    print(f"⚠ Erro ao coletar dados do NLTK: {erro}")

# 5. Hidden imports atualizados para spaCy 3.8+, NLTK 3.9+, TextBlob e interface
for pacote_submodulos in (
    "spacy.lang.pt",
    "spacy.lang.en",
    "spacy.lang.fr",
    "spacy.lang.es",
    "spacy.lang.xx",
    "spacytextblob",
    "textblob",
    "ttkbootstrap",
):
    _adicionar_submodulos(pacote_submodulos)

hiddenimports.extend(
    [
        "spacy",
        "spacy.pipeline",
        "spacy_lookups_data",
        "thinc",
        "thinc.api",
        "thinc.backends",
        "thinc.backends.numpy_ops",
        "confection",
        "cymem",
        "cymem.cymem",
        "preshed",
        "preshed.maps",
        "blis",
        "blis.py",
        "murmurhash",
        "murmurhash.mrmr",
        "wasabi",
        "srsly",
        "srsly.msgpack",
        "srsly.json",
        "catalogue",
        "weasel",
        "typer",
        "pydantic",
        "pydantic_core",
        "nltk",
        "nltk.tokenize",
        "nltk.tokenize.punkt",
        "nltk.corpus",
        "nltk.corpus.reader",
        "wikipediaapi",
        "tkinter",
        "tkinter.ttk",
        "tkinter.font",
        "tkinter.filedialog",
        "tkinter.messagebox",
        "PIL",
        "PIL._tkinter_finder",
    ]
)

# Remove duplicatas preservando ordem e filtra pacotes opcionais ausentes
hiddenimports = list(
    dict.fromkeys(
        modulo
        for modulo in hiddenimports
        if _pacote_instalado(modulo.split(".", 1)[0])
    )
)

a = Analysis(
    ["main.py"],
    pathex=[SPEC_DIR],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        "matplotlib",
        "scipy",
        "pandas",
        "numpy.testing",
        "IPython",
        "jupyter",
    ],
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

# === MODO STANDALONE (ONEFILE) PARA LINUX (UBUNTU / GNOME) ===
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name="LinGUI",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,  # Desativado no Linux para evitar falhas em .so (Tcl/Tk, thinc, blis)
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    target_arch=None,
    icon=None,  # No Ubuntu/GNOME, o ícone do lançador é definido via arquivo .desktop
)
