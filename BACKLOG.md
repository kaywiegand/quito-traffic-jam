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
| 6 | Notebook-Nummerierung auf Workspace-Standard bringen (`00_introduction` als externer Einstieg fehlt) | 2 | Fundament-Session 2026-07-11 |
| 7 | `src/wgnd/`-Fork-Kollision mit `wgnd-toolkit` — **nicht hier lösen**, gebündelt in Workspace-BACKLOG #24 | 3 | Fundament-Session 2026-07-11 |
| 8 | README.md ist generisch (StackFuel-Setup-Text, keine Findings/Pitch) — nach Cleanup auf Portfolio-Standard (`portfolio-readme-template.md`) heben | 2 | Fundament-Session 2026-07-11 |
| 9 | `notebooks/Initial-Models-Featrues-All.csv` (52 KB) liegt direkt in `notebooks/` statt in `data/` — bei Cleanup-Session 2026-07-11 entdeckt, nicht angefasst (nicht im Freigabe-Scope) | 3 | Cleanup-Session 2026-07-11 |
| 10 | `public/`-Portfolio-Layer (Schicht 2) fehlt komplett — kein Hub, keine Views, kein `public/md/portfolio.md` | 1 | project-case check 2026-07-11 |
| 11 | Notebook-Header-Format (Case-Standard: `# Title` Englisch + `**SUBTITLE**` + `---`) bei keinem der 4 Notebooks eingehalten — betrifft auch die migrierten `03_modelling`/`04_evaluating` | 2 | project-case check 2026-07-11 |
| 12 | ML-Dokumentation fehlt: kein Baseline-Vergleich, kein Leakage-Check, keine Error Analysis, keine Limitations trotz vorhandener MAE-Werte | 2 | project-case check 2026-07-11 |
| ~~13~~ | ~~`04_evaluating.ipynb` nicht mehr end-to-end re-runbar (`exports/`-Glob)~~ — Sweep als `scripts/run_sweep.py` neu aufgebaut, schreibt nach `data/processed/model_runs.csv`; erledigt Sweep-Session 2026-08-28 | — | project-case check 2026-07-11 |
| 14 | `src/features.py` und `src/features_1.py` sind zwei Varianten desselben Feature-Moduls mit abweichenden Spaltennamen (`est_speed_kmh` vs. `estimated_speed_kmh`, `distance_km` vs. `distance_m`) — auf ein kanonisches Modul konsolidieren | 1 | Sweep-Session 2026-08-28 |
| 15 | `04_evaluating.ipynb` Zellen 10, 15, 20: unredigierte Chatbot-Ausgabe (Emojis, Du-Ansprache, stehengebliebene Rückfragen wie "Soll ich dir zeigen…") — härtester Portfolio-Blocker, muss vollständig neu geschrieben werden | 1 | project-case check 2026-08-28 |
| 16 | `02_processing.ipynb`: Zellen 18–63 sind Modelling-Loops und Vendor-Experimente in einem Notebook mit Untertitel "Cleaning & Feature Engineering"; 24 komplett leere Zellen, 50 von 57 Code-Zellen ohne Output | 1 | project-case check 2026-08-28 |
| 17 | `pyproject.toml`: `dependencies = []` ist leer — das README verspricht `pip install -e .`, installiert aber nichts. Projektname `Verkehrsaufkommen-Quito` deutsch, Description ist Scaffold-Text | 2 | project-case check 2026-08-28 |
| 18 | `tests/` fehlt komplett — Case-Standard verlangt den Ordner | 3 | project-case check 2026-08-28 |
| 19 | `03_modelling.ipynb`: `y_train.clip(upper=3000)` ist toter Code — max. Trainingswert ist 1929 s, das Capping greift nie. Entfernen oder begründen | 3 | Sweep-Session 2026-08-28 |
| 20 | `config_models_catalog.py` enthält die tatsächlich ausgelieferte Modellkonfiguration nicht (RF 500/`max_depth=25`) — Sweep-Leaderboard und Champion sind dadurch nicht direkt vergleichbar | 2 | Sweep-Session 2026-08-28 |
| 21 | `notebooks/Initial-Models-Featrues-All.csv` — durch `data/processed/model_runs.csv` inhaltlich abgelöst (Vor-Log-Target-Snapshot, bestes MAE 145,26). Löschen oder nach `data/` archivieren; ersetzt #9 | 3 | Sweep-Session 2026-08-28 |
