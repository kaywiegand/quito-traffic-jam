# Hilfestellung zum Testprojekt: Verkehrsaufkommen

Modul 3 | Kapitel 3 | Notebook 2

Du hast in den letzten Kapiteln und Modulen zahlreiche Methoden kennengelernt. In dieser Übung erhältst du die Gelegenheit, sie selbstständig anzuwenden. Dazu erhältst du ein Datenset, welches einen Teil des Taxiverkehrs der Stadt Quito in Ecuador beinhaltet.

***

Am Ende der Übung hast du:

* Daten eingelesen und bereinigt,
* Feature Engineering betrieben,
* ein Modell an die Daten angepasst,
* die einzelnen Schritte zu einer Datenpipeline kombiniert

***

## Stillstand im Verkehr vorhersagen

In diesem Notebook erhältst du mehr Anleitungen für die Bearbeitung des Projekts. Ich empfehle dir, die Aufgaben zunächst in dem Notebook *[Testprojekt: Verkehrsaufkommen](../chapter-03/01-exercise.ipynb)* mit relativ wenig Anleitung zu lösen. Wenn du nicht weiterkommst oder mehr Hilfestellungen benötigst, kannst du hier weiter arbeiten. Die Aufgabenstellung ist identisch, aber du kannst mit weniger Vorgaben arbeiten. Du kannst aber auch jederzeit zurückwechseln.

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

Die Zielsetzung dieses Projektes ist es, ein Modell zu entwickeln, welches `wait_sec` möglichst gut vorhersagt. Um die untersuchten Modelle vergleichbar zu machen, hast du verschiedene Metriken kennengelernt. In diesem Projekt wollen wir hauptsächlich den **MAE**, also den *mean absolute error*, minimieren. Dies ist eine gut zu interpretierende Metrik, die bei Regressionsproblemen einen stabilen Wert angibt. 

### Gather Data

# import modules

# read data

## Explorative Data Analysis

In der explorativen Datenanalyse geht es ersteinmal darum, die vorliegenden Daten zu verstehen. Hier sollst du dir auf unterschiedliche Weisen die Daten anschauen und auch visualisieren. Zunächst wollen wir noch keine Daten bereinigen oder bearbeiten. Notiere dir gerne aber schon einmal wichtige Erkenntnisse für die spätere Datenreinigung. 

### Understand data

#check basic information

Typische Fragestellungen, die man sich bei der explorativen Datenanalyse
anschaut, sind folgende: 

* Welche Datentypen sind vorhanden?
* Gibt es fehlende Werte?
* Gibt es doppelte Einträge?
* Wie sind die Werte verteilt? 
* Welche Feature sollte man sich in Visualisierungen genauer anschauen?
* Wo gibt es Ausreißer? 

#checking data types

#check objects

#check NaNs and duplicates

# check distribution of values in each feature

Einen ersten visuellen Überblick zu den Verteilungen kannst du z.B. mit der Funktion
`sns.pairplot()` erhalten. Sie haben wir in *Modul 1, Kapitel 1,
Taiwanische Hauspreise* kennengelernt. 
Mit ihr kannst du oft schon sehen, welche Features besonders von 
Ausreißern betroffen sind oder wo es eventuell Korrelationen gibt.

Bei Daten, die auf geographischen Koordinaten beruhen, kann es hilfreich sein, diese als Streudiagramm darzustellen. Wenn genügend Datenpunkte vorliegen, kann man so eine Karte erkennen und sich ein besseres Bild der räumlichen Situation zu machen. Als zusätzliche Herausforderung könnte man noch überlegen, die Datenpunkte nach einem dritten Feature einzufärben. 

# import median absolute deviation (mad) from statsmodels and visualize data

An dieser Stelle gäbe es noch viele weitere Visualisierungen die wir uns überlegen könnten, die uns einen spannenden Einblick in die Daten verschaffen. Gerne kannst du, wenn du noch weitere Ideen hast, diese hier ausprobieren. 

# your additional Code here

**Glückwunsch**:
Du hast die Daten eingelesen und dir einen ersten Überblick verschafft. Jetzt ist es an der Zeit Ausreißer zu untersuchen.

### Outlier Detection

Zur Erkennung von Ausreißern haben wir unterschiedliche Methoden kennengelernt. In *Modul 1, Kapitel 5, Ausreißer in einer Datenreihe identifizieren* haben wir sehr unwahrscheinliche Werte anhand der Standardabweichung oder der Abweichung zum Median identifiziert. Die erste Methode eignet sich sehr gut, wenn wir annehmen können, dass die Daten normalverteilt sind. Die zweite Methode ist etwas robuster. In *Modul 1, Kapitel 5, Ausreißer von linearem Trend unterscheiden* haben wir gesehen, wie Ausreißer mit der RANSAC-Regression erkannt werden können. Um Ausreißer in numerischen Features visuell zu analysieren, eignen sich Histogramme und Boxplots am besten.

