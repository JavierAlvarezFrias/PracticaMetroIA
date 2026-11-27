import heapq
import json
import math


def cargar_red(ruta_json):
    archivo = open(ruta_json, "r", encoding="utf-8")
    datos = json.load(archivo)
    archivo.close()
    return datos


def lineas_de_estacion(red, estacion):
    lineas = []
    for codigo_linea, estaciones in red["lineas"].items():
        if estacion in estaciones:
            lineas.append(codigo_linea)
    return lineas


def calcular_heuristica(red, estacion_actual, estacion_destino, multiplicador_hora):
    if estacion_actual == estacion_destino:
        return 0.0

    info_a = red["estaciones"][estacion_actual]
    info_b = red["estaciones"][estacion_destino]

    dx = info_b["x"] - info_a["x"]
    dy = info_b["y"] - info_a["y"]
    distancia = math.sqrt(dx * dx + dy * dy)

    # Estimacion sencilla en minutos (no supera el coste real para mantener A* sano)
    return (distancia / 90.0) * multiplicador_hora


def calcular_coste_paso(red, es_transbordo, estacion_destino, coste_base, hora_punta, extra_transbordo, evitar_subterraneas):
    multiplicador_hora = 1.35 if hora_punta else 1.0
    coste = coste_base * multiplicador_hora

    if es_transbordo:
        coste = coste + extra_transbordo

    if evitar_subterraneas and red["estaciones"][estacion_destino]["subterranea"]:
        coste = coste + 15.0

    return coste


def obtener_vecinos(red, estado, hora_punta, extra_transbordo, evitar_subterraneas):
    estacion, linea = estado
    vecinos = []

    # 1. Estaciones vecinas en la misma linea
    lista_estaciones = red["lineas"][linea]
    indice = lista_estaciones.index(estacion)

    for cambio in (-1, 1):
        nuevo_indice = indice + cambio
        if 0 <= nuevo_indice < len(lista_estaciones):
            vecina = lista_estaciones[nuevo_indice]
            coste = calcular_coste_paso(
                red, False, vecina, 2.0, hora_punta, extra_transbordo, evitar_subterraneas
            )
            vecinos.append(((vecina, linea), coste, f"Avanzar a {vecina} por {linea}"))

    # 2. Transbordo a otra linea en la misma estacion
    for otra_linea in lineas_de_estacion(red, estacion):
        if otra_linea != linea:
            coste_base = red["transbordos"].get(estacion, 3.0)
            coste = calcular_coste_paso(
                red, True, estacion, coste_base, hora_punta, extra_transbordo, evitar_subterraneas
            )
            desc = f"Transbordo en {estacion}: de {linea} a {otra_linea}"
            vecinos.append(((estacion, otra_linea), coste, desc))

    return vecinos


def buscar_ruta(red, origen, destino, hora_punta=False, extra_transbordo=0.0, evitar_subterraneas=False):
    if origen == destino:
        return {
            "ok": True,
            "coste_total": 0.0,
            "nodos_vistos": 0,
            "pasos": [f"Ya estas en {origen}"],
            "estados": [],
        }

    multiplicador_hora = 1.35 if hora_punta else 1.0
    frontera = []
    contador = 0

    g_coste = {}
    padre = {}
    texto_paso = {}
    cerrados = set()

    for linea_inicio in lineas_de_estacion(red, origen):
        inicio = (origen, linea_inicio)
        g_coste[inicio] = 0.0
        padre[inicio] = None
        texto_paso[inicio] = f"Inicio en {origen} ({linea_inicio})"
        h_inicio = calcular_heuristica(red, origen, destino, multiplicador_hora)
        heapq.heappush(frontera, (h_inicio, contador, inicio))
        contador = contador + 1

    nodos_vistos = 0

    while len(frontera) > 0:
        _, _, actual = heapq.heappop(frontera)

        if actual in cerrados:
            continue
        cerrados.add(actual)
        nodos_vistos = nodos_vistos + 1

        estacion_actual, _ = actual
        if estacion_actual == destino:
            pasos = []
            estados = []
            nodo = actual
            while nodo is not None:
                pasos.append(texto_paso[nodo])
                estados.append(nodo)
                nodo = padre[nodo]
            pasos.reverse()
            estados.reverse()

            return {
                "ok": True,
                "coste_total": round(g_coste[actual], 2),
                "nodos_vistos": nodos_vistos,
                "pasos": pasos,
                "estados": estados,
            }

        for vecino, coste_paso, descripcion in obtener_vecinos(
            red, actual, hora_punta, extra_transbordo, evitar_subterraneas
        ):
            if vecino in cerrados:
                continue

            nuevo_g = g_coste[actual] + coste_paso
            if nuevo_g < g_coste.get(vecino, 999999.0):
                g_coste[vecino] = nuevo_g
                padre[vecino] = actual
                texto_paso[vecino] = descripcion
                h_vecino = calcular_heuristica(red, vecino[0], destino, multiplicador_hora)
                f_vecino = nuevo_g + h_vecino
                heapq.heappush(frontera, (f_vecino, contador, vecino))
                contador = contador + 1

    return {
        "ok": False,
        "coste_total": 0.0,
        "nodos_vistos": nodos_vistos,
        "pasos": ["No se encontro una ruta."],
        "estados": [],
    }