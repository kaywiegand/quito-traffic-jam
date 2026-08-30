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
    Target-Capping in `03_modelling` — das Capping greift auf diesen Daten nie (Beleg im
    Notebook). Gemessen, nicht vermutet. Toter Code, als BACKLOG #19 erfasst.
- **Neu:** `src/figures.py` — Figure-Export nach `public/img/`, portiert aus zh-tram-flow
  (`config.py::auto_export`). Fängt sowohl `plt.show()` als auch Inline-Backend-Flush ab, weil
  6 der 25 Charts in Zellen ohne `plt.show()` entstehen. 7 Testfälle grün.
- Chatbot-Prosa in `04_evaluating` (Zellen 10, 15, 20 — Emojis, Du-Ansprache, stehengebliebene
  Rückfragen) bewusst **nicht** angefasst: wird in der Aufräum-Phase komplett neu geschrieben,
  Zahlen dort zu korrigieren wäre verlorene Arbeit.
- Nächster Schritt: `/project-review` komplett, Notebooks und Struktur aufräumen — danach
  `/project-case`.

## 2026-08-29 — Methodik-Überarbeitung + finale Pipeline

- **Auslöser:** Beim Schreiben der Story fiel auf, dass der abgenommene Kernbefund
  ("systematische Unterschätzung um 68 s") ein Artefakt sein könnte. Nachgerechnet: MAE wird
  vom bedingten Median minimiert, `log1p`/`expm1` liefert näherungsweise den Median, und bei
  rechtsschiefem Ziel ist ein positiver mittlerer Residuenwert damit zwangsläufig. Die
  tatsächliche Modell-Drift liegt bei rund 9 s statt 68 s.
- **Sieben methodische Punkte eingearbeitet** (Details und Zahlen in den Notebooks):
  kanonisches Feature-Modul mit fit/transform statt Leakage pro Aufruf · temporaler Split
  zusätzlich zum zufälligen · Drei-Wege-Protokoll mit Auswahl auf Validierung · wiederholte
  CV für Streuungsmasse · korrigierte Fehler-Diagnostik · Ablation zur Datendecke ·
  Quantil-Modell als nutzungsgerechte Metrik.
- **Zwei Vorhersagen von mir waren falsch und wurden durch Messung korrigiert:** Der
  temporale Split liefert nicht die schlechtere, sondern die bessere Zahl (sein Testfenster
  ist reine Trockenzeit). Und die Auswahl auf dem Testset kostete nicht mehrere Sekunden,
  sondern 0,62 s beim zufälligen und 0,00 s beim temporalen Split.
- **Kay-Einwand, der den Case gerettet hat:** "Schau doch mal in die initiale
  Aufgabenstellung." Die ergänzten `docs/info.md` und `docs/help.md` zeigen, dass die
  Aufgabe nie nach Erkenntnissen über Quitos Verkehr fragte, sondern nach einer
  wiederholbaren Pipeline mit einer konkreten Zielmarke.
- **Drei Lücken gegenüber der Aufgabenstellung geschlossen:** Split war mit `test_size=0.2`
  statt der vorgeschriebenen `0.1` gefahren · die geforderte Orchestrierungsfunktion fehlte
  vollständig · die Abgabe-Vorhersage wurde nie erzeugt. Alle drei erledigt, siehe
  `notebooks/05_pipeline.ipynb`.
- **Ergebnis gegen die Zielmarke der Aufgabe** (Zahlen im Notebook): Referenz unterboten,
  ebenso der eigene erste Anlauf vom März. Bewertet gegen echte Werte, die während der
  Modellierung nicht vorlagen.
