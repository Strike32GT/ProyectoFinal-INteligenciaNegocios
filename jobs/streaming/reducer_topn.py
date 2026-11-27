#!/usr/bin/env python3
"""Job B etapa 2 - emite las 10 celdas con mayor trafico (1 reducer)."""
import sys

TOP = 10
registros = []

for linea in sys.stdin:
    partes = linea.rstrip("\n").split("\t")
    if len(partes) != 3:
        continue
    try:
        registros.append((float(partes[1]), partes[2]))
    except ValueError:
        continue

registros.sort(reverse=True)
for puesto, (mb, celda) in enumerate(registros[:TOP], 1):
    print(f"{puesto}\t{celda}\t{mb:.2f}")
