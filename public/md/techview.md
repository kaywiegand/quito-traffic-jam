# Quito Traffic Jam

**Projekt:** Quito Traffic Jam
**Beschreibung:** Technischer Deep Dive
**Autor:** Kay Wiegand
**Zielgruppe:** Data Scientists · Tech Leads · Interviewer
**Dauer:** 9 Minuten
**Zeitraum:** StackFuel Testprojekt
**GitHub:** [kaywiegand/quito-traffic-jam](https://github.com/kaywiegand/quito-traffic-jam)

---


---

### Einstieg

# Quito Traffic Jam

**Stillstandsprognose für Taxifahrten in Quito**
**Data-Science-Projekt mit 280-Konfigurationen-Sweep | StackFuel Testprojekt**

* **280** — Konfigurationen je Split-Variante
* **2** — Split-Regime im Vergleich
* **± 3 s** — Streuung in der Kreuzvalidierung
* **6** — Module in src/

## Agenda

1. Der Auftrag und die Messlatte
2. Was die Daten hergeben — und was nicht
3. Modellsuche über 280 Konfigurationen
4. Das Ergebnis gegen die Zielmarke
5. Methodische Prüfungen
6. Grenzen und Empfehlungen


---

### Auftrag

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


## Bereinigung

* **Regeln**
  - Koordinaten ausserhalb des Stadtgebiets
  - Geplante Geschwindigkeit über 120 km/h oder unter 1 km/h
  - Fahrzeit unter 1 Sekunde, Distanz unter 100 Metern
  - Exakte Duplikate
* **Anmerkung zur Schwelle**
  - Die Aufgabe nennt 50 km/h innerorts und 70 km/h Richtung Flughafen
  - Gefiltert wird bei 120 km/h — das trifft 2 von 15.657 Zeilen
  - Der Median der geplanten Geschwindigkeit liegt bei 28,8 km/h
  - Die Regel ist damit praktisch wirkungslos und als offener Punkt vermerkt


---

### Exploration

## Die Zielgrösse ist rechtsschief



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



---

### Methodik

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
> Der erste Durchgang hat den Sieger auf demselben Testset gekürt, auf dem er ihn berichtet hat.

## Die Rangliste trägt keine Information


## Der ehrlichere Split ist konfundiert


## Was der Auswahlfehler gekostet hat

> Das Vorgehen war falsch, der Schaden praktisch null — die 280 Kandidaten sind zu stark korreliert, als dass ein Bester-von-N-Effekt greifen könnte.

## Woher das Signal kommt


## Schiefe gegen echte Drift



---

### Grenzen

## Lange Fahrten sind schwerer


## MAE ist für das Produkt die falsche Metrik


## Was dieses Projekt nicht beantwortet



---

### Ende

## Quito Traffic Jam
*Stillstandsprognose für Taxifahrten in Quito<br>Data-Science-Projekt mit 280-Konfigurationen-Sweep | StackFuel Testprojekt*

> Die Grenze lag nicht am Modell
