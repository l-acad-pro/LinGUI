"""Funções para tokenização e análises linguísticas com spaCy."""

import spacy
from . import idiomas


def tokenizar_texto(texto, pln, idioma_interface="pt"):
    """
    Tokeniza o texto usando um modelo spaCy.
    
    Args:
        texto: Texto a ser tokenizado
        pln: Modelo spaCy carregado
        idioma_interface: Código do idioma ativo da interface
        
    Returns:
        Lista de tokens (excluindo espaços em branco)
    """
    if pln is None:
        raise ValueError(
            idiomas.traduzir(
                "erro.spacy.modelo_nao_selecionado",
                idioma_interface,
            )
        )
    
    doc = pln(texto)
    tokens = [token.text for token in doc if not token.is_space]
    return tokens


def tokenizar_sentencas(texto, pln, idioma_interface="pt"):
    """Retorna as sentenças segmentadas pelo modelo spaCy carregado."""
    if pln is None:
        raise ValueError(
            idiomas.traduzir(
                "erro.spacy.modelo_nao_selecionado",
                idioma_interface,
            )
        )

    doc = pln(texto)
    try:
        return [sentenca.text.strip() for sentenca in doc.sents if sentenca.text.strip()]
    except ValueError as erro:
        raise ValueError(
            idiomas.traduzir(
                "erro.spacy.sem_limites_sentenca",
                idioma_interface,
            )
        ) from erro


def obter_stopwords(
    idioma='english',
    pln=None,
    personalizadas=None,
    idioma_interface="pt",
):
    """Obtém stopwords dos padrões linguísticos do spaCy ou da lista personalizada."""
    codigos_idioma = {
        'portuguese': 'pt',
        'english': 'en',
        'french': 'fr',
        'spanish': 'es',
    }

    if idioma == 'personalizadas':
        return {palavra.casefold() for palavra in (personalizadas or set())}
    if not idioma or idioma in {'0', 'False'}:
        return set()

    codigo = codigos_idioma.get(idioma)
    if codigo is None:
        raise ValueError(
            idiomas.traduzir(
                "erro.spacy.idioma_stopwords_invalido",
                idioma_interface,
                language=idioma,
            )
        )

    if pln is not None and pln.lang == codigo:
        return pln.Defaults.stop_words

    classe_idioma = spacy.util.get_lang_class(codigo)
    return classe_idioma.Defaults.stop_words


def remover_stopwords(
    tokens,
    idioma='english',
    pln=None,
    personalizadas=None,
    idioma_interface="pt",
):
    """
    Remove stopwords dos tokens usando os padrões linguísticos do spaCy.
    
    Args:
        tokens: Lista de tokens
        idioma: Idioma dos padrões spaCy ou 'personalizadas'
        pln: Modelo spaCy carregado, quando disponível
        personalizadas: Stopwords fornecidas pelo usuário
        idioma_interface: Código do idioma ativo da interface
        
    Returns:
        Lista de tokens sem stopwords
    """
    palavras_vazias = obter_stopwords(
        idioma,
        pln,
        personalizadas,
        idioma_interface=idioma_interface,
    )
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


def lematizar_tokens(texto, pln, idioma_interface="pt"):
    """
    Lematiza o texto usando spaCy (reduz palavras à forma base).
    
    Args:
        texto: Texto a ser lematizado
        pln: Modelo spaCy carregado
        idioma_interface: Código do idioma ativo da interface
        
    Returns:
        Lista de lemas
    """
    if pln is None:
        raise ValueError(
            idiomas.traduzir(
                "erro.spacy.modelo_nao_selecionado",
                idioma_interface,
            )
        )
    
    doc = pln(texto)
    lemas = [token.lemma_ for token in doc if not token.is_space]
    return lemas


def etiquetar_tokens(texto, pln, idioma_interface="pt"):
    """
    Etiqueta o texto com POS tags usando spaCy.
    
    Args:
        texto: Texto a ser etiquetado
        pln: Modelo spaCy carregado
        idioma_interface: Código do idioma ativo da interface
        
    Returns:
        Lista de tuplas (token, etiqueta_POS)
    """
    if pln is None:
        raise ValueError(
            idiomas.traduzir(
                "erro.spacy.modelo_nao_selecionado",
                idioma_interface,
            )
        )
    
    doc = pln(texto)
    etiquetas = [(token.text, token.pos_) for token in doc if not token.is_space]
    return etiquetas


