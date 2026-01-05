import time
import tracemalloc
import os
import json

from statistics import mean
from typing import Dict

from exact_bb.exact_bb import resolver_branch_and_bound
from geo_heuristic.geo_heuristic import resolver_geo_heuristic
from metaheuristic.montecarlo import resolver_montecarlo
from modelo.grafo import evaluar_ruta


ALGORITMOS = {
    "exact_bb": resolver_branch_and_bound,
    "geo_heuristic": resolver_geo_heuristic,
    "montecarlo": resolver_montecarlo
}

TIMEOUT_MAX = 10.0


def cargar_instancias(carpeta="instancias") -> Dict[str, Dict]:
    print(f"Cargando instancias desde '{carpeta}/'")
    instancias = {}

    for f in sorted(os.listdir(carpeta)):
        if f.endswith(".json"):
            with open(os.path.join(carpeta, f), "r", encoding="utf-8") as fh:
                inst = json.load(fh)
                instancias[inst["nombre"]] = inst
                print(f"Instancia cargada: {inst['nombre']}")

    print()
    return instancias


def medir_algoritmo(funcion, nombre_algoritmo: str,
                    instancia: Dict, repeticiones=5):

    print(f"Algoritmo {nombre_algoritmo} ({repeticiones} repeticiones)")

    tiempos = []
    memorias = []
    soluciones = []

    for i in range(repeticiones):
        print(f"  Replica {i + 1}/{repeticiones}")

        tracemalloc.start()
        t0 = time.perf_counter()

        resultado = funcion(instancia)

        t1 = time.perf_counter()
        _, pico = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        tiempo = t1 - t0
        memoria = pico / 1024

        tiempos.append(min(tiempo, TIMEOUT_MAX))
        memorias.append(memoria)

        if tiempo > TIMEOUT_MAX:
            print(f"    TIMEOUT ({tiempo:.2f}s)")
            continue

        print(f"    Tiempo: {tiempo:.4f}s | Memoria pico: {memoria:.1f} KB")

        if resultado is None:
            print("    Sin solucion")
            continue

        ruta = resultado[0] if isinstance(resultado, tuple) else resultado
        valida, dist, riesgo, rec, _ = evaluar_ruta(instancia, ruta)

        if valida:
            soluciones.append((rec, riesgo, dist))
            print(f"    Solucion valida: rec={rec}, riesgo={riesgo}, dist={dist:.2f}")
        else:
            print("    Ruta invalida")

    resumen = {
        "tiempo": mean(tiempos),
        "memoria": mean(memorias),
        "soluciones": soluciones
    }

    print(
        f"Resumen {nombre_algoritmo}: "
        f"tiempo medio={resumen['tiempo']:.4f}s, "
        f"memoria media={resumen['memoria']:.1f} KB, "
        f"soluciones={len(soluciones)}\n"
    )

    return resumen


def ejecutar_benchmark():
    print("Inicio benchmark\n")

    instancias = cargar_instancias()
    resultados = {}

    for nombre_instancia, instancia in instancias.items():
        print(f"Instancia {nombre_instancia}")
        resultados[nombre_instancia] = {}

        for alg, func in ALGORITMOS.items():

            # Calcular número de destinos
            n_destinos = len([v for v in instancia["vertices"] if v["tipo"] == "destino"])

            # Limitar Branch & Bound solo a N=10
            if alg == "exact_bb" and n_destinos != 10:
                print(f"Algoritmo exact_bb omitido para N={n_destinos}\n")
                continue

            resultados[nombre_instancia][alg] = medir_algoritmo(
                func,
                alg,
                instancia
            )


    print("Fin benchmark\n")
    return resultados


if __name__ == "__main__":
    resultados = ejecutar_benchmark()

    print("Resumen final")
    for inst, data in resultados.items():
        print(f"\nInstancia {inst}")
        for alg, res in data.items():
            print(
                f"{alg}: "
                f"tiempo={res['tiempo']:.4f}s, "
                f"memoria={res['memoria']:.1f} KB, "
                f"soluciones={len(res['soluciones'])}"
            )
