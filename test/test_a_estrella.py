import sys
from pathlib import Path

# Añade la carpeta 'src' al path de Python para que encuentre el módulo
sys.path.append(str(Path(__file__).resolve().parent.parent / "src"))

from a_estrella import calcular_ruta_a_estrella, obtener_estaciones, heuristica


def test_origen_igual_destino():
    """Caso límite: La estación de origen y destino son la misma."""
    origen = "Universidad"
    destino = "Universidad"

    resultado = calcular_ruta_a_estrella(origen, destino)

    assert resultado is not None
    assert resultado["tiempo_real"] == 0.0
    assert resultado["camino"] == ["Universidad"]
    assert resultado["transbordos"] == 0
    assert resultado["nodos_explorados"] == 1


def test_trayecto_misma_linea():
    """Caso normal: Trayecto directo en la misma línea (Línea 2)."""
    origen = "Sendero"
    destino = "Universidad"

    resultado = calcular_ruta_a_estrella(origen, destino)

    assert resultado["camino"][0] == origen
    assert resultado["camino"][-1] == destino
    assert resultado["transbordos"] == 0
    assert resultado["tiempo_real"] > 0


def test_trayecto_con_transbordo_obligatorio():
    """Caso clave: Trayecto que cruza de Línea 1 a Línea 3 pasando por transbordo."""
    origen = "Talleres"
    destino = "Hospital Metropolitano"

    resultado = calcular_ruta_a_estrella(origen, destino)

    assert resultado["camino"][0] == origen
    assert resultado["camino"][-1] == destino
    assert resultado["transbordos"] > 0
    # Comprobar que pasa por al menos un punto de transbordo oficial
    transbordos_oficiales = {"Cuauhtémoc", "General I. Zaragoza", "Félix U. Gómez"}
    pasa_transbordo = any(est in transbordos_oficiales for est in resultado["camino"])
    assert pasa_transbordo, "El trayecto entre líneas debe pasar por un transbordo oficial"


def test_criterios_adicionales_hora_punta_y_clima():
    """Validar que los modificadores (hora punta y lluvia) incrementan el coste."""
    origen = "Sendero"
    destino = "Universidad"

    res_normal = calcular_ruta_a_estrella(origen, destino, {"es_hora_punta": False, "clima": "Normal"})
    res_especial = calcular_ruta_a_estrella(origen, destino, {"es_hora_punta": True, "clima": "Lluvia / Mal tiempo"})

    assert res_especial["tiempo_real"] > res_normal[
        "tiempo_real"], "La hora punta y la lluvia deben aumentar el tiempo estimado"


def test_comparativa_rendimiento_a_estrella_vs_dijkstra():
    """Prueba empírica de eficiencia: A* expande menos o igual nodos que Dijkstra h(n)=0."""
    origen = "Talleres"
    destino = "Exposición"

    # 1. Ejecución con A* estándar (heurística activa)
    res_a_estrella = calcular_ruta_a_estrella(origen, destino)

    # 2. Simulación de Dijkstra forzando la heurística a 0 temporalmente
    # (Modificamos temporalmente la función heurística para que devuelva 0)
    import a_estrella
    heuristica_original = a_estrella.heuristica
    a_estrella.heuristica = lambda a, b: 0.0

    res_dijkstra = calcular_ruta_a_estrella(origen, destino)

    # Restaurar la heurística original
    a_estrella.heuristica = heuristica_original

    # A* debe ser igual o más eficiente en nodos explorados
    assert res_a_estrella["nodos_explorados"] <= res_dijkstra["nodos_explorados"], \
        "El algoritmo A* debe explorar menos o igual número de nodos que Dijkstra"