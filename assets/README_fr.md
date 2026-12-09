<div align="center">

[Português](../README.md) | [English](README_en.md) | **Français** | [Español](README_es.md)

</div>

# LinGUI

Logiciel de tâches de base en Traitement Automatique des Langues (TAL) doté d’une interface graphique (Tkinter/ttkbootstrap), intégrant NLTK, spaCy et des requêtes sur Wikipédia.

Ce travail constitue une condition préalable à l’obtention de la Licence (Bacharelado) en Langues Étrangères Appliquées au Multilinguisme et à la Société de l’Information (Línguas Estrangeiras Aplicadas ao Multilinguismo e à Sociedade da Informação), réalisé à l’Université de Brasília (UnB).

![Interface en français](fr.gif)

## Aperçu
- Recherche et extraction de contenu sur Wikipédia
- Corpus de test en anglais, portugais, français et espagnol
- Tokenisation en mots et en phrases
- Lemmatisation, étiquetage morphosyntaxique (POS Tagging), analyse morphologique et Reconnaissance d’Entités Nommées (REN/NER)
- Analyse de sentiment
- Interface disponible en portugais, anglais, français et espagnol

## Caractéristiques
- Développé avec Python 3.12.8, isolé dans un environnement virtuel avec `venv`
- Bibliothèques standard de Python : `tkinter`, `sys`, `os`, `subprocess`, `configparser`, `re`, `csv`, `json`, `pathlib`
- Bibliothèques externes : `nltk`, `spacy`, `ttkbootstrap`, `wikipedia-api`, `spacytextblob`
- Modèles spaCy : `pt_core_news_sm`, `en_core_web_sm`, `fr_core_news_sm`, `es_core_news_sm`
- Paquets NLTK : `punkt_tab`, `stopwords`, `machado`, `gutenberg`, `europarl_raw` et `udhr2`
- Bibliothèques utilisées en dehors du code : `pipreqs` et `pyinstaller`

## Installation
```bash
# Installer les dépendances
python -m pip install -r requirements.txt

# Télécharger les modèles spaCy (si vous ne les avez pas téléchargés depuis les releases)
python -m spacy download pt_core_news_sm
python -m spacy download en_core_web_sm
python -m spacy download fr_core_news_sm
python -m spacy download es_core_news_sm

# Télécharger les paquets NLTK
python -m nltk.downloader punkt_tab stopwords machado gutenberg europarl_raw udhr2
```

## Exécution
```bash
# Lancer l’application
python main.py
```

## Empaquetage (PyInstaller)
```bash
# Générer un exécutable unique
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

## Remarques
- Le projet a été conçu pour un usage académique et pour la démonstration de techniques de TAL.
- Pour la portabilité, il est recommandé d’empaqueter les modèles spaCy et les données nécessaires via `LinGUI.spec`.

## Crédits
- Université de Brasília (UnB)
- Cursus : Langues Étrangères Appliquées au Multilinguisme et à la Société de l’Information
- Bibliothèques : NLTK, spaCy, TextBlob, ttkbootstrap, wikipedia-api
