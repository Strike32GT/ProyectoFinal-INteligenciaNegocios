#!/usr/bin/env python3
"""
Fase ASSESS: lee las salidas de MapReduce, genera graficos y un resumen
ejecutivo con hallazgos de negocio para el informe.
"""
from __future__ import annotations

import glob
import gzip
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "output"
IMG = ROOT / "docs" / "img"
SALIDAS = ROOT / "docs" / "salidas"
IMG.mkdir(parents=True, exist_ok=True)
SALIDAS.mkdir(parents=True, exist_ok=True)


def leer_partes(carpeta: str, sep: str = "\t", header=None) -> pd.DataFrame:
    archivos = sorted(glob.glob(str(OUT / carpeta / "part-*")))
    if not archivos:
        raise FileNotFoundError(f"No hay salidas en {OUT/carpeta}")
    dfs = []
    for f in archivos:
        abrir = gzip.open if f.endswith(".gz") else open
        with abrir(f, "rt", encoding="utf-8") as fh:
            dfs.append(pd.read_csv(fh, sep=sep, header=header, engine="python"))
    return pd.concat(dfs, ignore_index=True)


def main() -> None:
    # ---------- Job A: consumo por departamento y tecnologia ----------
    a = leer_partes("jobA_consumo_depto_tec")
    a.columns = ["clave", "valores"]
    a[["departamento", "tecnologia"]] = a["clave"].str.split("|", expand=True)
    a[["mb", "segundos", "facturado", "registros"]] = (
        a["valores"].str.split(",", expand=True).astype(float)
    )
    por_depto = a.groupby("departamento")["mb"].sum().sort_values(ascending=False)
    por_tec = a.groupby("tecnologia")["mb"].sum().sort_values(ascending=False)

    fig, ax = plt.subplots(figsize=(9, 4.8))
    por_depto.plot(kind="bar", ax=ax, color="#0b6e4f")
    ax.set_title("Tráfico de datos (MB) por departamento")
    ax.set_xlabel("Departamento"); ax.set_ylabel("MB consumidos")
    ax.tick_params(axis="x", rotation=35)
    fig.tight_layout(); fig.savefig(IMG / "consumo_por_departamento.png", dpi=140); plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4.5))
    por_tec.plot(kind="bar", ax=ax, color="#2563a6")
    ax.set_title("Tráfico de datos (MB) por tecnología de acceso")
    ax.set_xlabel("Tecnología"); ax.set_ylabel("MB consumidos")
    fig.tight_layout(); fig.savefig(IMG / "consumo_por_tecnologia.png", dpi=140); plt.close(fig)

    # ---------- Job B: Top 10 de celdas ----------
    b = leer_partes("jobB2_top10_celdas")
    b.columns = ["puesto", "celda", "mb"]
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(b["celda"][::-1], b["mb"][::-1], color="#b45309")
    ax.set_title("Top 10 de celdas con mayor tráfico")
    ax.set_xlabel("MB consumidos"); ax.set_ylabel("Celda")
    fig.tight_layout(); fig.savefig(IMG / "top10_celdas.png", dpi=140); plt.close(fig)

    # ---------- Job C: fallos por operador y hora ----------
    c = leer_partes("jobC_fallos_operador_hora")
    c.columns = ["clave", "total", "fallos", "tasa"]
    c[["operador", "hora"]] = c["clave"].str.split("|", expand=True)
    c["tasa"] = c["tasa"].astype(float)
    por_hora = c.groupby("hora")["tasa"].mean().sort_index()

    fig, ax = plt.subplots(figsize=(9, 4.5))
    for op, grupo in c.groupby("operador"):
        ax.plot(grupo["hora"].sort_values(), grupo.sort_values("hora")["tasa"], marker="o", label=op)
    ax.set_title("Tasa de fallos por operador y franja horaria")
    ax.set_xlabel("Hora del día"); ax.set_ylabel("Fallos (%)"); ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(IMG / "fallos_por_hora.png", dpi=140); plt.close(fig)

    # ---------- Job D: ingresos por plan ----------
    d = leer_partes("jobD_ingresos_plan")
    d.columns = ["clave", "total", "registros", "ticket"]
    d[["plan", "departamento"]] = d["clave"].str.split("|", expand=True)
    d["total"] = d["total"].astype(float)
    d["ticket"] = d["ticket"].astype(float)
    ticket_plan = d.groupby("plan")["ticket"].mean().sort_values(ascending=False)

    fig, ax = plt.subplots(figsize=(7, 4.5))
    ticket_plan.plot(kind="bar", ax=ax, color="#7c3aed")
    ax.set_title("Ticket promedio por tipo de plan")
    ax.set_xlabel("Plan"); ax.set_ylabel("Soles por registro")
    fig.tight_layout(); fig.savefig(IMG / "ticket_por_plan.png", dpi=140); plt.close(fig)

    # ---------- Resumen ejecutivo ----------
    lineas = [
        "RESUMEN EJECUTIVO - ANALISIS DE CONSUMO DE TELEFONIA",
        "=" * 60,
        f"Registros procesados (Job A): {int(a['registros'].sum()):,}",
        f"Tráfico total: {a['mb'].sum():,.0f} MB  ({a['mb'].sum()/1024:,.1f} GB)",
        f"Departamento con mayor tráfico: {por_depto.index[0]} ({por_depto.iloc[0]:,.0f} MB)",
        f"Tecnología dominante: {por_tec.index[0]} ({por_tec.iloc[0]/a['mb'].sum()*100:.1f}%)",
        f"Celda con mayor tráfico: {b.iloc[0]['celda']} ({b.iloc[0]['mb']:,.0f} MB)",
        f"Hora con mayor tasa de fallos: {por_hora.idxmax()} h ({por_hora.max():.3f}%)",
        (f"Ticket promedio por plan: {ticket_plan.index[0]} S/ {ticket_plan.iloc[0]:.2f} "
         f"(los 3 planes están empatados en ~S/ {ticket_plan.iloc[0]:.2f})"),
        f"Ingreso total facturado: S/ {d['total'].sum():,.2f}",
        "",
        "HALLAZGOS DE NEGOCIO",
        "-" * 60,
        f"1. {por_depto.index[0]} concentra el {por_depto.iloc[0]/a['mb'].sum()*100:.1f}% del",
        "   tráfico; justifica priorizar inversión en capacidad de red en esa región.",
        f"2. El tráfico se concentra en 4G/5G ({por_tec.get('4G',0)/a['mb'].sum()*100:.1f}% y",
        f"   {por_tec.get('5G',0)/a['mb'].sum()*100:.1f}%): el despliegue debe seguir esa curva.",
        f"3. La celda {b.iloc[0]['celda']} lidera el tráfico; las 10 primeras son candidatas",
        "   a ampliación de capacidad o descongestión.",
        f"4. La hora {por_hora.idxmax()} concentra la mayor tasa de fallos:",
        "   permite programar mantenimiento fuera de esa franja.",
        f"5. El ticket promedio es casi idéntico en los 3 planes (S/ {ticket_plan.iloc[0]:.2f}):",
        "   el generador no relacionó monto con plan, por lo que NO hay evidencia de que",
        "   corporativo sea más rentable; esa hipótesis requiere otro dataset para probarse.",
    ]
    (SALIDAS / "analisis_resumen.txt").write_text("\n".join(lineas), encoding="utf-8")
    print("\n".join(lineas))
    print(f"\nGraficos guardados en {IMG}")


if __name__ == "__main__":
    main()
