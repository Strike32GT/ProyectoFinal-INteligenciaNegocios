#!/usr/bin/env python3
"""
Suma generica de 4 campos agrupando claves consecutivas.

IMPORTANTE (Hadoop Streaming): el reducer recibe cada registro en una linea
"clave\tvalores"; las claves iguales llegan juntas pero NO vienen fusionadas.
Por eso hay que acumular hasta que cambie la clave y solo entonces emitir.
Se usa como reducer y tambien como combiner en losjobs A, B1 y D.
"""
import sys


def emitir(clave: str, acc: list[float]) -> None:
    print(f"{clave}\t{acc[0]:.2f},{acc[1]:.1f},{acc[2]:.2f},{int(acc[3])}")


clave_actual: str | None = None
acumulado = [0.0, 0.0, 0.0, 0.0]

for linea in sys.stdin:
    clave, separador, valores = linea.rstrip("\n").partition("\t")
    if not separador or not valores:
        continue
    partes = valores.split(",")
    if len(partes) != 4:
        continue
    try:
        nums = [float(p) for p in partes]
    except ValueError:
        continue

    if clave_actual is None:
        clave_actual = clave
    elif clave != clave_actual:
        emitir(clave_actual, acumulado)
        acumulado = [0.0, 0.0, 0.0, 0.0]
        clave_actual = clave

    for i in range(4):
        acumulado[i] += nums[i]

if clave_actual is not None:
    emitir(clave_actual, acumulado)
