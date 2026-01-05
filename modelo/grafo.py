import math
from typing import Tuple, Dict, List

Punto = Tuple[float, float]


def distancia_euclidea(a: Punto, b: Punto) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


def centroide_poligono(poligono: List[Punto]) -> Punto:
    x = sum(p[0] for p in poligono) / len(poligono)
    y = sum(p[1] for p in poligono) / len(poligono)
    return (x, y)


def orientacion(a: Punto, b: Punto, c: Punto) -> float:
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def punto_en_segmento(a: Punto, b: Punto, p: Punto) -> bool:
    return (min(a[0], b[0]) <= p[0] <= max(a[0], b[0]) and
            min(a[1], b[1]) <= p[1] <= max(a[1], b[1]))


def segmentos_intersectan(p1: Punto, p2: Punto, q1: Punto, q2: Punto) -> bool:
    o1 = orientacion(p1, p2, q1)
    o2 = orientacion(p1, p2, q2)
    o3 = orientacion(q1, q2, p1)
    o4 = orientacion(q1, q2, p2)

    if (o1 > 0) != (o2 > 0) and (o3 > 0) != (o4 > 0):
        return True

    eps = 1e-12
    if abs(o1) < eps and punto_en_segmento(p1, p2, q1): return True
    if abs(o2) < eps and punto_en_segmento(p1, p2, q2): return True
    if abs(o3) < eps and punto_en_segmento(q1, q2, p1): return True
    if abs(o4) < eps and punto_en_segmento(q1, q2, p2): return True

    return False


def segmento_intersecta_poligono(a: Punto, b: Punto, poligono: List[Punto]) -> bool:
    n = len(poligono)
    for i in range(n):
        c = poligono[i]
        d = poligono[(i + 1) % n]
        if segmentos_intersectan(a, b, c, d):
            return True
    return False


def arista_factible(instancia: Dict, id_i: int, id_j: int) -> bool:
    vertices = {v["id"]: v for v in instancia["vertices"]}
    a = tuple(vertices[id_i]["posicion"])
    b = tuple(vertices[id_j]["posicion"])

    for zona in instancia["zonas_no_fly"]:
        pol = [tuple(p) for p in zona["poligono"]]
        if segmento_intersecta_poligono(a, b, pol):
            return False

    return True


def umbral_riesgo(instancia: Dict) -> float:
    return float(instancia.get("parametros", {}).get("umbral_riesgo", 15.0))


def consumo_por_distancia(instancia: Dict) -> float:
    return float(instancia.get("parametros", {}).get("consumo_por_distancia", 1.0))


def bateria_maxima(instancia: Dict) -> float:
    return float(instancia.get("parametros", {}).get("bateria_maxima", 100.0))


def riesgo_arista(instancia: Dict, id_i: int, id_j: int) -> int:
    vertices = {v["id"]: v for v in instancia["vertices"]}
    a = tuple(vertices[id_i]["posicion"])
    b = tuple(vertices[id_j]["posicion"])

    mx = (a[0] + b[0]) / 2.0
    my = (a[1] + b[1]) / 2.0

    ur = umbral_riesgo(instancia)

    riesgo = 0
    for zona in instancia["zonas_no_fly"]:
        pol = [tuple(p) for p in zona["poligono"]]
        cx, cy = centroide_poligono(pol)
        d = math.hypot(mx - cx, my - cy)
        if d < ur:
            riesgo += 1

    return riesgo


def peso_arista(instancia: Dict, id_i: int, id_j: int) -> Tuple[bool, float, int, float]:
    if id_i == id_j:
        return False, math.inf, math.inf, math.inf

    if not arista_factible(instancia, id_i, id_j):
        return False, math.inf, math.inf, math.inf

    vertices = {v["id"]: v for v in instancia["vertices"]}
    a = tuple(vertices[id_i]["posicion"])
    b = tuple(vertices[id_j]["posicion"])

    distancia = distancia_euclidea(a, b)
    consumo_bateria = distancia * consumo_por_distancia(instancia)
    riesgo = riesgo_arista(instancia, id_i, id_j)

    return True, distancia, riesgo, consumo_bateria

def evaluar_ruta(instancia: Dict, ruta_ids: List[int]) -> Tuple[bool, float, int, int, str]:
    """
    Evalúa una ruta completa.
    Devuelve:
    (valida, distancia_total, riesgo_total, num_recargas, motivo)
    """

    vertices = {v["id"]: v for v in instancia["vertices"]}
    hub_id = instancia["hub_id"]

    # 1) Comprobaciones básicas de estructura
    if ruta_ids[0] != hub_id or ruta_ids[-1] != hub_id:
        return False, 0.0, 0, 0, "no_empieza_o_termina_en_hub"

    destinos = [v["id"] for v in instancia["vertices"] if v["tipo"] == "destino"]

    visitados = [v for v in ruta_ids if v in destinos]
    if sorted(visitados) != sorted(destinos):
        return False, 0.0, 0, 0, "no_visita_todos_los_destinos_una_vez"

    # 2) Inicialización de acumuladores
    distancia_total = 0.0
    riesgo_total = 0
    bateria = bateria_maxima(instancia)
    recargas = 0

    # 3) Recorrido de la ruta
    for i in range(len(ruta_ids) - 1):
        u = ruta_ids[i]
        v = ruta_ids[i + 1]

        factible, d, r, consumo = peso_arista(instancia, u, v)
        if not factible:
            return False, 0.0, 0, 0, "arista_no_factible"

        bateria -= consumo
        if bateria < 0:
            return False, 0.0, 0, 0, "bateria_agotada"

        distancia_total += d
        riesgo_total += r

        # Si llegamos a una estación de recarga, recargamos
        if vertices[v]["tipo"] == "recarga":
            bateria = bateria_maxima(instancia)
            recargas += 1

    return True, distancia_total, riesgo_total, recargas, "ok"