def processar_completo(
    texto,
    pln,
    lematizar=False,
    etiquetar=False,
    morfologia=False,
    entidades_nomeadas=False,
    idioma_interface="pt",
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
        idioma_interface: Código do idioma ativo da interface
        
    Returns:
        Lista de tuplas com os dados solicitados
    """
    if pln is None:
        raise ValueError(
            idiomas.traduzir(
                "erro.spacy.modelo_nao_selecionado",
                idioma_interface,
            )
        )

    doc = pln(texto)
    if morfologia and not doc.has_annotation("MORPH"):
        raise ValueError(
            idiomas.traduzir("erro.spacy.sem_morfologia", idioma_interface)
        )
    if entidades_nomeadas and not {'ner', 'entity_ruler'}.intersection(pln.pipe_names):
        raise ValueError(
            idiomas.traduzir("erro.spacy.sem_entidades", idioma_interface)
        )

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


def processar_sentencas_com_entidades(texto, pln, idioma_interface="pt"):
    """Retorna as frases do spaCy e as entidades nomeadas encontradas em cada uma."""
    if pln is None:
        raise ValueError(
            idiomas.traduzir(
                "erro.spacy.modelo_nao_selecionado",
                idioma_interface,
            )
        )
    if not {'ner', 'entity_ruler'}.intersection(pln.pipe_names):
        raise ValueError(
            idiomas.traduzir("erro.spacy.sem_entidades", idioma_interface)
        )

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
            idiomas.traduzir(
                "erro.spacy.sem_limites_sentenca",
                idioma_interface,
            )
        ) from erro


def obter_cabecalhos_processamento(
    lematizar=False,
    etiquetar=False,
    morfologia=False,
    entidades_nomeadas=False,
    idioma_interface="pt",
):
    """Retorna a lista de cabeçalhos traduzidos do processamento completo."""
    cabecalhos = [
        idiomas.traduzir("resultado.cabecalho.token", idioma_interface)
    ]
    if lematizar:
        cabecalhos.append(
            idiomas.traduzir("resultado.cabecalho.lema", idioma_interface)
        )
    if etiquetar:
        cabecalhos.append(
            idiomas.traduzir("resultado.cabecalho.pos", idioma_interface)
        )
    if morfologia:
        cabecalhos.append(
            idiomas.traduzir(
                "resultado.cabecalho.morfologia",
                idioma_interface,
            )
        )
    if entidades_nomeadas:
        cabecalhos.append(
            idiomas.traduzir(
                "resultado.cabecalho.entidade_iob",
                idioma_interface,
            )
        )
    return cabecalhos


def formatar_processamento_completo(
    dados,
    lematizar=False,
    etiquetar=False,
    morfologia=False,
    entidades_nomeadas=False,
    idioma_interface="pt",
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
        idioma_interface: Código do idioma ativo da interface
        
    Returns:
        String formatada com uma entrada por linha
    """
    cabecalhos = obter_cabecalhos_processamento(
        lematizar=lematizar,
        etiquetar=etiquetar,
        morfologia=morfologia,
        entidades_nomeadas=entidades_nomeadas,
        idioma_interface=idioma_interface,
    )

    linhas = ["\t".join(cabecalhos)]
    for item in dados:
        linhas.append("\t".join(item))
    return "\n".join(linhas)


def analisar_sentimento(texto, pln, idioma_interface="pt"):
    """
    Realiza análise de sentimento usando spacytextblob integrado ao spaCy.
    
    Args:
        texto: Texto a analisar
        pln: Modelo spaCy carregado
        idioma_interface: Código do idioma ativo da interface
        
    Returns:
        Dicionário com 'polaridade' e 'subjetividade' (valores entre -1 e 1)
    """
    if not texto or not texto.strip():
        raise ValueError(
            idiomas.traduzir("erro.sentimento.texto_vazio", idioma_interface)
        )
    
    if pln is None:
        raise ValueError(
            idiomas.traduzir(
                "erro.spacy.modelo_nao_selecionado",
                idioma_interface,
            )
        )
    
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
        raise RuntimeError(
            idiomas.traduzir(
                "erro.sentimento.processar",
                idioma_interface,
                error=str(e),
            )
        ) from e
