#!/usr/bin/env bash
# Construye la imagen y levanta el cluster Hadoop completo.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

docker compose -f docker/docker-compose.yml build
docker compose -f docker/docker-compose.yml up -d

echo "Esperando a que HDFS salga del modo seguro..."
until docker compose -f docker/docker-compose.yml exec -T namenode \
      bash -c 'hdfs dfsadmin -safemode get 2>/dev/null | grep -q "Safe mode is OFF"'; do
  sleep 3
done

wait_jps() {
  local servicio="$1" proceso="$2"
  echo "Esperando ${proceso} en ${servicio}..."
  until docker compose -f docker/docker-compose.yml exec -T "$servicio" \
        bash -c "jps | grep -q '${proceso}'"; do
    sleep 2
  done
}

wait_jps namenode NameNode
wait_jps datanode1 DataNode
wait_jps datanode2 DataNode
wait_jps resourcemanager ResourceManager
wait_jps nodemanager NodeManager
wait_jps historyserver JobHistoryServer

mkdir -p docs/salidas
{
echo "===== jps: NameNode ====="
docker compose -f docker/docker-compose.yml exec -T namenode jps
echo "===== jps: DataNode1 ====="
docker compose -f docker/docker-compose.yml exec -T datanode1 jps
echo "===== jps: DataNode2 ====="
docker compose -f docker/docker-compose.yml exec -T datanode2 jps
echo "===== jps: ResourceManager ====="
docker compose -f docker/docker-compose.yml exec -T resourcemanager jps
echo "===== jps: NodeManager ====="
docker compose -f docker/docker-compose.yml exec -T nodemanager jps
echo "===== jps: HistoryServer ====="
docker compose -f docker/docker-compose.yml exec -T historyserver jps

docker compose -f docker/docker-compose.yml exec -T namenode hdfs dfsadmin -report
} | tee docs/salidas/jps_namenode.txt
echo "Cluster listo. UIs: NameNode http://localhost:9870 | YARN http://localhost:8088"
