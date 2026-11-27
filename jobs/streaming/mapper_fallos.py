#!/usr/bin/env python3
"""Job C - tasa de fallos por operador y franja horaria (hora del dia)."""
import sys

for linea in sys.stdin:
    campos = linea.rstrip("\n").split(",")
    if len(campos) != 14 or campos[0] == "id_registro":
        continue
    try:
        hora = campos[1].split(" ")[1][:2]
    except (IndexError, ValueError):
        continue
    fallo = 1 if campos[12] != "completado" else 0
    clave = f"{campos[5]}|{hora}"
    print(f"{clave}\t1,{fallo},0,0")
