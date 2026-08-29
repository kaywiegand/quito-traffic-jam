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

| Spaltennummer | Spaltenname            | Datenniveau                 | Beschreibung                                                                                                   |
| ------------- |:----------------------:|:---------------------------:| --------------------------------------------------------------------------------------------------------------:|
| 0             | `'id'`                 | kategorisch  (`int`)        | Eine eindeutige Identifikationsnummer für jede Zeile                                                           |
| 1             | `'vendor_id'`          | kategorisch (`string`)      | Name des gebuchten Taxiunternehmens                                                                            |
| 2             | `'pickup_datetime'`    | kontinuierlich (`datetime`) | Datum und Uhrzeit des Fahrtbeginns                                                                             |
| 3             | `'pickup_longitude'`   | kontinuierlich (`float`)    | Längengrad, bei dem die Fahrt begonnen hat                                                                     |
| 4             | `'pickup_latitude'`    | kontinuierlich (`float`)    | Breitengrad, bei dem die Fahrt begonnen hat                                                                    |
| 5             | `'dropoff_longitude'`  | kontinuierlich (`float`)    | Längengrad des Zielorts                                                                                        |
| 6             | `'dropoff_latitude'`   | kontinuierlich (`float`)    | Breitengrad des Zielorts                                                                                       |
| 7             | `'store_and_fwd_flag'` | kategorisch                 | Gibt an, ob Daten überlängere Zeit zwischengespeichert wurden (`Y`) oder direkt an den Server gingen (`N`)     |
| 8             | `'trip_estimated'`     | kontinuierlich (`int`)      | Geschätze Fahrtdauer ohne Berücksichtigung des Verkehrs (Sekunden)                                             |
| 9             | `'distance_m'`         | kontinuierlich(`float`)     | Distanz zwischen Abhol- und Ankunftsort                                                                        |
| 10            | `'wait_sec'`           | kontinuierlich (`int`)      | Dauer, die Passagiere im Verkehr stecken geblieben sind (Sekunden). Dabei hat das Fahrzeug komplett gestanden. |

Die Daten findest du in der Datei *data_train.csv*. Die Zielvariable steckt in der Spalte `wait_sec`. 

Die folgenden Überschriften und Texte sollen dir eine grobe Richtlinie geben. Du kannst jederzeit weitere Codezellen einfügen oder dein Vorgehen ändern, wenn du das für richtig hältst.











## Preparation

### Define Metric

Die Zielsetzung dieses Projektes ist es, ein Modell zu entwickeln, welches `wait_sec` möglichst gut vorhersagt. Mit welcher Metrik kannst du später die Güte deines Modells evaluieren?

### Gather Data

Zu Beginn lohnt es sich, die Daten besser kennenzulernen. Lies sie zunächst ein.

## Explorative Data Analysis

In der explorativen Datenanalyse geht es erst einmal darum, die vorliegenden Daten zu verstehen. Hier sollst du dir auf unterschiedliche Weisen die Daten anschauen und auch visualisieren.

### Understand data

Typische Fragestellungen, die man sich bei der explorativen Datenanalyse
anschaut, sind folgende: 

* Welche Datentypen sind vorhanden?
* Gibt es fehlende Werte?
* Gibt es doppelte Einträge?
* Wie sind die Werte verteilt? 
* Welche Features sollte man sich in Visualisierungen genauer anschauen?
* Wo gibt es Ausreißer?

**Glückwunsch**:
Du hast die Daten eingelesen und dir einen ersten Überblick verschafft. Jetzt ist es an der Zeit Ausreißer zu untersuchen.

### Outlier Detection

Ausreißer können beim Training einen übermäßig hohen Einfluss auf das Modell ausüben. Es lohnt sich also, das Trainingsset von Ausreißern zu befreien. 

Den Umgang mit den Ausreißern werden wir im späteren Verlauf beim Sampling festlegen. Hier sollst du dir zunächst erst einmal einen Überblick verschaffen, welche Features Ausreißer enthalten und wie man mit ihnen umgehen könnte.

### Check correlations

Wie man die Korrelation berechnet, haben in *Modul 2, Kapitel 2, Kontinuierliche Features vorbereiten* gelernt. Dort haben wir sie auch visualisiert.

Schaue dir die Korrelations-Heatmap an und übeprüfe, ob es Auffälligkeiten gibt.

## Train-Test-Split

In diesem Projekt brauchst du sowohl die Trainings- als auch die Test- und Zieldaten. Erinnern wir uns, wofür sie jeweils gut sind.

**Trainingsdaten**

* Modell trainieren (*model fitting*)
* Mit einer Gittersuche die besten Hyperparameter finden
* Mit Kreuzvalidierung die Modellgüte bestimmen

**Testdaten**

* Das trainierte Modell evaluieren

