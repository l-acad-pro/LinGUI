"""
Módulo para gerenciar configurações persistentes do programa.
Salva e carrega configurações de um arquivo config.ini.
Compatível com Windows e Linux, inclusive empacotado com PyInstaller.
"""

import configparser
import os
from . import recursos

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
        'modelo': ''
    }
    
    config['Interface'] = {
        'idioma': 'pt',
        'tamanho_widgets': 'Médio',
        'tamanho_texto': 'Médio',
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
            'idioma_interface': None,
            'tamanho_widgets': 'Médio',
            'tamanho_texto': 'Médio',
        }
    
    try:
        config.read(caminho, encoding='utf-8')
        
        return {
            'wiki_user_agent': config.get('Wikipedia', 'user_agent', fallback=''),
            'wiki_idioma': config.get('Wikipedia', 'idioma', fallback='pt'),
            'spacy_modelo': config.get('SpaCy', 'modelo', fallback=''),
            'idioma_interface': config.get('Interface', 'idioma', fallback='pt'),
            'tamanho_widgets': config.get('Interface', 'tamanho_widgets', fallback='Médio'),
            'tamanho_texto': config.get('Interface', 'tamanho_texto', fallback='Médio'),
        }
    except Exception as e:
        print(f"Erro ao carregar configurações: {e}")
        return {
            'wiki_user_agent': '',
            'wiki_idioma': 'pt',
            'spacy_modelo': '',
            'idioma_interface': 'pt',
            'tamanho_widgets': 'Médio',
            'tamanho_texto': 'Médio',
        }


def salvar_configuracoes(
    wiki_user_agent=None,
    wiki_idioma=None,
    spacy_modelo=None,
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

    if idioma_interface is not None:
        config['Interface']['idioma'] = idioma_interface

    if tamanho_widgets is not None:
        config['Interface']['tamanho_widgets'] = tamanho_widgets

    if tamanho_texto is not None:
        config['Interface']['tamanho_texto'] = tamanho_texto
    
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
