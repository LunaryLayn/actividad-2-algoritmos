from typing import List, Tuple, Dict
import math

Solucion = Tuple[int, int, float]  # (recargas, riesgo, distancia)


def domina(a: Solucion, b: Solucion) -> bool:
    return (
        a[1] <= b[1] and
        a[2] <= b[2] and
        (a[1] < b[1] or a[2] < b[2])
    )


def frontera_pareto(soluciones: List[Solucion]) -> List[Solucion]:
    frontera = []
    for s in soluciones:
        dominada = False
        for t in soluciones:
            if domina(t, s):
                dominada = True
                break
        if not dominada:
            frontera.append(s)
    return frontera


def hipervolumen_2d(frontera: List[Solucion],
                    ref_riesgo: float,
                    ref_distancia: float) -> float:
    puntos = sorted(frontera, key=lambda x: x[1])  # por riesgo
    hv = 0.0
    prev_riesgo = ref_riesgo

    for _, riesgo, dist in puntos:
        ancho = prev_riesgo - riesgo
        alto = ref_distancia - dist
        if ancho > 0 and alto > 0:
            hv += ancho * alto
        prev_riesgo = riesgo

    return hv


def diversidad_frontera(frontera: List[Solucion]) -> float:
    if len(frontera) < 2:
        return 0.0

    frontera = sorted(frontera, key=lambda x: (x[1], x[2]))
    distancias = []

    for i in range(len(frontera) - 1):
        _, r1, d1 = frontera[i]
        _, r2, d2 = frontera[i + 1]
        dist = math.hypot(r2 - r1, d2 - d1)
        distancias.append(dist)

    return sum(distancias) / len(distancias)
