import tkinter as tk
from tkinter import ttk, messagebox

ESTACIONES = [
    "Talleres (L1)",
    "Cuauhtémoc (L1/L2)",
    "Félix U. Gómez (L1/L3)",
    "Exposición (L1)",
    "Sendero (L2)",
    "General Ignacio Zaragoza (L2/L3)",
    "Hospital Metropolitano (L3)",
]

# Coordenadas (x, y) de ejemplo para pintar un esquema en el Canvas
COORDENADAS = {
    "Talleres (L1)": (60, 120),
    "Cuauhtémoc (L1/L2)": (180, 120),
    "Félix U. Gómez (L1/L3)": (300, 120),
    "Exposición (L1)": (430, 120),
    "Sendero (L2)": (180, 40),
    "General Ignacio Zaragoza (L2/L3)": (180, 220),
    "Hospital Metropolitano (L3)": (360, 220),
}

def calcular_ruta_demo(origen, destino, evitar_escaleras, hora_punta):
    # Aquí conectarías tu algoritmo A* real
    camino = [origen, "Cuauhtémoc (L1/L2)", destino]
    coste = len(camino) * (3.5 if hora_punta else 2.5) + (1.5 if evitar_escaleras else 0.0)
    return camino, coste

def dibujar_red(canvas, ruta_resaltada=None):
    canvas.delete("all")
    # Dibujar líneas base: L1 (amarillo/dorado), L2 (verde), L3 (rojo)
    canvas.create_line(60, 120, 430, 120, fill="#E6B800", width=5)   # L1
    canvas.create_line(180, 40, 180, 220, fill="#2E8B57", width=5)   # L2
    canvas.create_line(180, 220, 300, 120, fill="#D62828", width=5)  # L3 tramo 1
    canvas.create_line(300, 120, 360, 220, fill="#D62828", width=5)  # L3 tramo 2

    # Resaltar ruta óptima si existe
    if ruta_resaltada and len(ruta_resaltada) > 1:
        for i in range(len(ruta_resaltada) - 1):
            x1, y1 = COORDENADAS[ruta_resaltada[i]]
            x2, y2 = COORDENADAS[ruta_resaltada[i + 1]]
            canvas.create_line(x1, y1, x2, y2, fill="#0055FF", width=9)

    # Dibujar nodos y etiquetas
    for nombre, (x, y) in COORDENADAS.items():
        r = 7 if ruta_resaltada and nombre in ruta_resaltada else 5
        color = "#0055FF" if ruta_resaltada and nombre in ruta_resaltada else "white"
        canvas.create_oval(x - r, y - r, x + r, y + r, fill=color, outline="black", width=2)
        canvas.create_text(x, y - 14, text=nombre.split(" (")[0], font=("Arial", 8, "bold"))

def al_pulsar_calcular():
    origen = combo_origen.get()
    destino = combo_destino.get()
    if origen == destino:
        messagebox.showwarning("Aviso", "Selecciona dos estaciones diferentes.")
        return

    camino, coste = calcular_ruta_demo(origen, destino, var_escaleras.get(), var_punta.get())
    dibujar_red(canvas, camino)
    lbl_resultado.config(text=f"Coste estimado: {coste:.1f} min\nRuta: {' → '.join(camino)}")

# Ventana principal
root = tk.Tk()
root.title("Metrorrey - Ruta Óptima A* (Tkinter)")
root.geometry("760x380")

panel_izq = ttk.Frame(root, padding=15)
panel_izq.pack(side="left", fill="y")

ttk.Label(panel_izq, text="Estación de origen:").pack(anchor="w")
combo_origen = ttk.Combobox(panel_izq, values=ESTACIONES, state="readonly", width=28)
combo_origen.current(0)
combo_origen.pack(pady=(2, 10))

ttk.Label(panel_izq, text="Estación de destino:").pack(anchor="w")
combo_destino = ttk.Combobox(panel_izq, values=ESTACIONES, state="readonly", width=28)
combo_destino.current(6)
combo_destino.pack(pady=(2, 10))

var_escaleras = tk.BooleanVar()
var_punta = tk.BooleanVar()
ttk.Checkbutton(panel_izq, text="Evitar escaleras", variable=var_escaleras).pack(anchor="w")
ttk.Checkbutton(panel_izq, text="Hora punta", variable=var_punta).pack(anchor="w", pady=(0, 12))

ttk.Button(panel_izq, text="Calcular ruta óptima", command=al_pulsar_calcular).pack(fill="x", pady=5)

lbl_resultado = ttk.Label(panel_izq, text="Pulsa calcular para ver el trayecto.", wraplength=220, justify="left")
lbl_resultado.pack(anchor="w", pady=(12, 0))

panel_der = ttk.Frame(root, padding=10)
panel_der.pack(side="right", fill="both", expand=True)

canvas = tk.Canvas(panel_der, bg="#F8F9FA", highlightthickness=1, highlightbackground="#CCC")
canvas.pack(fill="both", expand=True)
dibujar_red(canvas)

root.mainloop()