Darüber hinaus können wir Datenpunkte als Ausreißer definieren, wenn sie zu weit von einem Cluster entfernt liegen (vergleiche *Modul 1, Kapitel 3, Clustering mit DBSCAN*) oder hohe Abweichungen von einem ansonsten linearen Zusammenhang mit anderen Features abweichen (vergleiche *Modul 1, Kapitel 5, Robuste Regression)*. Mit einem Streudiagramm kannst du dir in diesen Fällen einen schnellen visuellen Eindruck von der Lage und Anzahl der mögliche Ausreißer machen, wenn du zwei Feature gemeinsam untersuchst. 

Den Umgang mit den Ausreißern werden wir im späteren Verlauf beim Sampling festlegen. Hier sollst du dir zunächst ersteinmal einen Überblick verschaffen, welche Feature Ausreißer enthalten und wie man mit ihnen umgehen könnte.

Von deinen Kollegen hast du erfahren, dass die geschätzte Zeit ohne Verkehr aktuell noch oft fehlerhaft ist. Hier kann es sich lohnen, Ausreißer zu identifizieren und entfernen.

**Tipp:** Zwischen der geschätzten Fahrtdauer und der Fahrtdistanz sollte ein grober linearer Zusammenhang bestehen.

#import modules for outlier detection

#histogram of trip_estimated showing outliers

# find outliers in trip_estimated using RANSAC

# visualize outliers with RANSAC

#histograms for outliers

### Check correlations

Wie man die Korrelation berechnet, haben in *Modul 2, Kapitel 2, Kontinuierliche Features vorbereiten* gelernt. Dort haben wir sie auch visualisiert.

Von einer starken Korrelation sprechen wir grob, wenn der absolute Korrelationkoeffizient ca. 0,9 überschreitet. Dann kann es sinnvoll sein, später eine PCA zu verwenden.

Schaue dir die Korrelations-Heatmap an, und schaue dir an ob es Auffälligkeiten gibt.

#check correlations using Pearson Correlation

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

#read in the dataframe again to remove previous changes

# perform train-test-split

# save features_test as 'features_test.csv'

**Glückwunsch**:
Du hast jetzt einen Trainingsdatensatz. Diesen kannst du nutzen, um neue Features zu erzeugen und um die Bausteine deines Modells zu trainieren.

## Data Preparation

Die Aufbereitung deiner Daten ist besonders für das Trainingsset wichtig. Durch ein sorgfältiges Bearbeiten der Daten wird ein Training deines Modells überhaupt erst möglich. 

### Datatype Transformation

Jetzt kannst du deine erlernten Methoden anwenden, um Datentypen zu transformieren, um sie im Modell besser verwenden zu können. Hierfür kannst du beispielsweise folgende Schritte anwenden: 

* Zeitangaben in ein Datumsformat umwandeln
* ordinale Daten in Integer umwandeln
* nominale Daten in boolesche Daten umwandeln
* metrische Daten ggf. bereinigen oder in `float`/`int` umwandeln

Lege am besten eine **Kopie** deiner `features_train`-Variablen an und nenne sie `df`, um dein Trainingsset zunächst unbearbeitet zu lassen und erst einmal deine Schritte zu testen.

#copy target_train

#change datetime

### Cleaning Data

Um am Ende deine Schritte leicht zu reproduzieren, solltest du eine Funktion definieren, die die Konvertierungsschritte für dich ausführt. Es ist dabei guter Stil für jede Funktion einen Doc-String (`"""myDocstring"""`) zu formulieren. Nenne deine erste Funktion `clean_data`. Diese Funktion sollte folgende Schritte beinhalten: 

* Datentypen transformieren
* mit NaNs oder fehlerhaften Werten umgehen

Diese Funktion werden wir auf das **Trainingsset**, das **Testset**  und auf alle weiteren eingehenden Daten (z.B. das **Zielset**) anwenden. Bedenke daher, dass hier noch keine Ausreißer entfernt werden sollten oder neue Features erzeugt werden - hierfür werden wir im nächsten Schritt eine `data_sampling`-Funktion und eine `engineer_features`-Funktion erstellen. Die `clean_data`-Funktion sollte dafür sorgen, dass alle deine Daten im Zielformat vorliegen und `NaN`s möglichst eliminiert werden.

# clean_data function

### Deal with Outliers

Du hast bereits Ausreißer erkannt und dir einen Überblick verschafft, um welche Outlier du dich nun kümmern solltest.

Es gibt 3 Wege mit Ausreißern fertig zu werden:

