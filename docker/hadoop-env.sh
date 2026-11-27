export JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64
export HADOOP_HOME=/opt/hadoop
export HADOOP_CONF_DIR=/opt/hadoop/etc/hadoop
export HADOOP_LOG_DIR=/var/log/hadoop
export HADOOP_PID_DIR=/var/run/hadoop

# Evita el warning "Unable to load native-hadoop library" en la bitacora
export HADOOP_OPTS="-Djava.library.path=${HADOOP_HOME}/lib/native ${HADOOP_OPTS}"
