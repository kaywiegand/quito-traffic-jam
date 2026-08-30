# Quito Traffic Jam

**Projekt:** Quito Traffic Jam
**Beschreibung:** Der komplette Projektverlauf
**Autor:** Kay Wiegand
**Zielgruppe:** Data Peers · Portfolio
**Dauer:** 12 Minuten
**Zeitraum:** 2016–2017
**GitHub:** [kaywiegand/quito-traffic-jam](https://github.com/kaywiegand/quito-traffic-jam)

---


---

### Einstieg

# Quito Traffic Jam

**Stillstandsprognose für Taxifahrten in Quito**
**Data-Science-Projekt mit 280-Konfigurationen-Sweep | 2016–2017**

* **15.657** — Taxifahrten im Datensatz
* **280** — getestete Modellkonfigurationen
* **138,94 s** — mittlerer Fehler der Prognose
* **−15,3 %** — gegenüber der Zielmarke

## Agenda

1. Der Auftrag und die Messlatte
2. Was die Daten hergeben — und was nicht
3. Modellsuche über 280 Konfigurationen
4. Das Ergebnis gegen die Zielmarke
5. Methodische Prüfungen
6. Grenzen und Empfehlungen


---

### Ausgangssituation

## Der Auftrag
*Eine Taxi-App in Quito will Fahrgäste vorwarnen*

> Wer vorher weiss, dass er im Stau stehen wird, erlebt die Fahrt weniger schlecht.

## Die Messlatte steht in der Aufgabe
*Eine einfache lineare Regression als Referenz*

* **164,09 s** — mittlerer Fehler der Referenz
* **0,08** — Bestimmtheitsmass der Referenz
* **222 s** — Median-Wartezeit im Datensatz
> „Kannst du diesen Wert unterbieten?“ — die Aufgabenstellung formuliert das Ziel selbst.


---

### Daten

## Der Datensatz


## Was die Daten kennen — und was nicht
*Der Grund für alles, was danach kommt*



---

### Exploration

## Die Zielgrösse ist rechtsschief


## Distanz erklärt einen Teil, nicht das Ganze



---

### Modell

## Konstruierte Features bringen 20 Sekunden


## Die Ziel-Transformation ist der grösste Hebel


## Bei 140 Sekunden ist Schluss


## Woran das Modell hängt



---

### Ergebnis

## Die Antwort auf die Frage der Aufgabe
*Bewertet gegen Werte, die während der Modellierung nicht vorlagen*


## Besser — und trotzdem grob

* **138,94 s** — mittlerer Fehler
* **228 s** — Median-Wartezeit
* **61 %** — Fehler im Verhältnis zum Median
> Für eine Vorwarnung reicht es. Für eine Sekundenangabe nicht.


---

### Evaluation

## Das Protokoll
*Auswählen und berichten sind zwei verschiedene Jobs*

* **Train**
  - 14.091 Fahrten
  - Alle 280 Konfigurationen werden hier trainiert
* **Validierung**
  - Alle 280 werden hier gemessen
  - Hier fällt die Auswahl
* **Test**
  - Genau einmal angefasst
  - Liefert die berichtete Zahl
> Der erste Durchgang hat den Sieger auf demselben Testset gekürt, auf dem er ihn berichtet hat — nachgemessen kostete das 0,62 s beim zufälligen und 0,00 s beim temporalen Split.

## Die Rangliste trägt keine Information


## Woher das Signal kommt


## Schiefe gegen echte Drift



---

### Überraschungen

## Was der zweite Blick kassiert hat
*Vier Befunde des ersten Durchgangs überlebten die Prüfung nicht*


## Woran das lag

> Rangfolgen ohne Streuungsmass und Verzerrungen ohne Verteilungskorrektur erzeugen Befunde, die keine sind.


---

### Grenzen

## Lange Fahrten sind schwerer


## MAE ist für das Produkt die falsche Metrik


## Was dieses Projekt nicht beantwortet



---

### Projektrahmen

## Was verlangt war und was fehlte



---

### Empfehlungen

## Empfehlungen
*Drei betreffen das Produkt, eine das Data-Engineering-Team*



---

### Ende

## Quito Traffic Jam
*Stillstandsprognose für Taxifahrten in Quito<br>Data-Science-Projekt mit 280-Konfigurationen-Sweep | 2016–2017*

> Die Grenze lag nicht am Modell
