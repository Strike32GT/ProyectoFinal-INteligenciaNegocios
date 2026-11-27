#!/usr/bin/env python3
"""
Fase SAMPLE (SEMMA): genera el "banco de volumenes de datos" de telefonía.

1) Crea un Excel con 2,000,000 de registros usando XlsxWriter en modo
   constant_memory (no carga todo en RAM).
2) Convierte ese Excel a CSV recorriéndolo en modo read_only con openpyxl.
   Hadoop no lee .xlsx, por eso el CSV es el formato que se sube a HDFS.

Uso:  python scripts/gen_dataset.py --rows 2000000
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import time
from pathlib import Path

import numpy as np
import openpyxl
import xlsxwriter

# Limite fisico del formato XLSX: 1,048,576 filas por hoja (incluida la cabecera).
MAX_FILAS_XLSX = 1_048_576
MAX_DATOS_XLSX = MAX_FILAS_XLSX - 1

HEADER = [
    "id_registro", "fecha_hora", "cliente_hash", "departamento", "ciudad",
    "operador", "tecnologia", "tipo_servicio", "plan", "duracion_seg",
    "mb_consumidos", "monto_facturado", "estado", "celda_id",
]

DEPTOS = ["Lima", "Arequipa", "Cusco", "La Libertad", "Piura",
          "Junín", "Puno", "Lambayeque", "Ica", "Áncash"]
P_DEPTO = [0.28, 0.11, 0.07, 0.09, 0.08, 0.07, 0.06, 0.08, 0.08, 0.08]
CIUDADES = {
    "Lima": ["Lima", "Callao"], "Arequipa": ["Arequipa"], "Cusco": ["Cusco"],
    "La Libertad": ["Trujillo"], "Piura": ["Piura", "Talara"],
    "Junín": ["Huancayo"], "Puno": ["Puno"], "Lambayeque": ["Chiclayo"],
    "Ica": ["Ica", "Chincha"], "Áncash": ["Huaraz", "Chimbote"],
}
OPERADORES = ["Movistar", "Claro", "Entel", "Bitel"]
P_OPERADOR = [0.34, 0.30, 0.25, 0.11]
TECNOLOGIAS = ["2G", "3G", "4G", "5G"]
P_TECNOLOGIA = [0.06, 0.19, 0.60, 0.15]
SERVICIOS = ["voz", "SMS", "datos"]
P_SERVICIO = [0.30, 0.10, 0.60]
PLANES = ["prepago", "postpago", "corporativo"]
P_PLAN = [0.62, 0.32, 0.06]
ESTADOS = ["completado", "fallido", "caído"]
P_ESTADO = [0.965, 0.025, 0.010]


def generar_excel(path: Path, n: int, seed: int) -> None:
    rng = np.random.default_rng(seed)
    inicio = int(dt.datetime(2025, 1, 1).timestamp())
    fin = int(dt.datetime(2026, 1, 1).timestamp())

    depto = rng.choice(DEPTOS, n, p=P_DEPTO)
    operador = rng.choice(OPERADORES, n, p=P_OPERADOR)
    tecnologia = rng.choice(TECNOLOGIAS, n, p=P_TECNOLOGIA)
    servicio = rng.choice(SERVICIOS, n, p=P_SERVICIO)
    plan = rng.choice(PLANES, n, p=P_PLAN)
    estado = rng.choice(ESTADOS, n, p=P_ESTADO)
    segundos = rng.integers(1, 2400, n)
    mb = np.round(rng.gamma(shape=1.6, scale=90.0, size=n), 2)
    mb = np.clip(mb, 0.1, 4096)
    monto = np.round(0.35 + mb * 0.0025 + segundos * 0.0015
                     + rng.normal(0, 0.35, n), 2)
    monto = np.clip(monto, 0.3, None)
    timestamps = rng.integers(inicio, fin, n)

    # Vectoriza las partes costosas; el bucle solo junta y escribe filas.
    horas = np.array([dt.datetime.fromtimestamp(int(t)).strftime("%Y-%m-%d %H:%M:%S")
                      for t in timestamps], dtype=object)
    hashes = np.array([hashlib.sha1(f"{seed}:{i}".encode()).hexdigest()[:10]
                       for i in range(n)], dtype=object)
    celdas = np.array([f"CEL-{rng.integers(1, 10000):05d}" for _ in range(n)], dtype=object)
    ciudades = np.array([CIUDADES[d][int(rng.integers(0, len(CIUDADES[d])))]
                         for d in depto], dtype=object)

    path.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    wb = xlsxwriter.Workbook(str(path), {"constant_memory": True, "use_zip64": True})
    # El formato XLSX admitemaximo 1,048,576 filas por hoja; para 2 M se reparten en 2 hojas.
    inicio = 0
    numero_hoja = 0
    while inicio < n:
        numero_hoja += 1
        ws = wb.add_worksheet(f"datos_{numero_hoja}")
        ws.write_row(0, 0, HEADER)
        fin = min(inicio + MAX_DATOS_XLSX, n)
        for i in range(inicio, fin):
            ws.write_row(i - inicio + 1, 0, [
                i + 1, horas[i], hashes[i], str(depto[i]), str(ciudades[i]),
                str(operador[i]), str(tecnologia[i]), str(servicio[i]), str(plan[i]),
                int(segundos[i]), float(mb[i]), float(monto[i]), str(estado[i]), str(celdas[i]),
            ])
        print(f"  hoja {numero_hoja}: filas {inicio+1:,} a {fin:,}")
        inicio = fin
    wb.close()
    print(f"[Excel] {n:,} filas en {numero_hoja} hojas -> {path} ({time.time()-t0:.1f}s)")


def excel_a_csv(xlsx: Path, csv: Path) -> int:
    t0 = time.time()
    csv.parent.mkdir(parents=True, exist_ok=True)
    filas = 0
    wb = openpyxl.load_workbook(xlsx, read_only=True, data_only=True)
    try:
        with csv.open("w", encoding="utf-8", newline="") as fh:
            fh.write(",".join(HEADER) + "\n")
            for ws in wb.worksheets:
                print(f"  leyendo hoja {ws.title}...")
                for fila in ws.iter_rows(values_only=True):
                    if fila[0] == "id_registro":   # cabecera de cada hoja
                        continue
                    valores = ["" if v is None else str(v) for v in fila]
                    fh.write(",".join(valores) + "\n")
                    filas += 1
    finally:
        wb.close()
    print(f"[CSV] {filas:,} registros -> {csv} ({time.time()-t0:.1f}s)")
    return filas


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", type=int, default=2_000_000)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    ap.add_argument("--no-excel", action="store_true",
                    help="Reutiliza un Excel ya generado y solo convierte a CSV")
    args = ap.parse_args()

    xlsx = args.root / "data" / "raw" / "consumo_telefonia.xlsx"
    csv = args.root / "data" / "staging" / "consumo_telefonia.csv"

    if not args.no_excel:
        generar_excel(xlsx, args.rows, args.seed)
    filas = excel_a_csv(xlsx, csv)

    stats = args.root / "docs" / "salidas"
    stats.mkdir(parents=True, exist_ok=True)
    (stats / "dataset_stats.txt").write_text(
        f"Registros de datos: {filas:,}\n"
        f"Filas del CSV (incluye cabecera): {filas+1:,}\n"
        f"Hojas del Excel: {len(openpyxl.load_workbook(xlsx, read_only=True).sheetnames)}\n"
        f"(XLSX admite maximo 1,048,576 filas por hoja; se usaron 2 hojas)\n"
        f"Excel: {xlsx} ({xlsx.stat().st_size/1024/1024:.1f} MB)\n"
        f"CSV:   {csv} ({csv.stat().st_size/1024/1024:.1f} MB)\n"
        f"Columnas: {', '.join(HEADER)}\n",
        encoding="utf-8",
    )
    print(f"[OK] Dataset listo: {filas:,} registros, {csv.stat().st_size/1024/1024:.1f} MB")


if __name__ == "__main__":
    main()
