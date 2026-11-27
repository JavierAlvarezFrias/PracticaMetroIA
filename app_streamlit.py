import matplotlib.pyplot as plt
import streamlit as st
from a_estrella import (
    ESTACIONES_META,
    GRAFO,
    LINEA_1_ORDEN,
    LINEA_2_ORDEN,
    LINEA_3_ORDEN,
    TRAMOS_INTERMEDIOS,
    TRANSBORDOS_OFICIALES,
    calcular_ruta_a_estrella,
    obtener_estaciones,
)

PESO_TRANSBORDO_PREDETERMINADO = 2.0
FIG_ANCHO = 10.5
FIG_ALTO = 6.8
FIG_DPI = 200
MAPA_ANCHO_PX = 760

FACTORES_DIA_SEMANA = {
    "Lunes": 1.05,
    "Martes": 1.05,
    "Miércoles": 1.08,
    "Jueves": 1.10,
    "Viernes": 1.15,
    "Sábado": 0.98,
    "Domingo": 0.95,
}

FRANJAS_HORARIAS = {
    "06:00 - 09:30": 1.15,
    "09:31 - 13:30": 1.00,
    "13:31 - 17:00": 1.05,
    "17:01 - 20:30": 1.15,
    "20:31 - 23:30": 0.95,
}

st.set_page_config(page_title="Metrorrey - Ruta Óptima A*", layout="wide")


def _puntos_tramo(a: str, b: str) -> tuple[list[float], list[float]]:
    """Devuelve (xs, ys) de un tramo pasando por sus puntos intermedios si existen."""
    x1, y1 = ESTACIONES_META[a]["coords"]
    x2, y2 = ESTACIONES_META[b]["coords"]

    if (a, b) in TRAMOS_INTERMEDIOS:
        intermedios = TRAMOS_INTERMEDIOS[(a, b)]
    elif (b, a) in TRAMOS_INTERMEDIOS:
        intermedios = list(reversed(TRAMOS_INTERMEDIOS[(b, a)]))
    else:
        intermedios = []

    xs = [x1] + [p[0] for p in intermedios] + [x2]
    ys = [y1] + [p[1] for p in intermedios] + [y2]
    return xs, ys


def dibujar_mapa(camino_resaltado: list[str] | None = None):
    fig, ax = plt.subplots(figsize=(FIG_ANCHO, FIG_ALTO), dpi=FIG_DPI)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")

    def trazar_linea(orden: list[str], color: str, etiqueta: str):
        xs = [ESTACIONES_META[e]["coords"][0] for e in orden]
        ys = [ESTACIONES_META[e]["coords"][1] for e in orden]
        ax.plot(
            xs,
            ys,
            color=color,
            linewidth=5.5,
            solid_capstyle="round",
            solid_joinstyle="round",
            label=etiqueta,
            zorder=2,
        )

    trazar_linea(LINEA_1_ORDEN, "#F5B800", "Línea 1 (Amarilla)")
    trazar_linea(LINEA_2_ORDEN, "#16A34A", "Línea 2 (Verde)")
    trazar_linea(LINEA_3_ORDEN, "#EF4444", "Línea 3 (Roja)")

    ax.plot([], [], color="#2563EB", linewidth=10, alpha=0.45, label="Ruta óptima A*")

    camino = camino_resaltado or []
    if len(camino) > 1:
        for i in range(len(camino) - 1):
            a, b = camino[i], camino[i + 1]
            vecinos_a = {ar["vecino"] for ar in GRAFO.get(a, [])}
            if b in vecinos_a:
                xs_t, ys_t = _puntos_tramo(a, b)
                ax.plot(
                    xs_t,
                    ys_t,
                    color="#2563EB",
                    linewidth=10,
                    alpha=0.45,
                    solid_capstyle="round",
                    solid_joinstyle="round",
                    zorder=3,
                )

    for est, info in ESTACIONES_META.items():
        x, y = info["coords"]
        es_trans = est in TRANSBORDOS_OFICIALES

        ax.scatter(
            x,
            y,
            s=130 if es_trans else 65,
            facecolor="#FFFFFF",
            edgecolor="#111827",
            linewidth=2.4 if es_trans else 1.4,
            zorder=5,
        )

        dx, dy = 0.0, 0.16
        ha = "center"
        if est in LINEA_2_ORDEN and est not in {"Cuauhtémoc", "General Ignacio Zaragoza"}:
            dx = -0.18
            dy = 0.0
            ha = "right"
        elif est in {"Penitenciaría", "Alfonso Reyes", "Mitras", "Simón Bolívar", "Hospital"}:
            dx = -0.18
            dy = 0.0
            ha = "right"
        elif est in {"Edison", "Central", "Del Golfo"}:
            dx = 0.0
            dy = -0.34
            ha = "center"
        elif est == "Parque Fundidora":
            dx = 0.0
            dy = 0.22
            ha = "center"
        elif est == "Exposición":
            dx = 0.0
            dy = -0.34
            ha = "center"
        elif est == "Lerdo de Tejada":
            dx = 0.0
            dy = 0.20
            ha = "center"
        elif est == "Y Griega":
            dx = 0.22
            dy = 0.0
            ha = "left"
        elif est == "Cuauhtémoc":
            dx = -0.20
            dy = -0.45
            ha = "right"
        elif est == "Félix U. Gómez":
            dx = 0.15
            dy = -0.45
            ha = "left"
        elif est == "General Ignacio Zaragoza":
            dx = 0.25
            dy = -0.35
            ha = "left"
        elif est in {
            "Santa Lucía",
            "Colonia Obrera",
            "Metalúrgicos",
            "Moderna",
            "Ruiz Cortines",
            "Los Ángeles",
            "Hospital Metropolitano",
        }:
            dx = 0.18
            dy = 0.0
            ha = "left"

        ax.text(
            x + dx,
            y + dy,
            est,
            fontsize=8.5,
            ha=ha,
            va="center" if ha in {"left", "right"} else "bottom",
            color="#111827",
            fontweight="bold" if es_trans else "normal",
            zorder=6,
        )

    ax.set_xlim(-1.2, 11.8)
    ax.set_ylim(0.2, 10.4)
    ax.axis("off")
    fig.subplots_adjust(left=0.02, right=0.98, top=0.96, bottom=0.06)
    ax.legend(
        loc="lower left",
        bbox_to_anchor=(0.01, 0.01),
        frameon=True,
        facecolor="#FFFFFF",
        edgecolor="#CBD5E1",
        fontsize=10,
    )
    return fig


