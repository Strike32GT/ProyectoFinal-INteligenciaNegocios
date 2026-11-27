#!/usr/bin/env python3
"""Job D - facturacion por plan y departamento (ticket promedio)."""
import sys

for linea in sys.stdin:
    campos = linea.rstrip("\n").split(",")
    if len(campos) != 14 or campos[0] == "id_registro":
        continue
    try:
        monto = float(campos[11])
    except ValueError:
        continue
    clave = f"{campos[8]}|{campos[3]}"
    print(f"{clave}\t{monto:.2f},0.0,0.0,1")
