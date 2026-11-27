#!/usr/bin/env python3
"""Job B etapa 2 - une todas las celdas en una sola clave para ordenar el Top-N."""
import sys

for linea in sys.stdin:
    clave, _, valores = linea.rstrip("\n").partition("\t")
    if not valores:
        continue
    mb = valores.split(",")[0]
    print(f"TOP\t{mb}\t{clave}")
