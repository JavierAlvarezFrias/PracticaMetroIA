import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import streamlit as st

from a_estrella import ESTACIONES, LINEAS, TRANSBORDOS, calcular_ruta_a_estrella, obtener_estaciones

FIG_SIZE = (10.5, 7.2)
FIG_DPI = 200
MAPA_ANCHO_PX = 780

FRANJAS_HORARIAS = {
    "06:00 - 09:30 (Hora punta)": True,
    "09:31 - 13:30 (Hora valle)": False,
    "13:31 - 17:00 (Hora valle)": False,
    "17:01 - 20:30 (Hora punta)": True,
    "20:31 - 23:30 (Hora valle)": False,
}

POS_ETIQUETAS = {
    "Cuauhtémoc": (-14, -14, "right"),
    "Félix U. Gómez": (14, -14, "left"),
    "General I. Zaragoza": (-14, 16, "right"),
}

st.set_page_config(page_title="Metrorrey - Ruta Óptima A*", layout="wide", initial_sidebar_state="expanded")


def _color_estacion(info: dict) -> str:
    if info["subterranea"] and info["accesible"]:
        return "#8B5CF6"
    if info["subterranea"]:
        return "#4B5563"
    if info["accesible"]:
        return "#38BDF8"
    return "#FFFFFF"


def _offset_etiqueta(est: str) -> tuple[float, float, str]:
    if est in POS_ETIQUETAS:
        return POS_ETIQUETAS[est]
    if est in LINEAS["L2"] or est in {"Talleres", "San Bernabé", "Unidad Modelo", "Aztlán", "Penitenciaría", "Alfonso Reyes", "Mitras", "Simón Bolívar"}:
        return (-12, 0, "right")
    if est in {"Hospital", "Edison", "Central", "Del Golfo", "Parque Fundidora", "Y Griega", "Eloy Cavazos", "Lerdo de Tejada", "Exposición"}:
        return (0, 18, "center")
    return (12, 0, "left")


def mostrar_mapa(camino: list[str] | None = None):
    fig, ax = plt.subplots(figsize=FIG_SIZE, dpi=FIG_DPI)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")

    colores_linea = {"L1": "#F5B800", "L2": "#16A34A", "L3": "#EF4444"}
    for linea, estaciones_linea in LINEAS.items():
        ax.plot(
            [ESTACIONES[e]["x"] for e in estaciones_linea],
            [ESTACIONES[e]["y"] for e in estaciones_linea],
            color=colores_linea[linea],
            linewidth=5.5,
            solid_capstyle="round",
            solid_joinstyle="round",
            zorder=2,
        )

    if camino and len(camino) > 1:
        ax.plot(
            [ESTACIONES[e]["x"] for e in camino],
            [ESTACIONES[e]["y"] for e in camino],
            color="#2563EB",
            linewidth=11,
            alpha=0.45,
            solid_capstyle="round",
            solid_joinstyle="round",
            zorder=3,
        )

    for est, info in ESTACIONES.items():
        es_trans = est in TRANSBORDOS
        ax.scatter(
            info["x"],
            info["y"],
            s=145 if es_trans else 75,
            facecolor=_color_estacion(info),
            edgecolor="#111827",
            linewidth=2.5 if es_trans else 1.4,
            zorder=5,
        )
        dx, dy, ha = _offset_etiqueta(est)
        ax.text(
            info["x"] + dx,
            info["y"] + dy,
            est,
            fontsize=8.2,
            ha=ha,
            va="center",
            color="#111827",
            fontweight="bold" if es_trans else "normal",
            zorder=6,
        )

    ax.set_xlim(220, 1020)
    ax.set_ylim(170, 840)
    ax.invert_yaxis()
    ax.axis("off")

    leyenda = [
        Line2D([0], [0], color="#F5B800", lw=4, label="Línea 1 (Amarilla)"),
        Line2D([0], [0], color="#16A34A", lw=4, label="Línea 2 (Verde)"),
        Line2D([0], [0], color="#EF4444", lw=4, label="Línea 3 (Roja)"),
        Line2D([0], [0], color="#2563EB", lw=7, alpha=0.45, label="Ruta óptima A*"),
        Line2D([0], [0], marker="o", color="w", label="Normal (Elevada)", markerfacecolor="#FFFFFF", markeredgecolor="#111827", markersize=8),
        Line2D([0], [0], marker="o", color="w", label="Accesible (Elevada)", markerfacecolor="#38BDF8", markeredgecolor="#111827", markersize=8),
        Line2D([0], [0], marker="o", color="w", label="Subterránea", markerfacecolor="#4B5563", markeredgecolor="#111827", markersize=8),
        Line2D([0], [0], marker="o", color="w", label="Subterránea + Accesible", markerfacecolor="#8B5CF6", markeredgecolor="#111827", markersize=8),
    ]
    ax.legend(handles=leyenda, loc="lower left", frameon=True, facecolor="#FFFFFF", edgecolor="#CBD5E1", fontsize=8.5)
    fig.subplots_adjust(left=0.02, right=0.98, top=0.97, bottom=0.03)
    st.pyplot(fig, clear_figure=True, width=MAPA_ANCHO_PX)
    plt.close(fig)


