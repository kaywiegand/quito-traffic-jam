# Portfolio Summary — Quito Traffic Jam
<!-- Interface-Datei: Wird von /project-case story befüllt.
     Einzige Zahlenquelle für /project-case report und /project-case slides.
     KEINE Inhalte aus Notebooks kopieren — nur kuratierte Kernaussagen.
-->

---

## Project

```
name:       Quito Traffic Jam
slug:       quito-traffic-jam
type:       DS
stage:      Phase 4 — Analyse abgeschlossen und reproduzierbar, Portfolio-Layer im Aufbau
target:     wait_sec — Sekunden, die ein Taxi während einer Fahrt im Stillstand steht
stack:      Python · pandas · scikit-learn · joblib · Matplotlib/Seaborn · Jupyter
period:     Juni 2016 – August 2017
rows:       15.657 Fahrten (12.525 Train / 3.132 Test)
notebooks:  5
findings:   6
dashboard:  — (für dieses Projekt nicht gebaut)
```

---

## Storyline

```
thesis:     Das Modell ist 28 % besser als der beste triviale Schätzer, aber es unterschätzt
            die Wartezeit systematisch — im Mittel um 68 s, auf dem längsten Distanz-Quartil
            um 113 s.
hook:       Die Kennzahl sagt 140 s Fehler. Die Fehleranalyse sagt: der Fehler hat eine Richtung.
proof:      280 Läufe über 28 Feature-Sets × 10 Modell-Konfigurationen → Plateau bei 140 s →
            Residuen einseitig verteilt → Bias wächst monoton mit der Fahrtdistanz.
so_what:    Die Bias-Korrektur ist billiger und wirksamer als jede weitere Modellrunde. Für eine
            Fahrgast-Anzeige ist eine verlässlich zu optimistische Schätzung schlechter als eine,
            die streut.
```

---

## Problem

```
kpi_name:   MAE der Wartezeit-Prognose
kpi_ist:    140,47 s (ausgeliefertes Modell auf dem Testsplit)
kpi_soll:   195,06 s (Median-Baseline — der zu schlagende Referenzwert)
kpi_gap:    −54,59 s bzw. −28 %
problem_statement: |
  Eine Taxi-App in Quito will Fahrgästen vorab sagen, wie lange sie auf der Fahrt im
  Stillstand stehen werden. Für das Unternehmen sind Staufahrten doppelt teuer: der Fahrpreis
  hängt an der Distanz, nicht an der Zeit, und eine unterschätzte Fahrtdauer beschädigt die
  wahrgenommene Qualität. Der beste triviale Schätzer — immer den Median vorhersagen — liegt
  195,06 s daneben. Die Frage ist, wie viel davon sich mit Feature Engineering und Modellwahl
  wirklich zurückholen lässt, und ob der verbleibende Fehler zufällig oder gerichtet ist.
```

---

## Key Findings

### F1 — Der Fehler hat eine Richtung
```
finding:   Das Modell unterschätzt die Wartezeit systematisch statt zufällig zu streuen —
           Folge der nicht korrigierten Rücktransformation des log1p-Ziels.
number:    +68,46 s mittlerer vorzeichenbehafteter Fehler
source:    04_evaluating.ipynb — Error Analysis
```

### F2 — Der Bias wächst mit der Distanz
```
finding:   Über die Distanz-Quartile steigen Fehler und Verzerrung monoton. Gerade bei den
           langen Fahrten, bei denen eine Prognose am meisten wert wäre, ist sie am
           unzuverlässigsten und am zu optimistischsten.
number:    Q1 90,06 s MAE / +51,13 s Bias → Q4 216,55 s MAE / +112,83 s Bias
source:    04_evaluating.ipynb — Error Analysis
```

### F3 — Plateau bei rund 140 Sekunden
```
finding:   Völlig verschiedene Algorithmen landen auf demselben Boden. Die Streuung zwischen
           SVR, Gradient Boosting und Random Forest ist kleiner als der Abstand zum
           nächstbesten Feature-Set.
number:    6 von 280 Läufen unter 145 s
source:    04_evaluating.ipynb — Model Stability
```

### F4 — Die Ziel-Transformation ist der grösste einzelne Hebel
```
finding:   Das log1p-transformierte Ziel entscheidet mehr als die Modellwahl — allerdings nicht
           pauschal: den linearen Modellen schadet es.
number:    bestes Ergebnis ohne Log-Target 147,49 s, mit 140,75 s; Linear/Ridge +4,2 s
source:    04_evaluating.ipynb — Top 10 Runs
```

### F5 — Vierzehn konstruierte Features reichen aus
```
finding:   Das kompakte Champion-Set erreicht dasselbe wie der volle Satz. Die sieben
           zusätzlichen Spalten bringen nichts Messbares.
number:    141_Champion_Full (14 Features) 140,80 s vs. all (21 Features) 140,75 s
source:    04_evaluating.ipynb — Feature Group Impact
```

### F6 — Mehr Spalten können schaden
```
finding:   Bei gleichem Spalten-Budget verdrängen One-Hot-Vendor-IDs und Cluster-Kennungen
           Features, die tatsächlich tragen. Reine Zeit-Features erklären für sich genommen
           praktisch nichts.
number:    champion_all_in 151,54 s bei 21 Spalten; temporal-only-Sets R² ≈ 0,01
source:    04_evaluating.ipynb — Feature Group Impact
```

---

## Model Results

