# Checklist de evidencias

Antes de generar el informe final, guardar las capturas en `docs/img/capturas/`.

- [ ] `01_cluster_contenedores.png`: `docker compose ps` con los seis servicios activos.
- [ ] `02_namenode_datanodes.png`: interfaz del NameNode (`http://localhost:9870`) mostrando dos DataNodes vivos.
- [ ] `03_hdfs_archivo_bloques.png`: archivo `consumo_telefonia.csv`, sus bloques y replicación 2.
- [ ] `04_yarn_aplicaciones.png`: interfaz de YARN (`http://localhost:8088`) con los jobs finalizados.
- [ ] `05_historyserver.png`: HistoryServer (`http://localhost:19888`) mostrando el historial MapReduce.
- [ ] `06_resultados_hdfs.png`: listado de `/data/out` o salida de uno de los jobs.
- [ ] `07_smoke_test.png`: terminal con el smoke test terminado correctamente.

También deben existir estas evidencias de texto en `docs/salidas/`:

- `jps_namenode.txt`
- `hdfs_carga.txt`
- `yarn_resumen.txt`
- `tiempos_hadoop.txt`
- `analisis_resumen.txt`
- `benchmark.txt`

