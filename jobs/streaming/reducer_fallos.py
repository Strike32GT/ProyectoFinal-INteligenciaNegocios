#!/usr/bin/env python3
"""Job C - acumula totales por operador|hora y calcula la tasa de fallos."""
import sys


def emitir(clave: str, total: int, fallos: int) -> None:
    if total > 0:
        print(f"{clave}\t{total}\t{fallos}\t{100.0 * fallos / total:.3f}")


clave_actual = None
total = 0
fallos = 0

for linea in sys.stdin:
    clave, separador, valores = linea.rstrip("\n").partition("\t")
    if not separador or not valores:
        continue
    partes = valores.split(",")
    if len(partes) < 2:
        continue
    try:
        n = int(float(partes[0]))
        f = int(float(partes[1]))
    except ValueError:
        continue

    if clave_actual is None:
        clave_actual = clave
    elif clave != clave_actual:
        emitir(clave_actual, total, fallos)
        total, fallos = 0, 0
        clave_actual = clave

    total += n
    fallos += f

if clave_actual is not None:
    emitir(clave_actual, total, fallos)
