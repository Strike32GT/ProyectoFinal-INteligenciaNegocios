# Bitácora de diagnóstico y resolución de problemas

Proyecto: análisis de consumo y facturación de telefonía con Apache Hadoop 3.4.1 en Docker.
Volumen procesado: 2,000,000 de registros. Clúster: 1 NameNode, 2 DataNodes, 1 ResourceManager, 1 NodeManager y MapReduce HistoryServer.

A continuación se documentan los incidentes reales encontrados durante la construcción y la ejecución, la causa identificada y la corrección aplicada. Todos quedaron resueltos antes de la corrida final.

## 1. El reducer emitía una salida por línea en lugar de agrupar por clave

Síntoma: en la prueba de 1,000 filas (`scripts/00_smoke.sh`) el contador `Reduce output records` daba 1000 y el archivo de salida repetía claves.

Causa: el reducer procesaba cada línea de forma independiente y emitía de inmediato. Hadoop Streaming entrega las claves ordenadas y agrupadas, por lo que las claves iguales llegan consecutivas y deben acumularse antes de escribir.

Corrección: se reescribió la lógica con `clave_actual` y `acumulado`; el grupo se libera cuando cambia la clave y también al terminar el último registro. Después del ajuste: `Combine output records=78`, `Reduce input groups=40`, `Reduce output records=40`. En la corrida completa sobre 2 M filas el Job A produjo 40 grupos.

Evidencia: `docs/salidas/smoke_test.log` y el log del Job A.

## 2. Límite de filas por hoja en Excel

Síntoma: `openpyxl` rechazó escribir 2,000,000 de filas en una sola hoja; el formato XLSX admite como máximo 1,048,576 filas por hoja.

Causa: restricción del propio formato de Excel, no un error de Hadoop.

Corrección: `scripts/gen_dataset.py` divide el dataset en 2 hojas y después `excel_a_csv()` concatena ambas en un único CSV de 2,000,001 líneas incluida la cabecera. El informe lo explica en la sección de Sample.

Evidencia: `docs/salidas/dataset_stats.txt`.

## 3. Uso incorrecto del context manager de openpyxl

Síntoma: al abrir el libro con `with load_workbook(...) as wb:` apareció `AttributeError: __enter__`. En otra prueba el CSV quedó incompleto porque el libro no se había cerrado correctamente.

Causa: la versión instalada de `openpyxl` no implementa el protocolo de contexto para `Workbook`.

Corrección: se cambió a apertura y cierre explícitos (`wb = load_workbook(..., read_only=True)` ... `wb.close()`). La conversión a CSV se ejecuta después de guardar el Excel.

Evidencia: `scripts/gen_dataset.py`.

## 4. `jps` ejecutado antes de que Hadoop terminara de arrancar

Síntoma: justo después de `docker compose up`, `jps` devolvía solo el propio proceso `Jps` o una lista incompleta de daemonos.

Causa: los contenedores todavía estaban formateando directorios y levantando servicios; el script consultaba el estado demasiado pronto.

Corrección: `scripts/01_iniciar.sh` espera a que aparezcan NameNode y los DataNodes, y a que la safe mode esté OFF, antes de escribir `docs/salidas/jps_namenode.txt`.

Evidencia: `docs/salidas/jps_namenode.txt`.

## 5. Versión de Java y chequeo de memoria virtual de YARN

Síntoma: dos fallos distintos: `UnsupportedClassVersionError` con Java 21 del equipo anfitrión, y contenedores de Hadoop Streaming terminados con `Container killed by YARN for exceeding virtual memory limits`.

Causa: Hadoop 3.4.1 no es totalmente compatible con Java 21 en todos sus componentes. Además, los procesos Python del Streaming reservan memoria virtual superior a la memoria residente.

Corrección: la imagen `docker/Dockerfile` usa Ubuntu 22.04 + OpenJDK 11. En `docker/conf/yarn-site.xml` se configuró `yarn.nodemanager.vmem-check-enabled=false`; la memoria de map y reduce se fijó en 768 MB con 2 vcores.

Evidencia: `docker/Dockerfile`, `docker/conf/yarn-site.xml` y logs de los jobs.

## 6. Lectura de salidas comprimidas con Gzip

Síntoma: `hdfs dfs -cat /data/out/.../part-00000.gz` mostraba bytes binarios ilegibles.

Causa: las salidas se comprimen con Gzip (`mapreduce.output.fileoutputformat.compress=true`) para reducir E/S y espacio.

Corrección: leer siempre con `hdfs dfs -text`, que descomprime de forma transparente. El análisis local abre los archivos bajados con `gzip.open()`.

Evidencia: logs de los jobs y `analysis/analisis_resultados.py`.

## 7. Conversión de rutas en Git Bash

Síntoma: al ejecutar comandos HDFS desde Git Bash con rutas de Windows apareció `ls: No FileSystem for scheme "C"`.

Causa: MSYS transformó `/c/Users/...` en `C:\Users\...` y Hadoop interpretó `C:` como un esquema de filesystem.

Corrección: todos los comandos HDFS se ejecutan dentro del contenedor (`docker compose exec -T namenode bash -c ...`) usando rutas HDFS absolutas como `/data/raw/...`. Si se usa Git Bash, también se puede exportar `MSYS_NO_PATHCONV=1`.

Evidencia: `scripts/02_cargar_hdfs.sh`, `scripts/03_ejecutar_jobs.sh` y `scripts/04_descargar_resultados.sh`.

## 8. Conclusiones escritas a mano que no coincidían con los datos

Síntoma: el primer borrador del informe afirmaba cifras y un orden de departamentos que no coincidían con los agregados reales calculados por Hadoop.

Causa: el texto tenía hallazgos copiados de una corrida anterior en lugar de leerse desde las salidas vigentes.

Corrección: `analysis/analisis_resultados.py` genera `docs/salidas/analisis_resumen.txt` directamente desde los archivos Gzip de salida, y `docs/generar_informe.py` incrusta ese archivo. Así el informe siempre refleja la ejecución actual.

Evidencia: `docs/salidas/analisis_resumen.txt` y sección 8 del informe.

## Estado final

Todos los incidentes quedaron resueltos. La ejecución final sobre 2,000,000 registros terminó con `FINISHED / SUCCEEDED` en las 5 aplicaciones YARN del flujo (A, B1, B2, C y D): Job A con 40 grupos, Job B1 con 9,999 celdas agregadas, Job B2 con el Top 10, Job C con 96 combinaciones operador/hora y Job D con 30 combinaciones plan/departamento. El dataset en HDFS ocupa 226,264,344 bytes (215.8 MB), 2 bloques de 128 MB con réplica 2 y estado `HEALTHY`.