**Zieldaten**

* Mit dem trainierten Modell Zielwerte vorhersagen, deren Ergebnis nicht bekannt ist

Generell kann man sagen, dass Data Scientists typischerweise den größten Teil ihrer Zeit mit den Trainingsdaten verbringen. Mit diesen Daten suchen sie ein gutes Modell, probieren Alternativen aus und trainieren eine Vielzahl an Machine-Learning-Modellen. **Validierungsdaten** werden während einer Kreuzvalidierung auch aus den **Trainingsdaten** herausgelöst. Die **Testdaten** zieht man erst ganz zum Schluss zu Rate, um das beste Modell abschließend zu evaluieren. Danach kann man dann normalerweise gleich unbekannte **Zielwerte** der Zieldaten vorhersagen.

Die **Testdaten** haben wir nicht vorgegeben. Deshalb empfehlen wir dir an dieser Stelle, die Daten in ein Trainings- und Testset zu teilen und mit dem **Trainingset** so zu arbeiten, als wären dies alle Daten die du zur Verfügung hast. Wenn du dein Modell dann fertig gebaut hast, kann du mit dem **Testset** simulieren, was passiert, wenn neue Daten in deine Datenpipeline hereinkommen, also beispielsweise neue Passagiere dein Modell in einer App verwenden.

Um sicherzugehen, dass vorherige Änderungen bei deiner Analyse nicht im Dataframe gespeichert sind, können wir vor dem Train-Test-Split noch einmal den Datensatz einlesen. 

Nutze `train_test_split` aus dem Submodul `sklearn.model_selection`, um die Daten in Test- und Trainingsset aufzuteilen. Übergebe die folgenden Parameter: `random_state = 42, test_size = 0.1` , damit du deine Vorhersagen später mit unserem Modell vergleichen kannst und eine erste Einschätzung erhältst. Speichere zusätzlich `features_test` als *features_test.csv* ab.

**Glückwunsch**: Du hast jetzt einen Trainingsdatensatz. Diesen kannst du nutzen, um neue Features zu erzeugen und um die Bausteine deines Modells zu trainieren.

## Data Preparation

Die Aufbereitung deiner Daten ist besonders für das Trainingsset wichtig. Durch ein sorgfältiges Bearbeiten der Daten wird ein Training deines Modells überhaupt erst möglich. 

### Datatype Transformation

Jetzt kannst du deine erlernten Methoden anwenden, um Datentypen zu transformieren, um sie im Modell besser verwenden zu können. Hierfür kannst du beispielsweise folgende Schritte anwenden: 

* Zeitangaben in ein Datumsformat umwandeln
* ordinale Daten in Integer umwandeln
* nominale Daten in boolesche Daten umwandeln
* metrische Daten ggf. bereinigen oder in `float`/`int` umwandeln

### Cleaning Data

Um am Ende deine Schritte leicht zu reproduzieren, solltest du eine Funktion definieren, die die Konvertierungsschritte für dich ausführt. Es ist dabei guter Stil, für jede Funktion einen Doc-String (`"""myDocstring"""`) zu formulieren. Nenne deine erste Funktion `clean_data`. Diese Funktion sollte folgende Schritte beinhalten: 

* Datentypen transformieren
* mit `NaN`s oder fehlerhaften Werten umgehen

Diese Funktion werden wir auf das **Trainingsset**, das **Testset**  und auf alle weiteren eingehenden Daten (z.B. das **Zielset**) anwenden. Bedenke daher, dass hier noch keine Ausreißer entfernt werden sollten oder neue Features erzeugt werden - hierfür werden wir im nächsten Schritt eine `data_sampling`-Funktion und eine `engineer_features`-Funktion erstellen. Die `clean_data`-Funktion sollte dafür sorgen, dass alle deine Daten im Zielformat vorliegen und `NaN`s möglichst eliminiert werden.

### Deal with Outliers

Du hast bereits Ausreißer erkannt und dir einen Überblick verschafft, um welche Outlier du dich nun kümmern solltest. 

Es gibt 3 Wege mit Ausreißern fertig zu werden:

* **Ausreißer löschen** (entweder Datenpunkt löschen oder nur den Wert als `NaN` markieren)
* **Ausreißerwerte ersetzen** (durch einheitlichen noch akzeptablen Extremwert oder mit *Data Imputation* durch wahrscheinlichen Wert ersetzen)
* **Einfluss der Ausreißer verringern** (Features transformieren oder robuste Verfahren)

Entscheide selber, wie du vorgehen möchtest und welche Grenzwerte du für sinnvoll hältst. Bedenke dabei, dass du nicht zu großzügig Daten löschen solltest, da du sonst eventuell Informationen verlierst und dein Modell diese nicht erlernen kann. 

