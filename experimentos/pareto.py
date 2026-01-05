from typing import List, Tuple


def domina(a: Tuple[int, int, float], b: Tuple[int, int, float]) -> bool:
    return (
        a[0] <= b[0] and
        a[1] <= b[1] and
        a[2] <= b[2] and
        a != b
    )


def frontera_pareto(puntos: List[Tuple[int, int, float]]) -> List[Tuple[int, int, float]]:
    frontera = []
    for p in puntos:
        if not any(domina(q, p) for q in puntos):
            frontera.append(p)
    return frontera


def diversidad(frontera: List[Tuple[int, int, float]]) -> float:
    if len(frontera) < 2:
        return 0.0

    frontera = sorted(frontera)
    dist = 0.0
    for i in range(len(frontera) - 1):
        a, b = frontera[i], frontera[i + 1]
        dist += abs(a[2] - b[2]) + abs(a[1] - b[1])
    return dist / (len(frontera) - 1)