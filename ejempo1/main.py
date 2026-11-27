import os
import sys

from src.a_estrella import cargar_red
from src.interfaz import mostrar_interfaz


def main():
    carpeta_actual = os.path.dirname(os.path.abspath(__file__))
    ruta_json = os.path.join(carpeta_actual, "data", "red_metrorrey.json")
    red = cargar_red(ruta_json)
    mostrar_interfaz(red)


if __name__ == "__main__":
    # Si se ejecuta con `python main.py`, relanza con `streamlit run`
    if os.environ.get("STREAMLIT_RUN") != "1":
        os.environ["STREAMLIT_RUN"] = "1"
        from streamlit.web import cli as stcli

        sys.argv = ["streamlit", "run", os.path.abspath(__file__)]
        sys.exit(stcli.main())
    else:
        main()