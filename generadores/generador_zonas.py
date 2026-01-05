import json
import math
import os
import random
from typing import List, Tuple, Dict

import matplotlib.pyplot as plt

Punto = Tuple[float, float]


# Calcula la distancia euclídea entre dos puntos
def distancia_euclidea(a: Punto, b: Punto) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


# Calcula el centroide aproximado de un polígono
def centroide_poligono(poligono: List[Punto]) -> Punto:
    x = sum(p[0] for p in poligono) / len(poligono)
    y = sum(p[1] for p in poligono) / len(poligono)
    return (x, y)


# Comprueba si un punto está dentro de un polígono (ray casting)
def punto_en_poligono(p: Punto, poligono: List[Punto]) -> bool:
    x, y = p
    dentro = False
    n = len(poligono)
    for i in range(n):
        x1, y1 = poligono[i]
        x2, y2 = poligono[(i + 1) % n]
        intersecta = ((y1 > y) != (y2 > y)) and (x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-12) + x1)
        if intersecta:
            dentro = not dentro
    return dentro


# Genera un polígono convexo aleatorio para una zona no-fly
def poligono_convexo_aleatorio(rng: random.Random, centro: Punto,
                               radio: float, n_lados: int) -> List[Punto]:
    angulos = sorted(rng.random() * 2 * math.pi for _ in range(n_lados))
    puntos = []
    for ang in angulos:
        r = radio * (0.6 + 0.4 * rng.random())
        puntos.append((centro[0] + r * math.cos(ang),
                       centro[1] + r * math.sin(ang)))
    return puntos



# Genera una instancia del mapa con nodos y zonas no-fly evitando nodos

def generar_instancia(n_destinos: int, semilla: int = 11,
                      limites_min=(0.0, 0.0), limites_max=(100.0, 100.0),
                      n_recargas: int = 3, n_no_fly: int = 3) -> Dict:

    rng = random.Random(semilla)

    def muestrear_punto() -> Punto:
        x = rng.uniform(limites_min[0] + 5, limites_max[0] - 5)
        y = rng.uniform(limites_min[1] + 5, limites_max[1] - 5)
        return (x, y)

    vertices = []
    hub = {"id": 0, "tipo": "hub", "posicion": [50.0, 50.0]}
    vertices.append(hub)

    for i in range(1, 1 + n_destinos):
        x, y = muestrear_punto()
        vertices.append({"id": i, "tipo": "destino", "posicion": [x, y]})

    base = 1 + n_destinos
    for j in range(n_recargas):
        x, y = muestrear_punto()
        vertices.append({"id": base + j, "tipo": "recarga", "posicion": [x, y]})

    puntos_vertices = [(v["posicion"][0], v["posicion"][1]) for v in vertices]

    zonas_no_fly = []
    margen_nodos = 6.0
    max_intentos = 5000

    for zid in range(n_no_fly):
        for _ in range(max_intentos):
            cx = rng.uniform(limites_min[0] + 20, limites_max[0] - 20)
            cy = rng.uniform(limites_min[1] + 20, limites_max[1] - 20)
            radio = rng.uniform(8, 14)
            lados = rng.randint(4, 7)

            pol = poligono_convexo_aleatorio(rng, (cx, cy), radio, lados)

            ok = True
            for pv in puntos_vertices:
                if punto_en_poligono(pv, pol):
                    ok = False
                    break
                if distancia_euclidea(pv, (cx, cy)) < (radio + margen_nodos):
                    ok = False
                    break

            if ok:
                zonas_no_fly.append({
                    "id": zid,
                    "poligono": [[float(x), float(y)] for x, y in pol]
                })
                break

    instancia = {
        "nombre": f"ciudad_N{n_destinos}_seed{semilla}",
        "limites": {"min": list(limites_min), "max": list(limites_max)},
        "hub_id": 0,
        "vertices": vertices,
        "zonas_no_fly": zonas_no_fly,
        "parametros": {
            "bateria_maxima": 100.0,
            "umbral_riesgo": 15.0,
            "consumo_por_distancia": 1.0
        }
    }

    return instancia


# Dibuja el mapa con nodos y zonas no-fly

def dibujar_instancia(instancia: Dict, ruta_png: str):

    vertices = instancia["vertices"]
    zonas = [[(p[0], p[1]) for p in z["poligono"]] for z in instancia["zonas_no_fly"]]

    fig = plt.figure()
    ax = plt.gca()

    for pol in zonas:
        xs = [p[0] for p in pol] + [pol[0][0]]
        ys = [p[1] for p in pol] + [pol[0][1]]
        ax.plot(xs, ys)
        ax.fill(xs, ys, alpha=0.2)

    for v in vertices:
        x, y = v["posicion"]
        if v["tipo"] == "hub":
            ax.scatter([x], [y], marker="s")
            ax.text(x + 1, y + 1, f"H({v['id']})")
        elif v["tipo"] == "recarga":
            ax.scatter([x], [y], marker="^")
            ax.text(x + 1, y + 1, f"R({v['id']})")
        else:
            ax.scatter([x], [y], marker="o")
            ax.text(x + 1, y + 1, str(v["id"]))

    ax.set_title(instancia["nombre"])
    ax.set_xlim(instancia["limites"]["min"][0], instancia["limites"]["max"][0])
    ax.set_ylim(instancia["limites"]["min"][1], instancia["limites"]["max"][1])
    ax.set_aspect("equal", adjustable="box")
    fig.savefig(ruta_png, dpi=160, bbox_inches="tight")
    plt.close(fig)



# Función principal: genera el mapa, el JSON y la imagen

def main():
    os.makedirs("instancias", exist_ok=True)
    os.makedirs("mapas", exist_ok=True)

    instancia = generar_instancia(n_destinos=5, semilla=46)

    ruta_json = os.path.join("instancias", f"{instancia['nombre']}.json")
    with open(ruta_json, "w", encoding="utf-8") as f:
        json.dump(instancia, f, ensure_ascii=False, indent=2)

    ruta_png = os.path.join("mapas", f"{instancia['nombre']}.png")
    dibujar_instancia(instancia, ruta_png)

    print("OK: mapa con nodos y zonas no-fly (sin colisiones) generado")


if __name__ == "__main__":
    main()
