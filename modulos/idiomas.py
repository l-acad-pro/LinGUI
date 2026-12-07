"""
Catálogo central de internacionalização do LinGUI.
Contém todos os textos visíveis à pessoa usuária em português (pt),
inglês (en), francês (fr) e espanhol (es), além de funções auxiliares
de tradução, formatação numérica e validação de integridade do catálogo.

Fallback documentado:
- Quando um código de idioma ausente ou inválido é informado, utiliza-se
  `IDIOMA_PADRAO` ("pt").
- Chaves inexistentes levantam `KeyError` explicitamente para evitar
  textos ausentes silenciosos.
"""

import string

IDIOMA_PADRAO = "pt"

IDIOMAS_DISPONIVEIS = {
    "pt": "Português (Brasil)",
    "en": "English",
    "fr": "Français",
    "es": "Español",
}

SUBLINHADO_MENU = {
    "pt": (0, 0, 1, 1),
    "en": (0, 0, 0, 0),
    "fr": (0, 0, 0, 0),
    "es": (0, 0, 1, 1),
}

TAMANHOS_FONTE = {
    "pequeno": 12,
    "medio": 14,
    "grande": 16,
    "muito_grande": 18,
}

TAMANHO_PADRAO = "medio"

_MAPA_TAMANHOS_LEGADO = {
    "pequeno": "pequeno",
    "médio": "medio",
    "medio": "medio",
    "grande": "grande",
    "muito grande": "muito_grande",
    "muito_grande": "muito_grande",
    "small": "pequeno",
    "medium": "medio",
    "large": "grande",
    "very large": "muito_grande",
    "petit": "pequeno",
    "moyen": "medio",
    "grand": "grande",
    "très grand": "muito_grande",
    "pequeño": "pequeno",
    "mediano": "medio",
    "muy grande": "muito_grande",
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

_TEXTOS_PT = {
    # Janela principal
    "janela.titulo": "LinGUI",
    "janela.titulo_carregando": "LinGUI - Carregando recursos de PLN...",
    "janela.aviso_tema": (
        "O tema não pôde ser carregado. Verifique se possui o pacote "
        "'ttkbootstrap' instalado.\n\nInicializando com o Tkinter padrão."
    ),

    # Barra de menus
    "menu.arquivo": "Arquivo",
    "menu.abrir_arquivo": "Abrir Arquivo",
    "menu.sair": "Sair",
    "menu.corpora": "Corpora",
    "menu.selecionar_corpus": "Selecionar Corpus do NLTK",
    "menu.configuracoes": "Configurações",
    "menu.configurar_wikipedia": "Configurar API da Wikipedia",
    "menu.selecionar_modelo_spacy": "Selecionar Modelo spaCy",
    "menu.tamanho_texto": "Configurar tamanho do texto de exibição",
    "menu.alterar_idioma": "Alterar idioma",
    "menu.ajuda": "Ajuda",
    "menu.glossario": "Glossário de funcionalidades",
    "menu.sobre": "Sobre",
    "ajuda.sobre_texto": (
        "Software criado seguindo a filosofia de Software Livre do "
        "Robert Stallman."
    ),

    # Nomes de idiomas (para seletores de Wikipedia, corpora e stopwords)
    "idioma.nome.pt": "Português",
    "idioma.nome.en": "Inglês",
    "idioma.nome.fr": "Francês",
    "idioma.nome.es": "Espanhol",

    # Opções de tamanho de fonte
    "tamanho.pequeno": "Pequeno",
    "tamanho.medio": "Médio",
    "tamanho.grande": "Grande",
    "tamanho.muito_grande": "Muito Grande",

    # Botões comuns e de transformação de texto
    "botao.aplicar": "Aplicar",
    "botao.cancelar": "Cancelar",
    "botao.fechar": "Fechar",
    "botao.limpar_texto": "Limpar Texto",
    "botao.remover_limpeza": "Remover Limpeza",
    "botao.limitar_caracteres": "Limitar Caracteres",
    "botao.texto_original": "Texto Original",

    # Títulos genéricos de diálogos
    "dialogo.sucesso.titulo": "Sucesso",
    "dialogo.erro.titulo": "Erro",
    "dialogo.aviso.titulo": "Aviso",
    "dialogo.erro_salvar.titulo": "Erro ao salvar",
    "dialogo.selecao_necessaria.titulo": "Seleção necessária",
    "dialogo.selecao_vazia.titulo": "Seleção vazia",
    "dialogo.texto_vazio.titulo": "Texto vazio",

    # Abas e área de entrada / Wikipedia
    "aba.entrada": "Entrada",
    "aba.wikipedia": "Wikipedia",
    "aba.resumo": "Resumo",
    "aba.conteudo": "Conteúdo",
    "entrada.instrucao": "Insira o texto ou importe um txt:",
    "contador.caracteres": "Caracteres: {count}",
    "wikipedia.instrucao_busca": "Digite o título da página da Wikipedia:",
    "wikipedia.botao_buscar": "Buscar",
    "wikipedia.rotulo_resumo": "Resumo da página:",
    "wikipedia.rotulo_conteudo": "Conteúdo completo:",
    "wikipedia.rotulo_fonte": "Fonte:",
    "wikipedia.erro.config_necessaria_titulo": "Configuração necessária",
    "wikipedia.erro.config_necessaria_mensagem": (
        "É preciso configurar a API da Wikipedia no menu Configurações!"
    ),
    "wikipedia.erro.campo_vazio_titulo": "Campo vazio",
    "wikipedia.erro.campo_vazio_mensagem": (
        "Por favor, digite o título da página da Wikipedia!"
    ),
    "wikipedia.erro.nao_encontrada_titulo": "Página não encontrada",
    "wikipedia.erro.nao_encontrada_mensagem": (
        "A página '{page}' não foi encontrada na Wikipedia!"
    ),
    "wikipedia.erro.busca": "Ocorreu um erro ao buscar a página:\n{error}",

    # Painel central: sentimento, tokenização, stopwords e types
    "sentimento.botao": "Análise de Sentimentos",
    "sentimento.polaridade_vazia": "Polaridade: --",
    "sentimento.polaridade_positivo": "Polaridade: {value} (Positivo)",
    "sentimento.polaridade_negativo": "Polaridade: {value} (Negativo)",
    "sentimento.polaridade_neutro": "Polaridade: {value} (Neutro)",
    "sentimento.subjetividade_vazia": "Subjetividade: --",
    "sentimento.subjetividade": "Subjetividade: {value}",
    "tokenizacao.grupo_titulo": "Escolha o tipo de tokenização:",
    "tokenizacao.palavras": "Tokenizar em palavras",
    "tokenizacao.frases": "Tokenizar em frases",
    "tokenizacao.por_linha": "Token por linha",
    "tokenizacao.remover_stopwords": "Remover stopwords",
    "stopwords.do_portugues": "Do português",
    "stopwords.do_ingles": "Do inglês",
    "stopwords.do_frances": "Do francês",
    "stopwords.do_espanhol": "Do espanhol",
    "stopwords.personalizadas": "Personalizadas",
    "tokenizacao.types": "Tokenizar types",
    "tokenizacao.case_sensitive": "Diferenciar maiúsculas",
    "tokenizacao.case_insensitive": "Ignorar maiúsculas",
    "tokenizacao.botao_tokenizar": "Tokenizar",

    # Painel direito: resultados NLTK e spaCy
    "resultado.nltk.titulo": "Processamento com NLTK",
    "resultado.spacy.titulo": "Processar com spaCy",
    "spacy.opcao.lematizar": "Lematizar",
    "spacy.opcao.etiquetar": "Etiquetar",
    "spacy.opcao.morfologia": "Morfologia",
    "spacy.opcao.entidades": "Reconhecer entidades",
    "spacy.botao_processar": "Processar",
    "resultado.botao_salvar": "Salvar",
    "resultado.total_tokens": "Total de tokens: {count}",
    "resultado.total_frases": "Total de frases: {count}",

    # Cabeçalhos e rótulos dos resultados estruturados
    "resultado.cabecalho.token": "Token",
    "resultado.cabecalho.lema": "Lema",
    "resultado.cabecalho.pos": "POS",
    "resultado.cabecalho.morfologia": "Morfologia",
    "resultado.cabecalho.entidade_iob": "Entidade nomeada (IOB)",
    "resultado.cabecalho.frase": "Frase",
    "resultado.cabecalho.entidades_nomeadas": "Entidades nomeadas",
    "resultado.rotulo.frase": "Frase:",
    "resultado.rotulo.entidades_nomeadas": "Entidades nomeadas:",
    "resultado.entidades_nenhuma": "Nenhuma",

    # Tooltips (Dicas)
    "dica.wikipedia.buscar": (
        "Certifique-se de incluir inicial maiúscula e acentuação correta."
    ),
    "dica.modelo.adicionar_diretorio": (
        "Adiciona uma pasta para pesquisar modelos spaCy, inclusive modelos "
        "personalizados."
    ),
    "dica.sentimento.botao": "Analisa a polaridade e a subjetividade do texto",
    "dica.sentimento.polaridade": (
        "A polaridade indica se o texto é positivo, negativo ou neutro"
    ),
    "dica.sentimento.subjetividade": (
        "A subjetividade indica se o texto expressa opinião (maior valor) "
        "ou fato (menor valor)"
    ),
    "dica.tokenizacao.por_linha": (
        "Exibe cada token em uma linha separada em vez de separados por vírgula"
    ),
    "dica.tokenizacao.remover_stopwords": (
        "Remove palavras de alta frequência usando a lista spaCy selecionada"
    ),
    "dica.stopwords.portugues": (
        "Clique para ver a lista de stopwords do português"
    ),
    "dica.stopwords.ingles": "Clique para ver a lista de stopwords do inglês",
    "dica.stopwords.frances": "Clique para ver a lista de stopwords do francês",
    "dica.stopwords.espanhol": (
        "Clique para ver a lista de stopwords do espanhol"
    ),
    "dica.stopwords.personalizadas": "Editar lista de stopwords personalizadas",
    "dica.tokenizacao.types": (
        "Type é uma forma lexical distinta (cada palavra única)"
    ),
    "dica.tokenizacao.botao": (
        "Tokenizar é transformar um texto contínuo em partes manipuláveis"
    ),
    "dica.spacy.lematizar": "A lematização reduz tokens à sua forma-base",
    "dica.spacy.etiquetar": (
        "Etiquetar (POS tag) atribui categorias gramaticais aos tokens"
    ),
    "dica.spacy.morfologia": (
        "Exibe os atributos morfológicos atribuídos pelo modelo spaCy"
    ),
    "dica.spacy.entidades": (
        "Identifica entidades nomeadas nos tokens ou em cada frase"
    ),
    "dica.salvar.nltk": "Salvar texto em .txt",
    "dica.salvar.spacy": "Salvar texto em .txt, .csv ou .json",
    "dica.modo_noturno": "Alternar entre modo claro e escuro",

    # Diálogo: Alterar idioma
    "dialogo.idioma.titulo": "Selecionar Idioma",
    "dialogo.idioma.instrucao": "Selecione o idioma da interface:",
    "dialogo.idioma.escolha_obrigatoria": (
        "Escolha o idioma da interface para continuar."
    ),
    "dialogo.idioma.selecione_antes": "Selecione um idioma antes de aplicar.",
    "dialogo.idioma.erro_salvar": (
        "O idioma foi alterado nesta sessão, mas não foi possível salvar a "
        "preferência."
    ),

    # Diálogo: Configurar API da Wikipedia
    "dialogo.wikipedia.titulo": "Configuração da API da Wikipedia",
    "dialogo.wikipedia.instrucao_agente": (
        "Informe seu agente de usuário para usar a API da Wikipedia:\n\n"
        "Exemplo: Nome (Email)"
    ),
    "dialogo.wikipedia.selecionar_idioma": "Selecione o idioma:",
    "dialogo.wikipedia.agente_atual": "Agente de usuário atual: {agent}",
    "dialogo.wikipedia.botao_salvar": "Salvar configurações",
    "dialogo.wikipedia.botao_alterar": "Alterar agente de usuário",
    "dialogo.wikipedia.erro_vazio": "O campo não pode estar vazio!",
    "dialogo.wikipedia.erro_curto": (
        "O campo deve ter no mínimo 5 caracteres!"
    ),
    "dialogo.wikipedia.sucesso": (
        "Configurações atualizadas!\nIdioma: {language}\nUser Agent: {agent}"
    ),
    "dialogo.wikipedia.erro_salvar": (
        "As configurações da Wikipedia foram aplicadas nesta sessão, mas não "
        "foi possível salvá-las no arquivo config.ini."
    ),

    # Diálogo: Selecionar modelo spaCy
    "dialogo.modelo.titulo": "Selecionar Modelo spaCy",
    "dialogo.modelo.sobre_titulo": "Sobre os modelos",
    "dialogo.modelo.sobre_mensagem": (
        "Os modelos são carregados do dispositivo. Para mais informações "
        "sobre os modelos spaCy, consulte a documentação oficial em "
        "spacy.io/models"
    ),
    "dialogo.modelo.escolha": "Escolha o modelo:",
    "dialogo.modelo.transformer_titulo": "Modelo spaCy Transformer",
    "dialogo.modelo.transformer_mensagem": (
        "Este modelo termina em 'trf' e usa a arquitetura Transformer, que "
        "costuma processar textos mais lentamente e exigir mais recursos do "
        "que outros modelos spaCy."
    ),
    "dialogo.modelo.selecao_vazia": "Por favor, selecione um modelo da lista.",
    "dialogo.modelo.erro_salvar": (
        "O modelo foi carregado, mas não foi possível salvar a seleção."
    ),
    "dialogo.modelo.sucesso": "Modelo '{model}' carregado com sucesso!",
    "dialogo.modelo.erro_carregar": (
        "Não foi possível carregar o modelo '{model}':\n{error}"
    ),
    "dialogo.modelo.botao_selecionar": "Selecionar modelo",
    "dialogo.modelo.botao_adicionar_diretorio": "Adicionar diretório",
    "dialogo.modelo.escolher_diretorio": (
        "Selecione um diretório com modelos spaCy"
    ),
    "dialogo.modelo.diretorio_invalido_titulo": "Diretório inválido",
    "dialogo.modelo.erro_acessar_diretorio": (
        "Não foi possível acessar o diretório selecionado:\n{error}"
    ),
    "dialogo.modelo.pasta_invalida": "Selecione uma pasta válida.",
    "dialogo.modelo.diretorio_existente_titulo": "Diretório já adicionado",
    "dialogo.modelo.diretorio_existente_mensagem": (
        "Esse diretório já está sendo pesquisado."
    ),
    "dialogo.modelo.erro_salvar_diretorio": (
        "Não foi possível salvar o diretório no arquivo config.ini."
    ),
    "dialogo.modelo.diretorio_adicionado_titulo": "Diretório adicionado",
    "dialogo.modelo.nenhum_modelo_novo": (
        "O diretório foi salvo, mas nenhum modelo novo foi encontrado nele."
    ),

    # Diálogo: Tamanho do texto de exibição
    "dialogo.tamanho.titulo": "Configurar Tamanho do Texto de Exibição",
    "dialogo.tamanho.instrucao_widgets": (
        "Selecione o tamanho dos elementos de exibição:"
    ),
    "dialogo.tamanho.instrucao_texto": (
        "Selecione o tamanho do texto de exibição:"
    ),
    "dialogo.tamanho.selecione_ambos": (
        "Selecione os dois tamanhos antes de aplicar."
    ),
    "dialogo.tamanho.erro_salvar": (
        "Os tamanhos foram aplicados nesta sessão, mas não foi possível "
        "salvar as preferências."
    ),

    # Diálogo: Limitar caracteres
    "dialogo.limites.texto_vazio": "Não há texto para definir limites.",
    "dialogo.limites.titulo": "Limitar Caracteres",
    "dialogo.limites.caractere_inicial": (
        "Caractere inicial (1 a {max}; vazio = início):"
    ),
    "dialogo.limites.caractere_final": (
        "Caractere final (1 a {max}; vazio = fim):"
    ),
    "dialogo.limites.valor_invalido_titulo": "Valor inválido",
    "dialogo.limites.valor_invalido_mensagem": (
        "Informe números inteiros ou deixe o campo vazio."
    ),
    "dialogo.limites.intervalo_invalido_titulo": "Intervalo inválido",
    "dialogo.limites.intervalo_invalido_mensagem": (
        "Informe um intervalo válido entre 1 e {max}."
    ),

    # Diálogo: Limpar texto
    "dialogo.limpar.texto_vazio": "Não há texto para limpar.",
    "dialogo.limpar.titulo": "Limpar Texto",
    "dialogo.limpar.remover_pontuacao": "Remover sinais de pontuação",
    "dialogo.limpar.converter_minusculas": (
        "Deixar todo o texto em letras minúsculas"
    ),
    "dialogo.limpar.nenhuma_opcao_titulo": "Nenhuma opção selecionada",
    "dialogo.limpar.nenhuma_opcao_mensagem": (
        "Selecione ao menos uma opção para aplicar."
    ),

    # Diálogo: Stopwords personalizadas
    "dialogo.stopwords_personalizadas.titulo": (
        "Incluir Stopwords Personalizadas"
    ),
    "dialogo.stopwords_personalizadas.instrucao": (
        "Digite suas stopwords personalizadas separadas por\n"
        "vírgula, espaço ou quebra de linha:"
    ),
    "dialogo.stopwords_personalizadas.botao_arquivo": "Carregar de arquivo",
    "dialogo.stopwords_personalizadas.botao_adicionar": "Adicionar Stopwords",
    "dialogo.stopwords_personalizadas.abrir_titulo": (
        "Selecionar arquivo de stopwords"
    ),
    "dialogo.stopwords_personalizadas.erro_arquivo_titulo": (
        "Erro ao carregar arquivo"
    ),
    "dialogo.stopwords_personalizadas.erro_arquivo_mensagem": (
        "Não foi possível ler o arquivo:\n{error}"
    ),

    # Diálogo: Lista de stopwords por idioma
    "dialogo.lista_stopwords.titulo": "Stopwords - {language}",
    "dialogo.lista_stopwords.cabecalho_aba": (
        "Lista de stopwords de {language} — {source}"
    ),
    "dialogo.lista_stopwords.total": "Total de stopwords: {count}",
    "dialogo.lista_stopwords.total_indisponivel": (
        "Total de stopwords: indisponível"
    ),
    "dialogo.lista_stopwords.erro_nltk": (
        "Não foi possível carregar as stopwords do NLTK:\n{error}"
    ),
    "dialogo.lista_stopwords.sem_modelo_spacy": (
        "Não há modelo spaCy configurado para {language}."
    ),
    "dialogo.lista_stopwords.modelo_nao_instalado": (
        "O modelo spaCy '{model}' não está instalado."
    ),
    "dialogo.lista_stopwords.erro_carregar_spacy": (
        "Não foi possível carregar o modelo spaCy '{model}':\n{error}"
    ),

    # Diálogo e fluxo: Corpora do NLTK
    "corpus.janela.titulo": "Selecionar Corpus NLTK",
    "corpus.janela.instrucao": (
        "Selecione um texto para carregá-lo na área de entrada:"
    ),
    "corpus.janela.total_disponiveis": (
        "Total: {count} texto(s) disponível(is)"
    ),
    "corpus.janela.total_com_indisponiveis": (
        "Total: {count} texto(s) disponível(is)\nIndisponíveis: {sources}"
    ),
    "corpus.janela.indisponivel": "Corpus '{corpus}' não disponível.",
    "corpus.janela.instrucao_download": "Baixe com: nltk.download('{corpus}')",
    "corpus.janela.nenhum_texto": "Nenhum texto disponível em {language}.",
    "corpus.botao.carregar": "Carregar Texto",
    "corpus.erro.selecao_vazia": "Por favor, selecione um texto da lista.",
    "corpus.erro.carregar_titulo": "Erro ao carregar",
    "corpus.erro.carregar_mensagem": (
        "Não foi possível carregar o texto:\n{error}"
    ),
    "corpus.sucesso.titulo": "Corpus carregado",
    "corpus.sucesso.mensagem": (
        "Texto carregado com sucesso!\n\nCorpus: {corpus}\nArquivo: {file}"
    ),

    # Abertura e salvamento de arquivos
    "arquivo.filtro.txt": "Arquivo de texto",
    "arquivo.filtro.csv": "Arquivo CSV",
    "arquivo.filtro.json": "Arquivo JSON",
    "arquivo.abrir.titulo": "Selecione um arquivo de texto",
    "arquivo.abrir.erro_titulo": "Erro ao abrir",
    "arquivo.abrir.erro_mensagem": (
        "Não foi possível abrir o arquivo:\n{error}"
    ),
    "salvar.erro.vazio": "Não há resultado para salvar.",
    "salvar.nltk.titulo": "Salvar resultado NLTK",
    "salvar.spacy.titulo": "Salvar resultado spaCy",
    "salvar.sucesso": "Arquivo salvo em:\n{path}",
    "salvar.erro.falha": "Erro ao salvar arquivo:\n{error}",

    # Processamento, validação e erros de PLN
    "processamento.limite_spacy.titulo": "Limite de caracteres do spaCy",
    "processamento.limite_spacy.mensagem": (
        "O spaCy tem um limite padrão de {limit} de caracteres por texto. "
        "O texto atual contém {count} caracteres; reduza o texto para "
        "continuar."
    ),
    "processamento.sem_modelo.titulo": "Modelo não carregado",
    "processamento.sem_modelo.tokenizar": (
        "É necessário selecionar um modelo spaCy no menu Configurações antes "
        "de tokenizar."
    ),
    "processamento.sem_modelo.sentimento": (
        "É necessário selecionar um modelo spaCy no menu Configurações antes "
        "de analisar sentimento."
    ),
    "processamento.texto_vazio.processar": (
        "Não há texto para processar. Insira um texto ou busque na Wikipedia."
    ),
    "processamento.texto_vazio.analisar": (
        "Não há texto para analisar. Insira um texto ou busque na Wikipedia."
    ),
    "processamento.erros": "Erros durante o processamento:\n{errors}",
    "processamento.sucesso.tokenizacao": (
        "Tokenização realizada com sucesso em NLTK e spaCy!"
    ),
    "processamento.sucesso.completo": (
        "Processamento realizado com sucesso!\n\nOperações: {operations}"
    ),
    "processamento.operacao.lematizacao": "lematização",
    "processamento.operacao.pos": "etiquetagem morfossintática",
    "processamento.operacao.pos_frases": (
        "etiquetagem morfossintática por frase"
    ),
    "processamento.operacao.morfologia": "morfologia",
    "processamento.operacao.entidades": "entidades nomeadas",
    "processamento.operacao.entidades_frases": (
        "entidades nomeadas por frase"
    ),

    # Erros internos dos módulos NLTK / spaCy / carregamento
    "erro.nlp.carregar_modulos_titulo": "Erro ao carregar recursos de PLN",
    "erro.nlp.carregar_modulos_mensagem": (
        "Não foi possível carregar os módulos de processamento:\n{error}"
    ),
    "erro.nlp.carregar_modelo_titulo": "Erro ao carregar modelo spaCy",
    "erro.nlp.carregar_modelo_mensagem": (
        "Não foi possível carregar o modelo '{model}':\n{error}"
    ),
    "erro.nltk.tokenizar": "Não foi possível tokenizar o texto:\n{error}",
    "erro.nltk.stopwords": "Erro ao remover stopwords: {error}",
    "erro.corpus.carregar_texto": "Erro ao carregar texto: {error}",
    "erro.spacy.modelo_nao_selecionado": (
        "Nenhum modelo spaCy foi selecionado. Configure em "
        "Configurações > Selecionar Modelo spaCy."
    ),
    "erro.spacy.sem_limites_sentenca": (
        "O modelo spaCy não forneceu limites de sentença."
    ),
    "erro.spacy.idioma_stopwords_invalido": (
        "Idioma de stopwords não suportado: {language}"
    ),
    "erro.spacy.sem_morfologia": (
        "O modelo spaCy não forneceu atributos morfológicos."
    ),
    "erro.spacy.sem_entidades": (
        "O modelo spaCy selecionado não possui componente de entidades "
        "nomeadas."
    ),
    "erro.sentimento.texto_vazio": "Texto vazio para análise de sentimento.",
    "erro.sentimento.processar": "Erro na análise de sentimento: {error}",

    # Glossário de funcionalidades
    "glossario.janela.titulo": "Glossário de funcionalidades",
    "glossario.titulo_geral": "Como interpretar os resultados",
    "glossario.descricao_geral": (
        "Consulte as abas para entender os campos exibidos no processamento."
    ),
    "glossario.aba.token_lema": "Token e lema",
    "glossario.aba.pos": "POS",
    "glossario.aba.morfologia": "Morfologia",
    "glossario.aba.entidades": "Entidades",
    "glossario.token_lema.explicacao": (
        "Token: unidade identificada pelo tokenizador; pode ser uma palavra, "
        "parte de palavra ou sinal de pontuação. Os espaços não aparecem na "
        "tabela de processamento completo.\n\n"
        "Lema: forma-base atribuída pelo modelo. Por exemplo, formas como "
        "\"trabalha\" podem ser reduzidas a \"trabalhar\". A análise depende "
        "do idioma e do modelo selecionado.\n\n"
    ),
    "glossario.token_lema.titulo_exemplo": (
        "Exemplo produzido pelo modelo ativo\n"
    ),
    "glossario.token_lema.sem_modelo": (
        "Nenhum modelo spaCy está carregado. Exemplo ilustrativo: "
        "\"Casas bonitas!\" pode ser tokenizado como \"Casas\", "
        "\"bonitas\" e \"!\", com lemas \"casa\", \"bonito\" e \"!\".\n"
    ),
    "glossario.token_lema.modelo_ativo": "Modelo: {model}\n",
    "glossario.token_lema.cabecalho_exemplo": (
        "Token | Lema | POS | Morph | Entidade nomeada (IOB)\n"
    ),
    "glossario.valor_vazio": "(vazio)",
    "glossario.pos.titulo": "POS Tags Universais do spaCy",
    "glossario.pos.descricao": (
        "Etiquetas utilizadas para classificação morfossintática dos tokens:"
    ),
    "glossario.pos.observacao": (
        "As categorias abaixo são as etiquetas universais POS. Um modelo "
        "pode não atribuir todas elas; SPACE é listado, mas espaços são "
        "ignorados na tabela de processamento completo.\n\n"
    ),
    "glossario.pos.exemplo_rotulo": "Exemplo:",
    "glossario.morfologia.introducao": (
        "Morph é uma lista de atributos morfossintáticos no formato "
        "atributo=valor, separados por |. Por exemplo, "
        "Gender=Fem|Number=Sing indica gênero feminino e número singular. "
        "Um campo vazio significa que o modelo não forneceu atributos para "
        "aquele token.\n\n"
    ),
    "glossario.morfologia.valores_modelo": (
        "Valores disponíveis em {model}:\n\n"
    ),
    "glossario.morfologia.linha_atributo": (
        "{description}. Valores: {values}.\n"
    ),
    "glossario.morfologia.atributo_padrao": (
        "atributo morfológico definido pelo modelo"
    ),
    "glossario.morfologia.sem_modelo": (
        "Carregue um modelo para consultar os atributos e valores "
        "específicos dele. Exemplos comuns são Gender=Fem, Number=Sing, "
        "Tense=Pres e VerbForm=Fin.\n"
    ),
    "glossario.morfologia.sem_inventario": (
        "O modelo ativo não disponibiliza um inventário de atributos "
        "morfológicos.\n"
    ),
    "glossario.entidades.introducao": (
        "Tipos de entidade são as categorias que o modelo atribui às "
        "entidades nomeadas, como PER (pessoa), ORG (organização) e LOC "
        "(local). A lista abaixo mostra os tipos reconhecidos pelo modelo "
        "ativo e exemplos ilustrativos.\n\n"
    ),
    "glossario.entidades.linha_rotulo": (
        "{description}; exemplo: {example}.\n"
    ),
    "glossario.entidades.categoria_padrao": "categoria definida pelo modelo",
    "glossario.entidades.exemplo_padrao": "exemplo depende do texto",
    "glossario.entidades.sem_modelo": (
        "Nenhum modelo está carregado para listar seus rótulos. Exemplos "
        "comuns são PER/PERSON (pessoa), ORG (organização), LOC (local) "
        "e GPE (localidade geopolítica).\n"
    ),
    "glossario.entidades.sem_rotulos": (
        "O modelo ativo não disponibiliza rótulos de entidades nomeadas.\n"
    ),
    "glossario.entidades.explicacao_iob": (
        "\nIOB marca a posição de cada token na entidade:\n"
        "B = primeiro token da entidade (ex.: B-PER);\n"
        "I = token seguinte da mesma entidade (ex.: I-PER);\n"
        "O = token fora de uma entidade reconhecida.\n\n"
        "Na coluna, a marca IOB aparece junto ao tipo de entidade: B-PER "
        "indica o primeiro token de uma entidade do tipo pessoa; I-ORG "
        "indica um token que dá continuidade a uma entidade do tipo "
        "organização; O indica que o token não pertence a uma entidade "
        "reconhecida."
    ),
}

_TEXTOS_EN = {
    # Main window
    "janela.titulo": "LinGUI",
    "janela.titulo_carregando": "LinGUI - Loading NLP resources...",
    "janela.aviso_tema": (
        "The theme could not be loaded. Please check whether the "
        "'ttkbootstrap' package is installed.\n\nStarting with standard "
        "Tkinter."
    ),

    # Menu bar
    "menu.arquivo": "File",
    "menu.abrir_arquivo": "Open File",
    "menu.sair": "Exit",
    "menu.corpora": "Corpora",
    "menu.selecionar_corpus": "Select NLTK Corpus",
    "menu.configuracoes": "Settings",
    "menu.configurar_wikipedia": "Configure Wikipedia API",
    "menu.selecionar_modelo_spacy": "Select spaCy Model",
    "menu.tamanho_texto": "Configure display text size",
    "menu.alterar_idioma": "Change language",
    "menu.ajuda": "Help",
    "menu.glossario": "Feature Glossary",
    "menu.sobre": "About",
    "ajuda.sobre_texto": (
        "Software created following Robert Stallman's Free Software "
        "philosophy."
    ),

    # Language names
    "idioma.nome.pt": "Portuguese",
    "idioma.nome.en": "English",
    "idioma.nome.fr": "French",
    "idioma.nome.es": "Spanish",

    # Font size options
    "tamanho.pequeno": "Small",
    "tamanho.medio": "Medium",
    "tamanho.grande": "Large",
    "tamanho.muito_grande": "Very Large",

    # Common & text transformation buttons
    "botao.aplicar": "Apply",
    "botao.cancelar": "Cancel",
    "botao.fechar": "Close",
    "botao.limpar_texto": "Clean Text",
    "botao.remover_limpeza": "Undo Cleaning",
    "botao.limitar_caracteres": "Limit Characters",
    "botao.texto_original": "Original Text",

    # Generic dialog titles
    "dialogo.sucesso.titulo": "Success",
    "dialogo.erro.titulo": "Error",
    "dialogo.aviso.titulo": "Warning",
    "dialogo.erro_salvar.titulo": "Error saving",
    "dialogo.selecao_necessaria.titulo": "Selection required",
    "dialogo.selecao_vazia.titulo": "Empty selection",
    "dialogo.texto_vazio.titulo": "Empty text",

    # Tabs & Input / Wikipedia area
    "aba.entrada": "Input",
    "aba.wikipedia": "Wikipedia",
    "aba.resumo": "Summary",
    "aba.conteudo": "Content",
    "entrada.instrucao": "Enter text or import a .txt file:",
    "contador.caracteres": "Characters: {count}",
    "wikipedia.instrucao_busca": "Enter the Wikipedia page title:",
    "wikipedia.botao_buscar": "Search",
    "wikipedia.rotulo_resumo": "Page summary:",
    "wikipedia.rotulo_conteudo": "Full content:",
    "wikipedia.rotulo_fonte": "Source:",
    "wikipedia.erro.config_necessaria_titulo": "Configuration required",
    "wikipedia.erro.config_necessaria_mensagem": (
        "Please configure the Wikipedia API in the Settings menu first!"
    ),
    "wikipedia.erro.campo_vazio_titulo": "Empty field",
    "wikipedia.erro.campo_vazio_mensagem": (
        "Please enter the Wikipedia page title!"
    ),
    "wikipedia.erro.nao_encontrada_titulo": "Page not found",
    "wikipedia.erro.nao_encontrada_mensagem": (
        "The page '{page}' was not found on Wikipedia!"
    ),
    "wikipedia.erro.busca": (
        "An error occurred while searching for the page:\n{error}"
    ),

    # Center panel: sentiment, tokenization, stopwords & types
    "sentimento.botao": "Sentiment Analysis",
    "sentimento.polaridade_vazia": "Polarity: --",
    "sentimento.polaridade_positivo": "Polarity: {value} (Positive)",
    "sentimento.polaridade_negativo": "Polarity: {value} (Negative)",
    "sentimento.polaridade_neutro": "Polarity: {value} (Neutral)",
    "sentimento.subjetividade_vazia": "Subjectivity: --",
    "sentimento.subjetividade": "Subjectivity: {value}",
    "tokenizacao.grupo_titulo": "Choose tokenization type:",
    "tokenizacao.palavras": "Tokenize into words",
    "tokenizacao.frases": "Tokenize into sentences",
    "tokenizacao.por_linha": "One token per line",
    "tokenizacao.remover_stopwords": "Remove stopwords",
    "stopwords.do_portugues": "Portuguese",
    "stopwords.do_ingles": "English",
    "stopwords.do_frances": "French",
    "stopwords.do_espanhol": "Spanish",
    "stopwords.personalizadas": "Custom",
    "tokenizacao.types": "Tokenize types",
    "tokenizacao.case_sensitive": "Case-sensitive",
    "tokenizacao.case_insensitive": "Case-insensitive",
    "tokenizacao.botao_tokenizar": "Tokenize",

    # Right panel: NLTK & spaCy results
    "resultado.nltk.titulo": "Processing with NLTK",
    "resultado.spacy.titulo": "Process with spaCy",
    "spacy.opcao.lematizar": "Lemmatize",
    "spacy.opcao.etiquetar": "POS tag",
    "spacy.opcao.morfologia": "Morphology",
    "spacy.opcao.entidades": "Recognize entities",
    "spacy.botao_processar": "Process",
    "resultado.botao_salvar": "Save",
    "resultado.total_tokens": "Total tokens: {count}",
    "resultado.total_frases": "Total sentences: {count}",

    # Structured result headers & labels
    "resultado.cabecalho.token": "Token",
    "resultado.cabecalho.lema": "Lemma",
    "resultado.cabecalho.pos": "POS",
    "resultado.cabecalho.morfologia": "Morphology",
    "resultado.cabecalho.entidade_iob": "Named entity (IOB)",
    "resultado.cabecalho.frase": "Sentence",
    "resultado.cabecalho.entidades_nomeadas": "Named entities",
    "resultado.rotulo.frase": "Sentence:",
    "resultado.rotulo.entidades_nomeadas": "Named entities:",
    "resultado.entidades_nenhuma": "None",

    # Tooltips
    "dica.wikipedia.buscar": (
        "Make sure to use proper capitalization and accents."
    ),
    "dica.modelo.adicionar_diretorio": (
        "Adds a folder to search for spaCy models, including custom models."
    ),
    "dica.sentimento.botao": (
        "Analyzes the polarity and subjectivity of the text"
    ),
    "dica.sentimento.polaridade": (
        "Polarity indicates whether the text is positive, negative, or neutral"
    ),
    "dica.sentimento.subjetividade": (
        "Subjectivity indicates whether the text expresses opinion "
        "(higher value) or fact (lower value)"
    ),
    "dica.tokenizacao.por_linha": (
        "Displays each token on a separate line instead of separated by commas"
    ),
    "dica.tokenizacao.remover_stopwords": (
        "Removes high-frequency words using the selected spaCy list"
    ),
    "dica.stopwords.portugues": "Click to view the Portuguese stopwords list",
    "dica.stopwords.ingles": "Click to view the English stopwords list",
    "dica.stopwords.frances": "Click to view the French stopwords list",
    "dica.stopwords.espanhol": "Click to view the Spanish stopwords list",
    "dica.stopwords.personalizadas": "Edit custom stopwords list",
    "dica.tokenizacao.types": (
        "A type is a distinct lexical form (each unique word)"
    ),
    "dica.tokenizacao.botao": (
        "Tokenizing splits continuous text into manageable units"
    ),
    "dica.spacy.lematizar": "Lemmatization reduces tokens to their base form",
    "dica.spacy.etiquetar": (
        "POS tagging assigns grammatical categories to tokens"
    ),
    "dica.spacy.morfologia": (
        "Displays morphological features assigned by the spaCy model"
    ),
    "dica.spacy.entidades": (
        "Identifies named entities in tokens or within each sentence"
    ),
    "dica.salvar.nltk": "Save text as .txt",
    "dica.salvar.spacy": "Save text as .txt, .csv, or .json",
    "dica.modo_noturno": "Toggle between light and dark mode",

    # Dialog: Change language
    "dialogo.idioma.titulo": "Select Language",
    "dialogo.idioma.instrucao": "Select the interface language:",
    "dialogo.idioma.escolha_obrigatoria": (
        "Choose the interface language to continue."
    ),
    "dialogo.idioma.selecione_antes": "Select a language before applying.",
    "dialogo.idioma.erro_salvar": (
        "The language was changed for this session, but the preference could "
        "not be saved."
    ),

    # Dialog: Configure Wikipedia API
    "dialogo.wikipedia.titulo": "Wikipedia API Configuration",
    "dialogo.wikipedia.instrucao_agente": (
        "Enter your user agent to use the Wikipedia API:\n\n"
        "Example: Name (Email)"
    ),
    "dialogo.wikipedia.selecionar_idioma": "Select language:",
    "dialogo.wikipedia.agente_atual": "Current user agent: {agent}",
    "dialogo.wikipedia.botao_salvar": "Save settings",
    "dialogo.wikipedia.botao_alterar": "Change user agent",
    "dialogo.wikipedia.erro_vazio": "The field cannot be empty!",
    "dialogo.wikipedia.erro_curto": (
        "The field must contain at least 5 characters!"
    ),
    "dialogo.wikipedia.sucesso": (
        "Settings updated!\nLanguage: {language}\nUser Agent: {agent}"
    ),
    "dialogo.wikipedia.erro_salvar": (
        "The Wikipedia settings were applied for this session, but could not "
        "be saved to config.ini."
    ),

    # Dialog: Select spaCy model
    "dialogo.modelo.titulo": "Select spaCy Model",
    "dialogo.modelo.sobre_titulo": "About the models",
    "dialogo.modelo.sobre_mensagem": (
        "Models are loaded from your device. For more information about "
        "spaCy models, see the official documentation at spacy.io/models"
    ),
    "dialogo.modelo.escolha": "Choose a model:",
    "dialogo.modelo.transformer_titulo": "spaCy Transformer Model",
    "dialogo.modelo.transformer_mensagem": (
        "This model ends with 'trf' and uses the Transformer architecture, "
        "which typically processes text more slowly and requires more "
        "resources than other spaCy models."
    ),
    "dialogo.modelo.selecao_vazia": "Please select a model from the list.",
    "dialogo.modelo.erro_salvar": (
        "The model was loaded, but the selection could not be saved."
    ),
    "dialogo.modelo.sucesso": "Model '{model}' loaded successfully!",
    "dialogo.modelo.erro_carregar": (
        "Could not load model '{model}':\n{error}"
    ),
    "dialogo.modelo.botao_selecionar": "Select model",
    "dialogo.modelo.botao_adicionar_diretorio": "Add directory",
    "dialogo.modelo.escolher_diretorio": (
        "Select a directory containing spaCy models"
    ),
    "dialogo.modelo.diretorio_invalido_titulo": "Invalid directory",
    "dialogo.modelo.erro_acessar_diretorio": (
        "Could not access the selected directory:\n{error}"
    ),
    "dialogo.modelo.pasta_invalida": "Please select a valid folder.",
    "dialogo.modelo.diretorio_existente_titulo": "Directory already added",
    "dialogo.modelo.diretorio_existente_mensagem": (
        "This directory is already included in the search list."
    ),
    "dialogo.modelo.erro_salvar_diretorio": (
        "Could not save the directory to config.ini."
    ),
    "dialogo.modelo.diretorio_adicionado_titulo": "Directory added",
    "dialogo.modelo.nenhum_modelo_novo": (
        "The directory was saved, but no new models were found in it."
    ),

    # Dialog: Display text size
    "dialogo.tamanho.titulo": "Configure Display Text Size",
    "dialogo.tamanho.instrucao_widgets": (
        "Select the size of interface elements:"
    ),
    "dialogo.tamanho.instrucao_texto": "Select the size of displayed text:",
    "dialogo.tamanho.selecione_ambos": "Select both sizes before applying.",
    "dialogo.tamanho.erro_salvar": (
        "The sizes were applied for this session, but the preferences could "
        "not be saved."
    ),

    # Dialog: Limit characters
    "dialogo.limites.texto_vazio": "There is no text to set character limits.",
    "dialogo.limites.titulo": "Limit Characters",
    "dialogo.limites.caractere_inicial": (
        "Start character (1 to {max}; empty = beginning):"
    ),
    "dialogo.limites.caractere_final": (
        "End character (1 to {max}; empty = end):"
    ),
    "dialogo.limites.valor_invalido_titulo": "Invalid value",
    "dialogo.limites.valor_invalido_mensagem": (
        "Enter whole numbers or leave the field empty."
    ),
    "dialogo.limites.intervalo_invalido_titulo": "Invalid range",
    "dialogo.limites.intervalo_invalido_mensagem": (
        "Enter a valid range between 1 and {max}."
    ),

    # Dialog: Clean text
    "dialogo.limpar.texto_vazio": "There is no text to clean.",
    "dialogo.limpar.titulo": "Clean Text",
    "dialogo.limpar.remover_pontuacao": "Remove punctuation marks",
    "dialogo.limpar.converter_minusculas": "Convert all text to lowercase",
    "dialogo.limpar.nenhuma_opcao_titulo": "No option selected",
    "dialogo.limpar.nenhuma_opcao_mensagem": (
        "Select at least one option to apply."
    ),

    # Dialog: Custom stopwords
    "dialogo.stopwords_personalizadas.titulo": "Include Custom Stopwords",
    "dialogo.stopwords_personalizadas.instrucao": (
        "Enter your custom stopwords separated by\n"
        "commas, spaces, or line breaks:"
    ),
    "dialogo.stopwords_personalizadas.botao_arquivo": "Load from file",
    "dialogo.stopwords_personalizadas.botao_adicionar": "Add Stopwords",
    "dialogo.stopwords_personalizadas.abrir_titulo": "Select stopwords file",
    "dialogo.stopwords_personalizadas.erro_arquivo_titulo": (
        "Error loading file"
    ),
    "dialogo.stopwords_personalizadas.erro_arquivo_mensagem": (
        "Could not read the file:\n{error}"
    ),

    # Dialog: Stopwords list by language
    "dialogo.lista_stopwords.titulo": "Stopwords - {language}",
    "dialogo.lista_stopwords.cabecalho_aba": (
        "{language} stopwords list — {source}"
    ),
    "dialogo.lista_stopwords.total": "Total stopwords: {count}",
    "dialogo.lista_stopwords.total_indisponivel": (
        "Total stopwords: unavailable"
    ),
    "dialogo.lista_stopwords.erro_nltk": (
        "Could not load NLTK stopwords:\n{error}"
    ),
    "dialogo.lista_stopwords.sem_modelo_spacy": (
        "No spaCy model is configured for {language}."
    ),
    "dialogo.lista_stopwords.modelo_nao_instalado": (
        "The spaCy model '{model}' is not installed."
    ),
    "dialogo.lista_stopwords.erro_carregar_spacy": (
        "Could not load spaCy model '{model}':\n{error}"
    ),

    # Dialog & flow: NLTK Corpora
    "corpus.janela.titulo": "Select NLTK Corpus",
    "corpus.janela.instrucao": (
        "Select a text to load it into the input area:"
    ),
    "corpus.janela.total_disponiveis": "Total: {count} text(s) available",
    "corpus.janela.total_com_indisponiveis": (
        "Total: {count} text(s) available\nUnavailable: {sources}"
    ),
    "corpus.janela.indisponivel": "Corpus '{corpus}' is unavailable.",
    "corpus.janela.instrucao_download": (
        "Download with: nltk.download('{corpus}')"
    ),
    "corpus.janela.nenhum_texto": "No texts available in {language}.",
    "corpus.botao.carregar": "Load Text",
    "corpus.erro.selecao_vazia": "Please select a text from the list.",
    "corpus.erro.carregar_titulo": "Error loading",
    "corpus.erro.carregar_mensagem": "Could not load the text:\n{error}",
    "corpus.sucesso.titulo": "Corpus loaded",
    "corpus.sucesso.mensagem": (
        "Text loaded successfully!\n\nCorpus: {corpus}\nFile: {file}"
    ),

    # File open & save
    "arquivo.filtro.txt": "Text file",
    "arquivo.filtro.csv": "CSV file",
    "arquivo.filtro.json": "JSON file",
    "arquivo.abrir.titulo": "Select a text file",
    "arquivo.abrir.erro_titulo": "Error opening file",
    "arquivo.abrir.erro_mensagem": "Could not open the file:\n{error}",
    "salvar.erro.vazio": "There is no result to save.",
    "salvar.nltk.titulo": "Save NLTK result",
    "salvar.spacy.titulo": "Save spaCy result",
    "salvar.sucesso": "File saved to:\n{path}",
    "salvar.erro.falha": "Error saving file:\n{error}",

    # Processing, validation & NLP errors
    "processamento.limite_spacy.titulo": "spaCy character limit",
    "processamento.limite_spacy.mensagem": (
        "spaCy has a default limit of {limit} characters per text. "
        "The current text contains {count} characters; shorten the text to "
        "continue."
    ),
    "processamento.sem_modelo.titulo": "Model not loaded",
    "processamento.sem_modelo.tokenizar": (
        "Please select a spaCy model in the Settings menu before tokenizing."
    ),
    "processamento.sem_modelo.sentimento": (
        "Please select a spaCy model in the Settings menu before running "
        "sentiment analysis."
    ),
    "processamento.texto_vazio.processar": (
        "There is no text to process. Enter text or search Wikipedia."
    ),
    "processamento.texto_vazio.analisar": (
        "There is no text to analyze. Enter text or search Wikipedia."
    ),
    "processamento.erros": "Errors during processing:\n{errors}",
    "processamento.sucesso.tokenizacao": (
        "Tokenization completed successfully in NLTK and spaCy!"
    ),
    "processamento.sucesso.completo": (
        "Processing completed successfully!\n\nOperations: {operations}"
    ),
    "processamento.operacao.lematizacao": "lemmatization",
    "processamento.operacao.pos": "POS tagging",
    "processamento.operacao.pos_frases": "sentence-level POS tagging",
    "processamento.operacao.morfologia": "morphology",
    "processamento.operacao.entidades": "named entities",
    "processamento.operacao.entidades_frases": (
        "sentence-level named entities"
    ),

    # Internal NLTK / spaCy / startup errors
    "erro.nlp.carregar_modulos_titulo": "Error loading NLP resources",
    "erro.nlp.carregar_modulos_mensagem": (
        "Could not load the processing modules:\n{error}"
    ),
    "erro.nlp.carregar_modelo_titulo": "Error loading spaCy model",
    "erro.nlp.carregar_modelo_mensagem": (
        "Could not load model '{model}':\n{error}"
    ),
    "erro.nltk.tokenizar": "Could not tokenize the text:\n{error}",
    "erro.nltk.stopwords": "Error removing stopwords: {error}",
    "erro.corpus.carregar_texto": "Error loading text: {error}",
    "erro.spacy.modelo_nao_selecionado": (
        "No spaCy model has been selected. Configure one in "
        "Settings > Select spaCy Model."
    ),
    "erro.spacy.sem_limites_sentenca": (
        "The spaCy model did not provide sentence boundaries."
    ),
    "erro.spacy.idioma_stopwords_invalido": (
        "Unsupported stopwords language: {language}"
    ),
    "erro.spacy.sem_morfologia": (
        "The spaCy model did not provide morphological features."
    ),
    "erro.spacy.sem_entidades": (
        "The selected spaCy model does not have a named entity component."
    ),
    "erro.sentimento.texto_vazio": "Empty text for sentiment analysis.",
    "erro.sentimento.processar": "Sentiment analysis error: {error}",

    # Feature Glossary
    "glossario.janela.titulo": "Feature Glossary",
    "glossario.titulo_geral": "How to interpret the results",
    "glossario.descricao_geral": (
        "Use the tabs to learn about the fields shown in the processing "
        "results."
    ),
    "glossario.aba.token_lema": "Token and lemma",
    "glossario.aba.pos": "POS",
    "glossario.aba.morfologia": "Morphology",
    "glossario.aba.entidades": "Entities",
    "glossario.token_lema.explicacao": (
        "Token: unit identified by the tokenizer; it can be a word, part of "
        "a word, or a punctuation mark. Spaces do not appear in the full "
        "processing table.\n\n"
        "Lemma: base form assigned by the model. For example, forms such as "
        "\"works\" or \"trabalha\" can be reduced to \"work\" or "
        "\"trabalhar\". The analysis depends on the language and the "
        "selected model.\n\n"
    ),
    "glossario.token_lema.titulo_exemplo": (
        "Example produced by the active model\n"
    ),
    "glossario.token_lema.sem_modelo": (
        "No spaCy model is loaded. Illustrative example: "
        "\"Casas bonitas!\" may be tokenized as \"Casas\", \"bonitas\", "
        "and \"!\", with lemmas \"casa\", \"bonito\", and \"!\".\n"
    ),
    "glossario.token_lema.modelo_ativo": "Model: {model}\n",
    "glossario.token_lema.cabecalho_exemplo": (
        "Token | Lemma | POS | Morph | Named entity (IOB)\n"
    ),
    "glossario.valor_vazio": "(empty)",
    "glossario.pos.titulo": "spaCy Universal POS Tags",
    "glossario.pos.descricao": (
        "Tags used for the morphosyntactic classification of tokens:"
    ),
    "glossario.pos.observacao": (
        "The categories below are the Universal POS tags. A model may not "
        "assign all of them; SPACE is listed, but whitespace is omitted from "
        "the full processing table.\n\n"
    ),
    "glossario.pos.exemplo_rotulo": "Example:",
    "glossario.morfologia.introducao": (
        "Morph is a list of morphosyntactic features in the format "
        "feature=value, separated by |. For example, "
        "Gender=Fem|Number=Sing indicates feminine gender and singular "
        "number. An empty field means the model did not provide features "
        "for that token.\n\n"
    ),
    "glossario.morfologia.valores_modelo": (
        "Available values in {model}:\n\n"
    ),
    "glossario.morfologia.linha_atributo": (
        "{description}. Values: {values}.\n"
    ),
    "glossario.morfologia.atributo_padrao": (
        "morphological feature defined by the model"
    ),
    "glossario.morfologia.sem_modelo": (
        "Load a model to inspect its specific features and values. Common "
        "examples include Gender=Fem, Number=Sing, Tense=Pres, and "
        "VerbForm=Fin.\n"
    ),
    "glossario.morfologia.sem_inventario": (
        "The active model does not expose an inventory of morphological "
        "features.\n"
    ),
    "glossario.entidades.introducao": (
        "Entity types are the categories assigned by the model to named "
        "entities, such as PER/PERSON (person), ORG (organization), and LOC "
        "(location). The list below shows the types recognized by the active "
        "model along with illustrative examples.\n\n"
    ),
    "glossario.entidades.linha_rotulo": (
        "{description}; example: {example}.\n"
    ),
    "glossario.entidades.categoria_padrao": "category defined by the model",
    "glossario.entidades.exemplo_padrao": "example depends on the text",
    "glossario.entidades.sem_modelo": (
        "No model is loaded to list its labels. Common examples include "
        "PER/PERSON (person), ORG (organization), LOC (location), and GPE "
        "(geopolitical entity).\n"
    ),
    "glossario.entidades.sem_rotulos": (
        "The active model does not expose named entity labels.\n"
    ),
    "glossario.entidades.explicacao_iob": (
        "\nIOB marks the position of each token within an entity:\n"
        "B = first token of the entity (e.g., B-PER);\n"
        "I = subsequent token of the same entity (e.g., I-PER);\n"
        "O = token outside any recognized entity.\n\n"
        "In the column, the IOB tag appears alongside the entity type: B-PER "
        "marks the first token of a person entity; I-ORG marks a token "
        "continuing an organization entity; O indicates that the token does "
        "not belong to a recognized entity."
    ),
}

_TEXTOS_FR = {
    # Fenêtre principale
    "janela.titulo": "LinGUI",
    "janela.titulo_carregando": (
        "LinGUI - Chargement des ressources de TAL..."
    ),
    "janela.aviso_tema": (
        "Le thème n’a pas pu être chargé. Vérifiez que le paquet "
        "'ttkbootstrap' est installé.\n\nDémarrage avec Tkinter standard."
    ),

    # Barre de menus
    "menu.arquivo": "Fichier",
    "menu.abrir_arquivo": "Ouvrir un fichier",
    "menu.sair": "Quitter",
    "menu.corpora": "Corpus",
    "menu.selecionar_corpus": "Sélectionner un corpus NLTK",
    "menu.configuracoes": "Paramètres",
    "menu.configurar_wikipedia": "Configurer l’API Wikipédia",
    "menu.selecionar_modelo_spacy": "Sélectionner un modèle spaCy",
    "menu.tamanho_texto": "Configurer la taille du texte affiché",
    "menu.alterar_idioma": "Changer de langue",
    "menu.ajuda": "Aide",
    "menu.glossario": "Glossaire des fonctionnalités",
    "menu.sobre": "À propos",
    "ajuda.sobre_texto": (
        "Logiciel créé selon la philosophie du Logiciel Libre de "
        "Robert Stallman."
    ),

    # Noms des langues
    "idioma.nome.pt": "Portugais",
    "idioma.nome.en": "Anglais",
    "idioma.nome.fr": "Français",
    "idioma.nome.es": "Espagnol",

    # Options de taille de police
    "tamanho.pequeno": "Petit",
    "tamanho.medio": "Moyen",
    "tamanho.grande": "Grand",
    "tamanho.muito_grande": "Très grand",

    # Boutons communs et de transformation du texte
    "botao.aplicar": "Appliquer",
    "botao.cancelar": "Annuler",
    "botao.fechar": "Fermer",
    "botao.limpar_texto": "Nettoyer le texte",
    "botao.remover_limpeza": "Annuler le nettoyage",
    "botao.limitar_caracteres": "Limiter les caractères",
    "botao.texto_original": "Texte original",

    # Titres génériques des boîtes de dialogue
    "dialogo.sucesso.titulo": "Succès",
    "dialogo.erro.titulo": "Erreur",
    "dialogo.aviso.titulo": "Avertissement",
    "dialogo.erro_salvar.titulo": "Erreur d’enregistrement",
    "dialogo.selecao_necessaria.titulo": "Sélection requise",
    "dialogo.selecao_vazia.titulo": "Sélection vide",
    "dialogo.texto_vazio.titulo": "Texte vide",

    # Onglets et zone Entrée / Wikipédia
    "aba.entrada": "Entrée",
    "aba.wikipedia": "Wikipédia",
    "aba.resumo": "Résumé",
    "aba.conteudo": "Contenu",
    "entrada.instrucao": (
        "Saisissez le texte ou importez un fichier .txt :"
    ),
    "contador.caracteres": "Caractères : {count}",
    "wikipedia.instrucao_busca": (
        "Saisissez le titre de la page Wikipédia :"
    ),
    "wikipedia.botao_buscar": "Rechercher",
    "wikipedia.rotulo_resumo": "Résumé de la page :",
    "wikipedia.rotulo_conteudo": "Contenu complet :",
    "wikipedia.rotulo_fonte": "Source :",
    "wikipedia.erro.config_necessaria_titulo": "Configuration requise",
    "wikipedia.erro.config_necessaria_mensagem": (
        "Veuillez configurer l’API Wikipédia dans le menu Paramètres !"
    ),
    "wikipedia.erro.campo_vazio_titulo": "Champ vide",
    "wikipedia.erro.campo_vazio_mensagem": (
        "Veuillez saisir le titre de la page Wikipédia !"
    ),
    "wikipedia.erro.nao_encontrada_titulo": "Page introuvable",
    "wikipedia.erro.nao_encontrada_mensagem": (
        "La page '{page}' est introuvable sur Wikipédia !"
    ),
    "wikipedia.erro.busca": (
        "Une erreur s’est produite lors de la recherche de la page :\n{error}"
    ),

    # Panneau central : sentiment, tokenisation, stopwords et types
    "sentimento.botao": "Analyse de sentiment",
    "sentimento.polaridade_vazia": "Polarité : --",
    "sentimento.polaridade_positivo": "Polarité : {value} (Positif)",
    "sentimento.polaridade_negativo": "Polarité : {value} (Négatif)",
    "sentimento.polaridade_neutro": "Polarité : {value} (Neutre)",
    "sentimento.subjetividade_vazia": "Subjectivité : --",
    "sentimento.subjetividade": "Subjectivité : {value}",
    "tokenizacao.grupo_titulo": "Choisissez le type de tokenisation :",
    "tokenizacao.palavras": "Tokeniser en mots",
    "tokenizacao.frases": "Tokeniser en phrases",
    "tokenizacao.por_linha": "Un token par ligne",
    "tokenizacao.remover_stopwords": "Supprimer les stopwords",
    "stopwords.do_portugues": "Du portugais",
    "stopwords.do_ingles": "De l’anglais",
    "stopwords.do_frances": "Du français",
    "stopwords.do_espanhol": "De l’espagnol",
    "stopwords.personalizadas": "Personnalisées",
    "tokenizacao.types": "Tokeniser les types",
    "tokenizacao.case_sensitive": "Sensible à la casse",
    "tokenizacao.case_insensitive": "Insensible à la casse",
    "tokenizacao.botao_tokenizar": "Tokeniser",

    # Panneau droit : résultats NLTK et spaCy
    "resultado.nltk.titulo": "Traitement avec NLTK",
    "resultado.spacy.titulo": "Traiter avec spaCy",
    "spacy.opcao.lematizar": "Lemmatiser",
    "spacy.opcao.etiquetar": "Étiqueter",
    "spacy.opcao.morfologia": "Morphologie",
    "spacy.opcao.entidades": "Reconnaître les entités",
    "spacy.botao_processar": "Traiter",
    "resultado.botao_salvar": "Enregistrer",
    "resultado.total_tokens": "Total de tokens : {count}",
    "resultado.total_frases": "Total de phrases : {count}",

    # En-têtes et libellés des résultats structurés
    "resultado.cabecalho.token": "Token",
    "resultado.cabecalho.lema": "Lemme",
    "resultado.cabecalho.pos": "POS",
    "resultado.cabecalho.morfologia": "Morphologie",
    "resultado.cabecalho.entidade_iob": "Entité nommée (IOB)",
    "resultado.cabecalho.frase": "Phrase",
    "resultado.cabecalho.entidades_nomeadas": "Entités nommées",
    "resultado.rotulo.frase": "Phrase :",
    "resultado.rotulo.entidades_nomeadas": "Entités nommées :",
    "resultado.entidades_nenhuma": "Aucune",

    # Infobulles (Dicas)
    "dica.wikipedia.buscar": (
        "Veillez à respecter la majuscule initiale et les accents."
    ),
    "dica.modelo.adicionar_diretorio": (
        "Ajoute un dossier où rechercher des modèles spaCy, y compris des "
        "modèles personnalisés."
    ),
    "dica.sentimento.botao": (
        "Analyse la polarité et la subjectivité du texte"
    ),
    "dica.sentimento.polaridade": (
        "La polarité indique si le texte est positif, négatif ou neutre"
    ),
    "dica.sentimento.subjetividade": (
        "La subjectivité indique si le texte exprime une opinion (valeur "
        "élevée) ou un fait (valeur faible)"
    ),
    "dica.tokenizacao.por_linha": (
        "Affiche chaque token sur une ligne distincte plutôt que séparés par "
        "des virgules"
    ),
    "dica.tokenizacao.remover_stopwords": (
        "Supprime les mots vides (très fréquents) selon la liste spaCy "
        "sélectionnée"
    ),
    "dica.stopwords.portugues": (
        "Cliquez pour voir la liste des stopwords du portugais"
    ),
    "dica.stopwords.ingles": (
        "Cliquez pour voir la liste des stopwords de l’anglais"
    ),
    "dica.stopwords.frances": (
        "Cliquez pour voir la liste des stopwords du français"
    ),
    "dica.stopwords.espanhol": (
        "Cliquez pour voir la liste des stopwords de l’espagnol"
    ),
    "dica.stopwords.personalizadas": (
        "Modifier la liste des stopwords personnalisées"
    ),
    "dica.tokenizacao.types": (
        "Un type est une forme lexicale distincte (chaque mot unique)"
    ),
    "dica.tokenizacao.botao": (
        "Tokeniser consiste à découper un texte continu en unités "
        "manipulables"
    ),
    "dica.spacy.lematizar": (
        "La lemmatisation ramène les tokens à leur forme de base"
    ),
    "dica.spacy.etiquetar": (
        "L’étiquetage (POS tag) attribue des catégories grammaticales aux "
        "tokens"
    ),
    "dica.spacy.morfologia": (
        "Affiche les traits morphologiques attribués par le modèle spaCy"
    ),
    "dica.spacy.entidades": (
        "Identifie les entités nommées dans les tokens ou dans chaque phrase"
    ),
    "dica.salvar.nltk": "Enregistrer le texte en .txt",
    "dica.salvar.spacy": "Enregistrer le texte en .txt, .csv ou .json",
    "dica.modo_noturno": "Basculer entre le mode clair et le mode sombre",

    # Dialogue : Changer de langue
    "dialogo.idioma.titulo": "Sélectionner la langue",
    "dialogo.idioma.instrucao": "Sélectionnez la langue de l’interface :",
    "dialogo.idioma.escolha_obrigatoria": (
        "Choisissez la langue de l’interface pour continuer."
    ),
    "dialogo.idioma.selecione_antes": (
        "Sélectionnez une langue avant d’appliquer."
    ),
    "dialogo.idioma.erro_salvar": (
        "La langue a été modifiée pour cette session, mais la préférence n’a "
        "pas pu être enregistrée."
    ),

    # Dialogue : Configurer l’API Wikipédia
    "dialogo.wikipedia.titulo": "Configuration de l’API Wikipédia",
    "dialogo.wikipedia.instrucao_agente": (
        "Indiquez votre agent utilisateur pour utiliser l’API Wikipédia :\n\n"
        "Exemple : Nom (Email)"
    ),
    "dialogo.wikipedia.selecionar_idioma": "Sélectionnez la langue :",
    "dialogo.wikipedia.agente_atual": "Agent utilisateur actuel : {agent}",
    "dialogo.wikipedia.botao_salvar": "Enregistrer les paramètres",
    "dialogo.wikipedia.botao_alterar": "Modifier l’agent utilisateur",
    "dialogo.wikipedia.erro_vazio": "Le champ ne peut pas être vide !",
    "dialogo.wikipedia.erro_curto": (
        "Le champ doit contenir au moins 5 caractères !"
    ),
    "dialogo.wikipedia.sucesso": (
        "Paramètres mis à jour !\nLangue : {language}\nUser Agent : {agent}"
    ),
    "dialogo.wikipedia.erro_salvar": (
        "Les paramètres Wikipédia ont été appliqués pour cette session, mais "
        "n’ont pas pu être enregistrés dans config.ini."
    ),

    # Dialogue : Sélectionner un modèle spaCy
    "dialogo.modelo.titulo": "Sélectionner un modèle spaCy",
    "dialogo.modelo.sobre_titulo": "À propos des modèles",
    "dialogo.modelo.sobre_mensagem": (
        "Les modèles sont chargés depuis votre appareil. Pour plus "
        "d’informations sur les modèles spaCy, consultez la documentation "
        "officielle sur spacy.io/models"
    ),
    "dialogo.modelo.escolha": "Choisissez le modèle :",
    "dialogo.modelo.transformer_titulo": "Modèle spaCy Transformer",
    "dialogo.modelo.transformer_mensagem": (
        "Ce modèle se termine par 'trf' et utilise l’architecture "
        "Transformer, qui traite généralement les textes plus lentement et "
        "demande davantage de ressources que les autres modèles spaCy."
    ),
    "dialogo.modelo.selecao_vazia": (
        "Veuillez sélectionner un modèle dans la liste."
    ),
    "dialogo.modelo.erro_salvar": (
        "Le modèle a été chargé, mais la sélection n’a pas pu être "
        "enregistrée."
    ),
    "dialogo.modelo.sucesso": "Modèle '{model}' chargé avec succès !",
    "dialogo.modelo.erro_carregar": (
        "Impossible de charger le modèle '{model}' :\n{error}"
    ),
    "dialogo.modelo.botao_selecionar": "Sélectionner le modèle",
    "dialogo.modelo.botao_adicionar_diretorio": "Ajouter un répertoire",
    "dialogo.modelo.escolher_diretorio": (
        "Sélectionnez un répertoire contenant des modèles spaCy"
    ),
    "dialogo.modelo.diretorio_invalido_titulo": "Répertoire invalide",
    "dialogo.modelo.erro_acessar_diretorio": (
        "Impossible d’accéder au répertoire sélectionné :\n{error}"
    ),
    "dialogo.modelo.pasta_invalida": "Sélectionnez un dossier valide.",
    "dialogo.modelo.diretorio_existente_titulo": "Répertoire déjà ajouté",
    "dialogo.modelo.diretorio_existente_mensagem": (
        "Ce répertoire fait déjà partie des dossiers recherchés."
    ),
    "dialogo.modelo.erro_salvar_diretorio": (
        "Impossible d’enregistrer le répertoire dans le fichier config.ini."
    ),
    "dialogo.modelo.diretorio_adicionado_titulo": "Répertoire ajouté",
    "dialogo.modelo.nenhum_modelo_novo": (
        "Le répertoire a été enregistré, mais aucun nouveau modèle n’y a été "
        "trouvé."
    ),

    # Dialogue : Taille du texte affiché
    "dialogo.tamanho.titulo": "Configurer la taille du texte affiché",
    "dialogo.tamanho.instrucao_widgets": (
        "Sélectionnez la taille des éléments d’interface :"
    ),
    "dialogo.tamanho.instrucao_texto": (
        "Sélectionnez la taille du texte affiché :"
    ),
    "dialogo.tamanho.selecione_ambos": (
        "Sélectionnez les deux tailles avant d’appliquer."
    ),
    "dialogo.tamanho.erro_salvar": (
        "Les tailles ont été appliquées pour cette session, mais les "
        "préférences n’ont pas pu être enregistrées."
    ),

    # Dialogue : Limiter les caractères
    "dialogo.limites.texto_vazio": (
        "Il n’y a aucun texte auquel appliquer des limites."
    ),
    "dialogo.limites.titulo": "Limiter les caractères",
    "dialogo.limites.caractere_inicial": (
        "Caractère initial (1 à {max} ; vide = début) :"
    ),
    "dialogo.limites.caractere_final": (
        "Caractère final (1 à {max} ; vide = fin) :"
    ),
    "dialogo.limites.valor_invalido_titulo": "Valeur invalide",
    "dialogo.limites.valor_invalido_mensagem": (
        "Saisissez des nombres entiers ou laissez le champ vide."
    ),
    "dialogo.limites.intervalo_invalido_titulo": "Intervalle invalide",
    "dialogo.limites.intervalo_invalido_mensagem": (
        "Indiquez un intervalle valide entre 1 et {max}."
    ),

    # Dialogue : Nettoyer le texte
    "dialogo.limpar.texto_vazio": "Il n’y a aucun texte à nettoyer.",
    "dialogo.limpar.titulo": "Nettoyer le texte",
    "dialogo.limpar.remover_pontuacao": "Supprimer les signes de ponctuation",
    "dialogo.limpar.converter_minusculas": (
        "Mettre tout le texte en minuscules"
    ),
    "dialogo.limpar.nenhuma_opcao_titulo": "Aucune option sélectionnée",
    "dialogo.limpar.nenhuma_opcao_mensagem": (
        "Sélectionnez au moins une option à appliquer."
    ),

    # Dialogue : Stopwords personnalisées
    "dialogo.stopwords_personalizadas.titulo": (
        "Inclure des stopwords personnalisées"
    ),
    "dialogo.stopwords_personalizadas.instrucao": (
        "Saisissez vos stopwords personnalisées séparées par\n"
        "une virgule, une espace ou un saut de ligne :"
    ),
    "dialogo.stopwords_personalizadas.botao_arquivo": (
        "Charger depuis un fichier"
    ),
    "dialogo.stopwords_personalizadas.botao_adicionar": (
        "Ajouter les stopwords"
    ),
    "dialogo.stopwords_personalizadas.abrir_titulo": (
        "Sélectionner un fichier de stopwords"
    ),
    "dialogo.stopwords_personalizadas.erro_arquivo_titulo": (
        "Erreur de chargement du fichier"
    ),
    "dialogo.stopwords_personalizadas.erro_arquivo_mensagem": (
        "Impossible de lire le fichier :\n{error}"
    ),

    # Dialogue : Liste des stopwords par langue
    "dialogo.lista_stopwords.titulo": "Stopwords - {language}",
    "dialogo.lista_stopwords.cabecalho_aba": (
        "Liste des stopwords ({language}) — {source}"
    ),
    "dialogo.lista_stopwords.total": "Total de stopwords : {count}",
    "dialogo.lista_stopwords.total_indisponivel": (
        "Total de stopwords : indisponible"
    ),
    "dialogo.lista_stopwords.erro_nltk": (
        "Impossible de charger les stopwords de NLTK :\n{error}"
    ),
    "dialogo.lista_stopwords.sem_modelo_spacy": (
        "Aucun modèle spaCy n’est configuré pour {language}."
    ),
    "dialogo.lista_stopwords.modelo_nao_instalado": (
        "Le modèle spaCy '{model}' n’est pas installé."
    ),
    "dialogo.lista_stopwords.erro_carregar_spacy": (
        "Impossible de charger le modèle spaCy '{model}' :\n{error}"
    ),

    # Dialogue et flux : Corpus NLTK
    "corpus.janela.titulo": "Sélectionner un corpus NLTK",
    "corpus.janela.instrucao": (
        "Sélectionnez un texte pour le charger dans la zone d’entrée :"
    ),
    "corpus.janela.total_disponiveis": (
        "Total : {count} texte(s) disponible(s)"
    ),
    "corpus.janela.total_com_indisponiveis": (
        "Total : {count} texte(s) disponible(s)\nIndisponibles : {sources}"
    ),
    "corpus.janela.indisponivel": "Corpus '{corpus}' indisponible.",
    "corpus.janela.instrucao_download": (
        "Téléchargez-le avec : nltk.download('{corpus}')"
    ),
    "corpus.janela.nenhum_texto": "Aucun texte disponible en {language}.",
    "corpus.botao.carregar": "Charger le texte",
    "corpus.erro.selecao_vazia": (
        "Veuillez sélectionner un texte dans la liste."
    ),
    "corpus.erro.carregar_titulo": "Erreur de chargement",
    "corpus.erro.carregar_mensagem": (
        "Impossible de charger le texte :\n{error}"
    ),
    "corpus.sucesso.titulo": "Corpus chargé",
    "corpus.sucesso.mensagem": (
        "Texte chargé avec succès !\n\nCorpus : {corpus}\nFichier : {file}"
    ),

    # Ouverture et enregistrement de fichiers
    "arquivo.filtro.txt": "Fichier texte",
    "arquivo.filtro.csv": "Fichier CSV",
    "arquivo.filtro.json": "Fichier JSON",
    "arquivo.abrir.titulo": "Sélectionnez un fichier texte",
    "arquivo.abrir.erro_titulo": "Erreur d’ouverture",
    "arquivo.abrir.erro_mensagem": "Impossible d’ouvrir le fichier :\n{error}",
    "salvar.erro.vazio": "Il n’y a aucun résultat à enregistrer.",
    "salvar.nltk.titulo": "Enregistrer le résultat NLTK",
    "salvar.spacy.titulo": "Enregistrer le résultat spaCy",
    "salvar.sucesso": "Fichier enregistré dans :\n{path}",
    "salvar.erro.falha": (
        "Erreur lors de l’enregistrement du fichier :\n{error}"
    ),

    # Traitement, validation et erreurs de TAL
    "processamento.limite_spacy.titulo": "Limite de caractères de spaCy",
    "processamento.limite_spacy.mensagem": (
        "spaCy applique une limite par défaut de {limit} caractères par "
        "texte. Le texte actuel contient {count} caractères ; réduisez-le "
        "pour continuer."
    ),
    "processamento.sem_modelo.titulo": "Modèle non chargé",
    "processamento.sem_modelo.tokenizar": (
        "Veuillez sélectionner un modèle spaCy dans le menu Paramètres avant "
        "de tokeniser."
    ),
    "processamento.sem_modelo.sentimento": (
        "Veuillez sélectionner un modèle spaCy dans le menu Paramètres avant "
        "d’analyser le sentiment."
    ),
    "processamento.texto_vazio.processar": (
        "Il n’y a aucun texte à traiter. Saisissez un texte ou effectuez une "
        "recherche sur Wikipédia."
    ),
    "processamento.texto_vazio.analisar": (
        "Il n’y a aucun texte à analyser. Saisissez un texte ou effectuez "
        "une recherche sur Wikipédia."
    ),
    "processamento.erros": "Erreurs lors du traitement :\n{errors}",
    "processamento.sucesso.tokenizacao": (
        "Tokenisation effectuée avec succès avec NLTK et spaCy !"
    ),
    "processamento.sucesso.completo": (
        "Traitement effectué avec succès !\n\nOpérations : {operations}"
    ),
    "processamento.operacao.lematizacao": "lemmatisation",
    "processamento.operacao.pos": "étiquetage morphosyntaxique",
    "processamento.operacao.pos_frases": (
        "étiquetage morphosyntaxique par phrase"
    ),
    "processamento.operacao.morfologia": "morphologie",
    "processamento.operacao.entidades": "entités nommées",
    "processamento.operacao.entidades_frases": "entités nommées par phrase",

    # Erreurs internes NLTK / spaCy / chargement
    "erro.nlp.carregar_modulos_titulo": (
        "Erreur de chargement des ressources de TAL"
    ),
    "erro.nlp.carregar_modulos_mensagem": (
        "Impossible de charger les modules de traitement :\n{error}"
    ),
    "erro.nlp.carregar_modelo_titulo": "Erreur de chargement du modèle spaCy",
    "erro.nlp.carregar_modelo_mensagem": (
        "Impossible de charger le modèle '{model}' :\n{error}"
    ),
    "erro.nltk.tokenizar": "Impossible de tokeniser le texte :\n{error}",
    "erro.nltk.stopwords": (
        "Erreur lors de la suppression des stopwords : {error}"
    ),
    "erro.corpus.carregar_texto": (
        "Erreur lors du chargement du texte : {error}"
    ),
    "erro.spacy.modelo_nao_selecionado": (
        "Aucun modèle spaCy n’a été sélectionné. Configurez-le dans "
        "Paramètres > Sélectionner un modèle spaCy."
    ),
    "erro.spacy.sem_limites_sentenca": (
        "Le modèle spaCy n’a pas fourni de limites de phrases."
    ),
    "erro.spacy.idioma_stopwords_invalido": (
        "Langue de stopwords non prise en charge : {language}"
    ),
    "erro.spacy.sem_morfologia": (
        "Le modèle spaCy n’a pas fourni de traits morphologiques."
    ),
    "erro.spacy.sem_entidades": (
        "Le modèle spaCy sélectionné ne comporte pas de composant d’entités "
        "nommées."
    ),
    "erro.sentimento.texto_vazio": "Texte vide pour l’analyse de sentiment.",
    "erro.sentimento.processar": (
        "Erreur lors de l’analyse de sentiment : {error}"
    ),

    # Glossaire des fonctionnalités
    "glossario.janela.titulo": "Glossaire des fonctionnalités",
    "glossario.titulo_geral": "Comment interpréter les résultats",
    "glossario.descricao_geral": (
        "Consultez les onglets pour comprendre les champs affichés dans les "
        "résultats."
    ),
    "glossario.aba.token_lema": "Token et lemme",
    "glossario.aba.pos": "POS",
    "glossario.aba.morfologia": "Morphologie",
    "glossario.aba.entidades": "Entités",
    "glossario.token_lema.explicacao": (
        "Token : unité identifiée par le tokeniseur ; il peut s’agir d’un "
        "mot, d’une partie de mot ou d’un signe de ponctuation. Les espaces "
        "n’apparaissent pas dans le tableau du traitement complet.\n\n"
        "Lemme : forme de base attribuée par le modèle. Par exemple, des "
        "formes comme \"travaille\" ou \"trabalha\" peuvent être ramenées à "
        "\"travailler\" ou \"trabalhar\". L’analyse dépend de la langue et "
        "du modèle sélectionné.\n\n"
    ),
    "glossario.token_lema.titulo_exemplo": (
        "Exemple produit par le modèle actif\n"
    ),
    "glossario.token_lema.sem_modelo": (
        "Aucun modèle spaCy n’est chargé. Exemple illustratif : "
        "\"Casas bonitas!\" peut être tokenisé en \"Casas\", \"bonitas\" et "
        "\"!\", avec pour lemmes \"casa\", \"bonito\" et \"!\".\n"
    ),
    "glossario.token_lema.modelo_ativo": "Modèle : {model}\n",
    "glossario.token_lema.cabecalho_exemplo": (
        "Token | Lemme | POS | Morph | Entité nommée (IOB)\n"
    ),
    "glossario.valor_vazio": "(vide)",
    "glossario.pos.titulo": "Étiquettes POS universelles de spaCy",
    "glossario.pos.descricao": (
        "Étiquettes utilisées pour la classification morphosyntaxique des "
        "tokens :"
    ),
    "glossario.pos.observacao": (
        "Les catégories ci-dessous correspondent aux étiquettes POS "
        "universelles. Un modèle peut ne pas toutes les attribuer ; SPACE "
        "est mentionné, mais les espaces sont ignorés dans le tableau du "
        "traitement complet.\n\n"
    ),
    "glossario.pos.exemplo_rotulo": "Exemple :",
    "glossario.morfologia.introducao": (
        "Morph est une liste de traits morphosyntaxiques au format "
        "attribut=valeur, séparés par |. Par exemple, "
        "Gender=Fem|Number=Sing indique le genre féminin et le nombre "
        "singulier. Un champ vide signifie que le modèle n’a pas fourni de "
        "traits pour ce token.\n\n"
    ),
    "glossario.morfologia.valores_modelo": (
        "Valeurs disponibles dans {model} :\n\n"
    ),
    "glossario.morfologia.linha_atributo": (
        "{description}. Valeurs : {values}.\n"
    ),
    "glossario.morfologia.atributo_padrao": (
        "trait morphologique défini par le modèle"
    ),
    "glossario.morfologia.sem_modelo": (
        "Chargez un modèle pour consulter ses traits et valeurs spécifiques. "
        "Exemples courants : Gender=Fem, Number=Sing, Tense=Pres et "
        "VerbForm=Fin.\n"
    ),
    "glossario.morfologia.sem_inventario": (
        "Le modèle actif ne met pas à disposition d’inventaire de traits "
        "morphologiques.\n"
    ),
    "glossario.entidades.introducao": (
        "Les types d’entités sont les catégories que le modèle attribue aux "
        "entités nommées, comme PER (personne), ORG (organisation) et LOC "
        "(lieu). La liste ci-dessous présente les types reconnus par le "
        "modèle actif ainsi que des exemples illustratifs.\n\n"
    ),
    "glossario.entidades.linha_rotulo": (
        "{description} ; exemple : {example}.\n"
    ),
    "glossario.entidades.categoria_padrao": "catégorie définie par le modèle",
    "glossario.entidades.exemplo_padrao": "exemple selon le texte",
    "glossario.entidades.sem_modelo": (
        "Aucun modèle n’est chargé pour lister ses étiquettes. Exemples "
        "courants : PER/PERSON (personne), ORG (organisation), LOC (lieu) "
        "et GPE (entité géopolitique).\n"
    ),
    "glossario.entidades.sem_rotulos": (
        "Le modèle actif ne fournit pas d’étiquettes d’entités nommées.\n"
    ),
    "glossario.entidades.explicacao_iob": (
        "\nIOB indique la position de chaque token dans l’entité :\n"
        "B = premier token de l’entité (ex. : B-PER) ;\n"
        "I = token suivant de la même entité (ex. : I-PER) ;\n"
        "O = token situé hors d’une entité reconnue.\n\n"
        "Dans la colonne, la marque IOB accompagne le type d’entité : B-PER "
        "indique le premier token d’une entité de type personne ; I-ORG "
        "indique un token prolongeant une entité de type organisation ; O "
        "indique que le token n’appartient à aucune entité reconnue."
    ),
}

_TEXTOS_ES = {
    # Ventana principal
    "janela.titulo": "LinGUI",
    "janela.titulo_carregando": "LinGUI - Cargando recursos de PLN...",
    "janela.aviso_tema": (
        "No se pudo cargar el tema. Compruebe si tiene instalado el paquete "
        "'ttkbootstrap'.\n\nIniciando con Tkinter estándar."
    ),

    # Barra de menús
    "menu.arquivo": "Archivo",
    "menu.abrir_arquivo": "Abrir archivo",
    "menu.sair": "Salir",
    "menu.corpora": "Corpus",
    "menu.selecionar_corpus": "Seleccionar corpus de NLTK",
    "menu.configuracoes": "Configuración",
    "menu.configurar_wikipedia": "Configurar API de Wikipedia",
    "menu.selecionar_modelo_spacy": "Seleccionar modelo de spaCy",
    "menu.tamanho_texto": "Configurar tamaño del texto mostrado",
    "menu.alterar_idioma": "Cambiar idioma",
    "menu.ajuda": "Ayuda",
    "menu.glossario": "Glosario de funcionalidades",
    "menu.sobre": "Acerca de",
    "ajuda.sobre_texto": (
        "Software creado siguiendo la filosofía del Software Libre de "
        "Robert Stallman."
    ),

    # Nombres de idiomas
    "idioma.nome.pt": "Portugués",
    "idioma.nome.en": "Inglés",
    "idioma.nome.fr": "Francés",
    "idioma.nome.es": "Español",

    # Opciones de tamaño de fuente
    "tamanho.pequeno": "Pequeño",
    "tamanho.medio": "Mediano",
    "tamanho.grande": "Grande",
    "tamanho.muito_grande": "Muy grande",

    # Botones comunes y de transformación de texto
    "botao.aplicar": "Aplicar",
    "botao.cancelar": "Cancelar",
    "botao.fechar": "Cerrar",
    "botao.limpar_texto": "Limpiar texto",
    "botao.remover_limpeza": "Revertir limpieza",
    "botao.limitar_caracteres": "Limitar caracteres",
    "botao.texto_original": "Texto original",

    # Títulos genéricos de diálogos
    "dialogo.sucesso.titulo": "Éxito",
    "dialogo.erro.titulo": "Error",
    "dialogo.aviso.titulo": "Aviso",
    "dialogo.erro_salvar.titulo": "Error al guardar",
    "dialogo.selecao_necessaria.titulo": "Selección necesaria",
    "dialogo.selecao_vazia.titulo": "Selección vacía",
    "dialogo.texto_vazio.titulo": "Texto vacío",

    # Pestañas y área de Entrada / Wikipedia
    "aba.entrada": "Entrada",
    "aba.wikipedia": "Wikipedia",
    "aba.resumo": "Resumen",
    "aba.conteudo": "Contenido",
    "entrada.instrucao": "Introduzca el texto o importe un archivo .txt:",
    "contador.caracteres": "Caracteres: {count}",
    "wikipedia.instrucao_busca": "Escriba el título de la página de Wikipedia:",
    "wikipedia.botao_buscar": "Buscar",
    "wikipedia.rotulo_resumo": "Resumen de la página:",
    "wikipedia.rotulo_conteudo": "Contenido completo:",
    "wikipedia.rotulo_fonte": "Fuente:",
    "wikipedia.erro.config_necessaria_titulo": "Configuración necesaria",
    "wikipedia.erro.config_necessaria_mensagem": (
        "¡Es necesario configurar la API de Wikipedia en el menú "
        "Configuración!"
    ),
    "wikipedia.erro.campo_vazio_titulo": "Campo vacío",
    "wikipedia.erro.campo_vazio_mensagem": (
        "¡Por favor, escriba el título de la página de Wikipedia!"
    ),
    "wikipedia.erro.nao_encontrada_titulo": "Página no encontrada",
    "wikipedia.erro.nao_encontrada_mensagem": (
        "¡No se encontró la página '{page}' en Wikipedia!"
    ),
    "wikipedia.erro.busca": (
        "Ocurrió un error al buscar la página:\n{error}"
    ),

    # Panel central: sentimiento, tokenización, stopwords y types
    "sentimento.botao": "Análisis de sentimiento",
    "sentimento.polaridade_vazia": "Polaridad: --",
    "sentimento.polaridade_positivo": "Polaridad: {value} (Positivo)",
    "sentimento.polaridade_negativo": "Polaridad: {value} (Negativo)",
    "sentimento.polaridade_neutro": "Polaridad: {value} (Neutro)",
    "sentimento.subjetividade_vazia": "Subjetividad: --",
    "sentimento.subjetividade": "Subjetividad: {value}",
    "tokenizacao.grupo_titulo": "Elija el tipo de tokenización:",
    "tokenizacao.palavras": "Tokenizar en palabras",
    "tokenizacao.frases": "Tokenizar en oraciones",
    "tokenizacao.por_linha": "Un token por línea",
    "tokenizacao.remover_stopwords": "Eliminar stopwords",
    "stopwords.do_portugues": "Del portugués",
    "stopwords.do_ingles": "Del inglés",
    "stopwords.do_frances": "Del francés",
    "stopwords.do_espanhol": "Del español",
    "stopwords.personalizadas": "Personalizadas",
    "tokenizacao.types": "Tokenizar types",
    "tokenizacao.case_sensitive": "Distinguir mayúsculas",
    "tokenizacao.case_insensitive": "Ignorar mayúsculas",
    "tokenizacao.botao_tokenizar": "Tokenizar",

    # Panel derecho: resultados NLTK y spaCy
    "resultado.nltk.titulo": "Procesamiento con NLTK",
    "resultado.spacy.titulo": "Procesar con spaCy",
    "spacy.opcao.lematizar": "Lematizar",
    "spacy.opcao.etiquetar": "Etiquetar",
    "spacy.opcao.morfologia": "Morfología",
    "spacy.opcao.entidades": "Reconocer entidades",
    "spacy.botao_processar": "Procesar",
    "resultado.botao_salvar": "Guardar",
    "resultado.total_tokens": "Total de tokens: {count}",
    "resultado.total_frases": "Total de oraciones: {count}",

    # Encabezados y etiquetas de resultados estructurados
    "resultado.cabecalho.token": "Token",
    "resultado.cabecalho.lema": "Lema",
    "resultado.cabecalho.pos": "POS",
    "resultado.cabecalho.morfologia": "Morfología",
    "resultado.cabecalho.entidade_iob": "Entidad nombrada (IOB)",
    "resultado.cabecalho.frase": "Oración",
    "resultado.cabecalho.entidades_nomeadas": "Entidades nombradas",
    "resultado.rotulo.frase": "Oración:",
    "resultado.rotulo.entidades_nomeadas": "Entidades nombradas:",
    "resultado.entidades_nenhuma": "Ninguna",

    # Descripciones emergentes (Dicas)
    "dica.wikipedia.buscar": (
        "Asegúrese de incluir la mayúscula inicial y la acentuación correcta."
    ),
    "dica.modelo.adicionar_diretorio": (
        "Añade una carpeta donde buscar modelos de spaCy, incluidos modelos "
        "personalizados."
    ),
    "dica.sentimento.botao": (
        "Analiza la polaridad y la subjetividad del texto"
    ),
    "dica.sentimento.polaridade": (
        "La polaridad indica si el texto es positivo, negativo o neutro"
    ),
    "dica.sentimento.subjetividade": (
        "La subjetividad indica si el texto expresa opinión (mayor valor) o "
        "hecho (menor valor)"
    ),
    "dica.tokenizacao.por_linha": (
        "Muestra cada token en una línea separada en lugar de separarlos por "
        "comas"
    ),
    "dica.tokenizacao.remover_stopwords": (
        "Elimina las palabras vacías (de alta frecuencia) usando la lista de "
        "spaCy seleccionada"
    ),
    "dica.stopwords.portugues": (
        "Haga clic para ver la lista de stopwords del portugués"
    ),
    "dica.stopwords.ingles": (
        "Haga clic para ver la lista de stopwords del inglés"
    ),
    "dica.stopwords.frances": (
        "Haga clic para ver la lista de stopwords del francés"
    ),
    "dica.stopwords.espanhol": (
        "Haga clic para ver la lista de stopwords del español"
    ),
    "dica.stopwords.personalizadas": (
        "Editar lista de stopwords personalizadas"
    ),
    "dica.tokenizacao.types": (
        "Un type es una forma léxica distinta (cada palabra única)"
    ),
    "dica.tokenizacao.botao": (
        "Tokenizar consiste en transformar un texto continuo en unidades "
        "manejables"
    ),
    "dica.spacy.lematizar": (
        "La lematización reduce los tokens a su forma base"
    ),
    "dica.spacy.etiquetar": (
        "Etiquetar (POS tag) asigna categorías gramaticales a los tokens"
    ),
    "dica.spacy.morfologia": (
        "Muestra los rasgos morfológicos asignados por el modelo de spaCy"
    ),
    "dica.spacy.entidades": (
        "Identifica entidades nombradas en los tokens o en cada oración"
    ),
    "dica.salvar.nltk": "Guardar texto en .txt",
    "dica.salvar.spacy": "Guardar texto en .txt, .csv o .json",
    "dica.modo_noturno": "Alternar entre modo claro y oscuro",

    # Diálogo: Cambiar idioma
    "dialogo.idioma.titulo": "Seleccionar idioma",
    "dialogo.idioma.instrucao": "Seleccione el idioma de la interfaz:",
    "dialogo.idioma.escolha_obrigatoria": (
        "Elija el idioma de la interfaz para continuar."
    ),
    "dialogo.idioma.selecione_antes": (
        "Seleccione un idioma antes de aplicar."
    ),
    "dialogo.idioma.erro_salvar": (
        "El idioma se cambió para esta sesión, pero no fue posible guardar "
        "la preferencia."
    ),

    # Diálogo: Configurar API de Wikipedia
    "dialogo.wikipedia.titulo": "Configuración de la API de Wikipedia",
    "dialogo.wikipedia.instrucao_agente": (
        "Indique su agente de usuario para usar la API de Wikipedia:\n\n"
        "Ejemplo: Nombre (Email)"
    ),
    "dialogo.wikipedia.selecionar_idioma": "Seleccione el idioma:",
    "dialogo.wikipedia.agente_atual": "Agente de usuario actual: {agent}",
    "dialogo.wikipedia.botao_salvar": "Guardar configuración",
    "dialogo.wikipedia.botao_alterar": "Cambiar agente de usuario",
    "dialogo.wikipedia.erro_vazio": "¡El campo no puede estar vacío!",
    "dialogo.wikipedia.erro_curto": (
        "¡El campo debe tener al menos 5 caracteres!"
    ),
    "dialogo.wikipedia.sucesso": (
        "¡Configuración actualizada!\nIdioma: {language}\nUser Agent: {agent}"
    ),
    "dialogo.wikipedia.erro_salvar": (
        "La configuración de Wikipedia se aplicó en esta sesión, pero no se "
        "pudo guardar en config.ini."
    ),

    # Diálogo: Seleccionar modelo de spaCy
    "dialogo.modelo.titulo": "Seleccionar modelo de spaCy",
    "dialogo.modelo.sobre_titulo": "Acerca de los modelos",
    "dialogo.modelo.sobre_mensagem": (
        "Los modelos se cargan desde el dispositivo. Para más información "
        "sobre los modelos de spaCy, consulte la documentación oficial en "
        "spacy.io/models"
    ),
    "dialogo.modelo.escolha": "Elija el modelo:",
    "dialogo.modelo.transformer_titulo": "Modelo Transformer de spaCy",
    "dialogo.modelo.transformer_mensagem": (
        "Este modelo termina en 'trf' y utiliza la arquitectura Transformer, "
        "que suele procesar los textos más lentamente y requerir más "
        "recursos que otros modelos de spaCy."
    ),
    "dialogo.modelo.selecao_vazia": (
        "Por favor, seleccione un modelo de la lista."
    ),
    "dialogo.modelo.erro_salvar": (
        "El modelo se cargó, pero no fue posible guardar la selección."
    ),
    "dialogo.modelo.sucesso": "¡Modelo '{model}' cargado con éxito!",
    "dialogo.modelo.erro_carregar": (
        "No se pudo cargar el modelo '{model}':\n{error}"
    ),
    "dialogo.modelo.botao_selecionar": "Seleccionar modelo",
    "dialogo.modelo.botao_adicionar_diretorio": "Añadir directorio",
    "dialogo.modelo.escolher_diretorio": (
        "Seleccione un directorio con modelos de spaCy"
    ),
    "dialogo.modelo.diretorio_invalido_titulo": "Directorio no válido",
    "dialogo.modelo.erro_acessar_diretorio": (
        "No se pudo acceder al directorio seleccionado:\n{error}"
    ),
    "dialogo.modelo.pasta_invalida": "Seleccione una carpeta válida.",
    "dialogo.modelo.diretorio_existente_titulo": "Directorio ya añadido",
    "dialogo.modelo.diretorio_existente_mensagem": (
        "Ese directorio ya forma parte de la búsqueda."
    ),
    "dialogo.modelo.erro_salvar_diretorio": (
        "No se pudo guardar el directorio en el archivo config.ini."
    ),
    "dialogo.modelo.diretorio_adicionado_titulo": "Directorio añadido",
    "dialogo.modelo.nenhum_modelo_novo": (
        "El directorio se guardó, pero no se encontraron modelos nuevos en él."
    ),

    # Diálogo: Tamaño del texto mostrado
    "dialogo.tamanho.titulo": "Configurar tamaño del texto mostrado",
    "dialogo.tamanho.instrucao_widgets": (
        "Seleccione el tamaño de los elementos de visualización:"
    ),
    "dialogo.tamanho.instrucao_texto": (
        "Seleccione el tamaño del texto mostrado:"
    ),
    "dialogo.tamanho.selecione_ambos": (
        "Seleccione ambos tamaños antes de aplicar."
    ),
    "dialogo.tamanho.erro_salvar": (
        "Los tamaños se aplicaron en esta sesión, pero no se pudieron "
        "guardar las preferencias."
    ),

    # Diálogo: Limitar caracteres
    "dialogo.limites.texto_vazio": "No hay texto para definir límites.",
    "dialogo.limites.titulo": "Limitar caracteres",
    "dialogo.limites.caractere_inicial": (
        "Carácter inicial (1 a {max}; vacío = inicio):"
    ),
    "dialogo.limites.caractere_final": (
        "Carácter final (1 a {max}; vacío = final):"
    ),
    "dialogo.limites.valor_invalido_titulo": "Valor no válido",
    "dialogo.limites.valor_invalido_mensagem": (
        "Introduzca números enteros o deje el campo vacío."
    ),
    "dialogo.limites.intervalo_invalido_titulo": "Intervalo no válido",
    "dialogo.limites.intervalo_invalido_mensagem": (
        "Introduzca un intervalo válido entre 1 y {max}."
    ),

    # Diálogo: Limpiar texto
    "dialogo.limpar.texto_vazio": "No hay texto para limpiar.",
    "dialogo.limpar.titulo": "Limpiar texto",
    "dialogo.limpar.remover_pontuacao": "Eliminar signos de puntuación",
    "dialogo.limpar.converter_minusculas": (
        "Convertir todo el texto a minúsculas"
    ),
    "dialogo.limpar.nenhuma_opcao_titulo": "Ninguna opción seleccionada",
    "dialogo.limpar.nenhuma_opcao_mensagem": (
        "Seleccione al menos una opción para aplicar."
    ),

    # Diálogo: Stopwords personalizadas
    "dialogo.stopwords_personalizadas.titulo": (
        "Incluir stopwords personalizadas"
    ),
    "dialogo.stopwords_personalizadas.instrucao": (
        "Escriba sus stopwords personalizadas separadas por\n"
        "coma, espacio o salto de línea:"
    ),
    "dialogo.stopwords_personalizadas.botao_arquivo": "Cargar desde archivo",
    "dialogo.stopwords_personalizadas.botao_adicionar": "Añadir stopwords",
    "dialogo.stopwords_personalizadas.abrir_titulo": (
        "Seleccionar archivo de stopwords"
    ),
    "dialogo.stopwords_personalizadas.erro_arquivo_titulo": (
        "Error al cargar archivo"
    ),
    "dialogo.stopwords_personalizadas.erro_arquivo_mensagem": (
        "No se pudo leer el archivo:\n{error}"
    ),

    # Diálogo: Lista de stopwords por idioma
    "dialogo.lista_stopwords.titulo": "Stopwords - {language}",
    "dialogo.lista_stopwords.cabecalho_aba": (
        "Lista de stopwords de {language} — {source}"
    ),
    "dialogo.lista_stopwords.total": "Total de stopwords: {count}",
    "dialogo.lista_stopwords.total_indisponivel": (
        "Total de stopwords: no disponible"
    ),
    "dialogo.lista_stopwords.erro_nltk": (
        "No se pudieron cargar las stopwords de NLTK:\n{error}"
    ),
    "dialogo.lista_stopwords.sem_modelo_spacy": (
        "No hay ningún modelo de spaCy configurado para {language}."
    ),
    "dialogo.lista_stopwords.modelo_nao_instalado": (
        "El modelo de spaCy '{model}' no está instalado."
    ),
    "dialogo.lista_stopwords.erro_carregar_spacy": (
        "No se pudo cargar el modelo de spaCy '{model}':\n{error}"
    ),

    # Diálogo y flujo: Corpus de NLTK
    "corpus.janela.titulo": "Seleccionar corpus de NLTK",
    "corpus.janela.instrucao": (
        "Seleccione un texto para cargarlo en el área de entrada:"
    ),
    "corpus.janela.total_disponiveis": "Total: {count} texto(s) disponible(s)",
    "corpus.janela.total_com_indisponiveis": (
        "Total: {count} texto(s) disponible(s)\nNo disponibles: {sources}"
    ),
    "corpus.janela.indisponivel": "Corpus '{corpus}' no disponible.",
    "corpus.janela.instrucao_download": (
        "Descárguelo con: nltk.download('{corpus}')"
    ),
    "corpus.janela.nenhum_texto": "No hay textos disponibles en {language}.",
    "corpus.botao.carregar": "Cargar texto",
    "corpus.erro.selecao_vazia": "Por favor, seleccione un texto de la lista.",
    "corpus.erro.carregar_titulo": "Error al cargar",
    "corpus.erro.carregar_mensagem": "No se pudo cargar el texto:\n{error}",
    "corpus.sucesso.titulo": "Corpus cargado",
    "corpus.sucesso.mensagem": (
        "¡Texto cargado con éxito!\n\nCorpus: {corpus}\nArchivo: {file}"
    ),

    # Apertura y guardado de archivos
    "arquivo.filtro.txt": "Archivo de texto",
    "arquivo.filtro.csv": "Archivo CSV",
    "arquivo.filtro.json": "Archivo JSON",
    "arquivo.abrir.titulo": "Seleccione un archivo de texto",
    "arquivo.abrir.erro_titulo": "Error al abrir",
    "arquivo.abrir.erro_mensagem": "No se pudo abrir el archivo:\n{error}",
    "salvar.erro.vazio": "No hay ningún resultado para guardar.",
    "salvar.nltk.titulo": "Guardar resultado de NLTK",
    "salvar.spacy.titulo": "Guardar resultado de spaCy",
    "salvar.sucesso": "Archivo guardado en:\n{path}",
    "salvar.erro.falha": "Error al guardar el archivo:\n{error}",

    # Procesamiento, validación y errores de PLN
    "processamento.limite_spacy.titulo": "Límite de caracteres de spaCy",
    "processamento.limite_spacy.mensagem": (
        "spaCy tiene un límite predeterminado de {limit} caracteres por "
        "texto. El texto actual contiene {count} caracteres; reduzca el "
        "texto para continuar."
    ),
    "processamento.sem_modelo.titulo": "Modelo no cargado",
    "processamento.sem_modelo.tokenizar": (
        "Es necesario seleccionar un modelo de spaCy en el menú "
        "Configuración antes de tokenizar."
    ),
    "processamento.sem_modelo.sentimento": (
        "Es necesario seleccionar un modelo de spaCy en el menú "
        "Configuración antes de analizar el sentimiento."
    ),
    "processamento.texto_vazio.processar": (
        "No hay texto para procesar. Introduzca un texto o busque en "
        "Wikipedia."
    ),
    "processamento.texto_vazio.analisar": (
        "No hay texto para analizar. Introduzca un texto o busque en "
        "Wikipedia."
    ),
    "processamento.erros": "Errores durante el procesamiento:\n{errors}",
    "processamento.sucesso.tokenizacao": (
        "¡Tokenización realizada con éxito en NLTK y spaCy!"
    ),
    "processamento.sucesso.completo": (
        "¡Procesamiento realizado con éxito!\n\nOperaciones: {operations}"
    ),
    "processamento.operacao.lematizacao": "lematización",
    "processamento.operacao.pos": "etiquetado morfosintáctico",
    "processamento.operacao.pos_frases": (
        "etiquetado morfosintáctico por oración"
    ),
    "processamento.operacao.morfologia": "morfología",
    "processamento.operacao.entidades": "entidades nombradas",
    "processamento.operacao.entidades_frases": (
        "entidades nombradas por oración"
    ),

    # Errores internos NLTK / spaCy / carga
    "erro.nlp.carregar_modulos_titulo": "Error al cargar recursos de PLN",
    "erro.nlp.carregar_modulos_mensagem": (
        "No se pudieron cargar los módulos de procesamiento:\n{error}"
    ),
    "erro.nlp.carregar_modelo_titulo": "Error al cargar modelo de spaCy",
    "erro.nlp.carregar_modelo_mensagem": (
        "No se pudo cargar el modelo '{model}':\n{error}"
    ),
    "erro.nltk.tokenizar": "No se pudo tokenizar el texto:\n{error}",
    "erro.nltk.stopwords": "Error al eliminar stopwords: {error}",
    "erro.corpus.carregar_texto": "Error al cargar el texto: {error}",
    "erro.spacy.modelo_nao_selecionado": (
        "No se ha seleccionado ningún modelo de spaCy. Configúrelo en "
        "Configuración > Seleccionar modelo de spaCy."
    ),
    "erro.spacy.sem_limites_sentenca": (
        "El modelo de spaCy no proporcionó límites de oración."
    ),
    "erro.spacy.idioma_stopwords_invalido": (
        "Idioma de stopwords no admitido: {language}"
    ),
    "erro.spacy.sem_morfologia": (
        "El modelo de spaCy no proporcionó rasgos morfológicos."
    ),
    "erro.spacy.sem_entidades": (
        "El modelo de spaCy seleccionado no dispone de componente de "
        "entidades nombradas."
    ),
    "erro.sentimento.texto_vazio": "Texto vacío para el análisis de sentimiento.",
    "erro.sentimento.processar": "Error en el análisis de sentimiento: {error}",

    # Glosario de funcionalidades
    "glossario.janela.titulo": "Glosario de funcionalidades",
    "glossario.titulo_geral": "Cómo interpretar los resultados",
    "glossario.descricao_geral": (
        "Consulte las pestañas para entender los campos mostrados en el "
        "procesamiento."
    ),
    "glossario.aba.token_lema": "Token y lema",
    "glossario.aba.pos": "POS",
    "glossario.aba.morfologia": "Morfología",
    "glossario.aba.entidades": "Entidades",
    "glossario.token_lema.explicacao": (
        "Token: unidad identificada por el tokenizador; puede ser una "
        "palabra, parte de una palabra o un signo de puntuación. Los "
        "espacios no aparecen en la tabla del procesamiento completo.\n\n"
        "Lema: forma base asignada por el modelo. Por ejemplo, formas como "
        "\"trabaja\" pueden reducirse a \"trabajar\". El análisis depende "
        "del idioma y del modelo seleccionado.\n\n"
    ),
    "glossario.token_lema.titulo_exemplo": (
        "Ejemplo producido por el modelo activo\n"
    ),
    "glossario.token_lema.sem_modelo": (
        "No hay ningún modelo de spaCy cargado. Ejemplo ilustrativo: "
        "\"Casas bonitas!\" puede tokenizarse como \"Casas\", \"bonitas\" y "
        "\"!\", con los lemas \"casa\", \"bonito\" y \"!\".\n"
    ),
    "glossario.token_lema.modelo_ativo": "Modelo: {model}\n",
    "glossario.token_lema.cabecalho_exemplo": (
        "Token | Lema | POS | Morph | Entidad nombrada (IOB)\n"
    ),
    "glossario.valor_vazio": "(vacío)",
    "glossario.pos.titulo": "Etiquetas POS universales de spaCy",
    "glossario.pos.descricao": (
        "Etiquetas utilizadas para la clasificación morfosintáctica de los "
        "tokens:"
    ),
    "glossario.pos.observacao": (
        "Las categorías siguientes corresponden a las etiquetas POS "
        "universales. Un modelo puede no asignarlas todas; SPACE se incluye "
        "en la lista, pero los espacios en blanco se omiten en la tabla del "
        "procesamiento completo.\n\n"
    ),
    "glossario.pos.exemplo_rotulo": "Ejemplo:",
    "glossario.morfologia.introducao": (
        "Morph es una lista de rasgos morfosintácticos con el formato "
        "rasgo=valor, separados por |. Por ejemplo, "
        "Gender=Fem|Number=Sing indica género femenino y número singular. "
        "Un campo vacío significa que el modelo no proporcionó rasgos para "
        "ese token.\n\n"
    ),
    "glossario.morfologia.valores_modelo": (
        "Valores disponibles en {model}:\n\n"
    ),
    "glossario.morfologia.linha_atributo": (
        "{description}. Valores: {values}.\n"
    ),
    "glossario.morfologia.atributo_padrao": (
        "rasgo morfológico definido por el modelo"
    ),
    "glossario.morfologia.sem_modelo": (
        "Cargue un modelo para consultar sus rasgos y valores específicos. "
        "Ejemplos habituales son Gender=Fem, Number=Sing, Tense=Pres y "
        "VerbForm=Fin.\n"
    ),
    "glossario.morfologia.sem_inventario": (
        "El modelo activo no expone un inventario de rasgos morfológicos.\n"
    ),
    "glossario.entidades.introducao": (
        "Los tipos de entidad son las categorías que el modelo asigna a las "
        "entidades nombradas, como PER (persona), ORG (organización) y LOC "
        "(lugar). La lista siguiente muestra los tipos reconocidos por el "
        "modelo activo junto con ejemplos ilustrativos.\n\n"
    ),
    "glossario.entidades.linha_rotulo": (
        "{description}; ejemplo: {example}.\n"
    ),
    "glossario.entidades.categoria_padrao": "categoría definida por el modelo",
    "glossario.entidades.exemplo_padrao": "el ejemplo depende del texto",
    "glossario.entidades.sem_modelo": (
        "No hay ningún modelo cargado para listar sus etiquetas. Ejemplos "
        "frecuentes son PER/PERSON (persona), ORG (organización), LOC "
        "(lugar) y GPE (entidad geopolítica).\n"
    ),
    "glossario.entidades.sem_rotulos": (
        "El modelo activo no expone etiquetas de entidades nombradas.\n"
    ),
    "glossario.entidades.explicacao_iob": (
        "\nIOB indica la posición de cada token dentro de la entidad:\n"
        "B = primer token de la entidad (p. ej., B-PER);\n"
        "I = token siguiente de la misma entidad (p. ej., I-PER);\n"
        "O = token fuera de cualquier entidad reconocida.\n\n"
        "En la columna, la marca IOB acompaña al tipo de entidad: B-PER "
        "indica el primer token de una entidad de tipo persona; I-ORG indica "
        "un token que continúa una entidad de tipo organización; O indica "
        "que el token no pertenece a ninguna entidad reconocida."
    ),
}

TEXTOS = {
    "pt": _TEXTOS_PT,
    "en": _TEXTOS_EN,
    "fr": _TEXTOS_FR,
    "es": _TEXTOS_ES,
}

# Etiquetas POS traduzidas na ordem de POS_TAGS
GLOSSARIO_TAGS_POS = {
    "pt": {
        "ADJ": ("Adjetivo", "Palavras que qualificam ou modificam substantivos."),
        "ADV": ("Advérbio", "Palavras que modificam verbos, adjetivos ou outros advérbios."),
        "ADP": ("Adposição (Preposição)", "Palavras que estabelecem relações entre termos."),
        "AUX": ("Verbo Auxiliar", "Verbos que auxiliam outros verbos na formação de tempos compostos."),
        "CCONJ": ("Conjunção Coordenativa", "Palavras que conectam elementos de mesma função sintática."),
        "DET": ("Determinante", "Palavras que determinam ou especificam substantivos."),
        "INTJ": ("Interjeição", "Palavras que expressam emoções ou reações."),
        "NOUN": ("Substantivo", "Palavras que nomeiam seres, objetos, lugares ou conceitos."),
        "NUM": ("Numeral", "Palavras que indicam quantidade ou ordem."),
        "PART": ("Partícula", "Palavras funcionais que não se encaixam em outras categorias."),
        "PRON": ("Pronome", "Palavras que substituem ou acompanham substantivos."),
        "PROPN": ("Nome Próprio", "Nomes que designam entidades específicas."),
        "PUNCT": ("Pontuação", "Sinais de pontuação."),
        "SCONJ": ("Conjunção Subordinativa", "Palavras que introduzem orações subordinadas."),
        "SYM": ("Símbolo", "Símbolos não alfabéticos."),
        "VERB": ("Verbo", "Palavras que expressam ações, estados ou processos."),
        "X": ("Outro", "Palavras que não se encaixam nas categorias acima."),
        "SPACE": ("Espaço", "Espaços em branco (geralmente filtrados na tokenização)."),
    },
    "en": {
        "ADJ": ("Adjective", "Words that qualify or modify nouns."),
        "ADV": ("Adverb", "Words that modify verbs, adjectives, or other adverbs."),
        "ADP": ("Adposition", "Words that express relationships between terms."),
        "AUX": ("Auxiliary Verb", "Verbs that help other verbs form compound tenses."),
        "CCONJ": ("Coordinating Conjunction", "Words that connect elements with the same syntactic function."),
        "DET": ("Determiner", "Words that determine or specify nouns."),
        "INTJ": ("Interjection", "Words that express emotions or reactions."),
        "NOUN": ("Noun", "Words that name people, objects, places, or concepts."),
        "NUM": ("Numeral", "Words that indicate quantity or order."),
        "PART": ("Particle", "Function words that do not fit into other categories."),
        "PRON": ("Pronoun", "Words that replace or accompany nouns."),
        "PROPN": ("Proper Noun", "Names that identify specific entities."),
        "PUNCT": ("Punctuation", "Punctuation marks."),
        "SCONJ": ("Subordinating Conjunction", "Words that introduce subordinate clauses."),
        "SYM": ("Symbol", "Non-alphabetic symbols."),
        "VERB": ("Verb", "Words that express actions, states, or processes."),
        "X": ("Other", "Words that do not fit into the categories above."),
        "SPACE": ("Space", "Whitespace (usually filtered during tokenization)."),
    },
    "fr": {
        "ADJ": ("Adjectif", "Mots qui qualifient ou modifient les noms."),
        "ADV": ("Adverbe", "Mots qui modifient les verbes, les adjectifs ou d’autres adverbes."),
        "ADP": ("Adposition", "Mots qui établissent des relations entre les termes."),
        "AUX": ("Verbe auxiliaire", "Verbes qui aident d’autres verbes à former des temps composés."),
        "CCONJ": ("Conjonction de coordination", "Mots qui relient des éléments de même fonction syntaxique."),
        "DET": ("Déterminant", "Mots qui déterminent ou précisent les noms."),
        "INTJ": ("Interjection", "Mots qui expriment des émotions ou des réactions."),
        "NOUN": ("Nom", "Mots qui désignent des êtres, des objets, des lieux ou des concepts."),
        "NUM": ("Numéral", "Mots qui indiquent une quantité ou un ordre."),
        "PART": ("Particule", "Mots fonctionnels qui ne relèvent pas des autres catégories."),
        "PRON": ("Pronom", "Mots qui remplacent ou accompagnent les noms."),
        "PROPN": ("Nom propre", "Noms qui désignent des entités spécifiques."),
        "PUNCT": ("Ponctuation", "Signes de ponctuation."),
        "SCONJ": ("Conjonction de subordination", "Mots qui introduisent des propositions subordonnées."),
        "SYM": ("Symbole", "Symboles non alfabétiques."),
        "VERB": ("Verbe", "Mots qui expriment des actions, des états ou des processus."),
        "X": ("Autre", "Mots qui ne correspondent pas aux catégories ci-dessus."),
        "SPACE": ("Espace", "Espaces blancs (généralement filtrés lors de la tokenisation)."),
    },
    "es": {
        "ADJ": ("Adjetivo", "Palabras que califican o modifican sustantivos."),
        "ADV": ("Adverbio", "Palabras que modifican verbos, adjetivos u otros adverbios."),
        "ADP": ("Adposición", "Palabras que establecen relaciones entre términos."),
        "AUX": ("Verbo auxiliar", "Verbos que ayudan a otros verbos a formar tiempos compuestos."),
        "CCONJ": ("Conjunción coordinante", "Palabras que conectan elementos con la misma función sintáctica."),
        "DET": ("Determinante", "Palabras que determinan o especifican sustantivos."),
        "INTJ": ("Interjección", "Palabras que expresan emociones o reacciones."),
        "NOUN": ("Sustantivo", "Palabras que nombran seres, objetos, lugares o conceptos."),
        "NUM": ("Numeral", "Palabras que indican cantidad u orden."),
        "PART": ("Partícula", "Palabras funcionales que no encajan en otras categorías."),
        "PRON": ("Pronombre", "Palabras que sustituyen o acompañan a los sustantivos."),
        "PROPN": ("Nombre propio", "Nombres que designan entidades específicas."),
        "PUNCT": ("Puntuación", "Signos de puntuación."),
        "SCONJ": ("Conjunción subordinante", "Palabras que introducen oraciones subordinadas."),
        "SYM": ("Símbolo", "Símbolos no alfabéticos."),
        "VERB": ("Verbo", "Palabras que expresan acciones, estados o procesos."),
        "X": ("Otro", "Palabras que no encajan en las categorías anteriores."),
        "SPACE": ("Espacio", "Espacios en blanco (generalmente filtrados durante la tokenización)."),
    },
}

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

DESCRICOES_MORFOLOGIA = {
    "pt": {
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
    },
    "en": {
        "AdvType": "adverb type",
        "Case": "grammatical case",
        "Definite": "definiteness (definite or indefinite)",
        "Degree": "degree of comparison",
        "Foreign": "foreign word indicator",
        "Gender": "grammatical gender",
        "Mood": "verbal mood",
        "NumForm": "numeral representation form",
        "NumType": "numeral type",
        "Number": "grammatical number",
        "Number[psor]": "possessor's grammatical number",
        "Person": "grammatical person",
        "Polarity": "polarity, such as affirmative or negative",
        "Polite": "politeness register",
        "Poss": "possession indicator",
        "PrepCase": "prepositional case/form",
        "PronType": "pronoun or determiner type",
        "PunctSide": "opening or closing punctuation side",
        "PunctType": "punctuation mark type",
        "Reflex": "reflexive form indicator",
        "Tense": "verbal tense",
        "Typo": "typographical error indicator",
        "VerbForm": "verb form",
        "Voice": "verbal voice",
    },
    "fr": {
        "AdvType": "type d’adverbe",
        "Case": "cas grammatical",
        "Definite": "définitude (défini ou indéfini)",
        "Degree": "degré de comparaison",
        "Foreign": "indication de mot étranger",
        "Gender": "genre grammatical",
        "Mood": "mode verbal",
        "NumForm": "forme de représentation du nombre",
        "NumType": "type de numéral",
        "Number": "nombre grammatical",
        "Number[psor]": "nombre grammatical du possesseur",
        "Person": "personne grammaticale",
        "Polarity": "polarité, comme l’affirmation ou la négation",
        "Polite": "forme de politesse",
        "Poss": "indication de possession",
        "PrepCase": "forme/cas prépositionnel",
        "PronType": "type de pronom ou de déterminant",
        "PunctSide": "position d’ouverture ou de fermeture de la ponctuation",
        "PunctType": "type de signe de ponctuation",
        "Reflex": "indication de forme réfléchie",
        "Tense": "temps verbal",
        "Typo": "indication de forme reconnue comme faute de frappe",
        "VerbForm": "forme verbale",
        "Voice": "voix verbale",
    },
    "es": {
        "AdvType": "tipo de adverbio",
        "Case": "caso gramatical",
        "Definite": "definición (definido o indefinido)",
        "Degree": "grado de comparación",
        "Foreign": "indicación de palabra extranjera",
        "Gender": "género gramatical",
        "Mood": "modo verbal",
        "NumForm": "forma de representación del número",
        "NumType": "tipo de numeral",
        "Number": "número gramatical",
        "Number[psor]": "número gramatical del poseedor",
        "Person": "persona gramatical",
        "Polarity": "polaridad, como afirmación o negación",
        "Polite": "forma de tratamiento de cortesía",
        "Poss": "indicación de posesión",
        "PrepCase": "forma/caso preposicional",
        "PronType": "tipo de pronombre o determinante",
        "PunctSide": "posición de apertura o cierre de la puntuación",
        "PunctType": "tipo de signo de puntuación",
        "Reflex": "indicación de forma reflexiva",
        "Tense": "tiempo verbal",
        "Typo": "indicación de forma reconocida como error tipográfico",
        "VerbForm": "forma verbal",
        "Voice": "voz verbal",
    },
}

DESCRICOES_ENTIDADES = {
    "pt": {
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
    },
    "en": {
        "CARDINAL": ("cardinal number", "three"),
        "DATE": ("date or period", "Monday"),
        "EVENT": ("event", "Olympics"),
        "FAC": ("facility or structure", "Golden Gate Bridge"),
        "GPE": ("geopolitical entity", "New York"),
        "LANGUAGE": ("language", "English"),
        "LAW": ("law or legal document", "Civil Rights Act"),
        "LOC": ("location", "Brasília"),
        "MISC": ("miscellaneous category defined by the model", "model label"),
        "MONEY": ("monetary value", "$5"),
        "NORP": ("nationality, religious, or political group", "Canadians"),
        "ORDINAL": ("ordinal number", "first"),
        "ORG": ("organization", "Microsoft"),
        "PERCENT": ("percentage", "10%"),
        "PER": ("person", "Maria Silva"),
        "PERSON": ("person", "Barack Obama"),
        "PRODUCT": ("product", "iPhone"),
        "QUANTITY": ("quantity or measurement", "5 km"),
        "TIME": ("time or period of day", "8 pm"),
        "WORK_OF_ART": ("work of art", "Hamlet"),
    },
    "fr": {
        "CARDINAL": ("nombre cardinal", "three"),
        "DATE": ("date ou période", "Monday"),
        "EVENT": ("événement", "Olympics"),
        "FAC": ("installation ou infrastructure", "Golden Gate Bridge"),
        "GPE": ("entité géopolitique", "New York"),
        "LANGUAGE": ("langue", "English"),
        "LAW": ("loi ou document juridique", "Civil Rights Act"),
        "LOC": ("lieu", "Brasília"),
        "MISC": ("catégorie diverse définie par le modèle", "étiquette du modèle"),
        "MONEY": ("valeur monétaire", "$5"),
        "NORP": ("nationalité, groupe religieux ou politique", "Canadians"),
        "ORDINAL": ("nombre ordinal", "first"),
        "ORG": ("organisation", "Microsoft"),
        "PERCENT": ("pourcentage", "10%"),
        "PER": ("personne", "Maria Silva"),
        "PERSON": ("personne", "Barack Obama"),
        "PRODUCT": ("produit", "iPhone"),
        "QUANTITY": ("quantité ou mesure", "5 km"),
        "TIME": ("heure ou plage horaire", "8 pm"),
        "WORK_OF_ART": ("œuvre artistique", "Hamlet"),
    },
    "es": {
        "CARDINAL": ("número cardinal", "three"),
        "DATE": ("fecha o período", "Monday"),
        "EVENT": ("evento", "Olympics"),
        "FAC": ("instalación o estructura", "Golden Gate Bridge"),
        "GPE": ("entidad geopolítica", "New York"),
        "LANGUAGE": ("idioma", "English"),
        "LAW": ("ley o documento jurídico", "Civil Rights Act"),
        "LOC": ("ubicación", "Brasília"),
        "MISC": ("categoría diversa definida por el modelo", "etiqueta del modelo"),
        "MONEY": ("valor monetario", "$5"),
        "NORP": ("nacionalidad, grupo religioso o político", "Canadians"),
        "ORDINAL": ("número ordinal", "first"),
        "ORG": ("organización", "Microsoft"),
        "PERCENT": ("porcentaje", "10%"),
        "PER": ("persona", "Maria Silva"),
        "PERSON": ("persona", "Barack Obama"),
        "PRODUCT": ("producto", "iPhone"),
        "QUANTITY": ("cantidad o medida", "5 km"),
        "TIME": ("hora o período de tiempo", "8 pm"),
        "WORK_OF_ART": ("obra artística", "Hamlet"),
    },
}


def normalizar_idioma(codigo_idioma):
    """Retorna um código de idioma suportado ou `IDIOMA_PADRAO` ('pt')."""
    if codigo_idioma in IDIOMAS_DISPONIVEIS:
        return codigo_idioma
    return IDIOMA_PADRAO


def normalizar_chave_tamanho(valor):
    """Converte chaves atuais ou rótulos legados para a chave interna estável."""
    if not isinstance(valor, str):
        return TAMANHO_PADRAO
    return _MAPA_TAMANHOS_LEGADO.get(valor.strip().casefold(), TAMANHO_PADRAO)


def obter_opcoes_tamanho(codigo_idioma=None):
    """Retorna pares (chave_interna, rotulo_visivel) no idioma ativo."""
    idioma_ativo = normalizar_idioma(codigo_idioma)
    return [
        (chave, traduzir(f"tamanho.{chave}", idioma_ativo))
        for chave in TAMANHOS_FONTE
    ]


def traduzir(chave, codigo_idioma=None, **valores):
    """
    Obtém um texto traduzido a partir da chave estável e do idioma informado.

    Usa `IDIOMA_PADRAO` ('pt') como fallback apenas para códigos de idioma
    ausentes ou inválidos. Levanta `KeyError` se `chave` não existir.
    """
    idioma_ativo = normalizar_idioma(codigo_idioma)
    texto = TEXTOS[idioma_ativo][chave]
    if valores:
        return texto.format(**valores)
    return texto


def formatar_decimal(valor, codigo_idioma=None, casas=1):
    """
    Formata número decimal respeitando o separador do idioma ativo
    (vírgula em português, francês e espanhol; ponto em inglês).
    """
    idioma_ativo = normalizar_idioma(codigo_idioma)
    numero = round(float(valor), casas)
    if numero == 0:
        numero = 0.0
    formatado = f"{numero:.{casas}f}"
    if idioma_ativo in {"pt", "fr", "es"}:
        return formatado.replace(".", ",")
    return formatado


def formatar_inteiro(valor, codigo_idioma=None):
    """Formata número inteiro com separador de milhar adequado ao idioma."""
    idioma_ativo = normalizar_idioma(codigo_idioma)
    formatado = f"{int(valor):,}"
    if idioma_ativo in {"pt", "es"}:
        return formatado.replace(",", ".")
    if idioma_ativo == "fr":
        return formatado.replace(",", "\u00a0")
    return formatado


def _extrair_placeholders(texto):
    formatador = string.Formatter()
    return {
        nome_campo
        for _, nome_campo, _, _ in formatador.parse(texto)
        if nome_campo is not None
    }


def validar_catalogo():
    """
    Valida que todos os idiomas suportados possuem exatamente as mesmas chaves,
    os mesmos placeholders dinâmicos e os mesmos dicionários auxiliares.
    """
    idiomas = tuple(IDIOMAS_DISPONIVEIS)
    chaves_base = set(TEXTOS[IDIOMA_PADRAO])

    for codigo in idiomas:
        if codigo not in TEXTOS:
            raise ValueError(f"Idioma ausente em TEXTOS: {codigo}")
        chaves_idioma = set(TEXTOS[codigo])
        faltantes = chaves_base - chaves_idioma
        excedentes = chaves_idioma - chaves_base
        if faltantes or excedentes:
            raise ValueError(
                f"Inconsistência de chaves em '{codigo}': "
                f"faltantes={sorted(faltantes)}, excedentes={sorted(excedentes)}"
            )

    for chave in sorted(chaves_base):
        placeholders_base = _extrair_placeholders(TEXTOS[IDIOMA_PADRAO][chave])
        for codigo in idiomas:
            placeholders = _extrair_placeholders(TEXTOS[codigo][chave])
            if placeholders != placeholders_base:
                raise ValueError(
                    f"Placeholders divergentes em '{chave}' ({codigo}): "
                    f"{sorted(placeholders)} != {sorted(placeholders_base)}"
                )

    tags_esperadas = {tag for tag, _ in POS_TAGS}
    exemplos_esperados = tags_esperadas - {"SPACE"}
    morfologia_esperada = set(DESCRICOES_MORFOLOGIA[IDIOMA_PADRAO])
    entidades_esperadas = set(DESCRICOES_ENTIDADES[IDIOMA_PADRAO])

    for codigo in idiomas:
        if set(GLOSSARIO_TAGS_POS[codigo]) != tags_esperadas:
            raise ValueError(f"Tags POS divergentes em '{codigo}'")
        if set(EXEMPLOS_POS[codigo]) != exemplos_esperados:
            raise ValueError(f"Exemplos POS divergentes em '{codigo}'")
        if set(DESCRICOES_MORFOLOGIA[codigo]) != morfologia_esperada:
            raise ValueError(f"Descrições de morfologia divergentes em '{codigo}'")
        if set(DESCRICOES_ENTIDADES[codigo]) != entidades_esperadas:
            raise ValueError(f"Descrições de entidades divergentes em '{codigo}'")


validar_catalogo()
