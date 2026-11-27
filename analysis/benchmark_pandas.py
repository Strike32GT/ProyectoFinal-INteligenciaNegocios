#!/usr/bin/env python3
"""
Comparacion Hadoop MapReduce vs Pandas local (criterio 3 de la rubrica:
justificar la eleccion frente a otras alternativas).
"""
from __future__ import annotations

import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CSV = ROOT / "data" / "staging" / "consumo_telefonia.csv"
SALIDAS = ROOT / "docs" / "salidas"


def main() -> None:
    t0 = time.perf_counter()
    df = pd.read_csv(CSV, usecols=["departamento", "tecnologia", "mb_consumidos", "monto_facturado"])
    t_read = time.perf_counter() - t0

    t0 = time.perf_counter()
    res = df.groupby(["departamento", "tecnologia"])["mb_consumidos"].sum()
    t_group = time.perf_counter() - t0
    total = t_read + t_group

    tiempos: dict[str, int] = {}
    f = SALIDAS / "tiempos_hadoop.txt"
    if f.exists():
        for linea in f.read_text(encoding="utf-8").splitlines():
            partes = linea.split()
            if len(partes) == 2 and partes[1].isdigit():
                tiempos[partes[0]] = int(partes[1])
    hadoop = tiempos.get("jobA_consumo_depto_tec", 0)

    texto = [
        "BENCHMARK: HADOOP MAPREDUCE vs PANDAS LOCAL",
        "=" * 62,
        f"Filas leidas: {len(df):,}",
        f"Tamaño del CSV: {CSV.stat().st_size/1024/1024:.1f} MB",
        "",
        "PANDAS (una sola maquina, sin paralelismo):",
        f"  lectura CSV          : {t_read:.2f} s",
        f"  groupby + suma       : {t_group:.2f} s",
        f"  TOTAL                : {total:.2f} s",
        f"  Memoria del DataFrame: {df.memory_usage(deep=True).sum()/1024/1024:.1f} MB",
        "",
        "HADOOP MAPREDUCE/YARN (Job A, 4 mappers + 2 reducers, 2 DataNodes):",
        f"  TOTAL (incluye arranque de contenedores): {hadoop} s" if hadoop else "  TOTAL: (sin medir)",
        "",
        "LECTURA PARA EL INFORME:",
        "- Pandas gana en velocidad pura con este volumen: no hay arranque de YARN ni shuffle.",
        "- Hadoop tarda mas en un dataset de 200 MB, pero el costo es casi constante:",
        "  al crecer a cientos de GB, el trabajo se reparte entre nodos y Pandas agota la RAM.",
        "- Hadoop ademas replica los datos (tolerancia a fallos) y reintenta tareas fallidas.",
        "- Decisión: para 200 MB se podria usar Pandas; se eligio Hadoop porque el caso",
        "  de negocio es un dataset mensual que crece y debe procesarse de forma repetible.",
        f"- Grupos resultantes: {len(res)}",
    ]
    salida = SALIDAS / "benchmark.txt"
    salida.write_text("\n".join(texto), encoding="utf-8")
    print("\n".join(texto))


if __name__ == "__main__":
    main()
