<div align="center">

[Português](../README.md) | [English](README_en.md) | [Français](README_fr.md) | **Español**

</div>

# LinGUI

Software para tareas básicas de Procesamiento del Lenguaje Natural (PLN) con interfaz gráfica (Tkinter/ttkbootstrap), que integra NLTK, spaCy y consultas a Wikipedia.

Este trabajo es un requisito previo para la obtención del título de Grado (Bacharelado) en Lenguas Extranjeras Aplicadas al Multilingüismo y a la Sociedad de la Información (Línguas Estrangeiras Aplicadas ao Multilinguismo e à Sociedade da Informação), desarrollado en la Universidad de Brasilia (UnB).

![Interfaz en español](es.gif)

## Visión general
- Consulta y extracción de contenido de Wikipedia
- Corpus de prueba en inglés, portugués, francés y español
- Tokenización en palabras y oraciones
- Lematización, etiquetado morfosintáctico (POS Tagging), análisis morfológico y Reconocimiento de Entidades Nombradas (NER)
- Análisis de sentimiento
- Interfaz disponible en portugués, inglés, francés y español

## Características
- Desarrollado con Python 3.12.8, aislado en un entorno virtual con `venv`
- Bibliotecas estándar de Python: `tkinter`, `sys`, `os`, `subprocess`, `configparser`, `re`, `csv`, `json`, `pathlib`
- Bibliotecas externas: `nltk`, `spacy`, `ttkbootstrap`, `wikipedia-api`, `spacytextblob`
- Modelos de spaCy: `pt_core_news_sm`, `en_core_web_sm`, `fr_core_news_sm`, `es_core_news_sm`
- Paquetes de NLTK: `punkt_tab`, `stopwords`, `machado`, `gutenberg`, `europarl_raw` y `udhr2`
- Bibliotecas utilizadas fuera del código: `pipreqs` y `pyinstaller`

## Instalación
```bash
# Instalar dependencias
python -m pip install -r requirements.txt

# Descargar los modelos de spaCy (si no los ha descargado desde los releases)
python -m spacy download pt_core_news_sm
python -m spacy download en_core_web_sm
python -m spacy download fr_core_news_sm
python -m spacy download es_core_news_sm

# Descargar los paquetes de NLTK
python -m nltk.downloader punkt_tab stopwords machado gutenberg europarl_raw udhr2
```

## Ejecución
```bash
# Ejecutar la aplicación
python main.py
```

## Empaquetado (PyInstaller)
```bash
# Generar un ejecutable único
pyinstaller LinGUI.spec
```

## Estructura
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

## Observaciones
- El proyecto fue concebido para uso académico y para la demostración de técnicas de PLN.
- Para mayor portabilidad, se recomienda empaquetar los modelos de spaCy y los datos necesarios mediante `LinGUI.spec`.

## Créditos
- Universidad de Brasilia (UnB)
- Carrera: Lenguas Extranjeras Aplicadas al Multilingüismo y a la Sociedad de la Información
- Bibliotecas: NLTK, spaCy, TextBlob, ttkbootstrap, wikipedia-api
