# CLAUDE.md — quito-traffic-jam

> Projektspezifische Anweisungen für Claude Code.
> Ergänzt die globale CLAUDE.md aus dem Workspace-Root.

---

## Projekt

| Feld | Inhalt |
| :--- | :--- |
| Slug | `quito-traffic-jam` |
| Typ | DS — Data Science (Regression) |
| Herkunft | StackFuel-Übungsaufgabe (Modul 3, Kapitel 3) — Datenbasis und Aufgabenstellung fremd vorgegeben, Umsetzung eigenständig |
| Stack | pandas · numpy · scikit-learn (Linear/Lasso/Ridge, RandomForest, GradientBoosting, SVR, KMeans) · joblib |
| Status | Phase 4 — Portfolio-Case in Arbeit (Fundament und Analyse stehen, `public/` fehlt noch) |

---

## Session-Einstieg

**Pflicht-Lesen, kein Skip — auch wenn die Session direkt in diesem Ordner startet:**

```
1. /Users/kaywiegand/Workspace/CLAUDE.md                    globale Arbeitsanweisungen
2. /Users/kaywiegand/Workspace/docs/personal/STYLE.md       Kommunikationsregeln (u. a. keine Emojis)
3. /Users/kaywiegand/Workspace/docs/CONVENTIONS.md          Notebook-Konventionen, Zahlenformat nach Sprache
4. PROCESS_LOG.md                                           aktueller Stand und letzte Session
5. ROADMAP.md                                               offene Phasen
6. BACKLOG.md                                               offene Cleanup-Punkte
```

**Zusätzlich vor Portfolio-Arbeit** (`/project-case story`, `slides` oder `report`):

```
7. /Users/kaywiegand/Workspace/wgnd-skills/project-case/build-pipeline.md
   Abschnitte 1c (Content-Item-Schema) und 1d (Title- und Closing-Slides)
```

Grund für die explizite Auflistung (2026-08-28): Die Pflicht-Lesen-Liste in der globalen
`CLAUDE.md` greift nur, wenn die Session im Workspace-Root startet. Startet sie im Projekt,
wird sie übersprungen — genau so entstand die Schema-Drift im Telefonica-Case.

---

## Zielvariable

`wait_sec` — Dauer, die ein Taxi in Quito im Stillstand im Verkehr verbringt (Sekunden).
Aufgabenstellung im Detail: `info.md` (StackFuel-Original, nicht verändern).

---

## Bekannte Baustellen (Details → BACKLOG.md)

- `src/wgnd/` ist ein lokaler Fork des `wgnd-toolkit` — kollidiert mit dem externen Package.
  Konsolidierung ist als **Workspace-BACKLOG #24** gebündelt über mehrere Projekte erfasst,
  hier **nicht** einzeln anfassen.
- `notebooks/` ist aufgeräumt (Cleanup-Session 2026-07-11): `outdated/`, Scratch-Kopien und
  `Test Analyse.ipynb` sind weg, Referenzversion je Analyseschritt ist `00`–`04`.
  Offen ist die Struktur *innerhalb* von `02_processing.ipynb` — dort liegen Modelling-Zellen
  und rund zwei Dutzend leere Zellen in einem Notebook, das laut Untertitel Cleaning und
  Feature Engineering macht (BACKLOG #16).
- Zwei Feature-Module nebeneinander: `src/features.py` (passt zu `config_features_catalog.py`,
  liefert `est_speed_kmh`) und `src/features_1.py` (liefert `estimated_speed_kmh`, erzeugt die
  Champion-Spalten). Nicht raten welches — `04_evaluating` und der Champion nutzen `features_1`,
  der Sweep nutzt `features`. Konsolidierung ist BACKLOG #14.
