import tkinter as tk
from tkinter import filedialog
from PIL import Image, ImageTk
import os
from datetime import datetime


buchstabe = "Z"
class ScrollableSnippingCropper:
    def __init__(self, root, file_path):
        self.root = root
        self.root.title(f"Snipping Tool - {os.path.basename(file_path)}")
        
        self.output_dir = f"{buchstabe}"
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
        
        # Bild laden
        self.original_image = Image.open(file_path).convert("RGB")
        self.tk_image = ImageTk.PhotoImage(self.original_image)
        
        # Frame für Canvas und Scrollbars
        self.frame = tk.Frame(root)
        self.frame.pack(fill=tk.BOTH, expand=True)
        
        # Scrollbars
        self.vsb = tk.Scrollbar(self.frame, orient=tk.VERTICAL)
        self.hsb = tk.Scrollbar(self.frame, orient=tk.HORIZONTAL)
        self.vsb.pack(side=tk.RIGHT, fill=tk.Y)
        self.hsb.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Canvas mit Scroll-Anbindung
        self.canvas = tk.Canvas(self.frame, 
                                cursor="cross",
                                xscrollcommand=self.hsb.set,
                                yscrollcommand=self.vsb.set,
                                scrollregion=(0, 0, self.original_image.width, self.original_image.height))
        
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.vsb.config(command=self.canvas.yview)
        self.hsb.config(command=self.canvas.xview)
        
        # Bild auf Canvas platzieren
        self.canvas.create_image(0, 0, anchor="nw", image=self.tk_image)
        
        # Variablen
        self.start_x = None
        self.start_y = None
        self.rect_id = None
        
        # Bindings für Auswahl
        self.canvas.bind("<ButtonPress-1>", self.on_button_press)
        self.canvas.bind("<B1-Motion>", self.on_move_press)
        self.canvas.bind("<ButtonRelease-1>", self.on_button_release)
        
        # Bindings für Mausrad-Scrolling
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel) # Windows
        self.canvas.bind_all("<Shift-MouseWheel>", self._on_mousewheel_h)
        
        self.status = tk.Label(root, text="Scrollen möglich | Bereich ziehen -> 32x32", bd=1, relief=tk.SUNKEN, anchor=tk.W)
        self.status.pack(side=tk.BOTTOM, fill=tk.X)

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")

    def _on_mousewheel_h(self, event):
        self.canvas.xview_scroll(int(-1*(event.delta/120)), "units")

    def on_button_press(self, event):
        # canvasx/canvasy berechnen die echten Bildkoordinaten trotz Scrollen
        self.start_x = self.canvas.canvasx(event.x)
        self.start_y = self.canvas.canvasy(event.y)
        self.rect_id = self.canvas.create_rectangle(self.start_x, self.start_y, self.start_x, self.start_y, outline="yellow", width=2)

    def on_move_press(self, event):
        cur_x = self.canvas.canvasx(event.x)
        cur_y = self.canvas.canvasy(event.y)
        self.canvas.coords(self.rect_id, self.start_x, self.start_y, cur_x, cur_y)

    def on_button_release(self, event):
        end_x = self.canvas.canvasx(event.x)
        end_y = self.canvas.canvasy(event.y)
        
        left, top = min(self.start_x, end_x), min(self.start_y, end_y)
        right, bottom = max(self.start_x, end_x), max(self.start_y, end_y)
        
        if right - left > 1 and bottom - top > 1:
            crop = self.original_image.crop((left, top, right, bottom))
            scaled_crop = crop.resize((32, 32), Image.Resampling.LANCZOS)
            
            timestamp = datetime.now().strftime("%H%M%S_%f")
            filename = f"{buchstabe}_{timestamp}.png"
            scaled_crop.save(os.path.join(self.output_dir, filename))
            self.status.config(text=f"Gespeichert: {filename}")
        
        self.canvas.delete(self.rect_id)

def main():
    while True:
        root_temp = tk.Tk()
        root_temp.withdraw()
        file_path = filedialog.askopenfilename(
            title="Bild auswählen (Abbrechen zum Beenden)",
            filetypes=[("Bilder", "*.png *.jpg *.jpeg *.bmp *.gif")]
        )
        root_temp.destroy()
        
        if not file_path:
            break
            
        root = tk.Tk()
        # Fenstergröße auf z.B. 80% des Bildschirms begrenzen, damit es nicht "explodiert"
        root.geometry("1000x800") 
        app = ScrollableSnippingCropper(root, file_path)
        root.mainloop()

if __name__ == "__main__":
    main()