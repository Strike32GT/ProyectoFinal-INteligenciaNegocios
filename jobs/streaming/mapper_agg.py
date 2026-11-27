#!/usr/bin/env python3
"""Job A - mapper: consumo de MB, segundos, facturacion y conteo por departamento|tecnologia."""
import sys

for linea in sys.stdin:
    campos = linea.rstrip("\n").split(",")
    if len(campos) != 14 or campos[0] == "id_registro":
        continue
    try:
        clave = f"{campos[3]}|{campos[6]}"
        dur = float(campos[9])
        mb = float(campos[10])
        monto = float(campos[11])
    except (ValueError, IndexError):
        continue
    # El combiner (reducer_sum.py) suma estos cuatro numeros antes del shuffle.
    print(f"{clave}\t{mb:.2f},{dur:.1f},{monto:.2f},1")
