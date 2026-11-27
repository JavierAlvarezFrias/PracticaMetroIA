import matplotlib.pyplot as plt

COLORES_LINEA = {
    "L1": "#F5A623",
    "L2": "#4CAF50",
    "L3": "#E53935",
}


def crear_figura(red, estados_ruta):
    fig, ax = plt.subplots(figsize=(8, 6), dpi=100)
    fig.patch.set_facecolor("#F7F5EE")
    ax.set_facecolor("#F7F5EE")

    # Dibujar las lineas
    for codigo_linea, estaciones in red["lineas"].items():
        xs = []
        ys = []
        for est in estaciones:
            info = red["estaciones"][est]
            xs.append(info["x"])
            ys.append(-info["y"])
        color = COLORES_LINEA.get(codigo_linea, "#333333")
        ax.plot(xs, ys, color=color, linewidth=3.0, alpha=0.7, label=codigo_linea)

    # Dibujar las estaciones
    for nombre, info in red["estaciones"].items():
        marcador = "s" if info["subterranea"] else "o"
        ax.scatter(
            info["x"],
            -info["y"],
            s=40,
            marker=marcador,
            color="#FFFFFF",
            edgecolors="#222222",
            linewidth=1.2,
            zorder=3,
        )
        ax.text(info["x"] + 5, -info["y"] + 4, nombre, fontsize=6.5, color="#222222", zorder=4)

    # Resaltar la ruta calculada
    if estados_ruta and len(estados_ruta) >= 2:
        xs_ruta = []
        ys_ruta = []
        for est, _ in estados_ruta:
            info = red["estaciones"][est]
            xs_ruta.append(info["x"])
            ys_ruta.append(-info["y"])

        ax.plot(
            xs_ruta,
            ys_ruta,
            color="#111111",
            linewidth=5.0,
            alpha=0.85,
            zorder=5,
            label="Ruta optima A*",
        )
        ax.scatter(
            [xs_ruta[0], xs_ruta[-1]],
            [ys_ruta[0], ys_ruta[-1]],
            s=85,
            color="#FFD600",
            edgecolors="#111111",
            linewidth=1.5,
            zorder=6,
        )

    ax.set_title("Metrorrey (Lineas 1, 2 y 3) - Ruta con A*")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.legend(loc="best", fontsize=8)
    fig.tight_layout()
    return fig