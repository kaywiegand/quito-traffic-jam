# BACKLOG.md — quito-traffic-jam

Projektspezifische offene Tasks und Todos.
Nie mitten in einer Session den Kontext wechseln — hier notieren, gesammelt abarbeiten.

Prio: `1` = hoch · `2` = mittel · `3` = niedrig

---

| # | Beschreibung | Prio | Entdeckt in |
| :--- | :--- | :--- | :--- |
| 1 | Root-Level-Junk entfernen: `Untitled-1.ipynb` (leer), `block_0.txt`–`block_3.txt` (Inhalt je nur "Hallo") — erst nach expliziter Freigabe löschen | 1 | Fundament-Session 2026-07-11 |
| 2 | `notebooks/outdated/` konsolidieren: 8+ Duplikate von `01_exploring` (`-Copy1`…`-Copy7`, `---`) sowie `02_claude.ipynb`, `02_gemini.ipynb`, `02_processing-Copy1.ipynb` — Referenzversion festlegen, Rest löschen/archivieren | 1 | Fundament-Session 2026-07-11 |
| 3 | `notebooks/`-Wurzel aufräumen: `Test Analyse.ipynb`, `Test Run.ipynb`, `DSC_Verkehrsaufkommen-Quito.ipynb` sind Duplikate/Sackgassen zu den nummerierten Notebooks (`01_exploring` … `04_evaluating`) | 1 | Fundament-Session 2026-07-11 |
| 4 | `notebooks/exports/` (~25 Dateien: zeitgestempelte CSV-Dumps + `.pkl`-Modelle) gehört nicht in `notebooks/` — finale Artefakte nach `data/processed/` bzw. `models/` verschieben, Rest löschen | 2 | Fundament-Session 2026-07-11 |
| 5 | `pyproject.toml`: Package-Name-Typo `"Verkehrsaufkommen-Qito"` → `"Verkehrsaufkommen-Quito"` | 3 | Fundament-Session 2026-07-11 |
| 6 | Notebook-Nummerierung auf Workspace-Standard bringen (`00_introduction` als externer Einstieg fehlt) | 2 | Fundament-Session 2026-07-11 |
| 7 | `src/wgnd/`-Fork-Kollision mit `wgnd-toolkit` — **nicht hier lösen**, gebündelt in Workspace-BACKLOG #24 | 3 | Fundament-Session 2026-07-11 |
| 8 | README.md ist generisch (StackFuel-Setup-Text, keine Findings/Pitch) — nach Cleanup auf Portfolio-Standard (`portfolio-readme-template.md`) heben | 2 | Fundament-Session 2026-07-11 |
