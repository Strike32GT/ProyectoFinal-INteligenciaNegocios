#!/usr/bin/env python3
"""Job B etapa 1 - agrega trafico por celda (estacion base)."""
import sys

for linea in sys.stdin:
    campos = linea.rstrip("\n").split(",")
    if len(campos) != 14 or campos[0] == "id_registro":
        continue
    try:
        mb = float(campos[10])
    except ValueError:
        continue
    # Reutiliza reducer_sum: campos = mb, segundos, monto, conteo
    print(f"{campos[13]}\t{mb:.2f},0.0,0.0,1")
