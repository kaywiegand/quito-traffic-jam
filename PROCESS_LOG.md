# PROCESS_LOG.md — quito-traffic-jam

Verlauf + Entscheidungen. Pointer auf Files — kein Inhalt kopieren.
Metriken, Findings, Outputs gehören in Notebooks/Code — nicht hier.

---

## 2026-07-11 — Fundament-Session

- Projekt hatte kein eigenes Git-Repo (lag ungetrackt im Workspace-Repo) — `git init` + Remote
  `git@github.com:kaywiegand/quito-traffic-jam.git` gesetzt, `.gitignore` (data/models/exports/pycache)
  angelegt.
- MD-Files nachgerüstet: `CLAUDE.md` · `ROADMAP.md` · `BACKLOG.md` · `PROCESS_LOG.md` (adaptiertes
  `/project-init` — nur fehlende Meta-Files, `data/`/`notebooks/`/`src/` unangetastet).
- Cleanup-Bedarf in `BACKLOG.md` erfasst (Root-Junk, Notebook-Duplikate, `exports/`-Dump,
  Package-Name-Typo) — noch nicht umgesetzt.
- `src/wgnd/`-Fork-Kollision bewusst nicht angefasst — gebündelt in Workspace-BACKLOG #24.
- Nächster Schritt: `/project-review` laufen lassen (Audit, read-only).

## 2026-07-11 — Audit-Session

- `/project-review` (manuell, read-only) durchgeführt. Verdict: **NEIN** für `/project-case`.
  Hauptbefund: `03_modelling.ipynb`/`04_evaluating.ipynb` waren leer, die eigentliche
  Modellierungs-/Auswertungsarbeit steckte in `Test Analyse.ipynb`.
- `docs/PROJECTS.md`-Status bewusst nicht verändert (Verdict bestätigt bestehendes
  "cleanup nötig").
- Nächster Schritt: Cleanup laut BACKLOG.md #1–4, danach Re-Review.

## 2026-07-11 — Cleanup-Session

- Root-Junk (`Untitled-1.ipynb`, `block_0.txt`–`block_3.txt`) gelöscht.
- `notebooks/outdated/` (11 Duplikate) sowie `02_processing-INT-Copy1.ipynb`,
  `02_processing-LOG-Copy1.ipynb`, `02_processing_lab.ipynb` (Scratch-Varianten, bei
  Inspektion zusätzlich entdeckt) gelöscht.
- `Test Analyse.ipynb` inhaltlich aufgeteilt und migriert: Trainingslauf-Zelle →
  `03_modelling.ipynb`, Meta-Analyse-Zellen (Top-10/Feature-Gruppen/Stabilität/Korrelation)
  → `04_evaluating.ipynb`, jeweils mit Zweck/Input/Output-Header. Danach `Test Analyse.ipynb`
  sowie `Test Run.ipynb` und `DSC_Verkehrsaufkommen-Quito.ipynb` (leeres StackFuel-Scaffold)
  gelöscht.
- `notebooks/exports/` (Zwischenstände aus 396-Läufe-Tracking, nie versioniert) komplett
  gelöscht — finales Modell lag bereits unter `models/`, Auswertungs-Outputs sind in
  `04_evaluating.ipynb` eingebacken erhalten.
- `pyproject.toml`: Package-Name-Typo (`Qito` → `Quito`) sowie ein verirrtes Sonderzeichen
  am Dateiende gefixt.