Die Funktion, die den Umgang mit den Ausreißern umsetzt, nennen wir `sampling_data`. Dort kannst du alle Schritte zusammenfassen, die später dein **Trainingsset** (nur das Trainingsset wird von Outliern bereinigt!) von Ausreißern befreit.

**Glückwunsch**:
Du hast deine Daten bereinigt und diese Schritte in eine Funktion gepackt. So kannst du die Datenreinigung bei Bedarf unkompliziert wiederholen.

## Modeling

Kommen wir nun endlich zur Modellentwicklung, dem Herzstück dieses Projektes. Hier kannst du auch gerne zusätzliche Schritte ausprobieren und deine eigenen Ideen einfließen lassen.

### Build a simple Baselinemodel

Fange zunächst mit einem Baseline-Modell an, um deine Ergebnisse mit einem ersten einfachen Modell ohne jegliche Hyperparameteroptimierung vergleichen zu können.

### Feature Engineering

Das Erzeugen neuer Features bietet unzählige Möglichkeiten, achte also auf deine eigene Zeit. Häufig sind gute Features aber essenziell für gute Vorhersagen. Du kannst also später, wenn du noch Zeit hast, immer weitere Ideen ausprobieren.

Erstelle nun deine `engineer_features` Funktion, um sie nun auf dein Trainings- und Testset anzuwenden. Wenn du noch andere Funktionen erstellt hast, kannst du diese hier auch noch mal aufführen, um eine Übersicht zu haben. Überlege auch noch einmal, welche Spalten du entfernen kannst.

Wenn du deine Features auch noch einmal auf Outlier untersucht hast und bestimmte Werte entfernen möchtest, kannst du noch eine weitere `sampling_feature_df()` Funktion erstellen oder deine `sampling_data()` Funktion erweitern, da das Löschen von Datenpunkten im **Testset** keine gute Praxis ist. Daher beachte, dass du das Sampling nur auf dein **Trainingsset** anwendest. 

### Feature Selection

Überlege dir, mit welchen Features du dein Modell trainieren möchtest. Welche sind wichtig für dein Modell und auf welche kannst du verzichten? Dies ist ebenfalls ein experimenteller Schritt und du kannst hier noch verschiedene Sets ausprobieren.

### Train model

- Nutze deine bisherigen Erkenntnisse, um ein Modell zu erzeugen. Du hast im Training folgende Regressions-Modelle kennengelernt:
  * `sklearn.linear_model.LinearRegression` (siehe *Einfache lineare Regression mit sklearn (Modul 1, Kapitel 1)*)
  * `sklearn.linear_model.Ridge` (siehe *Regularisierung (Modul 1, Kapitel 1)*)
  * `sklearn.linear_model.Lasso` (siehe *Regularisierung (Modul 1, Kapitel 1)*)
  * `sklearn.preprocessing.PolynomialFeatures` für polynomiale Regression (siehe *Polynomiale Regression (Modul 1, Kapitel 4)*)
  * `sklearn.linear_model.RANSACRegressor` für ein Regressionsmodell, welches sich kaum durch Ausreißer beeinflussen lässt (siehe *Robuste Regression (Modul 1, Kapitel 5)*)
- Validiere dein Modell. Dabei können dir folgende Objekte weiterhelfen:
  * `sklearn.pipeline.Pipeline` (siehe *Kreuzvalidierung mit Pipelines (Modul 1, Kapitel 1)*)
  * `sklearn.model_selection.KFold` (siehe *Modelle validieren mit Kreuzvalidierung (Modul 1, Kapitel 1)*)
  * `sklearn.model_selection.cross_val_score()` (siehe *Kreuzvalidierung mit Pipelines (Modul 1, Kapitel 1)*)
  * `sklearn.model_selection.validation_curve()` (siehe *Gittersuche (Modul 1, Kapitel 1)*)
  * `sklearn.model_selection.GridSearchCV` (siehe *Gittersuche (Modul 1, Kapitel 1)*)
- Welche Metrik eignet sich deiner Meinung nach? Diese Modellgütemaße für Regressionsmodelle hast du kennengelernt:
  * `sklearn.metrics.mean_squared_error()` (siehe *Modellgüte von Regressionsmodellen (Modul 1, Kapitel 1)*)
  * `sklearn.metrics.r2_score()` (siehe *Modellgüte von Regressionsmodellen (Modul 1, Kapitel 1)*)
  * `sklearn.metrics.mean_absolute_error()` (siehe *Hauptkomponentenanalyse als Teil der Datenpipeline (Modul 1, Kapitel 4)*)

Das Bauen eines Modells ist ein iterativer Prozess. Teste ruhig verschiedene Modelltypen und Featurekombinationen aus. Denke ebenfalls daran, die Hyperparameter zu optimieren.

