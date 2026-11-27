#!/usr/bin/env bash
# Sube el CSV al HDFS y deja evidencia de la distribucion por bloques.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
C="docker compose -f docker/docker-compose.yml exec -T namenode bash -c"
OUT="docs/salidas"
mkdir -p "$OUT"

$C 'hdfs dfs -mkdir -p /data/raw /data/out /data/tmp' | tee "$OUT/hdfs_mkdir.txt"
$C 'hdfs dfs -rm -f -skipTrash /data/raw/consumo_telefonia.csv || true'
$C 'hdfs dfs -put /workspace/data/staging/consumo_telefonia.csv /data/raw/consumo_telefonia.csv'

{
  echo "===== hdfs dfs -ls -h /data/raw ====="
  $C 'hdfs dfs -ls -h /data/raw'
  echo
  echo "===== hdfs dfs -stat '%n %b bytes %r replicas' ====="
  $C 'hdfs dfs -stat "%n %b bytes %r replicas" /data/raw/consumo_telefonia.csv'
  echo
  echo "===== hdfs fsck (bloques y ubicacion) ====="
  $C 'hdfs fsck /data/raw/consumo_telefonia.csv -files -blocks -locations'
  echo
  echo "===== hdfs dfsadmin -report ====="
  $C 'hdfs dfsadmin -report'
} | tee "$OUT/hdfs_carga.txt"

echo "CSV cargado en HDFS. Evidencia en $OUT/hdfs_carga.txt"
