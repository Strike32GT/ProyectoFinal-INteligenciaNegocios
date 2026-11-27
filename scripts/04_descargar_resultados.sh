#!/usr/bin/env bash
# Baja las salidas de HDFS al carpeta local data/output para analizarlas.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
mkdir -p data/output
C="docker compose -f docker/docker-compose.yml exec -T namenode bash -c"

for SALIDA in jobA_consumo_depto_tec jobB1_celdas_agg jobB2_top10_celdas \
              jobC_fallos_operador_hora jobD_ingresos_plan; do
  $C "hdfs dfs -get -f /data/out/$SALIDA /workspace/data/output/" 
done

echo "Resultados descargados en data/output/:"
find data/output -maxdepth 2 -type f