Damit du weniger Tipparbeit hast, habe ich schon eine Import-Befehle vorgegeben. Du kannst sie gerne ergänzen:

# Regression

from sklearn.linear_model import LinearRegression, Ridge, Lasso, RANSACRegressor

# Preprocessing

from sklearn.preprocessing import StandardScaler, PolynomialFeatures
from sklearn.decomposition import PCA
from sklearn.pipeline import Pipeline

# Validation

from sklearn.model_selection import KFold, cross_val_score, validation_curve, GridSearchCV

# Metrics

from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from sklearn.svm import SVC
from statsmodels.robust import mad

Hier noch einmal zur Erinnerung: Wende die `fit()`-Funktion eines Modells immer auf das **Trainingsset** an und die `predict()`-Funktion auf das **Testset**.

Nun arbeite dich Schritt für Schritt vor, trainiere dein Modell, teste die Vorhersage auf deinem Testset und evaluiere deine Ergebnisse.

### Model selection

Je mehr Modelle du getestet hast, desto schwieriger wird die Wahl deines finalen Modells - du musst dich jedoch für eins entscheiden.

**Glückwunsch**:
Du hast dein finales Model gebaut und abgespeichert. Nun kannst du dich daran machen, all deine harte Arbeit zu automatisieren, so dass neue Daten sofort vorhergesagt werden können.

## Die finale Datenpipeline

Nun hast du alle Schritte abgeschlossen. Jetzt ist es an der Zeit, sie in einer Funktion zu kombinieren, welche neue Daten aus einer *csv*-Datei ausliest und anschließend eine Vorhersage für jeden Datenpunkt ausgibt. Wende hier auch nochmal die notwendigen Funktionen auf dein  *features_test.csv* und *feautures_aim.csv* am. Beachte, dass Sampling bei den Testsets nicht angewendet werden sollte. Nutze folgendes Muster:

```python
def predict_wait_sec(csv_file, model):
    """Estimate waiting time in seconds for taxi-rides in the Quito area.

    Args:
        csv_file (str): Path of the incoming data csv file holding the following columns;
           '', 'id', 'vendor_id', 'pickup_datetime', 'dropoff_datetime',
           'pickup_longitude', 'pickup_latitude', 'dropoff_longitude',
           'dropoff_latitude', 'store_and_fwd_flag', 'trip_estimated', 'distance_m'
        model (model): The trained model.

    Returns:
        numpyArray: Estimated waiting time [seconds]
    """
```

Verwende nun deine Funktion, um vollautomatisch eine Vorhersage für die Daten in *features_test.csv* zu erhalten. Bestimme im Anschluss den R2-Wert und den MAE deiner Vorhersagen (springe zurück zum Train-Test-Split, um zu sehen welchen Namen du `target_test` gegeben hast). Zum Vergleich - eine einfache lineare Regression mit wenigen Features aber Ausreißer-Entfernung lieferte die folgenden Scores:

* R2: 0,08
* MAE: 164,09

Diese sind nicht besonders überragend, aber ein durchschnittlicher Fehler von weniger als 3 Minuten ist für einen Prototypen nicht so verkehrt. Kannst du diesen Wert unterbieten?

Welches Ergebnis erhältst du? Das vorhandene Datenset bietet relativ wenige Informationen. Fallen dir Daten ein, die das Modell weiter verbessern könnten?
Diese Ideen solltest du vielleicht an Data Engineering Team zurückspielen, damit das Produkt langfristig noch weiter verbessert werden kann.

## Abschluss des Projekts

In der Datei *features_aim.csv* findest du die Features für deine Abschluss-Vorhersage. Jetzt testen wir dein bestes Modell auf diesem weiteren Testset.

Speichere nur deine vorhergesagten Werte für `'wait_sec'` in einer CSV-Datei namens `predictions_aim.csv`. In der Projekt-Besprechung erfährst du dann, wie groß deine Abweichungen zu den tatsächlichen Werten sind.

Gerne kannst du hier auch noch mal deine Erkenntnisse, die du nun über das Projekt gewonnen hast, hier vermerken, um sie bei der Projektbesprechung parat zu haben.

**Glückwunsch**: Du hast dein erstes eigenständiges Data-Science-Projekt abgeschlossen. Mit etwas Data Engineering und Web Development könnte man deine `predict_wait_sec`-Funktion jetzt in der Taxi-App einsetzen.

***

Hast du eine Frage zu dieser Übung? Schau ins Forum, ob sie bereits gestellt und beantwortet wurde.

***

Fehler gefunden? Kontaktiere den Support unter support@stackfuel.com .

***

Die Daten wurden von Mario Navas [hier](https://www.kaggle.com/mnavas/taxi-routes-for-mexico-city-and-quito) unter der Lizenz CC BY-SA 4.0 veröffentlicht. Sie wurden für das Projekt leicht verändert.
