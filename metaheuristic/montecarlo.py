import json
import random
from typing import Dict, List, Tuple, Optional

from modelo.grafo import evaluar_ruta
from geo_heuristic.geo_heuristic import resolver_geo_heuristic


def cargar_instancia(ruta_json: str) -> Dict:
    with open(ruta_json, "r", encoding="utf-8") as f:
        return json.load(f)


def perturbar_ruta(ruta: List[int], hub_id: int) -> List[int]:
    """
    Intercambia dos destinos aleatorios (no hub, no recargas)
    """
    nueva = ruta.copy()

    indices = [i for i in range(1, len(ruta) - 1)]
    if len(indices) < 2:
        return nueva

    i, j = random.sample(indices, 2)
    nueva[i], nueva[j] = nueva[j], nueva[i]
    return nueva


def resolver_montecarlo(instancia: Dict,
                        iteraciones: int = 5000) -> Optional[List[int]]:

    hub_id = instancia["hub_id"]

    # Ruta inicial desde heurística geométrica
    ruta_actual = resolver_geo_heuristic(instancia)
    if ruta_actual is None:
        return None

    valida, dist, riesgo, rec, _ = evaluar_ruta(instancia, ruta_actual)
    mejor_ruta = ruta_actual
    mejor_coste = (rec, riesgo, dist)

    for _ in range(iteraciones):
        candidata = perturbar_ruta(ruta_actual, hub_id)
        valida, dist, riesgo, rec, _ = evaluar_ruta(instancia, candidata)

        if not valida:
            continue

        coste = (rec, riesgo, dist)

        # Aceptación Monte Carlo
        if coste < mejor_coste or random.random() < 0.1:
            ruta_actual = candidata

            if coste < mejor_coste:
                mejor_coste = coste
                mejor_ruta = candidata

    return mejor_ruta


def main():
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--instancia", required=True, help="Ruta al .json de la instancia")
    args = parser.parse_args()

    instancia = cargar_instancia(args.instancia)
    ruta = resolver_montecarlo(instancia)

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
