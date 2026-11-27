# Laboratorio 15 - Inteligencia de Negocios
# Imagen base para un cluster Hadoop 3.4.1 (HDFS + YARN + MapReduce)
# Se construye una imagen propia para poder justificar cada decision de configuracion.
FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
        openjdk-11-jdk-headless \
        python3 \
        curl \
        ca-certificates \
        netcat-openbsd \
        procps \
        net-tools \
        openssh-client \
        tzdata \
    && rm -rf /var/lib/apt/lists/*

ENV HADOOP_VERSION=3.4.1
ENV HADOOP_HOME=/opt/hadoop
ENV HADOOP_CONF_DIR=/opt/hadoop/etc/hadoop
ENV PATH=$HADOOP_HOME/bin:$HADOOP_HOME/sbin:$PATH
ENV JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64

# Descarga oficial del Apache Software Foundation (URL verificada con HEAD 200)
RUN curl -fsSL "https://archive.apache.org/dist/hadoop/common/hadoop-${HADOOP_VERSION}/hadoop-${HADOOP_VERSION}.tar.gz" \
        -o /tmp/hadoop.tar.gz \
    && tar -xzf /tmp/hadoop.tar.gz -C /opt/ \
    && ln -s "/opt/hadoop-${HADOOP_VERSION}" /opt/hadoop \
    && rm -f /tmp/hadoop.tar.gz

# Los daemons se lanzan como root dentro del contenedor: Hadoop lo exige declararlo.
ENV HDFS_NAMENODE_USER=root \
    HDFS_DATANODE_USER=root \
    HDFS_SECONDARYNAMENODE_USER=root \
    YARN_RESOURCEMANAGER_USER=root \
    YARN_NODEMANAGER_USER=root

COPY conf/core-site.xml      $HADOOP_CONF_DIR/core-site.xml
COPY conf/hdfs-site.xml      $HADOOP_CONF_DIR/hdfs-site.xml
COPY conf/yarn-site.xml      $HADOOP_CONF_DIR/yarn-site.xml
COPY conf/mapred-site.xml    $HADOOP_CONF_DIR/mapred-site.xml
COPY hadoop-env.sh           $HADOOP_CONF_DIR/hadoop-env.sh
COPY entrypoint.sh           /usr/local/bin/hadoop-role
RUN chmod +x /usr/local/bin/hadoop-role

# Directorios que usan YARN, el historial y la agregacion de logs
RUN mkdir -p /data/hdfs/namenode /data/hdfs/datanode \
             /var/log/hadoop-yarn /var/log/hadoop-mapreduce \
             /workspace/data /workspace/jobs /workspace/scripts /workspace/docs

WORKDIR /workspace

EXPOSE 9000 9870 9864 8088 19888 8032

CMD ["hadoop-role", "namenode"]
