#!/usr/bin/env bash
# Arranca UN unico daemon segun el rol. Evita tener que configurar SSH entre
# contenedores (start-dfs.sh lo exigiria) y hace mas visible cada componente.
set -e

ROLE="${1:-namenode}"

wait_for() {
  local host="$1" port="$2" name="$3"
  echo "[arranque] Esperando a ${name} (${host}:${port})..."
  until nc -z "$host" "$port" 2>/dev/null; do
    sleep 2
  done
  echo "[arranque] ${name} disponible."
}

wait_for_hdfs_writable() {
  echo "[arranque] Esperando a que HDFS salga del modo seguro..."
  until hdfs dfsadmin -safemode get 2>/dev/null | grep -q "Safe mode is OFF"; do
    sleep 2
  done
  echo "[arranque] HDFS disponible para escritura."
}

case "$ROLE" in
  namenode)
    mkdir -p /data/hdfs/namenode /data/hdfs/tmp /var/run/hadoop
    if [ ! -f /data/hdfs/namenode/current/VERSION ]; then
      echo "[arranque] Formateando NameNode por primera vez..."
      hdfs namenode -format -force -nonInteractive
    else
      echo "[arranque] NameNode ya formateado; se conserva el estado."
    fi
    hdfs --daemon start namenode
    ;;

  datanode)
    wait_for namenode 9000 NameNode
    mkdir -p /data/hdfs/datanode /var/run/hadoop
    hdfs --daemon start datanode
    ;;

  resourcemanager)
    wait_for namenode 9000 NameNode
    wait_for_hdfs_writable
    echo "[arranque] Preparando directorios HDFS de YARN..."
    hdfs dfs -mkdir -p /tmp /logs /mr-history/tmp /mr-history/done /user
    hdfs dfs -chmod -R 1777 /tmp /logs /mr-history/tmp
    yarn --daemon start resourcemanager
    ;;

  nodemanager)
    wait_for resourcemanager 8032 ResourceManager
    wait_for namenode 9000 NameNode
    yarn --daemon start nodemanager
    ;;

  historyserver)
    wait_for namenode 9000 NameNode
    wait_for_hdfs_writable
    hdfs dfs -mkdir -p /mr-history/tmp /mr-history/done
    hdfs dfs -chmod -R 1777 /mr-history/tmp
    mapred --daemon start historyserver
    ;;

  *)
    echo "Rol desconocido: $ROLE" >&2
    exit 1
    ;;
esac

echo "[arranque] ${ROLE} iniciado. Manteniendo el contenedor activo."
tail -f /dev/null