def mostrar_mapa(camino_resaltado: list[str] | None = None):
    fig_mapa = dibujar_mapa(camino_resaltado)
    st.pyplot(fig_mapa, clear_figure=True, width=MAPA_ANCHO_PX)
    plt.close(fig_mapa)


estaciones = obtener_estaciones()

st.title("Plano Metrorrey (Líneas 1, 2 y 3) — Búsqueda A*")

with st.sidebar:
    st.header("Seleccionar trayecto")
    origen = st.selectbox("Origen", estaciones, index=estaciones.index("Cuauhtémoc"))
    destino = st.selectbox("Destino", estaciones, index=estaciones.index("Hospital Metropolitano"))

    st.subheader("Criterios")
    evitar_escaleras = st.checkbox("Evitar escaleras")
    dia_semana = st.selectbox(
        "Día de la semana",
        ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"],
    )
    franja_horaria = st.selectbox(
        "Franja horaria",
        list(FRANJAS_HORARIAS.keys()),
    )
    clima = st.selectbox("Clima", ["Normal", "Lluvia / Mal tiempo"])

    calcular = st.button("Calcular ruta óptima", type="primary", use_container_width=True)

if "resultado_ruta" not in st.session_state:
    st.session_state.resultado_ruta = None
if "trayecto_calculado" not in st.session_state:
    st.session_state.trayecto_calculado = None

if calcular:
    if origen == destino:
        st.warning("Elige un origen y un destino distintos.")
    else:
        factor_dia = FACTORES_DIA_SEMANA[dia_semana]
        factor_franja = FRANJAS_HORARIAS[franja_horaria]
        factor_total = factor_dia * factor_franja
        hora_compat = "Hora punta" if factor_franja >= 1.15 else "Normal / Valle"

        res = calcular_ruta_a_estrella(
            origen,
            destino,
            {
                "peso_transbordo": PESO_TRANSBORDO_PREDETERMINADO,
                "evitar_escaleras": evitar_escaleras,
                "dia_semana": dia_semana,
                "factor_dia": factor_dia,
                "franja_horaria": franja_horaria,
                "factor_franja": factor_franja,
                "hora_dia": hora_compat,
                "factor_hora": factor_franja,
                "clima": clima,
            },
        )
        if not res.get("aplicado_factores_tiempo", False):
            res["coste"] = round(res["coste"] * factor_total, 2)

        st.session_state.resultado_ruta = res
        st.session_state.trayecto_calculado = (origen, destino)

col_izq, col_der = st.columns([1, 1.55], gap="medium")
res_actual = st.session_state.resultado_ruta
trayecto_actual = st.session_state.trayecto_calculado

if res_actual and trayecto_actual and trayecto_actual[0] != trayecto_actual[1]:
    with col_izq:
        st.subheader("Resultado")
        c1, c2, c3 = st.columns(3)
        c1.metric("Tiempo", f"{res_actual['coste']:.1f}", delta="min", delta_color="off")
        c2.metric("Paradas", len(res_actual["camino"]))
        c3.metric("Transbordos", res_actual["transbordos"])

        st.caption(f"Nodos explorados por A*: {res_actual['nodos_explorados']}")
        st.write("**Camino calculado:**")
        with st.container(height=280):
            for idx, est in enumerate(res_actual["camino"], start=1):
                extra = " [Transbordo]" if est in res_actual.get("eventos_transbordo", set()) else ""
                st.write(f"{idx}. **{est}**{extra}")

    with col_der:
        mostrar_mapa(res_actual["camino"])
else:
    with col_izq:
        st.info("Selecciona origen y destino y pulsa **Calcular ruta óptima**.")
    with col_der:
        mostrar_mapa()