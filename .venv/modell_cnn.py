import os
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

import os
import numpy as np
import tensorflow as tf
from tensorflow.keras import layers, models
from PIL import Image
from sklearn.model_selection import train_test_split

DATA_PATH = r"C:\Users\Gabriel\Desktop\Schule\4aHEL\KI\Schrifterkennung\.venv\BigDataSet_32x32"
IMG_SIZE = 32

def load_and_preprocess_data(base_path):
    images = []
    labels = []
    class_names = sorted([d for d in os.listdir(base_path) if os.path.isdir(os.path.join(base_path, d))])
    
    for idx, label_name in enumerate(class_names):
        folder_path = os.path.join(base_path, label_name)
        for img_name in os.listdir(folder_path):
            try:
                img_path = os.path.join(folder_path, img_name)
                # Graustufen und Resize
                img = Image.open(img_path).convert('L').resize((IMG_SIZE, IMG_SIZE))
                images.append(np.array(img))
                labels.append(idx)
            except Exception as e:
                print(f"Fehler beim Laden von {img_name}: {e}")

    return np.array(images), np.array(labels), class_names

# --- 2. Daten laden und vorbereiten ---
X, y, class_names = load_and_preprocess_data(DATA_PATH)

# Normierung (0.0 - 1.0)
X = X.astype("float32") / 255.0

# Reshape für CNN (Batch, Höhe, Breite, Kanäle)
X = X.reshape(-1, IMG_SIZE, IMG_SIZE, 1)

# Split 90/10
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.1, random_state=42)

# --- 3. KI-Modell erstellen (CNN Architektur) ---
model = models.Sequential([
    # Erster Block: Extrahiert einfache Merkmale
    layers.Conv2D(32, (3, 3), activation='relu', input_shape=(IMG_SIZE, IMG_SIZE, 1)),
    layers.MaxPooling2D((2, 2)),
    
    # Zweiter Block: Komplexere Muster
    layers.Conv2D(64, (3, 3), activation='relu'),
    layers.MaxPooling2D((2, 2)),
    
    # Dropout gegen Overfitting (schaltet zufällig Neuronen ab)
    layers.Dropout(0.25),
    
    # Klassifizierungs-Teil
    layers.Flatten(),
    layers.Dense(128, activation='relu'),
    layers.Dropout(0.5),
    layers.Dense(len(class_names), activation='softmax')
])

model.compile(optimizer='adam',
              loss='sparse_categorical_crossentropy',
              metrics=['accuracy'])

# --- 4. Training mit Early Stopping ---
# Stoppt das Training, wenn die Genauigkeit auf den Testdaten nicht mehr steigt
early_stop = tf.keras.callbacks.EarlyStopping(
    monitor='val_loss', 
    patience=10, 
    restore_best_weights=True
)

print(f"Training startet für {len(class_names)} Klassen...")
history = model.fit(
    X_train, y_train, 
    epochs=25, 
    batch_size=32,
    validation_data=(X_test, y_test),
    callbacks=[early_stop]
)

# --- 5. Modell speichern ---
model.save("erkennung1.keras")
print("\nModell wurde erfolgreich gespeichert.")

# Kurze Auswertung
test_loss, test_acc = model.evaluate(X_test, y_test, verbose=2)
print(f'\nFinale Test-Genauigkeit: {test_acc*100:.2f}%')