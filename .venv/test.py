import os
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

import numpy as np
import tensorflow as tf
from PIL import Image, ImageDraw
import tkinter as tk
from tkinter import messagebox
import os

# --- 1. Konfiguration ---
MODEL_PATH = r"C:\Users\Gabriel\Desktop\Schule\4aHEL\KI\Schrifterkennung\erkennung.keras"
DATA_PATH = r"C:\Users\Gabriel\Desktop\Schule\4aHEL\KI\Schrifterkennung\.venv\buchstaben"
IMG_SIZE = 32

if os.path.exists(DATA_PATH):
    class_names = sorted([d for d in os.listdir(DATA_PATH) if os.path.isdir(os.path.join(DATA_PATH, d))])
else:
    class_names = []

model = tf.keras.models.load_model(MODEL_PATH)

# --- 2. GUI Klasse ---
class HandwritingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("KI-Erkennung (Schwarz auf Weiß)")
        
        self.last_x, self.last_y = None, None
        
        self.main_frame = tk.Frame(root)
        self.main_frame.pack(padx=10, pady=10)
        
        self.left_frame = tk.Frame(self.main_frame)
        self.left_frame.pack(side=tk.LEFT)
        
        self.canvas_size = 300
        # Hintergrund auf Weiß (255) setzen
        self.image = Image.new("L", (self.canvas_size, self.canvas_size), 255)
        self.draw = ImageDraw.Draw(self.image)
        
        # Canvas Hintergrund auf Weiß setzen
        self.canvas = tk.Canvas(self.left_frame, width=self.canvas_size, height=self.canvas_size, bg="white", cursor="pencil")
        self.canvas.pack()
        
        self.canvas.bind("<B1-Motion>", self.paint)
        self.canvas.bind("<ButtonRelease-1>", self.reset_coords)
        
        self.lbl_top = tk.Label(self.left_frame, text="Schreibe einen Buchstaben", font=("Arial", 18, "bold"), fg="black")
        self.lbl_top.pack(pady=10)
        
        self.btn_clear = tk.Button(self.left_frame, text="Löschen", command=self.clear_canvas, bg="lightgrey")
        self.btn_clear.pack(fill=tk.X)

        self.right_frame = tk.Frame(self.main_frame)
        self.right_frame.pack(side=tk.RIGHT, padx=20, fill=tk.Y)
        
        tk.Label(self.right_frame, text="Wahrscheinlichkeiten:", font=("Arial", 12, "bold")).pack()
        
        self.lst_probs = tk.Listbox(self.right_frame, font=("Courier", 11), width=25, height=15)
        self.lst_probs.pack()

    def reset_coords(self, event):
        self.last_x, self.last_y = None, None

    def paint(self, event):
        line_width = 15 # Etwas dünner wirkt auf Weiß oft natürlicher
        
        if self.last_x is not None and self.last_y is not None:
            # Auf Canvas schwarz zeichnen
            self.canvas.create_line(self.last_x, self.last_y, event.x, event.y, 
                                    width=line_width, fill="black", capstyle=tk.ROUND, smooth=True)
            
            # Im PIL-Bild schwarz (0) zeichnen
            self.draw.line([self.last_x, self.last_y, event.x, event.y], 
                           fill=0, width=line_width)

        self.last_x, self.last_y = event.x, event.y
        self.predict()

    def clear_canvas(self):
        self.canvas.delete("all")
        self.image = Image.new("L", (self.canvas_size, self.canvas_size), 255) # Zurück auf Weiß
        self.draw = ImageDraw.Draw(self.image)
        self.lst_probs.delete(0, tk.END)
        self.lbl_top.config(text="Geleert")
        self.last_x, self.last_y = None, None

    def predict(self):
        try:
            img_resized = self.image.resize((IMG_SIZE, IMG_SIZE))
            
            # WICHTIG: Wenn dein Modell auf Weißer Schrift trainiert wurde, 
            # musst du hier ggf. invertieren. 
            # Wir lassen es jetzt so, dass Schwarz = niedriger Wert (nahe 0) ist.
            img_array = np.array(img_resized).astype("float32") / 255.0
            
            img_array = img_array.reshape(1, IMG_SIZE, IMG_SIZE, 1)
            
            preds = model.predict(img_array, verbose=0)[0]
            
            results = []
            for i in range(len(preds)):
                name = class_names[i] if i < len(class_names) else f"ID {i}"
                results.append((name, preds[i] * 100))
            
            results.sort(key=lambda x: x[1], reverse=True)
            
            self.lst_probs.delete(0, tk.END)
            for name, prob in results[:10]:
                self.lst_probs.insert(tk.END, f"{name}: {prob:>6.2f}%")
            
            top_char, top_prob = results[0]
            self.lbl_top.config(text=f"{top_char} ({top_prob:.1f}%)")
            
        except Exception:
            pass 

if __name__ == "__main__":
    root = tk.Tk()
    app = HandwritingApp(root)
    root.mainloop()