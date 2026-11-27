import streamlit as st

from src.a_estrella import buscar_ruta
from src.dibujo_mapa import crear_figura


def mostrar_interfaz(red):
    st.set_page_config(page_title="Metrorrey - Ruta A*", layout="wide")
    st.title("Metrorrey - Buscador de Ruta Optima (A*)")

    estaciones = sorted(red["estaciones"].keys())

    col_controles, col_mapa = st.columns([1, 2])

    with col_controles:
        origen = st.selectbox("Estacion origen", estaciones, index=0)
        indice_destino = estaciones.index("Hospital Metropolitano") if "Hospital Metropolitano" in estaciones else 1
        destino = st.selectbox("Estacion destino", estaciones, index=indice_destino)

        hora_punta = st.checkbox("Hora punta (+35% tiempo)", value=False)
        evitar_sub = st.checkbox("Evitar estaciones subterraneas", value=False)
        extra_tb = st.number_input(
            "Penalizacion extra transbordo (min)",
            min_value=0.0,
            max_value=15.0,
            value=0.0,
            step=0.5,
        )

        resultado = buscar_ruta(
            red,
            origen,
            destino,
            hora_punta=hora_punta,
            extra_transbordo=extra_tb,
            evitar_subterraneas=evitar_sub,
        )

        st.write(f"**Coste total g(n):** {resultado['coste_total']} min")
        st.write(f"**Nodos vistos:** {resultado['nodos_vistos']}")

        st.subheader("Pasos del recorrido")
        for paso in resultado["pasos"]:
            st.write(f"- {paso}")

    with col_mapa:
        fig = crear_figura(red, resultado["estados"])
        st.pyplot(fig)