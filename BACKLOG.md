# BACKLOG.md — quito-traffic-jam

Projektspezifische offene Tasks und Todos.
Nie mitten in einer Session den Kontext wechseln — hier notieren, gesammelt abarbeiten.

Prio: `1` = hoch · `2` = mittel · `3` = niedrig

---

| # | Beschreibung | Prio | Entdeckt in |
| :--- | :--- | :--- | :--- |
| ~~1~~ | ~~Root-Level-Junk entfernen: `Untitled-1.ipynb`, `block_0.txt`–`block_3.txt`~~ — erledigt Cleanup-Session 2026-07-11 | — | Fundament-Session 2026-07-11 |
| ~~2~~ | ~~`notebooks/outdated/` konsolidieren~~ — Ordner komplett gelöscht (Referenz war eindeutig `01_exploring.ipynb`/`02_processing.ipynb` in `notebooks/`), erledigt Cleanup-Session 2026-07-11 | — | Fundament-Session 2026-07-11 |
| ~~3~~ | ~~`notebooks/`-Wurzel aufräumen~~ — `Test Analyse.ipynb` in `03_modelling.ipynb`/`04_evaluating.ipynb` migriert, `Test Run.ipynb`/`DSC_Verkehrsaufkommen-Quito.ipynb` gelöscht, erledigt Cleanup-Session 2026-07-11 | — | Fundament-Session 2026-07-11 |
| ~~4~~ | ~~`notebooks/exports/` aufräumen~~ — Ordner komplett gelöscht (finale Artefakte lagen bereits in `models/`, Auswertungs-Outputs in `04_evaluating.ipynb` eingebacken), erledigt Cleanup-Session 2026-07-11 | — | Fundament-Session 2026-07-11 |
| ~~5~~ | ~~`pyproject.toml`: Package-Name-Typo~~ — erledigt Cleanup-Session 2026-07-11 (zusätzlich verirrtes Sonderzeichen am Dateiende entfernt) | — | Fundament-Session 2026-07-11 |
| ~~6~~ | ~~Notebook-Nummerierung auf Workspace-Standard~~ — `00_introduction.ipynb` angelegt, erledigt 2026-08-28 (`3b7f9ed`) | — | Fundament-Session 2026-07-11 |
| 7 | `src/wgnd/`-Fork-Kollision mit `wgnd-toolkit` — **nicht hier lösen**, gebündelt in Workspace-BACKLOG #24 | 3 | Fundament-Session 2026-07-11 |
| ~~8~~ | ~~README.md generisch~~ — auf Portfolio-Standard gehoben (TL;DR, Where to start, Problem Statement, Dataset, Approach, Results, Setup), erledigt 2026-08-28 | — | Fundament-Session 2026-07-11 |
| ~~9~~ | ~~`Initial-Models-Featrues-All.csv` liegt in `notebooks/` statt `data/`~~ — gelöscht 2026-08-29, abgelöst durch `data/processed/model_runs_*.csv` | — | Cleanup-Session 2026-07-11 |
| ~~10~~ | ~~`public/`-Portfolio-Layer fehlt komplett~~ — Hub, drei Views, 14 Charts, `portfolio.md` und `slides.yaml` stehen; erledigt 2026-08-29 | — | project-case check 2026-07-11 |
| ~~11~~ | ~~Notebook-Header-Format nicht eingehalten~~ — alle 5 Notebooks auf `# Title` + `**SUBTITLE**` + `---` + `## Content`, erledigt 2026-08-28 (`3b7f9ed`) | — | project-case check 2026-07-11 |
| ~~12~~ | ~~ML-Dokumentation fehlt~~ — Baseline + Leakage Check in `03_modelling`, Error Analysis + Limitations in `04_evaluating`, erledigt 2026-08-28 | — | project-case check 2026-07-11 |
| ~~13~~ | ~~`04_evaluating.ipynb` nicht mehr end-to-end re-runbar (`exports/`-Glob)~~ — Sweep als `scripts/run_sweep.py` neu aufgebaut, schreibt nach `data/processed/model_runs.csv`; erledigt Sweep-Session 2026-08-28 | — | project-case check 2026-07-11 |
| ~~14~~ | ~~Zwei Feature-Module~~ — `TripFeatures` in `src/features.py` ist kanonisch, mit fit/transform statt Leakage pro Aufruf; erledigt 2026-08-29 | — | Sweep-Session 2026-08-28 |
| ~~15~~ | ~~Chatbot-Prosa in `04_evaluating`~~ — vier Prosa-Zellen neu geschrieben auf Basis der Sweep-Zahlen, Analyse-Zellen auf `data/processed/model_runs.csv` umgestellt, Header vereinheitlicht; erledigt 2026-08-28 | — | project-case check 2026-08-28 |
| ~~16~~ | ~~`02_processing.ipynb` enthielt toten Modelling-Code~~ — von 64 auf 19 Zellen reduziert, Struktur Setup/Loading/Cleaning/Feature Engineering/Test Split; erledigt 2026-08-28 | — | project-case check 2026-08-28 |
| ~~17~~ | ~~`pyproject.toml` unbrauchbar~~ — 9 Dependencies deklariert, Extras `notebooks`/`boost`, Name auf `quito-traffic-jam`, `py-modules` explizit; erledigt 2026-08-28 | — | project-case check 2026-08-28 |
| ~~18~~ | ~~`tests/` fehlt~~ — 29 Tests in vier Dateien, gegen Mutationen geprüft; erledigt 2026-08-29 | — | project-case check 2026-08-28 |
| 19 | `03_modelling.ipynb`: `y_train.clip(upper=3000)` ist toter Code — das Capping greift auf diesen Daten nie. Entfernen oder begründen | 3 | Sweep-Session 2026-08-28 |
| 20 | `config_models_catalog.py` enthält die tatsächlich ausgelieferte Modellkonfiguration nicht (RF 500/`max_depth=25`) — Sweep-Leaderboard und Champion sind dadurch nicht direkt vergleichbar | 2 | Sweep-Session 2026-08-28 |
| ~~21~~ | ~~`Initial-Models-Featrues-All.csv` in `notebooks/`~~ — Vor-Log-Target-Snapshot, vollständig abgelöst; gelöscht 2026-08-29 | — | Sweep-Session 2026-08-28 |
| 22 | `config_features_catalog.py`: `145_Stable_Hybrid` und `hybrid_smart` sind identische Spaltenlisten unter zwei Namen. Zusammenlegen | 3 | 04_evaluating-Neuaufbau 2026-08-28 |
| 23 | Projekt ist dreifach editable installiert (`Verkehrsaufkommen-Quito`, `Verkehrsaufkommen-Qito` mit altem Typo, nochmal `Verkehrsaufkommen-Quito`). Nach der Umbenennung auf `quito-traffic-jam` alle drei deinstallieren und einmal sauber neu installieren — greift in Kays Umgebung ein, deshalb manuell | 2 | Cleanup-Session 2026-08-28 |
| ~~24~~ | ~~`01_exploring.ipynb` 10,7 MB durch eingebettete PNGs~~ — alle Charts erhalten, auf max. 1400 px und 256-Farb-Palette gebracht: Notebooks gesamt 12,7 → 4,4 MB (−65 %); erledigt 2026-08-29 | — | project-review 2026-08-28 |
| ~~25~~ | ~~`src/features_1.py`~~ — `03_modelling` und `04_evaluating` auf `TripFeatures` + `wait_sec_pipeline.pkl` migriert, Modul gelöscht 2026-08-29 | — | Pipeline-Session 2026-08-29 |
| 26 | Tempolimit aus der Aufgabenstellung (50 km/h Stadt, 70 km/h Flughafen) ist im Cleaning nicht abgebildet — gefiltert wird bei 120 km/h, was 2 von 15.657 Zeilen trifft. Schwelle begründen oder anpassen | 2 | Aufgaben-Audit 2026-08-29 |
| ~~27~~ | ~~`src/sampling.py` ungenutzt~~ — gelöscht 2026-08-29. Der in der Aufgabe erwähnte Sampling-Schritt bleibt bewusst weg: MAD-Filterung auf dem Ziel entfernt reale Extremfälle, die das Produkt gerade vorhersagen soll | — | Aufgaben-Audit 2026-08-29 |
| ~~28~~ | ~~`taxi_champion_141.pkl` 230 MB~~ — abgelöst durch `wait_sec_pipeline.pkl` (2,25 MB), gelöscht 2026-08-29 | — | Pipeline-Session 2026-08-29 |
| 29 | `src/utils_export.py` und `src/utils_tracker.py` gelöscht (2026-08-29, nirgends importiert) — falls der Tracker für spätere Sweeps wieder gebraucht wird, steht er in der Git-Historie | 3 | Cleanup-Session 2026-08-29 |
| 30 | `.git` ist 38 MB, weil die alten grossen Blobs in der Historie bleiben. Nur durch History-Rewrite zu beheben — bewusst nicht gemacht, da das alle bisherigen Commit-IDs ändert | 3 | Cleanup-Session 2026-08-29 |
| 31 | Pages liefert 404. `.github/workflows/pages.yml` liegt im Repo und ist gepusht — offen ist, ob der Workflow fehlgeschlagen ist oder unter Settings → Pages die Source noch auf „Deploy from a branch" statt „GitHub Actions" steht. **Einziger verbleibender Blocker für den Portfolio-Status.** | 1 | Deploy-Versuch 2026-08-29 |