```
algorithm:      Random Forest (500 Bäume, max_depth=25) in TransformedTargetRegressor (log1p/expm1)
target:         wait_sec
metric:         MAE (Mean Absolute Error)
split_strategy: zufälliger 80/20-Split (random_state=42) — kein temporaler Split, siehe Limitations
train_rows:     12.525
test_rows:      3.132
```

### Baseline Benchmark

| Modell | Logik | MAE |
|---|---|---|
| Mittelwert | immer 304 s vorhersagen | 205,45 s |
| **Median** | **immer 222 s vorhersagen** | **195,06 s ← Referenz** |

### Model Progression

| Modell | Features | Test-MAE | vs. Baseline | Datenbedarf |
|---|---|---|---|---|
| Median-Baseline | — | 195,06 s | — | keiner |
| Roh-Physik (`baseline_pure`) | 2 | 160,74 s | −34,32 s | Distanz + geschätzte Fahrzeit |
| bester Sweep-Lauf (`GBM_Standard_Log` auf `all`) | 21 | 140,75 s | −54,31 s | + Geo, Zeit, Saison, abgeleitete Physik |
| **ausgeliefert (RF 500, `max_depth=25`, Log-Ziel)** | **14** | **140,47 s** | **−54,59 s** | dieselben Signale, kompakter |

```
best_model:     Random Forest 500 Bäume, max_depth=25, log1p-Ziel, champion_14-Features
best_metric:    140,47 s MAE — entspricht 62 % der Median-Wartezeit von 225 s
key_insight:    trip_estimated trägt 22,5 % der Feature Importance, distance_m 15,1 %,
                haversine_dist_km 14,7 % — zusammen mehr als die Hälfte. is_airport_trip
                trägt praktisch nichts (nur 1 von 3.132 Testfahrten).
mbe:            +68,46 s — das Modell sagt durchgängig zu niedrige Werte voraus
```

---

## Figures

```yaml
exploration:
  - ../img/target-distribution.png      # Rechtsschiefe des Ziels, roh und nach log1p
  - ../img/wait-vs-distance.png         # Grundbeziehung Distanz zu Wartezeit, r = 0,42

model:
  - ../img/champion-feature-importance.png  # Feature Importance des ausgelieferten Modells
  - ../img/log-target-effect.png            # Wirkung der Ziel-Transformation je Algorithmus
  - ../img/feature-set-progression.png      # Bestes MAE je Feature-Set
  - ../img/model-feature-matrix.png         # Modelle × Feature-Sets, Konvergenz
  - ../img/convergence-plateau.png          # alle 280 Läufe sortiert, Boden bei 140 s

error:
  - ../img/error-by-distance.png        # MAE und Bias je Distanz-Quartil
  - ../img/error-by-segment.png         # MAE je Binär-Flag des Modells
  - ../img/residual-distribution.png    # Residuen-Verteilung, einseitig
```

---

## Recommendations

```
r1:
  title:  Rücktransformations-Bias korrigieren
  detail: Der Mittelwert der Residuen liegt bei +68,46 s, weil expm1 den Erwartungswert der
          Rücktransformation verzerrt. Eine Smearing-Korrektur nach Duan ist ein
          Nachverarbeitungsschritt ohne Neutraining und adressiert genau den Fehler, der
          Fahrgästen auffällt.

r2:
  title:  Als Spanne anzeigen, nicht als Punktwert
  detail: Bei 140 s mittlerem Fehler auf 225 s Median-Wartezeit trägt eine Sekundenangabe eine
          Genauigkeit vor, die sie nicht hat. Ein Intervall, das mit der Fahrtdistanz breiter
          wird, bildet die tatsächliche Unsicherheit ab — der Fehler auf dem längsten Quartil
          ist mehr als doppelt so gross wie auf dem kürzesten.

r3:
  title:  Feature-Katalog entschlacken
  detail: Vendor-One-Hots und reine Zeit-Sets kosten Leistung statt sie zu bringen. Der
          14-Spalten-Satz erreicht dasselbe wie 21 Spalten und ist billiger zu pflegen und
          zu erklären.

r4:
  title:  Nicht weiter tunen, sondern Datenlage verbessern
  detail: 280 Läufe über zehn Modell-Konfigurationen landen in einem Band von unter 4 s. Der
          nächste sinnvolle Schritt sind zusätzliche Signale — Live-Verkehrslage,
          Ereigniskalender, Strassenkategorie — nicht mehr Modellkomplexität.
```

---

## Research Opportunities
<!-- VIEWS: storyview, techview -->

- **Temporaler Split statt zufälligem.** Die Daten decken 14 Monate ab, aufgeteilt wurde mit
  `train_test_split(random_state=42)`. Damit sieht das Modell dieselben Monate in Training und
  Test, und die Saison-Features lassen sich nicht auf Übertragbarkeit in eine spätere Periode
  prüfen.
- **Getrennter Validierungssplit.** Alle 280 Läufe wurden gegen dasselbe Testset bewertet und
  der Champion danach ausgewählt. Der berichtete Wert ist dadurch optimistisch.
- **Flughafenfahrten.** `is_airport_trip` ist mit einer einzigen Fahrt im Testset nicht
  bewertbar. Entweder die Schwelle weiten oder das Feature streichen.
- **Modell-Katalog schliessen.** Die ausgelieferte Konfiguration steht in keinem Katalog —
  Sweep-Leaderboard und ausgeliefertes Modell sind dadurch nicht direkt vergleichbar.

---

## Status

```
generated_by:    /project-case story
generated_at:    2026-08-28
summary_version: 1
portfolio_check: ✅ passed
report_html:     ❌ pending
slides_html:     ❌ pending
dashboard:       ❌ not deployed
```
