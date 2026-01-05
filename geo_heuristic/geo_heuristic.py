import json
import math
from typing import Dict, List, Tuple, Optional

from modelo.grafo import peso_arista, bateria_maxima, evaluar_ruta


def cargar_instancia(ruta_json: str) -> Dict:
    with open(ruta_json, "r", encoding="utf-8") as f:
        return json.load(f)


def obtener_ids(instancia: Dict) -> Tuple[int, List[int], List[int]]:
    hub_id = instancia["hub_id"]
    destinos = [v["id"] for v in instancia["vertices"] if v["tipo"] == "destino"]
    recargas = [v["id"] for v in instancia["vertices"] if v["tipo"] == "recarga"]
    return hub_id, destinos, recargas


def distancia(a: Tuple[float, float], b: Tuple[float, float]) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


def resolver_geo_heuristic(instancia: Dict) -> Optional[List[int]]:
    vertices = {v["id"]: v for v in instancia["vertices"]}
    hub_id, destinos, recargas = obtener_ids(instancia)

    bateria = bateria_maxima(instancia)
    ruta = [hub_id]
    actual = hub_id
    pendientes = destinos.copy()

    while pendientes:
        # Ordenar destinos por cercanía geométrica
        pendientes.sort(
            key=lambda d: distancia(
                vertices[actual]["posicion"],
                vertices[d]["posicion"]
            )
        )

        encontrado = False

        for d in pendientes:
            factible, dist, riesgo, consumo = peso_arista(instancia, actual, d)

            if factible and consumo <= bateria:
                ruta.append(d)
                bateria -= consumo
                actual = d
                pendientes.remove(d)
                encontrado = True
                break

        if encontrado:
            continue

        # Si no podemos ir a ningún destino, buscamos recarga
        mejor_r = None
        mejor_dist = math.inf

        for r in recargas:
            factible, dist, riesgo, consumo = peso_arista(instancia, actual, r)
            if factible and consumo <= bateria and dist < mejor_dist:
                mejor_r = r
                mejor_dist = dist

        if mejor_r is None:
            return None

        ruta.append(mejor_r)
        bateria = bateria_maxima(instancia)
        actual = mejor_r

    # Volver al hub
    ruta.append(hub_id)

    # Validar ruta final
    valida, *_ = evaluar_ruta(instancia, ruta)
    if not valida:
        return None

    return ruta


def main():
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--instancia", required=True, help="Ruta al .json de la instancia")
    args = parser.parse_args()

    instancia = cargar_instancia(args.instancia)
    ruta = resolver_geo_heuristic(instancia)

    if ruta is None:
        print("No se encontró ruta factible (ni con recargas).")
        return

    valida, distancia_total, riesgo_total, recargas, _ = evaluar_ruta(instancia, ruta)

    print("Ruta encontrada (con recargas si hace falta):")
    print(ruta)
    print(f"Recargas: {recargas}")
    print(f"Riesgo total: {riesgo_total}")
    print(f"Distancia total: {distancia_total:.3f}")


if __name__ == "__main__":
    main()