* **Ausreißer löschen** (entweder Datenpunkt löschen oder nur den Wert als `NaN` markieren)
* **Ausreißerwerte ersetzen** (durch einheitlichen noch akzeptablen Extremwert oder mit *Data Imputation* durch wahrscheinlichen Wert ersetzen)
* **Einfluss der Ausreißer verringern** (Features transformieren oder robuste Verfahren)

Entscheide selber, wie du vorgehen möchtest und welche Grenzwerte du für sinnvoll hältst. Bedenke dabei, dass du nicht zu großzügig Daten löschen solltest, da du sonst eventuell Informationen verlierst und dein Modell diese nicht erlernen kann. 

**Tipp:** Beachte die Längen- und Breitengrade, in der sich die Stadt Quito befindet. 

#remove latitude and longitude out of range: [-0.4, 0.05][-78.6, -78.3]

#removing outliers in trip_estimated with RANSAC

Die Funktion, die den Umgang mit den Ausreißern umsetzt, nennen wir `sampling_data`. Dort kannst du alle Schritte zusammenfassen, die später dein **Trainingsset** (nur das Trainingsset wird von Outliern bereinigt!) von Ausreißern befreit.

#sampling data function

**Glückwunsch**:
Du hast deine Daten bereinigt und diese Schritte in eine Funktion gepackt. So kannst du die Datenreinigung bei Bedarf unkompliziert wiederholen.

## Modeling

Kommen wir nun endlich zur Modellentwicklung, dem Herzstück dieses Projektes. Hier kannst du auch gerne zusätzliche Schritte ausprobieren und deine eigenen Ideen einfließen lassen.

### Build a simple Baselinemodel

Fange zunächst mit einem Baseline-Modell an, um deine Ergebnisse mit einem ersten einfaches Modell ohne jegliche Hyperparameteroptimierung vergleichen zu können.

# feature selection

#simple linear regression

### Feature Engineering

Das Erzeugen neuer Features bietet unzählige Möglichkeiten, achte also auf deine eigene Zeit. Häufig sind gute Features aber essenziell für gute Vorhersagen. Du kannst also später, wenn du noch Zeit hast, immer weitere Ideen ausprobieren. Hier sind ein paar Ideen:

- Was kannst du mit der Fahrtzeit und der Distanz berechnen?
- Welche Features lassen sich aus Datum und Uhrzeit des Fahrtantritts berechen?
* kategorische Feature in boolesche Features umwandeln (ggf. mit *One-Hot-Encoding*) 
- Musst du ggf. auch die neuen Features noch einmal auf Outlier untersuchen? 

Gerne kannst du dir auch weitere Funktionen hier definieren, um sie schneller später wieder anwenden zu können.

#transform vendor_id to binary, call the column 'Quito'

#create new feature speed

#histogram of speed

# define plausible speed range

#plot speed against wait_sec

# weekend

# season

# calculating haversine distance

#distance to center using haversine formula

# show histogram of distance to center

#going downtown or uptown

Erstelle nun deine `engineer_features` Funktion, um sie nun auf dein Trainings- und Testset anzuwenden, wenn du noch andere Funktionen erstellt hast, kannst du diese hier auch noch mal aufführen um ein Übersicht zu haben. Überlege auch noch einmal, welche Spalten du entfernen kannst.
Wenn du deine Feature auch noch einmal auf Outlier untersucht hast und bestimmte Werte entfernen möchtest, kannst du noch eine weitere `sampling_feature_df()` Funktion erstellen, oder deine `sampling_data()` Funktion erweitern, da das Löschen von Datenpunkten im **Testset** keine gute Prraxis ist. Daher beachte dass du das Sampling nur auf dein **Trainingsset** anwendest. 

# define engineer_features function

#sampling_feature_df function

### Feature Selection

Überlege dir mit welchen Features du dein Modell trainieren möchtest. Welche sind wichtig für dein Modell und auf welche kannst du verzichten? Dies ist ebenfalls ein experimenteller Schritt und du kannst hier noch verschiedene Sets ausprobieren.

# feature selection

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

An dieser Stelle ist es noch einmal wichtig, dein Trainings- und Testset richtig vorzubereiten. Hier sind folgende Schritte wichtig: 

* Wende deine`clean_data`-Funktion auf das **Trainingsset** und das **Testset** an. 
* Bereinige dann dein **Trainingsset** von Ausreißern mit deiner `sampling_data`-Funktion. 
* Deine `engineere_features`-Funktion wendest du auf **beide Sets** an. Solltest du deine neuen Features noch einmal reinigen, wende die `sampling_feature_df()`-Funktion noch zusätzlich auf dein **Trainigsset** an. 
* Führe deine *Feature Selection* auf beiden Sets aus.
* Dann verfahre weiter mit deinem **Trainingsset**, um ein Modell zu kreieren. 

