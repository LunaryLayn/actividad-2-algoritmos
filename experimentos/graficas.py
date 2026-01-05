import matplotlib.pyplot as plt
import math

from experimentos.mediciones import ejecutar_benchmark
from experimentos.pareto import frontera_pareto, diversidad


def extraer_N(nombre):
    return int(nombre.split("_N")[1].split("_")[0])


def main():
    resultados = ejecutar_benchmark()

    tiempos = {"exact_bb": [], "geo_heuristic": [], "montecarlo": []}
    Ns = []

    for instancia, data in resultados.items():
        N = extraer_N(instancia)
        Ns.append(N)
        for alg in tiempos:
            tiempos[alg].append(data[alg]["tiempo"])

    # ---- Tiempo vs N ----
    for alg, vals in tiempos.items():
        plt.plot(Ns, vals, marker="o", label=alg)

    plt.xscale("log")
    plt.xlabel("N destinos")
    plt.ylabel("Tiempo medio (s)")
    plt.legend()
    plt.title("Tiempo vs N")
    plt.show()

    # ---- Pareto y diversidad ----
    for instancia, data in resultados.items():
        print(f"\nInstancia {instancia}")
        for alg, res in data.items():
            frontera = frontera_pareto(res["soluciones"])
            div = diversidad(frontera)
            print(f"  {alg}: |Pareto|={len(frontera)}, diversidad={div:.3f}")


if __name__ == "__main__":
    main()