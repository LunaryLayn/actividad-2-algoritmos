import os
import matplotlib.pyplot as plt

from experimentos.mediciones import ejecutar_benchmark
from experimentos.pareto import (
    frontera_pareto,
    hipervolumen_2d,
    diversidad_frontera
)


def filtrar_instancias_N10(resultados):
    return {
        k: v for k, v in resultados.items()
        if "_N10_" in k
    }


def graficar_pareto(resultados_N10):
    plt.figure()

    for inst, datos in resultados_N10.items():
        for alg, res in datos.items():
            sols = res["soluciones"]
            if not sols:
                continue

            frontera = frontera_pareto(sols)
            riesgos = [s[1] for s in frontera]
            distancias = [s[2] for s in frontera]

            plt.scatter(distancias, riesgos, label=f"{alg}")

    plt.xlabel("Distancia total")
    plt.ylabel("Riesgo total")
    plt.title("Frontera de Pareto (N=10)")
    plt.legend()
    plt.grid(True)
    plt.show()


def graficar_hipervolumen(resultados_N10):
    plt.figure()

    for inst, datos in resultados_N10.items():
        for alg, res in datos.items():
            sols = res["soluciones"]
            if not sols:
                continue

            frontera = frontera_pareto(sols)
            hv = hipervolumen_2d(frontera, ref_riesgo=10, ref_distancia=600)
            plt.bar(alg, hv)

    plt.title("Hipervolumen dominado (N=10)")
    plt.ylabel("Hipervolumen")
    plt.show()


def graficar_diversidad(resultados_N10):
    plt.figure()

    for inst, datos in resultados_N10.items():
        for alg, res in datos.items():
            sols = res["soluciones"]
            if not sols:
                continue

            frontera = frontera_pareto(sols)
            div = diversidad_frontera(frontera)
            plt.bar(alg, div)

    plt.title("Diversidad de la frontera (N=10)")
    plt.ylabel("Distancia media")
    plt.show()


def main():
    resultados = ejecutar_benchmark()
    resultados_N10 = filtrar_instancias_N10(resultados)

    graficar_pareto(resultados_N10)
    graficar_hipervolumen(resultados_N10)
    graficar_diversidad(resultados_N10)


if __name__ == "__main__":
    main()
