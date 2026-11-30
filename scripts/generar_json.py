import csv
import json
import math
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
RAW = BASE / "data" / "raw"
SALIDA = BASE / "data" / "red_metrorrey.json"


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    radio_tierra_km = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2.0 * radio_tierra_km * math.asin(math.sqrt(a))


def main() -> None:
    # 1. Cargar JSON base (conserva lineas, transbordos, subterranea, x, y)
    with open(RAW / "red_metrorrey_base.json", "r", encoding="utf-8") as f:
        red = json.load(f)

    # 2. Corregir orden real de la L3 (Metalúrgicos va antes que Col. Moderna)
    red["lineas"]["L3"] = [
        "General I. Zaragoza",
        "Santa Lucía",
        "Col. Obrera",
        "Félix U. Gómez",
        "Metalúrgicos",
        "Col. Moderna",
        "Ruiz Cortines",
        "Los Ángeles",
        "Hospital Metropolitano",
    ]
    # Intercambiar sus coordenadas y esquemáticas del JSON antiguo para que el dibujo no cruce
    y_mod = red["estaciones"]["Col. Moderna"]["y"]
    y_met = red["estaciones"]["Metalúrgicos"]["y"]
    if y_mod > y_met:
        red["estaciones"]["Col. Moderna"]["y"] = y_met
        red["estaciones"]["Metalúrgicos"]["y"] = y_mod

    # 3. Cargar parámetros globales de Metrorrey
    parametros = {}
    with open(RAW / "parametros.csv", "r", encoding="utf-8-sig") as f:
        for fila in csv.DictReader(f):
            clave = fila["clave"].strip()
            parametros[clave] = float(fila["valor"].strip())
    red["parametros"] = parametros

    # 4. Inyectar lat, lon y accesible en cada una de las 38 estaciones
    with open(RAW / "estaciones_extra.csv", "r", encoding="utf-8-sig") as f:
        for fila in csv.DictReader(f):
            nombre = fila["nombre"].strip()
            if nombre not in red["estaciones"]:
                raise ValueError(f"Estación no encontrada en el JSON base: {nombre}")
            est = red["estaciones"][nombre]
            est["lat"] = round(float(fila["lat"].strip()), 6)
            est["lon"] = round(float(fila["lon"].strip()), 6)
            col_acc = "accesible" if "accesible" in fila else "ascensor"
            est["accesible"] = fila[col_acc].strip().lower() == "true"

    # 5. Cargar tramos, blindar distancia >= Haversine y calcular tiempo_base_min
    velocidad = parametros.get("velocidad_marcha_kmh", parametros["velocidad_comercial_kmh"])
    t_parada = parametros.get("tiempo_parada_estacion_min", 0.0)
    tramos = []

    with open(RAW / "tramos.csv", "r", encoding="utf-8-sig") as f:
        for fila in csv.DictReader(f):
            linea = fila["linea"].strip()
            origen = fila["origen"].strip()
            destino = fila["destino"].strip()
            dist_csv = float(fila["distancia_km"].strip())

            e_o = red["estaciones"][origen]
            e_d = red["estaciones"][destino]
            dist_hav = haversine_km(e_o["lat"], e_o["lon"], e_d["lat"], e_d["lon"])

            dist_final = round(max(dist_csv, dist_hav), 3)
            tiempo_min = round((dist_final / velocidad) * 60.0 + t_parada, 2)

            tramos.append({
                "linea": linea,
                "origen": origen,
                "destino": destino,
                "distancia_km": dist_final,
                "tiempo_base_min": tiempo_min,
            })

    red["tramos"] = tramos

    # 6. Validaciones de integridad antes de escribir el archivo definitivo
    assert len(red["estaciones"]) == 38, "Debe haber 38 estaciones"
    assert len(red["tramos"]) == 38, "Debe haber 38 tramos"
    for nombre, info in red["estaciones"].items():
        assert "lat" in info and "lon" in info, f"Faltan coordenadas GPS en {nombre}"
        assert "subterranea" in info and "accesible" in info, f"Faltan flags en {nombre}"

    with open(SALIDA, "w", encoding="utf-8") as f:
        json.dump(red, f, indent=2, ensure_ascii=False)

    # Resumen por consola para comprobar que todo cuadra
    n_acc = sum(1 for e in red["estaciones"].values() if e["accesible"])
    n_sub = sum(1 for e in red["estaciones"].values() if e["subterranea"])
    print(f"OK -> {SALIDA}")
    print(f"Estaciones: {len(red['estaciones'])} | Accesibles: {n_acc} | Subterráneas: {n_sub}")
    for lin in ("L1", "L2", "L3"):
        t_lin = [t for t in tramos if t["linea"] == lin]
        km = sum(t["distancia_km"] for t in t_lin)
        mins = sum(t["tiempo_base_min"] for t in t_lin)
        print(f"  {lin}: {len(t_lin)} tramos | {km:.2f} km | {mins:.1f} min estimados")


if __name__ == "__main__":
    main()