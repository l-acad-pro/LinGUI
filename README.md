<div align="center">

**Português** | [English](assets/README_en.md) | [Français](assets/README_fr.md) | [Español](assets/README_es.md)

</div>

# LinGUI

Software de tarefas básicas de Processamento de Linguagem Natural (PLN) com interface gráfica (Tkinter/ttkbootstrap), integrando NLTK, spaCy e consultas à Wikipedia.

Este trabalho se trata de um pré-requisito para a obtenção do título em Bacharel em Línguas Estrangeiras Aplicadas ao Multilinguismo e à Sociedade da Informação, desenvolvido na Universidade de Brasília (UnB).

![Interface em português](assets/pt.gif)

## Visão
- Consulta e extração de conteúdo da Wikipedia
- Corpora para testes em inglês, português, francês e espanhol
- Tokenização de palavras e frases
- Lematização, etiquetagem morfossintática (POS Tagging), análise morfológica e Reconhecimento de Entidades Nomeadas (NER)
- Análise de sentimentos
- Interface disponível em português, inglês, francês e espanhol

## Características
- Foi criado com Python na versão 3.12.8 isolado em um ambiente virtual usando `venv`
- Bibliotecas padrão do Python: `tkinter`, `sys`, `os`, `subprocess`, `configparser`, `re`, `csv`, `json`, `pathlib`
- Bibliotecas externas: `nltk`, `spacy`, `ttkbootstrap`, `wikipedia-api`, `spacytextblob`
- Modelos spaCy: `pt_core_news_sm`, `en_core_web_sm`, `fr_core_news_sm`, `es_core_news_sm`
- Pacotes NLTK: `punkt_tab`, `stopwords`, `machado`, `gutenberg`, `europarl_raw` e `udhr2`
- Bibliotecas usadas fora do código: `pipreqs` e `pyinstaller`

## Instalação
```bash
# Instalar dependências
python -m pip install -r requirements.txt

# Baixar modelos do spaCy (caso não tenha baixado dos releases)
python -m spacy download pt_core_news_sm
python -m spacy download en_core_web_sm
python -m spacy download fr_core_news_sm
python -m spacy download es_core_news_sm

# Baixar módulos do NLTK
python -m nltk.downloader punkt_tab stopwords machado gutenberg europarl_raw udhr2
```

## Execução
```bash
# Rodar a aplicação
python main.py
```

## Empacotamento (PyInstaller)
```bash
# Gerar executável único
pyinstaller LinGUI.spec
```

## Estrutura
```
PLN_LEA/
├─ main.py
├─ LinGUI.spec
├─ requirements.txt
├─ modulos/
│  ├─ configuracao.py
│  ├─ ferramentas_nltk.py
│  ├─ ferramentas_spacy.py
│  ├─ idiomas.py
│  ├─ recursos.py
│  └─ utils.py
├─ assets/
│  ├─ en.gif
│  ├─ es.gif
│  ├─ fr.gif
│  ├─ pt.gif
│  ├─ README_en.md
│  ├─ README_es.md
│  └─ README_fr.md
└─ README.md
```

## Observações
- O projeto foi pensado para uso acadêmico e demonstração de técnicas de PLN.
- Para portabilidade, recomenda-se empacotar os modelos spaCy e dados necessários via `LinGUI.spec`.

## Créditos
- Universidade de Brasília (UnB)
- Curso: Línguas Estrangeiras Aplicadas ao Multilinguismo e à Sociedade da Informação
- Bibliotecas: NLTK, spaCy, TextBlob, ttkbootstrap, wikipedia-api