Hier noch einmal zur Erinnerung: Wende die `fit()`-Funktion eines Modells immer auf das **Trainingsset** an und die `predict()`-Funktion auf das **Testset**.

# apply clean_data, sampling_data, engineer_features and sampling_feature_df

#select features

Nun arbeite dich Schritt für Schritt vor, trainiere dein Modell, teste die Vorhersage auf deinem Testset und evaluiere deine Ergebnisse.

#linreg

#SVM

# Ridge

#ANN

#visualize loss

### Model selection

Je mehr Modelle du getestet hast, desto schwieriger wird die Wahl deines finalen Modells - du musst dich jedoch für eins entscheiden.
Bei der Entscheidung für ein Modell solltest du folgende Punkte berücksichtigen:

* Welches Modell passt am besten zum vorliegenden Businessproblem?
* Welches Modell hat die beste Performance?
* Welches Modell ist am besten Interpretierbar?

#save best model

**Glückwunsch**:
Du hast dein finales Model gebaut und abgespeichert. Nun kannst du dich daran machen, all deine harte Arbeit zu automatisieren, so dass neue Daten sofort vorhergesagt werden können.

## Die finale Datenpipeline

Nun hast du alle Schritte abgeschlossen. Jetzt ist es an der Zeit sie in einer Funktion zu kombinieren, welche neue Daten aus einer *csv*-Datei ausliest und anschließend eine Vorhersage für jeden Datenpunkt ausgibt. Wende hier auch nochmal die notwendigen funktionen auf dein  *features_test.csv* und *feautures_aim.csv* am. Beachte das Sampling bei den Testsets nicht angewendet werden sollte. Nutze folgendes Muster:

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

Folgender Pseudocode sollte dir helfen:

1. CSV-Datei einlesen
2. `data_clean()` durchführen (Datenaufbereitung)
3. `engineere_features()` mit entsprechenden Parameter ausführen
4. Nur die relevanten Features auswählen. 
5. `predictions = model.predict()`

# define master function

Verwende nun deine Funktion um vollautomatisch eine Vorhersage für die Daten in *features_test.csv* zu erhalten. Im Anschluss bestimme den R2-Wert und den MAE deiner Vorhersagen. (Springe zurück zum Train-Test-Split um zu sehen welchen namen du `target_test` gegeben hast). Zum Vergleich - eine einfache lineare Regression mit wenigen Features aber Ausreißer-Entfernung lieferte die folgenden Scores:

* R2: 0,08
* MAE: 164,09

Diese sind nicht besonders überragend, aber ein durchschnittlicher Fehler von weniger als 3 Minuten ist für einen Prototypen nicht so verkehrt. Kannst du diesen Wert unterbieten?

### reference:

#model = LinearRegression(n_jobs=-1)
#train
#model.fit(features_train, target_train)

Welches Ergebnis erhältst du? Das vorhandene Datenset bietet relativ wenige Informationen. Fallen dir Daten ein, die das Modell weiter verbessern könnten?
Diese Ideen solltest du vielleicht an Data Engineering Team zurückspielen, damit das Produkt langfristig noch weiter verbessert werden kann.

## Abschluss des Projekts

In der Datei *features_aim.csv* findest du die Features für deine Abschluss-Vorhersage. Jetzt testen wir dein bestes Modell auf diesem weiteren Testset.

Speichere nur deine vorhergesagten Werte für `'wait_sec'` in einer CSV-Datei namens `predictions_aim.csv`. In der Projekt-Besprechung erfährst du dann, wie groß deine Abweichungen zu den tatsächlichen Werten sind.

Gerne kannst du hier auch noch mal deine Erkenntnisse die, du nun über das Projekt gewonnen hast, hier vermerken, um sie bei der Projektbesprechung parat zu haben.

# make predictions on features_aim.csv

#save predictions as predictions_aim.csv

**Glückwunsch**: Du hast dein erstes eigenständiges Data-Science-Projekt abgeschlossen. Mit etwas Data Engineering und Web Development könnte man deine `predict_wait_sec`-Funktion jetzt in der Taxi-App einsetzen.

***

Hast du eine Frage zu dieser Übung? Schau ins Forum, ob sie bereits gestellt und beantwortet wurde.

***

Fehler gefunden? Kontaktiere den Support unter support@stackfuel.com .

***

Die Daten wurden von Mario Navas [hier](https://www.kaggle.com/mnavas/taxi-routes-for-mexico-city-and-quito) unter der Lizenz CC BY-SA 4.0 veröffentlicht. Sie wurden für das Projekt leicht verändert.
