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
| Status | 🔴 cleanup nötig |

---

## Session-Einstieg

```
1. PROCESS_LOG.md lesen — aktueller Stand und letzte Session
2. ROADMAP.md lesen — offene Phasen
3. BACKLOG.md lesen — offene Cleanup-Punkte
4. Globale CLAUDE.md aus /Users/kaywiegand/Workspace/ gilt weiterhin
```

---

## Zielvariable

`wait_sec` — Dauer, die ein Taxi in Quito im Stillstand im Verkehr verbringt (Sekunden).
Aufgabenstellung im Detail: `info.md` (StackFuel-Original, nicht verändern).

---

## Bekannte Baustellen (Details → BACKLOG.md)

- `src/wgnd/` ist ein lokaler Fork des `wgnd-toolkit` — kollidiert mit dem externen Package.
  Konsolidierung ist als **Workspace-BACKLOG #24** gebündelt über mehrere Projekte erfasst,
  hier **nicht** einzeln anfassen.
- `notebooks/` enthält Duplikate und Sackgassen (u.a. `notebooks/outdated/`) — Referenzversion
  je Analyseschritt noch nicht geklärt.
