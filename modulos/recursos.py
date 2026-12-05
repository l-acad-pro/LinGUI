"""
Módulo para gerenciar recursos quando empacotado com PyInstaller.
Fornece funções para localizar arquivos e dados em ambos os ambientes.
"""

import json
import os
import re
import sys
from pathlib import Path


_SINAIS_PONTUACAO = (
    r"""!"#%&'()*,./:;?@[]_{}"""
    "-\\"
    "¡¿§¶·«»“”‘’‚‛„‟‹›…‐‑‒–—―"
    "、。，．！？；：・「」『』（）［］｛｝〈〉《》【】〔〕"
)
_RE_PONTUACAO = re.compile(f"[{re.escape(_SINAIS_PONTUACAO)}]")
_RE_ZERO_WIDTH_SPACE = re.compile(r"\u200b")
_RE_PALAVRA = re.compile(r"[\w\u0300-\u036f]")
_RE_LETRA = re.compile(r"[^\W\d_]")
_RE_NUMERO = re.compile(r"\d")
_RE_MARCA = re.compile(r"[\u0300-\u036f]")
_RE_ESPACO = re.compile(r"\s")

_PADROES_TEXTO_PROTEGIDO = (
    re.compile(r"(?i)\b(?:https?://|ftp://|www\.)[^\s<>]+"),
    re.compile(
        r"(?<![\w.+-])[\w.!#$%&'*+/=?^_`{|}~-]+@[\w.-]+\.[^\W\d_]{2,}",
        re.UNICODE,
    ),
    re.compile(r"(?<!\w)[#@][\w]+", re.UNICODE),
)


def _caractere_de_palavra(caractere):
    return bool(_RE_PALAVRA.fullmatch(caractere))


def _classe_ao_lado(texto, indice, direcao):
    while 0 <= indice < len(texto) and _RE_MARCA.fullmatch(texto[indice]):
        indice += direcao
    if not 0 <= indice < len(texto):
        return ""
    caractere = texto[indice]
    if _RE_LETRA.fullmatch(caractere):
        return "letra"
    if _RE_NUMERO.fullmatch(caractere):
        return "numero"
    return ""


def _preservar_pontuacao(texto, indice):
    caractere = texto[indice]
    anterior = texto[indice - 1] if indice else ""
    seguinte = texto[indice + 1] if indice + 1 < len(texto) else ""
    antes = bool(anterior) and _caractere_de_palavra(anterior)
    depois = bool(seguinte) and _caractere_de_palavra(seguinte)

    if caractere == ",":
        classe_antes = _classe_ao_lado(texto, indice - 1, -1)
        classe_depois = _classe_ao_lado(texto, indice + 1, 1)
        return bool(classe_antes) and classe_antes == classe_depois
    if caractere == "/":
        indice_antes = indice - 1
        indice_depois = indice + 1
        while indice_antes >= 0 and _RE_ESPACO.fullmatch(texto[indice_antes]):
            indice_antes -= 1
        while (
            indice_depois < len(texto)
            and _RE_ESPACO.fullmatch(texto[indice_depois])
        ):
            indice_depois += 1
        return (
            indice_antes >= 0
            and indice_depois < len(texto)
            and _caractere_de_palavra(texto[indice_antes])
            and _caractere_de_palavra(texto[indice_depois])
        )
    if caractere in "'’ʼ.@-&_‐‑":
        return antes and depois or (
            caractere in "-‐‑"
            and _RE_NUMERO.fullmatch(seguinte)
            and (not anterior or _RE_ESPACO.fullmatch(anterior))
        )
    if caractere == ":":
        return _RE_NUMERO.fullmatch(anterior) and _RE_NUMERO.fullmatch(seguinte)
    if caractere == "%":
        return _RE_NUMERO.fullmatch(anterior) and (
            not seguinte
            or _RE_ESPACO.fullmatch(seguinte)
            or _RE_PONTUACAO.fullmatch(seguinte)
        )
    return (
        caractere == "."
        and _RE_NUMERO.fullmatch(anterior)
        and _RE_NUMERO.fullmatch(seguinte)
    )


def remover_pontuacao_multilingue(texto):
    """Remove pontuação com regex, sem normalizar nem substituir caracteres."""
    texto = _RE_ZERO_WIDTH_SPACE.sub("", texto)
    protegidas = set()
    for indice_padrao, padrao in enumerate(_PADROES_TEXTO_PROTEGIDO):
        for correspondencia in padrao.finditer(texto):
            fim = correspondencia.end()
            if indice_padrao == 0:
                while fim > correspondencia.start() and texto[fim - 1] in ".,;:!?)]}»”’":
                    fim -= 1
            protegidas.update(range(correspondencia.start(), fim))

    def limpar(match):
        caractere = match.group()
        indice = match.start()
        if indice in protegidas and caractere != ",":
            return caractere
        return caractere if _preservar_pontuacao(texto, indice) else ""

    return _RE_PONTUACAO.sub(limpar, texto)


def esta_empacotado():
    """
    Verifica se o programa está rodando como executável PyInstaller.
    
    Returns:
        True se empacotado, False se em desenvolvimento
    """
    return getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS')


def obter_diretorio_base():
    """
    Retorna o diretório base do programa.
    
    Returns:
        Caminho do diretório base (diferente se empacotado ou não)
    """
    if esta_empacotado():
        # PyInstaller extrai para _MEIPASS
        return sys._MEIPASS
    else:
        # Desenvolvimento: diretório do projeto
        return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def obter_diretorio_executavel():
    """
    Retorna o diretório onde o executável está localizado.
    Útil para salvar arquivos de configuração ao lado do .exe
    
    Returns:
        Caminho do diretório do executável
    """
    if esta_empacotado():
        return os.path.dirname(sys.executable)
    else:
        return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def obter_caminho_recurso(caminho_relativo):
    """
    Obtém o caminho absoluto de um recurso.
    
    Args:
        caminho_relativo: Caminho relativo ao diretório base
        
    Returns:
        Caminho absoluto do recurso
    """
    return os.path.join(obter_diretorio_base(), caminho_relativo)