estaciones = obtener_estaciones()
st.title("Plano Metrorrey (Líneas 1, 2 y 3) — Búsqueda A*")

with st.sidebar:
    st.header("Seleccionar trayecto")
    origen = st.selectbox("Origen", estaciones, index=estaciones.index("Cuauhtémoc"))
    destino = st.selectbox("Destino", estaciones, index=estaciones.index("Hospital Metropolitano"))

    st.subheader("Criterios")
    franja = st.selectbox("Franja horaria", list(FRANJAS_HORARIAS.keys()))
    clima = st.selectbox("Clima", ["Normal", "Lluvia / Mal tiempo"])
    evitar_sub = st.checkbox("Evitar estaciones subterráneas")
    mov_red = st.checkbox("Ruta accesible (movilidad reducida)")
    calcular = st.button("Calcular ruta óptima", type="primary", use_container_width=True)

st.session_state.setdefault("resultado_ruta", None)
st.session_state.setdefault("trayecto_calculado", None)

if calcular:
    if origen == destino:
        st.warning("Elige un origen y un destino distintos.")
    else:
        st.session_state.resultado_ruta = calcular_ruta_a_estrella(
            origen,
            destino,
            {
                "es_hora_punta": FRANJAS_HORARIAS[franja],
                "clima": clima,
                "evitar_subterraneas": evitar_sub,
                "movilidad_reducida": mov_red,
            },
        )
        st.session_state.trayecto_calculado = (origen, destino)

col_izq, col_der = st.columns([1, 1.55], gap="medium")
res = st.session_state.resultado_ruta
trayecto = st.session_state.trayecto_calculado

if res and trayecto and trayecto[0] != trayecto[1]:
    with col_izq:
        st.subheader("Resultado")
        if res.get("origen_efectivo") != trayecto[0]:
            st.info(f"Origen adaptado por accesibilidad: **{trayecto[0]}** → **{res['origen_efectivo']}**")
        if res.get("destino_efectivo") != trayecto[1]:
            st.info(f"Destino adaptado por accesibilidad: **{trayecto[1]}** → **{res['destino_efectivo']}**")

        if res.get("origen_efectivo") == res.get("destino_efectivo"):
            st.warning(f"Ambos extremos convergen en la estación accesible más cercana: **{res['origen_efectivo']}**.")
        else:
            c1, c2, c3 = st.columns(3)
            c1.metric("Tiempo est.", f"{res['tiempo_real']:.1f}", delta="min", delta_color="off")
            c2.metric("Paradas", len(res["camino"]))
            c3.metric("Transbordos", res["transbordos"])

            st.caption(f"Nodos explorados por A*: {res['nodos_explorados']}")
            st.write("**Camino calculado:**")
            with st.container(height=300):
                for idx, est in enumerate(res["camino"], start=1):
                    tags = [t for cond, t in [(est in res.get("eventos_transbordo", set()), "Transbordo"), (ESTACIONES[est]["subterranea"], "Subterránea"), (ESTACIONES[est]["accesible"], "Accesible")] if cond]
                    st.write(f"{idx}. **{est}**" + (f" `[{', '.join(tags)}]`" if tags else ""))
    with col_der:
        mostrar_mapa(res["camino"])
else:
    with col_izq:
        st.info("Selecciona origen y destino y pulsa **Calcular ruta óptima**.")
    with col_der:
        mostrar_mapa()