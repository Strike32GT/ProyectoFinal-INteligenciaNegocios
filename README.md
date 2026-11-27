# Laboratorio 15 — Inteligencia de Negocios

**Proyecto:** Análisis de consumo y facturación de telefonía con **Apache Hadoop** (HDFS + YARN + MapReduce).

**Integrantes:** Fernando Mas · Leonardo Olortegui · Aldy Montoya · Jhon Boza 

---

## 1. ¿Qué es esto?

Un clúster Hadoop **distribuido en Docker** (1 NameNode, 2 DataNodes, 1 ResourceManager, 1 NodeManager, 1 HistoryServer) que procesa **2,000,000 de registros de consumo de telefonía**.

- El dataset nace en **Excel** (`data/raw/consumo_telefonia.xlsx`) y se convierte a **CSV** (`data/staging/`), formato que HDFS puede leer.
- Los 4 trabajos MapReduce se escriben en **Python con Hadoop Streaming** (parte oficial de Hadoop). No se usa Java.
- Los resultados vuelven de HDFS, se grafican y se documentan en un **PDF** con las evidencias.

## 2. Requisitos

- Docker Desktop con el motor de Linux activo.
- Python 3.11 o superior.
- Git Bash o WSL para ejecutar los scripts `.sh` en Windows.
- Aproximadamente 10 GB libres para imágenes, volúmenes y datos generados.

Se recomienda usar un entorno virtual. La carpeta `.venv` es local y está excluida de Git; las dependencias reproducibles se declaran en `requirements.txt`.

```powershell
# PowerShell, desde la raíz del proyecto
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

En Git Bash:

```bash
source .venv/Scripts/activate
```

## 3. Estructura

```
docker/        Dockerfile, docker-compose.yml, conf/*.xml, entrypoint.sh
data/          raw/ y staging/ (generados localmente) · output/ (resultados de ejemplo)
jobs/streaming/ mapper*.py · reducer*.py
scripts/       01_iniciar · 02_cargar_hdfs · 03_ejecutar_jobs · 04_descargar_resultados · gen_dataset.py
analysis/      analisis_resultados.py · benchmark_pandas.py
docs/          generar_informe.py · CHECKLIST_CAPTURAS.md · img/ · salidas/
```

> El Excel y el CSV completos no se publican en GitHub por su tamaño. Se reproducen con `scripts/gen_dataset.py`.

## 4. Ejecución

Ejecutar desde Git Bash o WSL, en la raíz del proyecto y con Docker Desktop activo:

```bash
# 1) Construir la imagen (descarga Hadoop 3.4.1, ~1 GB) y levantar el clúster
bash scripts/01_iniciar.sh

# 2) Generar el Excel de 2M filas y su CSV
python scripts/gen_dataset.py --rows 2000000

# 3) Subir el CSV a HDFS y dejar evidencia de bloques/replicación
bash scripts/02_cargar_hdfs.sh

# 4) Correr los 4 jobs MapReduce sobre YARN
bash scripts/03_ejecutar_jobs.sh

# 5) Bajar los resultados
bash scripts/04_descargar_resultados.sh

# 6) Análisis, gráficos y benchmark
python analysis/analisis_resultados.py
python analysis/benchmark_pandas.py

# 7) Generar el PDF del informe
python docs/generar_informe.py
```

## 5. Prueba rápida

Después de generar el dataset y levantar el clúster, se puede validar toda la ruta HDFS + YARN + Streaming con 1000 registros:

```bash
bash scripts/00_smoke.sh
```

## 6. Interfaces web (para tomar las capturas)

| Interfaz | URL |
|---|---|
| NameNode (HDFS, bloques, DataNodes) | http://localhost:9870 |
| YARN ResourceManager (aplicaciones) | http://localhost:8088 |
| DataNode 1 | http://localhost:9864 |
| NodeManager | http://localhost:8042 |
| MapReduce HistoryServer | http://localhost:19888 |

## 7. Comandos útiles de verificación

```bash
docker compose -f docker/docker-compose.yml ps
docker compose -f docker/docker-compose.yml logs -f namenode
docker compose -f docker/docker-compose.yml exec -T namenode jps
docker compose -f docker/docker-compose.yml exec -T namenode hdfs dfsadmin -report
docker compose -f docker/docker-compose.yml exec -T namenode yarn node -list
docker compose -f docker/docker-compose.yml exec -T namenode yarn application -list
```

## 8. Evidencias y entregables

- `data/output/`: resultados MapReduce de ejemplo.
- `docs/img/`: gráficas generadas por el análisis.
- `docs/img/capturas/`: capturas manuales indicadas en `docs/CHECKLIST_CAPTURAS.md`.
- `docs/salidas/`: logs y resúmenes de ejecución.
- `docs/Informe_Laboratorio15_Hadoop.pdf`: informe final generado.

Los archivos de evidencia se regeneran ejecutando el flujo completo. El informe puede crearse con:

```bash
python docs/generar_informe.py
```

## 9. Apagar / reiniciar

```bash
docker compose -f docker/docker-compose.yml down          # apaga (conserva volúmenes)
docker compose -f docker/docker-compose.yml down -v       # apaga y borra HDFS
```