- Neuer Fund bei Inspektion: `notebooks/Initial-Models-Featrues-All.csv` liegt direkt in
  `notebooks/` statt `data/` — nicht angefasst (BACKLOG #9), nicht im Freigabe-Scope dieser
  Session.
- Nächster Schritt: Re-Review (`/project-review`), danach Entscheidung über Phase 3
  (README + Notebook-Struktur).
- Cleanup-Commit (`7d7e320`) + initialer Fundament-Commit (`3883767`) auf
  `git@github.com:kaywiegand/quito-traffic-jam.git` gepusht.

## 2026-07-11 — Re-Review + project-case check

- `/project-review` erneut (manuell, read-only) durchgeführt: Blocker aus der ersten Runde
  (leere `03_modelling`/`04_evaluating`) behoben. Verdict: **BEDINGT** — offene Punkte waren
  README-Qualität und fehlendes `00_introduction.ipynb`.
- `/project-case check` durchgeführt (read-only) — deckt einen deutlich größeren Rückstand
  auf als der manuelle Review: Portfolio-Layer (`public/`) wurde nie begonnen, README ist
  reines StackFuel-Setup-Boilerplate ohne jede Case-Standard-Section, Notebook-Header-Format
  bei keinem der 4 Notebooks eingehalten, ML-Dokumentation (Baseline/Leakage/Error
  Analysis/Limitations) fehlt vollständig. Verdict: **Bereit für Story-Phase: NEIN**.
- Neue Befunde in `BACKLOG.md` #10–13 erfasst.
- Nächster Schritt: eigene Session für Schicht-2-Aufbau (README → `00_introduction.ipynb` →
  Notebook-Header → `/project-case story` → `slides` → `report`), siehe Prompt-Vorlage
  unten für den Sessionstart.

## 2026-08-28 — Sweep-Rekonstruktion + Zahlen-Korrektur

- **Befund:** `04_evaluating.ipynb` war nicht mehr ausführbar. Es las seine Tabellen aus
  `notebooks/exports/` — ungetrackt, ausserhalb `data/`, beim Cleanup am 2026-07-11 gelöscht.
  Damit war keine der Aggregat-Auswertungen reproduzierbar (BACKLOG #13, war als Prio 3
  unterschätzt — es blockierte die gesamte Chart-Arbeit).
- **Architektur-Entscheidung (Kay):** Ein Zwischenergebnis, das der nächste Schritt als Input
  liest, ist kein "Export" und gehört nach `data/` — nicht in einen Ordner neben die Notebooks.
  Der Sweep ist deshalb als `scripts/run_sweep.py` neu aufgebaut und schreibt nach
  `data/processed/model_runs.csv`. Wiederholbar per Kommando, ~26 Min.
- **Neulauf statt Abschreiben:** Erste Schätzung "Stunden Laufzeit" war unbelegt und falsch —
  gemessen 26,3 Min für 280 Konfigurationen (28 Feature-Sets × 10 Modelle), 0 Fehlschläge.
  Der Neulauf **stützt das ursprüngliche Ergebnis** (Vergleichstabelle in `04_evaluating.ipynb`,
  Abschnitt "Hinweis zur Datenbasis").
- **Zwei Bugs beim Neuaufbau gefunden und behoben:** `direction_8` blieb als Kompass-String
  stehen (jede Konfiguration mit diesem Feature wäre gecrasht) — jetzt als Grad kodiert;
  172 NaN darin über `SimpleImputer` in der Pipeline, auf Train gefittet.
- **Zahlen-Korrekturen** in README, `00_introduction`, `03_modelling`, `04_evaluating`:
  - "396 Läufe" war ein missverstandenes `groupby`-Ergebnis (396 Konfigurationen aus 1137 Läufen).
  - Die Roh-Physik-Baseline im README verwies auf `base_physics` — ein Set mit nur *einem*
    Feature. Das beschriebene "Distanz + geschätzte Zeit" ist `baseline_pure`.
  - Der Vorsprung des ausgelieferten Modells kommt aus der Modellgrösse, nicht aus dem
    Target-Capping in `03_modelling` — `clip(upper=3000)` greift nie (max. Trainingswert 1929 s).
    Gemessen, nicht vermutet. Toter Code, Notiz für die Aufräum-Phase.
- **Neu:** `src/figures.py` — Figure-Export nach `public/img/`, portiert aus zh-tram-flow
  (`config.py::auto_export`). Fängt sowohl `plt.show()` als auch Inline-Backend-Flush ab, weil
  6 der 25 Charts in Zellen ohne `plt.show()` entstehen. 7 Testfälle grün.
- Chatbot-Prosa in `04_evaluating` (Zellen 10, 15, 20 — Emojis, Du-Ansprache, stehengebliebene
  Rückfragen) bewusst **nicht** angefasst: wird in der Aufräum-Phase komplett neu geschrieben,
  Zahlen dort zu korrigieren wäre verlorene Arbeit.
- Nächster Schritt: `/project-review` komplett, Notebooks und Struktur aufräumen — danach
  `/project-case`.
