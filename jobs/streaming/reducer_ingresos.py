#!/usr/bin/env python3
"""Job D - total facturado, cantidad y ticket promedio por plan|departamento."""
import sys


def emitir(clave: str, total: float, cantidad: int) -> None:
    ticket = total / cantidad if cantidad else 0.0
    print(f"{clave}\t{total:.2f}\t{cantidad}\t{ticket:.2f}")


clave_actual = None
total = 0.0
cantidad = 0

for linea in sys.stdin:
    clave, separador, valores = linea.rstrip("\n").partition("\t")
    if not separador or not valores:
        continue
    partes = valores.split(",")
    if len(partes) != 4:
        continue
    try:
        monto = float(partes[0])
        cnt = int(float(partes[3]))
    except ValueError:
        continue

    if clave_actual is None:
        clave_actual = clave
    elif clave != clave_actual:
        emitir(clave_actual, total, cantidad)
        total, cantidad = 0.0, 0
        clave_actual = clave

    total += monto
    cantidad += cnt

if clave_actual is not None:
    emitir(clave_actual, total, cantidad)
