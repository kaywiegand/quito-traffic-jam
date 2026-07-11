# Testprojekt: Verkehrsaufkommen (Lösung)
Modul 3 | Kapitel 3 | Notebook 1

Du hast in den letzten Kapiteln und Modulen zahlreiche Methoden kennengelernt. In dieser Übung erhältst du die Gelegenheit, sie selbstständig anzuwenden. Dazu erhältst du ein Datenset, welches einen Teil des Taxiverkehrs der Stadt Quito in Ecuador beinhaltet.

***
Am Ende der Übung hast du:
* Daten eingelesen und bereinigt,
* Feature Engineering betrieben,
* ein Modell an die Daten angepasst,
* die einzelnen Schritte zu einer Datenpipeline kombiniert
***

## Stillstand im Verkehr vorhersagen

In diesem Notebook gibt es wenig Anleitung und Struktur. Versuche so weit zu kommen, wie du kannst. Wenn du aber nicht weiterkommst, kannst du in das folgende Notebook *[Hilfestellung zum Testprojekt: Verkehrsaufkommen](../chapter-03/02-exercise.ipynb)* schauen. Die Aufgabenstellung ist identisch, aber du bekommst mehr Vorgaben und Anleitungen. Du kannst aber auch jederzeit zurückwechseln.

Die Strukturvorgabe lehnt sich an den  *Stackfuel-Way* an, der dir die Arbeitschritte einer Data-Science-Pipeline erleichtert. Du findest die PDF hierzu in der Datei *Der Data Science Workflow* hier in diesem Kapitel.

Am Ende dieses Projekts wirst du Vorhersagen für Datenpunkte erzeugen, deren Zielwerte nur wir kennen. Anhand der Güte deiner Vorhersagen und deinem Notebook werden wir dir Feedback zu deinem Projekt geben. Du wirst also die meisten Schritte wiederholen müssen. Am einfachsten kannst du das umsetzen, indem du alle relevanten Arbeitsabschnitte (wie z.B. Data Cleaning, Feature Engineering und Prediction) in Funktionen verpackst. Diese Funktionen rufst du am Ende mit Hilfe einer weiteren Funktion in der richtigen Reihenfolge auf und wendest sie auf das Zieldatenset an.


**Szenario:** Du arbeitest als Data Scientist für eine Taxi-App, die unter anderem in Ecuador tätig ist. Dort ist das Unternehmen vor allem in der Hauptstadt Quito vertreten. Um die Benutzerfreundlichkeit zu erhöhen, soll die Dauer, wie lange Passagiere voraussichtlich im Verkehr stecken werden, genauer modelliert werden. Dazu hat dein Unternehmen nachverfolgt, wie lange das Fahrzeug bei jeder Fahrt komplett stehen bleibt. Das ist die im Voraus zu berechnende Variable. 

Wenn die Passagiere vorher wissen, wie lange sie im Verkehr stecken, können sie sich besser auf potentiell lange Fahrtdauern einstellen und erleben die Fahrt positiver. Da die Kosten vor allem nach Strecke und weniger nach Fahrtdauer berechnet werden, sind diese Fahrten außerdem nicht so lukrativ, wie Fahrten, die das Taxi vielleicht ansonsten durchführen könnte.

Folgende Hintergrundinformationen zu Quito könnten bei der Aufgabe hilfreich sein:

* [Hier](https://www.openstreetmap.org/#map=12/-0.2472/-78.5049) kannst du dir einen Überblick über die Stadt verschaffen.
* Da es besonders um den Verkehr innerhalb der Stadt und Randbezirke inkl. Flughafen geht, kannst du davon ausgehen, dass nur die Daten innerhalb der folgenden Koordinaten für die Vorhersage relevant sind:
    * Maximaler und minimaler Breitengrad: `[-0.4,0.05]`
    * Maximaler und minimaler Längengrad: `[-78.6,-78.3]`
* In Ecuador herrscht von Oktober bis Mai die Regenzeit und von Juni bis September die Trockenzeit.
* Die Geschwindigkeitsbegrenzung liegt in der Stadt bei 50 km/h und in Richtung Flughafen bei 70 km/h.

Jede Zeile des Datensets entspricht einer Taxifahrt in Quito, Ecuador. Das Datenwörterbuch sieht wie folgt aus:

Spaltennummer | Spaltenname             | Datenniveau                   | Beschreibung
 ------------ | :---------:             | :---------:                   | ------------:
0             | `'id'`                  | kategorisch  (`int`)          | Eine eindeutige Identifikationsnummer für jede Zeile
1             | `'vendor_id'`           | kategorisch (`string`)        | Name des gebuchten Taxiunternehmens
2             | `'pickup_datetime'`     | kontinuierlich (`datetime`)   | Datum und Uhrzeit des Fahrtbeginns
3             | `'pickup_longitude'`    | kontinuierlich (`float`)      | Längengrad, bei dem die Fahrt begonnen hat
4             | `'pickup_latitude'`     | kontinuierlich (`float`)      | Breitengrad, bei dem die Fahrt begonnen hat
5             | `'dropoff_longitude'`   | kontinuierlich (`float`)      | Längengrad des Zielorts
6             | `'dropoff_latitude'`    | kontinuierlich (`float`)      | Breitengrad des Zielorts
7             | `'store_and_fwd_flag'`  | kategorisch                   | Gibt an, ob Daten überlängere Zeit zwischengespeichert wurden (`Y`) oder direkt an den Server gingen (`N`)
8             | `'trip_estimated'`      | kontinuierlich (`int`)        | Geschätze Fahrtdauer ohne Berücksichtigung des Verkehrs (Sekunden)
9            | `'distance_m'`          | kontinuierlich(`float`)        | Distanz zwischen Abhol- und Ankunftsort
10            | `'wait_sec'`            | kontinuierlich (`int`)        | Dauer, die Passagiere im Verkehr stecken geblieben sind (Sekunden). Dabei hat das Fahrzeug komplett gestanden.


Die Daten findest du in der Datei *data_train.csv*. Die Zielvariable steckt in der Spalte `wait_sec`. 

Die folgenden Überschriften und Texte sollen dir eine grobe Richtlinie geben. Du kannst jederzeit weitere Codezellen einfügen oder dein Vorgehen ändern, wenn du das für richtig hältst.


