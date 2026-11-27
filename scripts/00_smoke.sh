#!/usr/bin/env bash
# Prueba de humo: 1000 filas para validar HDFS + YARN + Streaming antes del dataset completo.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
mkdir -p docs/salidas

head -1001 data/staging/consumo_telefonia.csv > data/staging/smoke.csv

C="docker compose -f docker/docker-compose.yml exec -T namenode bash -c"
$C 'hdfs dfs -mkdir -p /data/tmp; hdfs dfs -rm -f /data/tmp/smoke.csv; hdfs dfs -put /workspace/data/staging/smoke.csv /data/tmp/smoke.csv; hdfs dfs -rm -r -f /data/tmp/smoke_out'

$C 'JAR=$(find $HADOOP_HOME/share/hadoop/tools/lib -name "hadoop-streaming-*.jar" | head -1); echo "STREAMING_JAR=$JAR"; yarn jar $JAR \
  -D mapreduce.job.name="SmokeTest" \
  -D mapreduce.job.reduces=1 \
  -files /workspace/jobs/streaming/mapper_agg.py,/workspace/jobs/streaming/reducer_sum.py \
  -mapper "python3 mapper_agg.py" \
  -combiner "python3 reducer_sum.py" \
  -reducer "python3 reducer_sum.py" \
  -input /data/tmp/smoke.csv \
  -output /data/tmp/smoke_out' 2>&1 | tee docs/salidas/smoke_test.log

$C 'hdfs dfs -text /data/tmp/smoke_out/part-*' | head -15
