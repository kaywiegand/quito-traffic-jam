# 🚦 Verkehrsaufkommen Quito – Data Science Projekt

Dieses Projekt analysiert Verkehrsdaten aus Quito. Die Struktur folgt dem Industriestandard für Data Science, um eine saubere Trennung zwischen Daten, explorativer Analyse (Notebooks) und produktivem Code (Skripte) zu gewährleisten.

---

## Erstmalige Einrichtung (Setup)

Damit du in deinen Notebooks Funktionen direkt aus dem `src/`-Ordner importieren kannst, muss das Projekt im **Editable Mode** in der spezifischen Jupyter-Umgebung installiert werden.

#### Installation im Terminal
Führe diesen Befehl im Hauptverzeichnis des Projekts aus:

```bash
    /Users/kaywiegand/Library/jupyterlab-desktop/jlab_server/bin/python -m pip install -e .
```
---

## Project Structure

```bash
DSC_Verkehrsaufkommen-Quito/
├── pyproject.toml       # Konfiguration für die Paket-Installation
├── data/                # Datensätze (lokal, nicht in Git!)
│   ├── raw/             # Ursprüngliche, unveränderliche Daten
│   ├── interim/         # Zwischenschritte (bereinigt)
│   └── processed/       # Finale Daten für die Modellierung
├── notebooks/           # Jupyter Notebooks (nach Phasen nummeriert)
│   ├── 1.0-eda.ipynb
│   └── 2.0-feature-engineering.ipynb
├── src/                 # Der produktive Quellcode
│   ├── __init__.py      # Macht den Ordner zum Paket
│   ├── utils.py         # Allgemeine Hilfsfunktionen
│   └── wgnd/            # Projektspezifische Sub-Pakete
│       └── __init__.py
├── .gitignore           # Verhindert Upload von großen Datenmenge
└── README.md            # Diese Dokumentation
```
---

## Workflow Notebook

#### 1. Automatisches Neuladen von Skripten aktivieren
%load_ext autoreload
%autoreload 2

#### 2. Imports (Dank Setup nun global verfügbar)
import utils
from wgnd import eigene_files

---
