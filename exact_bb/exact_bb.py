import json
import math
from typing import Dict, List, Tuple, Optional

from modelo.grafo import peso_arista, bateria_maxima


def cargar_instancia(ruta_json: str) -> Dict:
    with open(ruta_json, "r", encoding="utf-8") as f:
        return json.load(f)


def obtener_ids(instancia: Dict) -> Tuple[int, List[int], List[int]]:
    hub_id = instancia["hub_id"]
    destinos = [v["id"] for v in instancia["vertices"] if v["tipo"] == "destino"]
    recargas = [v["id"] for v in instancia["vertices"] if v["tipo"] == "recarga"]
    return hub_id, destinos, recargas


def _mejor_ruta(a: Tuple[int, int, float], b: Tuple[int, int, float]) -> bool:
    # True si a es mejor que b, minimizando (recargas, riesgo, distancia)
    return a < b


def resolver_branch_and_bound(instancia: Dict) -> Tuple[Optional[List[int]], Tuple[int, int, float]]:
    hub_id, destinos, recargas = obtener_ids(instancia)
    ids_vertices = [v["id"] for v in instancia["vertices"]]
    tipo = {v["id"]: v["tipo"] for v in instancia["vertices"]}

    BMAX = bateria_maxima(instancia)

    # Precalcular pesos para acelerar
    pesos: Dict[Tuple[int, int], Tuple[bool, float, int, float]] = {}
    for i in ids_vertices:
        for j in ids_vertices:
            if i == j:
                continue
            pesos[(i, j)] = peso_arista(instancia, i, j)

    mejor_ruta: Optional[List[int]] = None
    mejor_coste: Tuple[int, int, float] = (10**9, 10**9, math.inf)  # (recargas, riesgo, distancia), aqui lo que hago es poner valores muy grandes para que cualquier ruta factible los mejore

    # Cota optimista simple: 0 recargas/riesgo extra y 0 distancia extra 
    # Para podar mejor sin complicarnos, usamos:
    # - si ya tienes más recargas que la mejor -> poda
    # - si empatas recargas y ya tienes más riesgo -> poda
    # - si empatas recargas+riesgo y ya tienes más distancia -> poda

    def mejor_recarga_intermedia(origen: int, destino: int, bateria: float) -> Optional[int]:
        """
        Devuelve una recarga r tal que origen->r y r->destino sean factibles,
        y origen->r consuma <= bateria. Elige la que minimiza (riesgo_total, dist_total).
        """
        mejor_r = None
        mejor = (10**9, math.inf)  # (riesgo_sum, dist_sum)

        for r in recargas:
            f1, d1, r1, c1 = pesos.get((origen, r), (False, math.inf, math.inf, math.inf))
            if not f1 or c1 > bateria:
                continue
            f2, d2, r2, c2 = pesos.get((r, destino), (False, math.inf, math.inf, math.inf))
            if not f2:
                continue

            score = (r1 + r2, d1 + d2)
            if score < mejor:
                mejor = score
                mejor_r = r

        return mejor_r

    def avanzar_con_recargas(origen: int, siguiente: int, bateria: float) -> Optional[Tuple[List[int], float, int, int, float]]:
        """
        Intenta ir de origen a siguiente. Si no alcanza batería, inserta 1 recarga intermedia.
        Devuelve:
        (nodos_insertados, distancia_extra, riesgo_extra, recargas_extra, bateria_final)
        - nodos_insertados incluye el 'siguiente' y quizás una recarga previa.
        """
        f, d, r, c = pesos.get((origen, siguiente), (False, math.inf, math.inf, math.inf))
        if not f:
            return None

        if c <= bateria:
            return ([siguiente], d, r, 0, bateria - c)

        # No llega: prueba insertar una recarga (1 salto extra)
        r_id = mejor_recarga_intermedia(origen, siguiente, bateria)
        if r_id is None:
            return None

        f1, d1, r1, c1 = pesos[(origen, r_id)]
        f2, d2, r2, c2 = pesos[(r_id, siguiente)]
        # al llegar a recarga, se resetea batería
        bateria_despues_r = BMAX  # recarga completa
        if c2 > bateria_despues_r:
            return None  # incluso recargando, no puede ir

        bateria_final = bateria_despues_r - c2
        return ([r_id, siguiente], d1 + d2, r1 + r2, 1, bateria_final)

    def backtrack(actual: int,
                  restantes: List[int],
                  ruta: List[int],
                  distancia: float,
                  riesgo: int,
                  nrec: int,
                  bateria: float):
        nonlocal mejor_ruta, mejor_coste

        # Podas a contra la mejor solución
        if nrec > mejor_coste[0]:
            return
        if nrec == mejor_coste[0] and riesgo > mejor_coste[1]:
            return
        if nrec == mejor_coste[0] and riesgo == mejor_coste[1] and distancia >= mejor_coste[2]:
            return

        if not restantes:
            # cerrar al hub (con posible recarga)
            paso = avanzar_con_recargas(actual, hub_id, bateria)
            if paso is None:
                return
            nodos_ins, dist_extra, riesgo_extra, rec_extra, _bfin = paso

            coste_final = (nrec + rec_extra, riesgo + riesgo_extra, distancia + dist_extra)
            if _mejor_ruta(coste_final, mejor_coste):
                mejor_coste = coste_final
                mejor_ruta = ruta + nodos_ins  # ya incluye hub_id (y quizás recarga)
            return

       
        candidatos = []
        for nxt in restantes:
            f, d, r, c = pesos.get((actual, nxt), (False, math.inf, math.inf, math.inf))
            if not f:
                continue
            candidatos.append((d, r, nxt))
        candidatos.sort(key=lambda x: (x[0], x[1]))

        for _d0, _r0, nxt in candidatos:
            paso = avanzar_con_recargas(actual, nxt, bateria)
            if paso is None:
                continue

            nodos_ins, dist_extra, riesgo_extra, rec_extra, bateria_final = paso

            nuevos_restantes = [x for x in restantes if x != nxt]
            backtrack(
                actual=nxt,
                restantes=nuevos_restantes,
                ruta=ruta + nodos_ins,  # incluye nxt y quizá una recarga
                distancia=distancia + dist_extra,
                riesgo=riesgo + riesgo_extra,
                nrec=nrec + rec_extra,
                bateria=bateria_final
            )

    backtrack(
        actual=hub_id,
        restantes=destinos,
        ruta=[hub_id],
        distancia=0.0,
        riesgo=0,
        nrec=0,
        bateria=BMAX
    )

    return mejor_ruta, mejor_coste


def main():
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--instancia", required=True, help="Ruta al .json de la instancia")
    args = parser.parse_args()

    instancia = cargar_instancia(args.instancia)
    ruta, coste = resolver_branch_and_bound(instancia)

    if ruta is None:
        print("No se encontró ruta factible (ni con recargas).")
        return

    nrec, riesgo, dist = coste
    print("Ruta encontrada (con recargas si hace falta):")
    print(ruta)
    print(f"Recargas: {nrec}")
    print(f"Riesgo total: {riesgo}")
    print(f"Distancia total: {dist:.3f}")


if __name__ == "__main__":
    main()
