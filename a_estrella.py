import heapq
import math

ESTACIONES_META = {
    # --- LÍNEA 1 (AMARILLA): Talleres -> Exposición ---
    "Talleres": {"coords": (1.0, 9.2), "linea": "L1", "transbordo": False},
    "San Bernabé": {"coords": (1.5, 8.7), "linea": "L1", "transbordo": False},
    "Unidad Modelo": {"coords": (2.0, 8.2), "linea": "L1", "transbordo": False},
    "Aztlán": {"coords": (2.5, 7.7), "linea": "L1", "transbordo": False},
    "Penitenciaría": {"coords": (2.8, 7.2), "linea": "L1", "transbordo": False},
    "Alfonso Reyes": {"coords": (2.8, 6.4), "linea": "L1", "transbordo": False},
    "Mitras": {"coords": (2.8, 5.6), "linea": "L1", "transbordo": False},
    "Simón Bolívar": {"coords": (2.8, 4.8), "linea": "L1", "transbordo": False},
    "Hospital": {"coords": (2.8, 3.4), "linea": "L1", "transbordo": False},
    "Edison": {"coords": (3.6, 3.4), "linea": "L1", "transbordo": False},
    "Central": {"coords": (4.4, 3.4), "linea": "L1", "transbordo": False},
    "Cuauhtémoc": {"coords": (5.2, 3.4), "linea": "L1/L2", "transbordo": True},
    "Del Golfo": {"coords": (6.0, 3.4), "linea": "L1", "transbordo": False},
    "Félix U. Gómez": {"coords": (6.8, 3.4), "linea": "L1/L3", "transbordo": True},
    "Parque Fundidora": {"coords": (7.6, 3.4), "linea": "L1", "transbordo": False},
    "Y Griega": {"coords": (8.4, 3.4), "linea": "L1", "transbordo": False},
    "Eloy Cavazos": {"coords": (9.0, 2.7), "linea": "L1", "transbordo": False},
    "Lerdo de Tejada": {"coords": (9.7, 2.5), "linea": "L1", "transbordo": False},
    "Exposición": {"coords": (10.5, 2.5), "linea": "L1", "transbordo": False},

    # --- LÍNEA 2 (VERDE): Sendero -> General Ignacio Zaragoza ---
    "Sendero": {"coords": (5.2, 9.6), "linea": "L2", "transbordo": False},
    "Santiago Tapia": {"coords": (5.2, 8.9), "linea": "L2", "transbordo": False},
    "San Nicolás": {"coords": (5.2, 8.2), "linea": "L2", "transbordo": False},
    "Anáhuac": {"coords": (5.2, 7.4), "linea": "L2", "transbordo": False},
    "Universidad": {"coords": (5.2, 6.6), "linea": "L2", "transbordo": False},
    "Niños Héroes": {"coords": (5.2, 5.8), "linea": "L2", "transbordo": False},
    "Regina": {"coords": (5.2, 5.0), "linea": "L2", "transbordo": False},
    "General Anaya": {"coords": (5.2, 4.2), "linea": "L2", "transbordo": False},
    "Alameda": {"coords": (5.2, 2.6), "linea": "L2", "transbordo": False},
    "Fundadores": {"coords": (5.2, 1.9), "linea": "L2", "transbordo": False},
    "Padre Mier": {"coords": (5.2, 1.3), "linea": "L2", "transbordo": False},
    "General Ignacio Zaragoza": {"coords": (6.0, 1.0), "linea": "L2/L3", "transbordo": True},

    # --- LÍNEA 3 (ROJA): General Ignacio Zaragoza -> Hospital Metropolitano ---
    "Santa Lucía": {"coords": (6.5, 1.6), "linea": "L3", "transbordo": False},
    "Colonia Obrera": {"coords": (6.8, 2.4), "linea": "L3", "transbordo": False},
    "Metalúrgicos": {"coords": (6.8, 4.2), "linea": "L3", "transbordo": False},
    "Moderna": {"coords": (7.3, 4.8), "linea": "L3", "transbordo": False},
    "Ruiz Cortines": {"coords": (7.8, 5.4), "linea": "L3", "transbordo": False},
    "Los Ángeles": {"coords": (8.3, 6.0), "linea": "L3", "transbordo": False},
    "Hospital Metropolitano": {"coords": (8.9, 6.6), "linea": "L3", "transbordo": False},
}

LINEA_1_ORDEN = [
    "Talleres", "San Bernabé", "Unidad Modelo", "Aztlán", "Penitenciaría",
    "Alfonso Reyes", "Mitras", "Simón Bolívar", "Hospital", "Edison",
    "Central", "Cuauhtémoc", "Del Golfo", "Félix U. Gómez", "Parque Fundidora",
    "Y Griega", "Eloy Cavazos", "Lerdo de Tejada", "Exposición",
]

