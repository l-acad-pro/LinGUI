"""Funções para tokenização e análises linguísticas com spaCy."""

import spacy


def tokenizar_texto(texto, pln):
    """
    Tokeniza o texto usando um modelo spaCy.
    
    Args:
        texto: Texto a ser tokenizado
        pln: Modelo spaCy carregado
        
    Returns:
        Lista de tokens (excluindo espaços em branco)
    """
    if pln is None:
        raise Exception("Nenhum modelo spaCy foi selecionado. Configure em Configurações > Selecionar Modelo SpaCy")
    
    doc = pln(texto)
    tokens = [token.text for token in doc if not token.is_space]
    return tokens


def tokenizar_sentencas(texto, pln):
    """Retorna as sentenças segmentadas pelo modelo spaCy carregado."""
    if pln is None:
        raise ValueError(
            "Nenhum modelo spaCy foi selecionado. Configure em "
            "Configurações > Selecionar Modelo SpaCy."
        )

    doc = pln(texto)
    try:
        return [sentenca.text.strip() for sentenca in doc.sents if sentenca.text.strip()]
    except ValueError as erro:
        raise ValueError(
            "O modelo spaCy não forneceu limites de sentença."
        ) from erro


def obter_stopwords(idioma='english', pln=None, personalizadas=None):
    """Obtém stopwords dos padrões linguísticos do spaCy ou da lista personalizada."""
    codigos_idioma = {
        'portuguese': 'pt',
        'english': 'en',
        'french': 'fr',
        'spanish': 'es',
    }

    if idioma == 'personalizadas':
        return {palavra.casefold() for palavra in (personalizadas or set())}
    if not idioma or idioma == '0':
        return set()

    codigo = codigos_idioma.get(idioma)
    if codigo is None:
        raise ValueError(f"Idioma de stopwords não suportado: {idioma}")

    if pln is not None and pln.lang == codigo:
        return pln.Defaults.stop_words

    classe_idioma = spacy.util.get_lang_class(codigo)
    return classe_idioma.Defaults.stop_words


def remover_stopwords(tokens, idioma='english', pln=None, personalizadas=None):
    """
    Remove stopwords dos tokens usando os padrões linguísticos do spaCy.
    
    Args:
        tokens: Lista de tokens
        idioma: Idioma dos padrões spaCy ou 'personalizadas'
        pln: Modelo spaCy carregado, quando disponível
        personalizadas: Stopwords fornecidas pelo usuário
        
    Returns:
        Lista de tokens sem stopwords
    """
    palavras_vazias = obter_stopwords(idioma, pln, personalizadas)
    return [token for token in tokens if token.casefold() not in palavras_vazias]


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


def obter_types_processados(dados, case_sensitive=True):
    """Mantém a primeira linha de cada token nos resultados com atributos."""
    vistos = set()
    dados_unicos = []
    for item in dados:
        chave = _chave_type(item[0], case_sensitive)
        if chave not in vistos:
            vistos.add(chave)
            dados_unicos.append(item)
    return dados_unicos


def formatar_tokens_para_exibicao(tokens):
    """
    Formata lista de tokens para exibição em widget Text.
    
    Args:
        tokens: Lista de tokens
        
    Returns:
        String formatada com tokens separados por vírgula
    """
    return ", ".join(tokens)


def lematizar_tokens(texto, pln):
    """
    Lematiza o texto usando spaCy (reduz palavras à forma base).
    
    Args:
        texto: Texto a ser lematizado
        pln: Modelo spaCy carregado
        
    Returns:
        Lista de lemas
    """
    if pln is None:
        raise Exception("Nenhum modelo spaCy foi selecionado. Configure em Configurações > Selecionar Modelo SpaCy")
    
    doc = pln(texto)
    lemas = [token.lemma_ for token in doc if not token.is_space]
    return lemas


def etiquetar_tokens(texto, pln):
    """
    Etiqueta o texto com POS tags usando spaCy.
    
    Args:
        texto: Texto a ser etiquetado
        pln: Modelo spaCy carregado
        
    Returns:
        Lista de tuplas (token, etiqueta_POS)
    """
    if pln is None:
        raise Exception("Nenhum modelo spaCy foi selecionado. Configure em Configurações > Selecionar Modelo SpaCy")
    
    doc = pln(texto)
    etiquetas = [(token.text, token.pos_) for token in doc if not token.is_space] # [(token.text, token.pos_) for token in doc if not token.is_space]
    return etiquetas