- **Weitere Funde aus dem Aufgaben-Audit:** Tempolimit-Angaben der Aufgabe (50/70 km/h) im
  Cleaning nicht abgebildet (BACKLOG #26) · `apply_sampling` nirgends verwendet (#27) ·
  Lizenzangabe im README war falsch, Daten stehen unter CC BY-SA 4.0 mit Namensnennung.
- Nächster Schritt: `/project-case slides` (Tabelle zur Abnahme), dann `report`, dann Pages.

## 2026-08-29 — Aufräumen vor dem Review

- **`src/` von 11 auf 6 Module.** Gelöscht: `sampling.py`, `utils_tracker.py`,
  `utils_export.py` (nirgends importiert), `features_1.py` (nach Migration der Notebooks),
  `__init__.py` (leer, liess `src` fälschlich wie ein Paket aussehen). `utils.py` enthielt nur
  die Quito-Grenzen und eine ungenutzte Funktion — Grenzen sind jetzt in `cleaning.py`.
- **`03_modelling` und `04_evaluating` auf die ausgelieferte Pipeline migriert.** Beide
  beschrieben noch den alten Random-Forest-Champion, während `05_pipeline` das
  Gradient-Boosting-Modell ausliefert. Jetzt erzählen alle sechs Notebooks dasselbe Modell
  auf demselben vorgeschriebenen Split.
- **`04_evaluating` komplett neu gebaut statt geflickt.** Die Analyse-Zellen lasen noch das
  alte Schema (`MAE` statt `val_MAE`), zwei Zellen erzeugten Charts, die es nicht mehr gibt,
  und — der eigentliche Fehler — **fünf neue Charts lagen in `public/img/`, ohne dass eine
  Zelle sie erzeugte**. Jetzt gilt: jeder Chart im Portfolio-Layer hat eine erzeugende
  Notebook-Zelle, maschinell geprüft.
- **Artefakte entfernt:** `taxi_champion_141.pkl` (230 MB, abgelöst durch 2,25 MB),
  `champion_features.pkl`, `data/processed/model_runs.csv` (alter Sweep),
  `notebooks/Initial-Models-Featrues-All.csv` (Vor-Log-Target-Snapshot, nicht
  reproduzierbar), `src/Verkehrsaufkommen_Quito.egg-info` (alter Paketname).
- **Meta-Files:** `pyproject.toml` `py-modules` auf die sechs verbliebenen Module,
  `CLAUDE.md` Pfad zu `docs/info.md` korrigiert und Baustellen-Abschnitt auf den realen
  Stand, README-Verweis auf die neuen Sweep-Dateien.
- **Verifiziert:** alle sechs Module importieren, alle vier Skripte parsen, Pipeline liefert
  end-to-end 1.635 Vorhersagen, kein Notebook verweist auf Gelöschtes, keine leere Code-Zelle.
- Offen bleibt die Repo-Grösse: `01_exploring.ipynb` ist mit 10,7 MB der einzige schwere
  Brocken (26 eingebettete EDA-Charts), siehe BACKLOG #24.
- Nächster Schritt: `/project-review` auf dem aufgeräumten Stand, danach `/project-case slides`.

## 2026-08-29 — Tests + Subline-Korrektur

- **Subline-Muster korrigiert (Kay-Einwand).** Ich hatte als Tagline eine Frage gesetzt
  („Wie lange steht ein Taxi in Quito im Stau?"). Alle anderen Portfolio-Projekte nutzen eine
  beschreibende Substantivphrase, und `period` ist bei den StackFuel-Projekten der Kurskontext,
  nicht der Datenzeitraum. Jetzt: „Stillstandsprognose für Taxifahrten in Quito" /
  „Data-Science-Projekt mit 280-Konfigurationen-Sweep | StackFuel Testprojekt", identisch in
  Hub, drei Title-Slides und Closing.
- **`tests/` angelegt — 29 Tests in vier Dateien.** Nicht als Pflichtübung, sondern gegen die
  Fehlerklassen, die in diesem Projekt tatsächlich aufgetreten sind: Spaltennamen-Drift
  zwischen zwei Feature-Modulen, pro Aufruf neu gefittetes KMeans, ein Kompass-String als
  Feature, verwaiste Charts ohne erzeugende Zelle, abweichende Sublines zwischen den Views.
- **Testqualität selbst geprüft.** Drei Mutationen in den Code eingebaut (Kompass-String
  zurück, KMeans wieder pro Transform, verwaister Chart) — jede wird von genau dem Test
  gefangen, der sie fangen soll. Ein Test, der auf kaputtem Code grün bleibt, wäre wertlos.
- **Ein Test hat einen Fehler von mir gefangen:** Meine Annahme „Plaza Grande zum Flughafen
  sind rund 18 km" war falsch, es sind 20,1 km Luftlinie. Von Hand nachgerechnet, die
  Funktion war korrekt, die Testgrenze nicht.
- `pyproject.toml` um das `test`-Extra ergänzt, README um den Testhinweis.
- Nächster Schritt: `pages.yml`, Push, Pages-URL prüfen.