LINEA_2_ORDEN = [
    "Sendero", "Santiago Tapia", "San Nicolás", "Anáhuac", "Universidad",
    "Niños Héroes", "Regina", "General Anaya", "Cuauhtémoc", "Alameda",
    "Fundadores", "Padre Mier", "General Ignacio Zaragoza",
]

LINEA_3_ORDEN = [
    "General Ignacio Zaragoza", "Santa Lucía", "Colonia Obrera",
    "Félix U. Gómez", "Metalúrgicos", "Moderna", "Ruiz Cortines",
    "Los Ángeles", "Hospital Metropolitano",
]

TRANSBORDOS_OFICIALES = {
    "Cuauhtémoc",
    "General Ignacio Zaragoza",
    "Félix U. Gómez",
}

TRAMOS_CON_ESCALERAS = {
    ("Del Golfo", "Félix U. Gómez"),
    ("Félix U. Gómez", "Del Golfo"),
    ("Félix U. Gómez", "Parque Fundidora"),
    ("Parque Fundidora", "Félix U. Gómez"),
    ("Colonia Obrera", "Félix U. Gómez"),
    ("Félix U. Gómez", "Colonia Obrera"),
    ("Félix U. Gómez", "Metalúrgicos"),
    ("Metalúrgicos", "Félix U. Gómez"),
}

# Puntos intermedios (x, y) por donde debe pasar cada tramo especial
TRAMOS_INTERMEDIOS: dict[tuple[str, str], list[tuple[float, float]]] = {
    ("Cuauhtémoc", "General Ignacio Zaragoza"): [
        (5.2, 2.6),
        (5.2, 1.9),
        (5.2, 1.3),
        (5.6, 1.0),
    ],
    ("General Ignacio Zaragoza", "Colonia Obrera"): [
        (6.5, 1.6),
    ],
    ("Colonia Obrera", "Moderna"): [
        (6.8, 3.4),
        (6.8, 4.2),
    ],
}


def _construir_grafo() -> dict[str, list[dict]]:
    grafo: dict[str, list[dict]] = {k: [] for k in ESTACIONES_META}

    def conectar_secuencia(secuencia: list[str], linea: str, tiempo_tramo: float = 2.0):
        for i in range(len(secuencia) - 1):
            a = secuencia[i]
            b = secuencia[i + 1]
            tiene_esc = (a, b) in TRAMOS_CON_ESCALERAS
            grafo[a].append({
                "vecino": b,
                "linea": linea,
                "tiempo": tiempo_tramo,
                "escaleras": tiene_esc,
            })
            grafo[b].append({
                "vecino": a,
                "linea": linea,
                "tiempo": tiempo_tramo,
                "escaleras": tiene_esc,
            })

    conectar_secuencia(LINEA_1_ORDEN, "L1", 2.0)
    conectar_secuencia(LINEA_2_ORDEN, "L2", 2.1)
    conectar_secuencia(LINEA_3_ORDEN, "L3", 2.1)

    grafo["Cuauhtémoc"].append({
        "vecino": "General Ignacio Zaragoza",
        "linea": "L2",
        "tiempo": 4.0,
        "escaleras": False,
    })
    grafo["General Ignacio Zaragoza"].append({
        "vecino": "Cuauhtémoc",
        "linea": "L2",
        "tiempo": 4.0,
        "escaleras": False,
    })

    grafo["General Ignacio Zaragoza"].append({
        "vecino": "Colonia Obrera",
        "linea": "L3",
        "tiempo": 3.0,
        "escaleras": False,
    })
    grafo["Colonia Obrera"].append({
        "vecino": "General Ignacio Zaragoza",
        "linea": "L3",
        "tiempo": 3.0,
        "escaleras": False,
    })

    grafo["Colonia Obrera"].append({
        "vecino": "Moderna",
        "linea": "L3",
        "tiempo": 4.0,
        "escaleras": False,
    })
    grafo["Moderna"].append({
        "vecino": "Colonia Obrera",
        "linea": "L3",
        "tiempo": 4.0,
        "escaleras": False,
    })

    return grafo


GRAFO = _construir_grafo()


def obtener_estaciones() -> list[str]:
    return list(ESTACIONES_META.keys())


def obtener_recorrido_detallado(camino: list[str]) -> list[tuple[float, float]]:
    """Devuelve las coordenadas (x, y) siguiendo los puntos intermedios de cada tramo."""
    if not camino:
        return []

    puntos: list[tuple[float, float]] = [ESTACIONES_META[camino[0]]["coords"]]
    for i in range(len(camino) - 1):
        a, b = camino[i], camino[i + 1]
        if (a, b) in TRAMOS_INTERMEDIOS:
            puntos.extend(TRAMOS_INTERMEDIOS[(a, b)])
        elif (b, a) in TRAMOS_INTERMEDIOS:
            puntos.extend(reversed(TRAMOS_INTERMEDIOS[(b, a)]))
        puntos.append(ESTACIONES_META[b]["coords"])
    return puntos


