import json
import math
import os
import random
from typing import Tuple, Dict

import matplotlib.pyplot as plt

Punto = Tuple[float, float]


# -------------------------------------------------
# Calcula la distancia euclídea entre dos puntos
# -------------------------------------------------
def distancia_euclidea(a: Punto, b: Punto) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


# -------------------------------------------------
# Genera una instancia del mapa con hub, destinos y recargas
# -------------------------------------------------
def generar_instancia(n_destinos: int, semilla: int = 11,
                      limites_min=(0.0, 0.0), limites_max=(100.0, 100.0),
                      n_recargas: int = 2) -> Dict:

    rng = random.Random(semilla)

    vertices = []

    hub = {"id": 0, "tipo": "hub", "posicion": [50.0, 50.0]}
    vertices.append(hub)

    for i in range(1, 1 + n_destinos):
        x = rng.uniform(limites_min[0] + 5, limites_max[0] - 5)
        y = rng.uniform(limites_min[1] + 5, limites_max[1] - 5)
        vertices.append({"id": i, "tipo": "destino", "posicion": [x, y]})

    base = 1 + n_destinos
    for j in range(n_recargas):
        x = rng.uniform(limites_min[0] + 5, limites_max[0] - 5)
        y = rng.uniform(limites_min[1] + 5, limites_max[1] - 5)
        vertices.append({"id": base + j, "tipo": "recarga", "posicion": [x, y]})

    instancia = {
        "nombre": f"ciudad_N{n_destinos}_seed{semilla}",
        "limites": {"min": list(limites_min), "max": list(limites_max)},
        "hub_id": 0,
        "vertices": vertices
    }

    return instancia


# -------------------------------------------------
# Dibuja el mapa con los nodos y guarda la imagen
# -------------------------------------------------
def dibujar_instancia(instancia: Dict, ruta_png: str):

    vertices = instancia["vertices"]

    fig = plt.figure()
    ax = plt.gca()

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


# -------------------------------------------------
# Función principal: genera el mapa, guarda JSON y PNG
# -------------------------------------------------
def main():
    os.makedirs("instancias", exist_ok=True)
    os.makedirs("mapas", exist_ok=True)

    instancia = generar_instancia(n_destinos=5)

    ruta_json = os.path.join("instancias", f"{instancia['nombre']}.json")
    with open(ruta_json, "w", encoding="utf-8") as f:
        json.dump(instancia, f, ensure_ascii=False, indent=2)

    ruta_png = os.path.join("mapas", f"{instancia['nombre']}.png")
    dibujar_instancia(instancia, ruta_png)

    print("OK: mapagenerado")


if __name__ == "__main__":
    main()
