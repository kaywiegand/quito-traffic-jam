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
| 13 | `04_evaluating.ipynb` nicht mehr end-to-end re-runbar — referenziert `exports/`-Ordner (Glob-Pfad), der beim Cleanup gelöscht wurde; Outputs sind eingebacken, Zellen aber nicht neu ausführbar | 3 | project-case check 2026-07-11 |