def heuristica(actual: str, destino: str) -> float:
    """Heurística admisible basada en distancia euclídea escalada (h(n) <= h*(n))."""
    x1, y1 = ESTACIONES_META[actual]["coords"]
    x2, y2 = ESTACIONES_META[destino]["coords"]
    return math.hypot(x2 - x1, y2 - y1) * 0.5


def calcular_ruta_a_estrella(origen: str, destino: str, criterios: dict | None = None) -> dict:
    """
    Algoritmo A* con f(n) = g(n) + h(n) siguiendo búsqueda en grafos con listas
    abierta y cerrada y actualización/redirección de caminos con menor coste g.
    """
    if criterios is None:
        criterios = {}

    if origen == destino:
        return {
            "camino": [origen],
            "recorrido_coords": obtener_recorrido_detallado([origen]),
            "coste": 0.0,
            "transbordos": 0,
            "nodos_explorados": 1,
            "eventos_transbordo": set(),
        }

    peso_transbordo = float(criterios.get("peso_transbordo", 2.0))
    evitar_escaleras = bool(criterios.get("evitar_escaleras", False))
    factor_hora = 1.25 if criterios.get("hora_dia") == "Hora punta" else 1.0
    factor_clima = 1.15 if criterios.get("clima") == "Lluvia / Mal tiempo" else 1.0

    estado_inicial = (origen, None, evitar_escaleras)
    h_inicial = heuristica(origen, destino)

    abierta: list[tuple[float, float, str, list[str], int, str | None, frozenset[str]]] = [
        (h_inicial, 0.0, origen, [origen], 0, None, frozenset())
    ]

    mejor_g: dict[tuple[str, str | None, bool], float] = {estado_inicial: 0.0}
    cerrada: set[tuple[str, str | None, bool]] = set()
    explorados = 0

    def _reconstruir_abierta_si_mejora_cerrado(
        estado_objetivo: tuple[str, str | None, bool],
        nuevo_g: float,
        nuevo_camino: list[str],
        nuevos_trans: int,
        nueva_linea: str | None,
        nuevos_eventos: frozenset[str],
    ) -> None:
        if estado_objetivo not in cerrada:
            return
        cerrada.remove(estado_objetivo)
        f_nuevo = nuevo_g + heuristica(estado_objetivo[0], destino)
        heapq.heappush(
            abierta,
            (
                f_nuevo,
                nuevo_g,
                estado_objetivo[0],
                nuevo_camino,
                nuevos_trans,
                nueva_linea,
                nuevos_eventos,
            ),
        )

    while abierta:
        _, g_actual, actual, camino, transbordos, linea_actual, est_trans = heapq.heappop(abierta)
        estado_actual = (actual, linea_actual, evitar_escaleras)

        if g_actual > mejor_g.get(estado_actual, float("inf")):
            continue

        if estado_actual in cerrada:
            continue

        cerrada.add(estado_actual)
        explorados += 1

        if actual == destino:
            return {
                "camino": camino,
                "recorrido_coords": obtener_recorrido_detallado(camino),
                "coste": round(g_actual, 2),
                "transbordos": transbordos,
                "nodos_explorados": explorados,
                "eventos_transbordo": set(est_trans),
            }

        for arista in GRAFO.get(actual, []):
            vecino = arista["vecino"]
            if vecino in camino:
                continue

            linea_arista = arista["linea"]
            cambio_linea = (
                linea_actual in {"L1", "L2", "L3"}
                and linea_arista in {"L1", "L2", "L3"}
                and linea_arista != linea_actual
                and actual in TRANSBORDOS_OFICIALES
            )

            coste_tramo = arista["tiempo"] * factor_hora * factor_clima
            extra_trans = peso_transbordo if cambio_linea else 0.0
            extra_esc = 40.0 if (evitar_escaleras and arista.get("escaleras", False)) else 0.0

            nuevo_g = g_actual + coste_tramo + extra_trans + extra_esc
            nuevo_estado = (vecino, linea_arista, evitar_escaleras)
            nuevo_camino = camino + [vecino]
            nuevos_trans = transbordos + (1 if cambio_linea else 0)
            nuevos_eventos = est_trans | ({actual} if cambio_linea else set())

            if nuevo_g < mejor_g.get(nuevo_estado, float("inf")):
                mejor_g[nuevo_estado] = nuevo_g
                f_vecino = nuevo_g + heuristica(vecino, destino)
                heapq.heappush(
                    abierta,
                    (
                        f_vecino,
                        nuevo_g,
                        vecino,
                        nuevo_camino,
                        nuevos_trans,
                        linea_arista,
                        nuevos_eventos,
                    ),
                )
                _reconstruir_abierta_si_mejora_cerrado(
                    nuevo_estado,
                    nuevo_g,
                    nuevo_camino,
                    nuevos_trans,
                    linea_arista,
                    nuevos_eventos,
                )

    return {
        "camino": [],
        "recorrido_coords": [],
        "coste": float("inf"),
        "transbordos": 0,
        "nodos_explorados": explorados,
        "eventos_transbordo": set(),
    }