def processar_completo(
    texto,
    pln,
    lematizar=False,
    etiquetar=False,
    morfologia=False,
    entidades_nomeadas=False,
):
    """
    Processa o texto retornando os atributos selecionados para cada token.
    
    Args:
        texto: Texto a ser processado
        pln: Modelo spaCy carregado
        lematizar: Se True, inclui lema no resultado
        etiquetar: Se True, inclui etiqueta POS no resultado
        morfologia: Se True, inclui atributos morfológicos
        entidades_nomeadas: Se True, inclui a etiqueta IOB e o tipo de entidade
        
    Returns:
        Lista de tuplas com os dados solicitados
    """
    if pln is None:
        raise Exception("Nenhum modelo spaCy foi selecionado. Configure em Configurações > Selecionar Modelo SpaCy")

    doc = pln(texto)
    if morfologia and not doc.has_annotation("MORPH"):
        raise ValueError("O modelo spaCy não forneceu atributos morfológicos.")
    if entidades_nomeadas and not {'ner', 'entity_ruler'}.intersection(pln.pipe_names):
        raise ValueError("O modelo spaCy selecionado não possui componente de entidades nomeadas.")

    resultados = []

    for token in doc:
        if token.is_space:
            continue

        dados = [token.text]
        if lematizar:
            dados.append(token.lemma_)
        if etiquetar:
            dados.append(token.pos_)
        if morfologia:
            dados.append(str(token.morph))
        if entidades_nomeadas:
            entidade = (
                f"{token.ent_iob_}-{token.ent_type_}"
                if token.ent_type_
                else token.ent_iob_
            )
            dados.append(entidade)

        resultados.append(tuple(dados))

    return resultados


def processar_sentencas_com_entidades(texto, pln):
    """Retorna as frases do spaCy e as entidades nomeadas encontradas em cada uma."""
    if pln is None:
        raise ValueError(
            "Nenhum modelo spaCy foi selecionado. Configure em "
            "Configurações > Selecionar Modelo SpaCy."
        )
    if not {'ner', 'entity_ruler'}.intersection(pln.pipe_names):
        raise ValueError("O modelo spaCy selecionado não possui componente de entidades nomeadas.")

    doc = pln(texto)
    try:
        return [
            {
                "sentenca": sentenca.text.strip(),
                "entidades_nomeadas": "; ".join(
                    f"{entidade.text} ({entidade.label_})"
                    for entidade in sentenca.ents
                ),
            }
            for sentenca in doc.sents
            if sentenca.text.strip()
        ]
    except ValueError as erro:
        raise ValueError(
            "O modelo spaCy não forneceu limites de sentença."
        ) from erro


def formatar_processamento_completo(
    dados,
    lematizar=False,
    etiquetar=False,
    morfologia=False,
    entidades_nomeadas=False,
):
    """
    Formata os dados processados para exibição em widget Text.
    Cada token é exibido em uma linha com cabeçalhos e atributos solicitados.
    
    Args:
        dados: Lista de tuplas com os dados processados
        lematizar: Se True, inclui lema na formatação
        etiquetar: Se True, inclui etiqueta na formatação
        morfologia: Se True, inclui morfologia na formatação
        entidades_nomeadas: Se True, inclui a entidade na formatação
        
    Returns:
        String formatada com uma entrada por linha
    """
    cabecalhos = ["Token"]
    if lematizar:
        cabecalhos.append("Lema")
    if etiquetar:
        cabecalhos.append("POS")
    if morfologia:
        cabecalhos.append("Morfologia")
    if entidades_nomeadas:
        cabecalhos.append("Entidade nomeada (IOB)")

    linhas = ["\t".join(cabecalhos)]
    for item in dados:
        linhas.append("\t".join(item))
    return "\n".join(linhas)

def analisar_sentimento(texto, pln):
    """
    Realiza análise de sentimento usando spacytextblob integrado ao spaCy.
    
    Args:
        texto: Texto a analisar
        pln: Modelo spaCy carregado
        
    Returns:
        Dicionário com 'polaridade' e 'subjetividade' (valores entre -1 e 1)
    """
    if not texto or not texto.strip():
        raise Exception("Texto vazio para análise de sentimento")
    
    if pln is None:
        raise Exception("Nenhum modelo spaCy foi selecionado. Configure em Configurações > Selecionar Modelo SpaCy")
    
    try:
        # Adiciona o pipeline spacytextblob se não estiver presente
        if "spacytextblob" not in pln.pipe_names:
            from spacytextblob.spacytextblob import SpacyTextBlob
            pln.add_pipe("spacytextblob")
        
        doc = pln(texto)
        polaridade = doc._.blob.polarity
        subjetividade = doc._.blob.subjectivity
        
        return {
            'polaridade': round(polaridade, 1),
            'subjetividade': round(subjetividade, 1)
        }
    except Exception as e:
        raise Exception(f"Erro na análise de sentimento: {str(e)}")
