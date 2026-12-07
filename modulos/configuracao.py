"""
Módulo para gerenciar configurações persistentes do programa.
Salva e carrega configurações de um arquivo config.ini.
Compatível com Windows e Linux, inclusive empacotado com PyInstaller.
"""

import configparser
import json
import os
from . import idiomas, recursos

ARQUIVO_CONFIG = "config.ini"


def obter_caminho_config():
    """
    Retorna o caminho completo do arquivo de configuração.
    Funciona em desenvolvimento e empacotado com PyInstaller.
    
    Returns:
        Caminho absoluto do arquivo config.ini
    """
    # Usa diretório do executável para salvar config ao lado do .exe
    diretorio_base = recursos.obter_diretorio_executavel()
    return os.path.join(diretorio_base, ARQUIVO_CONFIG)


def criar_config_padrao():
    """
    Cria um arquivo de configuração com valores padrão.
    
    Returns:
        Objeto ConfigParser com valores padrão
    """
    config = configparser.ConfigParser()
    
    config['Wikipedia'] = {
        'user_agent': '',
        'idioma': 'pt'
    }
    
    config['SpaCy'] = {
        'modelo': '',
        'diretorios_modelos': '[]',
    }
    
    config['Interface'] = {
        'idioma': idiomas.IDIOMA_PADRAO,
        'tamanho_widgets': idiomas.TAMANHO_PADRAO,
        'tamanho_texto': idiomas.TAMANHO_PADRAO,
    }

    return config


def carregar_configuracoes():
    """
    Carrega as configurações do arquivo config.ini.
    
    Returns:
        Dicionário com as configurações:
        - wiki_user_agent: Agente de usuário da Wikipedia
        - wiki_idioma: Idioma da Wikipedia
        - spacy_modelo: Modelo spaCy selecionado
        - spacy_diretorios_modelos: Diretórios adicionais de modelos spaCy
        - idioma_interface: Idioma da interface ('pt', 'en', 'fr', 'es' ou None)
        - tamanho_widgets: Tamanho configurado para os widgets gerais
        - tamanho_texto: Tamanho configurado para Texts e Entries
    """
    config = configparser.ConfigParser()
    caminho = obter_caminho_config()
    
    if not os.path.exists(caminho):
        return {
            'wiki_user_agent': '',
            'wiki_idioma': 'pt',
            'spacy_modelo': '',
            'spacy_diretorios_modelos': [],
            'idioma_interface': None,
            'tamanho_widgets': idiomas.TAMANHO_PADRAO,
            'tamanho_texto': idiomas.TAMANHO_PADRAO,
        }
    
    try:
        config.read(caminho, encoding='utf-8')
        idioma_lido = config.get('Interface', 'idioma', fallback=idiomas.IDIOMA_PADRAO).strip()
        
        return {
            'wiki_user_agent': config.get('Wikipedia', 'user_agent', fallback=''),
            'wiki_idioma': config.get('Wikipedia', 'idioma', fallback='pt'),
            'spacy_modelo': config.get('SpaCy', 'modelo', fallback=''),
            'spacy_diretorios_modelos': _ler_diretorios_modelos(config),
            'idioma_interface': idioma_lido or None,
            'tamanho_widgets': idiomas.normalizar_chave_tamanho(
                config.get('Interface', 'tamanho_widgets', fallback=idiomas.TAMANHO_PADRAO)
            ),
            'tamanho_texto': idiomas.normalizar_chave_tamanho(
                config.get('Interface', 'tamanho_texto', fallback=idiomas.TAMANHO_PADRAO)
            ),
        }
    except Exception as e:
        print(f"Erro ao carregar configurações: {e}")
        return {
            'wiki_user_agent': '',
            'wiki_idioma': 'pt',
            'spacy_modelo': '',
            'spacy_diretorios_modelos': [],
            'idioma_interface': idiomas.IDIOMA_PADRAO,
            'tamanho_widgets': idiomas.TAMANHO_PADRAO,
            'tamanho_texto': idiomas.TAMANHO_PADRAO,
        }


def salvar_configuracoes(
    wiki_user_agent=None,
    wiki_idioma=None,
    spacy_modelo=None,
    spacy_diretorios_modelos=None,
    idioma_interface=None,
    tamanho_widgets=None,
    tamanho_texto=None,
):
    """
    Salva as configurações no arquivo config.ini.
    Apenas atualiza os valores fornecidos (não-None).
    
    Args:
        wiki_user_agent: Agente de usuário para Wikipedia API
        wiki_idioma: Idioma da Wikipedia ('pt' ou 'en')
        spacy_modelo: Nome do modelo spaCy selecionado
        spacy_diretorios_modelos: Lista de diretórios adicionais de modelos spaCy
        idioma_interface: Idioma da interface ('pt', 'en', 'fr' ou 'es')
        tamanho_widgets: Tamanho escolhido para os demais widgets
        tamanho_texto: Tamanho escolhido para Texts e Entries
        
    Returns:
        True se salvou com sucesso, False caso contrário
    """
    config = configparser.ConfigParser()
    caminho = obter_caminho_config()
    
    if os.path.exists(caminho):
        config.read(caminho, encoding='utf-8')
    else:
        config = criar_config_padrao()
    
    # Garante que as seções existam
    if 'Wikipedia' not in config:
        config['Wikipedia'] = {}
    if 'SpaCy' not in config:
        config['SpaCy'] = {}
    if 'Interface' not in config:
        config['Interface'] = {}
    
    # Atualiza apenas os valores fornecidos
    if wiki_user_agent is not None:
        config['Wikipedia']['user_agent'] = wiki_user_agent
    
    if wiki_idioma is not None:
        config['Wikipedia']['idioma'] = wiki_idioma
    
    if spacy_modelo is not None:
        config['SpaCy']['modelo'] = spacy_modelo

    if spacy_diretorios_modelos is not None:
        config['SpaCy']['diretorios_modelos'] = json.dumps(
            spacy_diretorios_modelos,
            ensure_ascii=False,
        )

    if idioma_interface is not None:
        config['Interface']['idioma'] = idiomas.normalizar_idioma(idioma_interface)

    if tamanho_widgets is not None:
        config['Interface']['tamanho_widgets'] = idiomas.normalizar_chave_tamanho(
            tamanho_widgets
        )

    if tamanho_texto is not None:
        config['Interface']['tamanho_texto'] = idiomas.normalizar_chave_tamanho(
            tamanho_texto
        )
    
    try:
        with open(caminho, 'w', encoding='utf-8') as f:
            config.write(f)
        return True
    except Exception as e:
        print(f"Erro ao salvar configurações: {e}")
        return False


def config_existe():
    """
    Verifica se o arquivo de configuração existe.
    
    Returns:
        True se existe, False caso contrário
    """
    return os.path.exists(obter_caminho_config())


def _ler_diretorios_modelos(config):
    """Lê a lista de diretórios adicionais de modelos do INI."""
    valor = config.get('SpaCy', 'diretorios_modelos', fallback='[]')
    try:
        diretorios = json.loads(valor)
    except json.JSONDecodeError as erro:
        print(f"Erro ao ler diretórios de modelos spaCy: {erro}")
        return []

    if not isinstance(diretorios, list):
        print("A configuração de diretórios de modelos spaCy deve ser uma lista.")
        return []

    return [
        diretorio.strip()
        for diretorio in diretorios
        if isinstance(diretorio, str) and diretorio.strip()
    ]