def configurar_nltk_data():
    """
    Configura o caminho dos dados NLTK quando empacotado.
    Deve ser chamado antes de usar funções NLTK.
    """
    import nltk
    
    if esta_empacotado():
        nltk_data_path = os.path.join(sys._MEIPASS, 'nltk_data')
        if os.path.exists(nltk_data_path):
            nltk.data.path.insert(0, nltk_data_path)
    
    # Também verifica diretório padrão do usuário
    user_nltk_data = os.path.expanduser('~/nltk_data')
    if os.path.exists(user_nltk_data) and user_nltk_data not in nltk.data.path:
        nltk.data.path.append(user_nltk_data)


def _ler_metadados_modelo(diretorio):
    """Lê os metadados de um diretório de pipeline spaCy válido."""
    caminho_meta = Path(diretorio) / "meta.json"
    if not caminho_meta.is_file():
        return None

    try:
        metadados = json.loads(caminho_meta.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None

    return metadados if isinstance(metadados, dict) else None


def _iterar_modelos_em_diretorio(diretorio, profundidade):
    """Procura modelos até uma profundidade limitada para evitar varreduras amplas."""
    raiz = Path(diretorio).expanduser()
    if not raiz.is_dir():
        return

    pendentes = [(raiz, 0)]
    while pendentes:
        atual, nivel = pendentes.pop()
        metadados = _ler_metadados_modelo(atual)
        if metadados is not None:
            subdiretorios_modelo = [
                item
                for item in _diretorios_imediatos(atual)
                if item.name.startswith(f"{atual.name}-")
                and _ler_metadados_modelo(item) is not None
            ]
            if subdiretorios_modelo:
                pendentes.extend(
                    (item, nivel + 1)
                    for item in reversed(subdiretorios_modelo)
                )
                continue
            yield atual
            continue
        if nivel >= profundidade:
            continue

        subdiretorios = _diretorios_imediatos(atual)
        pendentes.extend((item, nivel + 1) for item in reversed(subdiretorios))


def _diretorios_imediatos(diretorio):
    try:
        return sorted(
            (item for item in diretorio.iterdir() if item.is_dir()),
            key=lambda item: item.name.casefold(),
        )
    except OSError:
        return []


def _nome_modelo(metadados, diretorio):
    idioma = str(metadados.get("lang", "")).strip()
    nome = str(metadados.get("name", "")).strip()
    if idioma and nome:
        prefixo = f"{idioma}_"
        return nome if nome.startswith(prefixo) else f"{prefixo}{nome}"
    return Path(diretorio).name


def _rotulo_modelo(metadados, diretorio):
    nome = _nome_modelo(metadados, diretorio)
    versao = str(metadados.get("version", "")).strip()
    return f"{nome} ({versao})" if versao else nome


def _adicionar_modelo(modelos, identificador, rotulo):
    if identificador in modelos:
        return

    rotulos_existentes = {valor.casefold() for valor in modelos.values()}
    if rotulo.casefold() in rotulos_existentes:
        origem = Path(identificador).parent.name
        rotulo = f"{rotulo} — {origem or identificador}"
    modelos[identificador] = rotulo


def listar_modelos_spacy_disponiveis(diretorios_adicionais=()):
    """
    Lista modelos spaCy instalados, empacotados e encontrados nos diretórios informados.

    Os modelos instalados são obtidos do spaCy ativo. O retorno mapeia o
    identificador usado para carregar o modelo ao rótulo exibido.
    """
    from spacy.util import get_installed_models

    modelos = {}
    for nome in sorted(get_installed_models()):
        _adicionar_modelo(modelos, nome, nome)

    raizes = [
        (Path(diretorio).expanduser(), 2, False)
        for diretorio in diretorios_adicionais
        if isinstance(diretorio, (str, os.PathLike)) and str(diretorio).strip()
    ]
    if esta_empacotado():
        raizes.insert(0, (Path(sys._MEIPASS), 2, True))

    for raiz, profundidade, empacotado in raizes:
        for diretorio_modelo in _iterar_modelos_em_diretorio(raiz, profundidade):
            metadados = _ler_metadados_modelo(diretorio_modelo)
            nome = _nome_modelo(metadados, diretorio_modelo)
            if empacotado:
                identificador = nome
            else:
                identificador = str(diretorio_modelo.resolve())
            _adicionar_modelo(
                modelos,
                identificador,
                _rotulo_modelo(metadados, diretorio_modelo),
            )

    return dict(sorted(modelos.items(), key=lambda item: item[1].casefold()))


def carregar_modelo_spacy(nome_modelo):
    """
    Carrega um modelo spaCy de forma compatível com PyInstaller.
    
    Args:
        nome_modelo: Nome do modelo (ex: 'pt_core_news_sm')
        
    Returns:
        Modelo spaCy carregado
        
    Raises:
        Exception: Se o spaCy não puder carregar o modelo solicitado
    """
    import spacy

    caminho_modelo = Path(nome_modelo).expanduser()
    if caminho_modelo.is_dir():
        return spacy.load(caminho_modelo)

    if esta_empacotado():
        base = Path(sys._MEIPASS)
        modelo_dir = base / nome_modelo
        for diretorio_modelo in _iterar_modelos_em_diretorio(modelo_dir, 2):
            return spacy.load(diretorio_modelo)

    return spacy.load(nome_modelo)
