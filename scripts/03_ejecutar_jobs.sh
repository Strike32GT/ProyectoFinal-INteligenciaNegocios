#!/usr/bin/env bash
# Ejecuta los 4 trabajos MapReduce (Hadoop Streaming con Python) sobre YARN.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
OUT="docs/salidas"
mkdir -p "$OUT"
: > "$OUT/tiempos_hadoop.txt"

run_job() {
  local nombre="$1" ; shift
  local inicio fin
  inicio=$(date +%s)
  echo "================================================================"
  echo " EJECUTANDO: $nombre"
  echo "================================================================"
  docker compose -f docker/docker-compose.yml exec -T namenode bash -c "$*" 2>&1 | tee "$OUT/${nombre}.log"
  fin=$(date +%s)
  echo "$nombre $((fin-inicio))" >> "$OUT/tiempos_hadoop.txt"
}

PRE='JAR=$(find $HADOOP_HOME/share/hadoop/tools/lib -name "hadoop-streaming-*.jar" | head -1); '

run_job jobA_consumo_depto_tec "$PRE"'hdfs dfs -rm -r -f /data/out/jobA_consumo_depto_tec; yarn jar $JAR \
  -D mapreduce.job.name="JobA_Consumo_Depto_Tecnologia" \
  -D mapreduce.job.reduces=2 \
  -D mapreduce.input.fileinputformat.split.maxsize=67108864 \
  -files /workspace/jobs/streaming/mapper_agg.py,/workspace/jobs/streaming/reducer_sum.py \
  -mapper "python3 mapper_agg.py" \
  -combiner "python3 reducer_sum.py" \
  -reducer "python3 reducer_sum.py" \
  -input /data/raw/consumo_telefonia.csv \
  -output /data/out/jobA_consumo_depto_tec'

run_job jobB1_celdas_agg "$PRE"'hdfs dfs -rm -r -f /data/out/jobB1_celdas_agg; yarn jar $JAR \
  -D mapreduce.job.name="JobB1_Trafico_Celdas" \
  -D mapreduce.job.reduces=2 \
  -D mapreduce.input.fileinputformat.split.maxsize=67108864 \
  -files /workspace/jobs/streaming/mapper_celda.py,/workspace/jobs/streaming/reducer_sum.py \
  -mapper "python3 mapper_celda.py" \
  -combiner "python3 reducer_sum.py" \
  -reducer "python3 reducer_sum.py" \
  -input /data/raw/consumo_telefonia.csv \
  -output /data/out/jobB1_celdas_agg'

run_job jobB2_top10_celdas "$PRE"'hdfs dfs -rm -r -f /data/out/jobB2_top10_celdas; yarn jar $JAR \
  -D mapreduce.job.name="JobB2_Top10_Celdas" \
  -D mapreduce.job.reduces=1 \
  -files /workspace/jobs/streaming/mapper_topn.py,/workspace/jobs/streaming/reducer_topn.py \
  -mapper "python3 mapper_topn.py" \
  -reducer "python3 reducer_topn.py" \
  -input /data/out/jobB1_celdas_agg/part-* \
  -output /data/out/jobB2_top10_celdas'

run_job jobC_fallos_operador_hora "$PRE"'hdfs dfs -rm -r -f /data/out/jobC_fallos_operador_hora; yarn jar $JAR \
  -D mapreduce.job.name="JobC_Fallos_Operador_Hora" \
  -D mapreduce.job.reduces=2 \
  -D mapreduce.input.fileinputformat.split.maxsize=67108864 \
  -files /workspace/jobs/streaming/mapper_fallos.py,/workspace/jobs/streaming/reducer_fallos.py \
  -mapper "python3 mapper_fallos.py" \
  -reducer "python3 reducer_fallos.py" \
  -input /data/raw/consumo_telefonia.csv \
  -output /data/out/jobC_fallos_operador_hora'

run_job jobD_ingresos_plan "$PRE"'hdfs dfs -rm -r -f /data/out/jobD_ingresos_plan; yarn jar $JAR \
  -D mapreduce.job.name="JobD_Ingresos_Plan_Depto" \
  -D mapreduce.job.reduces=2 \
  -D mapreduce.input.fileinputformat.split.maxsize=67108864 \
  -files /workspace/jobs/streaming/mapper_ingresos.py,/workspace/jobs/streaming/reducer_sum.py,/workspace/jobs/streaming/reducer_ingresos.py \
  -mapper "python3 mapper_ingresos.py" \
  -combiner "python3 reducer_sum.py" \
  -reducer "python3 reducer_ingresos.py" \
  -input /data/raw/consumo_telefonia.csv \
  -output /data/out/jobD_ingresos_plan'

{
  echo "===== yarn application -list -appStates ALL ====="
  docker compose -f docker/docker-compose.yml exec -T namenode bash -c 'yarn application -list -appStates ALL'
  echo
  echo "===== hdfs dfs -ls -h /data/out ====="
  docker compose -f docker/docker-compose.yml exec -T namenode bash -c 'hdfs dfs -ls -h /data/out'
} | tee "$OUT/yarn_resumen.txt"

echo "Jobs terminados. Logs y contadores en $OUT/"
