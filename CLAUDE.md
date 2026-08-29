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
| Status | Phase 5 — Analyse und Pipeline fertig, Abgabe erzeugt; offen sind die Präsentations-Views (`slides` → `report` → Pages) |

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
Aufgabenstellung im Detail: `docs/info.md` und `docs/help.md` (StackFuel-Original, nicht verändern).

---

## Bekannte Baustellen (Details → BACKLOG.md)

- `src/wgnd/` ist ein lokaler Fork des `wgnd-toolkit` — kollidiert mit dem externen Package.
  Konsolidierung ist als **Workspace-BACKLOG #24** gebündelt über mehrere Projekte erfasst,
  hier **nicht** einzeln anfassen.
- Sonst nichts Offenes von Gewicht: `src/` ist auf sechs Module konsolidiert, alle Notebooks
  laufen gegen dieselbe Pipeline (`src/pipeline.py`), jeder Chart in `public/img/` wird von
  einer Notebook-Zelle erzeugt.
