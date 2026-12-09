<div align="center">

[Português](../README.md) | **English** | [Français](README_fr.md) | [Español](README_es.md)

</div>

# LinGUI

Software for basic Natural Language Processing (NLP) tasks with a graphical user interface (Tkinter/ttkbootstrap), integrating NLTK, spaCy and Wikipedia queries.

This project is a prerequisite for the Bachelor's degree in Foreign Languages Applied to Multilingualism and the Information Society (Línguas Estrangeiras Aplicadas ao Multilinguismo e à Sociedade da Informação), developed at the University of Brasília (UnB).

![Interface in English](en.gif)

## Overview
- Wikipedia content search and extraction
- Test corpora in English, Portuguese, French and Spanish
- Word and sentence tokenization
- Lemmatization, part-of-speech tagging (POS Tagging), morphological analysis and Named Entity Recognition (NER)
- Sentiment analysis
- Interface available in Portuguese, English, French and Spanish

## Features
- Built with Python 3.12.8, isolated in a virtual environment using `venv`
- Python standard libraries: `tkinter`, `sys`, `os`, `subprocess`, `configparser`, `re`, `csv`, `json`, `pathlib`
- External libraries: `nltk`, `spacy`, `ttkbootstrap`, `wikipedia-api`, `spacytextblob`
- spaCy models: `pt_core_news_sm`, `en_core_web_sm`, `fr_core_news_sm`, `es_core_news_sm`
- NLTK packages: `punkt_tab`, `stopwords`, `machado`, `gutenberg`, `europarl_raw` and `udhr2`
- Libraries used outside the code: `pipreqs` and `pyinstaller`

## Installation
```bash
# Install dependencies
python -m pip install -r requirements.txt

# Download spaCy models (if you have not downloaded them from the releases)
python -m spacy download pt_core_news_sm
python -m spacy download en_core_web_sm
python -m spacy download fr_core_news_sm
python -m spacy download es_core_news_sm

# Download NLTK packages
python -m nltk.downloader punkt_tab stopwords machado gutenberg europarl_raw udhr2
```

## Running
```bash
# Run the application
python main.py
```

## Packaging (PyInstaller)
```bash
# Build a single executable
pyinstaller LinGUI.spec
```

## Structure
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

## Notes
- The project was designed for academic use and for demonstrating NLP techniques.
- For portability, it is recommended to bundle the spaCy models and required data using `LinGUI.spec`.

## Credits
- University of Brasília (UnB)
- Program: Foreign Languages Applied to Multilingualism and the Information Society
- Libraries: NLTK, spaCy, TextBlob, ttkbootstrap, wikipedia-api
