import sys
from pathlib import Path
from streamlit.web import cli as stcli


def main():
    ruta_interfaz = Path(__file__).resolve().parent / "interfaz.py"
    sys.argv = ["streamlit", "run", str(ruta_interfaz)]
    sys.exit(stcli.main())


if __name__ == "__main__":
    main()