# Handschriftliche Buchstabenerkennung mit CNN

Dieses Projekt implementiert eine **KI zur Erkennung handgeschriebener Buchstaben** mithilfe eines **Convolutional Neural Networks (CNN)**.  
Das Modell wird mit einem Bilddatensatz trainiert und kann anschließend über eine **grafische Oberfläche (Tkinter)** handgezeichnete Buchstaben erkennen.

---

# Projektübersicht

Das Projekt besteht aus zwei Hauptteilen:

1. **Training des KI-Modells** (`modell_cnn.py`)
2. **Testen des trainierten Modells über eine GUI** (`test.py`)

Das Modell erkennt Buchstaben aus **32×32 Pixel Graustufenbildern**.

---

# Installation

## Voraussetzungen

Python 3.9 oder neuer wird empfohlen.

Benötigte Bibliotheken:

```
tensorflow
numpy
pillow
scikit-learn
tkinter
```

Installation mit pip:

```bash
pip install tensorflow numpy pillow scikit-learn
```

Tkinter ist bei den meisten Python-Installationen bereits enthalten.

---

# Datensatzstruktur

Der Trainingsdatensatz muss folgende Struktur besitzen:

```
dataset/
│
├── A/
│   ├── img1.png
│   ├── img2.png
│   └── ...
│
├── B/
│   ├── img1.png
│   └── ...
│
├── C/
│   └── ...
```

- Jeder **Ordner entspricht einer Klasse (Buchstabe)**.
- Die Bilder werden automatisch geladen und gelabelt.
- Alle Bilder werden beim Laden auf **32×32 Pixel** skaliert.

---

# Modelltraining

Das Training wird mit folgendem Script gestartet:

```bash
python modell_cnn.py
```

Das Script:

1. Lädt alle Bilder aus dem Datensatz  
2. Konvertiert sie zu Graustufen  
3. Normalisiert die Pixelwerte  
4. Teilt die Daten in **Trainings- und Testdaten**  
5. Trainiert ein **Convolutional Neural Network**

## CNN Architektur

Das Modell besteht aus:

- Conv2D Layer (32 Filter)
- MaxPooling
- Conv2D Layer (64 Filter)
- MaxPooling
- Dropout (gegen Overfitting)
- Dense Layer (128 Neuronen)
- Softmax Output Layer

Zusätzlich wird **Early Stopping** verwendet, um Overfitting zu verhindern.

Nach dem Training wird das Modell gespeichert als:

```
erkennung1.keras
```

---

# Modell testen (GUI)

Nach dem Training kann das Modell mit einer grafischen Oberfläche getestet werden.

Starten mit:

```bash
python test.py
```

## Funktionen der GUI

- Zeichnen eines Buchstabens mit der Maus
- Echtzeit-Vorhersage der KI
- Anzeige der **Top-Wahrscheinlichkeiten**
- Button zum **Zurücksetzen der Zeichenfläche**

Beispielausgabe:

```
A: 85.23%
B: 10.11%
C: 3.40%
```

---

# Bildverarbeitung

Vor der Vorhersage wird das gezeichnete Bild:

1. Auf **32×32 Pixel** skaliert
2. In **Graustufen** konvertiert
3. **Normalisiert (0–1)**
4. In die Form gebracht:

```
(1, 32, 32, 1)
```

Dies entspricht dem erwarteten Eingabeformat des CNN.

---

# Projektstruktur

```
project/
│
├── modell_cnn.py      # Training des CNN
├── test.py            # GUI zur Handschrifterkennung
├── erkennung.keras    # gespeichertes Modell
└── dataset/           # Trainingsdaten
```

---

# Verbesserungsmöglichkeiten

Mögliche Erweiterungen des Projekts:

- Größerer Datensatz
- Data Augmentation
- Genauigkeitsanalyse (Confusion Matrix)
- Unterstützung für ganze Wörter
- Nutzung von GPU Training
- Webinterface statt Tkinter