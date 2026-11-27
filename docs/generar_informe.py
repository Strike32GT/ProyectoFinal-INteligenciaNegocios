#!/usr/bin/env python3
"""
Genera docs/informe.html y lo convierte a PDF con Microsoft Edge en modo headless.
Toma los numeros reales de docs/salidas/ y las graficas de docs/img/.
"""
from __future__ import annotations

import html
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
SAL = DOCS / "salidas"
IMG = DOCS / "img"


def leer(nombre: str, limite: int | None = None) -> str:
    p = SAL / nombre
    if not p.exists():
        return "(evidencia pendiente: ejecuta los scripts en orden)"
    texto = p.read_text(encoding="utf-8", errors="replace")
    if limite:
        texto = "\n".join(texto.splitlines()[:limite])
    return texto


def pre(texto: str, extra: str = "") -> str:
    return f'<pre class="consola {extra}">{html.escape(texto)}</pre>'


def img(nombre: str, titulo: str) -> str:
    p = IMG / nombre
    if not p.exists():
        return f'<p class="aviso">[Falta la gráfica {html.escape(nombre)}]</p>'
    return (f'<figure><img src="img/{html.escape(nombre)}" alt="{html.escape(titulo)}">'
            f'<figcaption>{html.escape(titulo)}</figcaption></figure>')


DIAGRAMA = """
<svg viewBox="0 0 960 300" xmlns="http://www.w3.org/2000/svg" class="diagrama">
  <defs><marker id="f" markerWidth="8" markerHeight="8" refX="7" refY="3" orient="auto">
    <path d="M0,0 L0,6 L7,3 z" fill="#334155"/></marker></defs>
  <rect x="10" y="20" width="190" height="80" rx="8" fill="#dcfce7" stroke="#166534"/>
  <text x="105" y="48" text-anchor="middle" font-size="15" font-weight="bold">Cliente / Excel</text>
  <text x="105" y="70" text-anchor="middle" font-size="12">2 M filas → CSV</text>
  <text x="105" y="87" text-anchor="middle" font-size="11">Fase SAMPLE</text>

  <rect x="270" y="10" width="200" height="110" rx="8" fill="#dbeafe" stroke="#1e40af"/>
  <text x="370" y="35" text-anchor="middle" font-size="15" font-weight="bold">HDFS</text>
  <text x="370" y="57" text-anchor="middle" font-size="12">NameNode (metadatos)</text>
  <text x="370" y="76" text-anchor="middle" font-size="12">DataNode 1 · DataNode 2</text>
  <text x="370" y="96" text-anchor="middle" font-size="11">Bloques de 128 MB · réplica 2</text>

  <rect x="540" y="10" width="200" height="110" rx="8" fill="#fef3c7" stroke="#92400e"/>
  <text x="640" y="35" text-anchor="middle" font-size="15" font-weight="bold">YARN</text>
  <text x="640" y="57" text-anchor="middle" font-size="12">ResourceManager</text>
  <text x="640" y="76" text-anchor="middle" font-size="12">NodeManager</text>
  <text x="640" y="96" text-anchor="middle" font-size="11">Contenedores de 768 MB</text>

  <rect x="810" y="10" width="140" height="110" rx="8" fill="#ede9fe" stroke="#5b21b6"/>
  <text x="880" y="35" text-anchor="middle" font-size="15" font-weight="bold">MapReduce</text>
  <text x="880" y="57" text-anchor="middle" font-size="12">Mapper</text>
  <text x="880" y="76" text-anchor="middle" font-size="12">Combiner</text>
  <text x="880" y="95" text-anchor="middle" font-size="12">Reducer</text>

  <rect x="270" y="180" width="680" height="80" rx="8" fill="#f1f5f9" stroke="#475569"/>
  <text x="610" y="207" text-anchor="middle" font-size="13" font-weight="bold">Resultados en HDFS → descarga local → Pandas / matplotlib → informe PDF</text>
  <text x="610" y="230" text-anchor="middle" font-size="11">ASM (Sample · Explore · Modify · Model · Assess)</text>

  <line x1="200" y1="60" x2="265" y2="60" stroke="#334155" stroke-width="2" marker-end="url(#f)"/>
  <line x1="470" y1="60" x2="535" y2="60" stroke="#334155" stroke-width="2" marker-end="url(#f)"/>
  <line x1="740" y1="60" x2="805" y2="60" stroke="#334155" stroke-width="2" marker-end="url(#f)"/>
  <line x1="880" y1="122" x2="880" y2="175" stroke="#334155" stroke-width="2" marker-end="url(#f)"/>
  <line x1="370" y1="122" x2="370" y2="175" stroke="#334155" stroke-width="2" marker-end="url(#f)"/>
</svg>
"""

CSS = """
@page { size: A4; margin: 17mm 14mm; }
* { box-sizing: border-box; }
body { font-family: 'Segoe UI', Arial, sans-serif; color:#1e293b; font-size:10.5pt; line-height:1.45; }
h1 { color:#0b6e4f; font-size:22pt; margin:0 0 4pt; }
h2 { color:#0b6e4f; font-size:14pt; border-bottom:2px solid #0b6e4f; padding-bottom:3pt; margin-top:20pt; }
h3 { color:#1e40af; font-size:11.5pt; margin-top:13pt; }
p { margin:6pt 0; }
table { border-collapse:collapse; width:100%; margin:8pt 0; font-size:9pt; }
th,td { border:1px solid #94a3b8; padding:4pt 6pt; vertical-align:top; }
th { background:#0b6e4f; color:white; text-align:left; }
tr:nth-child(even) td { background:#f1f5f9; }
pre.consola { background:#0f172a; color:#e2e8f0; padding:8pt; border-radius:4pt;
  font-family:Consolas,monospace; font-size:7.4pt; white-space:pre-wrap; word-break:break-word;
  overflow-wrap:anywhere; }
figure { margin:10pt 0; text-align:center; break-inside:avoid; }
figure img { max-width:100%; max-height:95mm; border:1px solid #cbd5e1; }
figcaption { font-size:9pt; color:#475569; margin-top:3pt; }
.diagrama { width:100%; max-height:85mm; }
.portada { text-align:center; padding:20pt 0 12pt; }
.portada .tecsup { font-size:12pt; letter-spacing:3pt; color:#92400e; font-weight:bold; }
.portada .curso { font-size:19pt; color:#0b6e4f; font-weight:bold; margin-top:14pt; }
.portada .titulo { font-size:15pt; margin:16pt 0 6pt; }
.portada .integrantes { margin-top:16pt; font-size:11pt; }
.aviso { color:#b91c1c; font-style:italic; }
.caja { background:#f1f5f9; border-left:4pt solid #0b6e4f; padding:8pt 10pt; margin:8pt 0; }
.caja.alerta { border-color:#b45309; background:#fffbeb; }
.salto { break-before:page; }
.pequeno { font-size:8.5pt; color:#475569; }
"""


def main() -> None:
    resumen = leer("analisis_resumen.txt")
    benchmark = leer("benchmark.txt")
    dataset = leer("dataset_stats.txt")
    hdfs = leer("hdfs_carga.txt", 45)
    jobA = leer("jobA_consumo_depto_tec.log", 70)
    yarn = leer("yarn_resumen.txt", 30)
    tiempos = leer("tiempos_hadoop.txt")
    trouble_path = DOCS / "salidas" / "troubleshooting.md"
    trouble = (trouble_path.read_text(encoding="utf-8")
               if trouble_path.exists()
               else "Bitácora pendiente: registra aquí los incidentes reales encontrados durante la ejecución.")

    def md_a_html(texto: str) -> str:
        # Conversor mínimo para la bitácora (títulos, negritas y guiones).
        out = []
        for linea in texto.splitlines():
            if linea.startswith("# "):
                out.append(f"<h3>{html.escape(linea[2:])}</h3>")
            elif linea.startswith("## "):
                out.append(f"<h3>{html.escape(linea[3:])}</h3>")
            elif linea.strip().startswith("- "):
                out.append(f"<li>{html.escape(linea.strip()[2:])}</li>")
            elif linea.strip():
                out.append(f"<p>{html.escape(linea)}</p>")
        return "\n".join(out)

    partes = [f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">
<title>Informe Laboratorio 15 - Hadoop</title><style>{CSS}</style></head><body>

<div class="portada">
  <div class="tecsup">TECSUP · INTELIGENCIA DE NEGOCIOS</div>
  <div class="curso">LABORATORIO N° 15</div>
  <div class="titulo"><b>Análisis de consumo y facturación de telefonía<br>
  mediante Apache Hadoop (HDFS, YARN y MapReduce)</b></div>
  <p>Aplicación de la metodología SEMMA sobre 2,000,000 de registros<br>
  en un clúster distribuido desplegado con Docker</p>
  <div class="integrantes"><b>Integrantes:</b><br>
  Fernando Mas<br>Leonardo Olortegui<br>Aldy Montoya<br>Jhon Boza</div>
  <p class="pequeno">Noviembre 2026</p>
</div>

<h2>1. Objetivo y alcance</h2>
<p>Según la guía del laboratorio: <i>“Aplicar la metodología SEMMA (Sample, Explore, Modify,
Model, Assess) para organizar y gestionar eficientemente los recursos materiales y humanos en
proyectos de inteligencia de negocios...”</i> y <i>“explorar el proceso de instalación y
configuración de herramientas clave del ecosistema Big Data, centrándose principalmente en
Apache Hadoop”</i>.</p>
<div class="caja"><b>Caso de negocio elegido:</b> una operadora de telefonía necesita conocer el
tráfico por departamento y tecnología, identificar las celdas con mayor carga, medir la tasa de
fallos por operador y franja horaria, y consolidar la facturación por plan. El tema es libre
según la guía y se eligió telefonía por tratarse de datos de alto volumen y generación continua.</div>

<h2>2. Arquitectura del clúster y flujo SEMMA</h2>
{DIAGRAMA}
<p>El clúster se despliega en contenedores Docker independientes: <b>1 NameNode</b> y
<b>2 DataNodes</b> (capa HDFS), <b>1 ResourceManager</b> y <b>1 NodeManager</b> (capa YARN),
además del <b>MapReduce HistoryServer</b>. Se usa Docker porque permite arrancar el entorno de
forma reproducible, sin instalar Java/Hadoop directamente en el equipo anfitrión; cada decisión
de configuración queda versionada en archivos XML.</p>
<table>
<tr><th>Fase SEMMA</th><th>Qué se hizo</th><th>Componente Hadoop</th></tr>
<tr><td>Sample</td><td>Generación del Excel de 2 M registros y conversión a CSV</td><td>(fuente local)</td></tr>
<tr><td>Explore</td><td>Revisión de esquema, conteo y tamaño de los datos</td><td>HDFS: <code>-ls</code>, <code>-stat</code>, <code>fsck</code></td></tr>
<tr><td>Modify</td><td>Limpieza de cabecera, parsing y claves compuestas en los mapper</td><td>MapReduce (map)</td></tr>
<tr><td>Model</td><td>4 trabajos de agregación (consumo, celdas, fallos, ingresos)</td><td>YARN + MapReduce</td></tr>
<tr><td>Assess</td><td>Gráficos, conclusiones de negocio y benchmark vs Pandas</td><td>HDFS → pandas / matplotlib</td></tr>
</table>

<h2>3. Instalación y configuración (criterio 1)</h2>
<p>Imagen propia basada en Ubuntu 22.04 + OpenJDK 11 + Hadoop 3.4.1. Se eligió Java 11 porque
es la versión soportada por Hadoop 3.x (el equipo anfitrión tiene Java 21, que no es compatible
con todos los componentes). El tarball se descarga desde <code>archive.apache.org</code>.</p>
<table>
<tr><th>Parámetro</th><th>Valor</th><th>Justificación de la decisión</th></tr>
<tr><td>fs.defaultFS</td><td>hdfs://namenode:9000</td><td>DNS interno de Docker; cada daemon corre en su contenedor.</td></tr>
<tr><td>dfs.replication</td><td>2</td><td>Hay exactamente 2 DataNodes: tolera la caída de uno sin el 50 % de espacio extra de replicar a 3.</td></tr>
<tr><td>dfs.blocksize</td><td>128 MB</td><td>Menos objetos en el NameNode y menos presión de memoria; con 200 MB se obtienen 2 bloques distribuidos.</td></tr>
<tr><td>dfs.permissions.enabled</td><td>false</td><td>Evita fallos por propietario de archivos en un clúster de laboratorio.</td></tr>
<tr><td>yarn.nodemanager.resource.memory-mb</td><td>2048</td><td>Compatible con los ~8 GB disponibles en Docker; deja margen para el resto de contenedores.</td></tr>
<tr><td>mapreduce.map/reduce.memory.mb</td><td>768</td><td>Permite 2 contenedores simultáneos con 2 vcores, en lugar de uno grande.</td></tr>
<tr><td>yarn.nodemanager.vmem-check-enabled</td><td>false</td><td>Los procesos Python de Streaming pueden exceder brevemente la memoria virtual; el chequeo los mataría falsamente.</td></tr>
<tr><td>mapreduce.output...compress</td><td>true (Gzip)</td><td>Menos E/S y menos espacio: ahorro energético y de almacenamiento.</td></tr>
<tr><td>Combiner en los jobs A, B1 y D</td><td>activado</td><td>Reduce el volumen transferido en el shuffle antes del reducer.</td></tr>
</table>
<h3>Evidencia de arranque</h3>
{pre(leer('jps_namenode.txt') or 'NameNode activo (ver capturas en docs/img/capturas/)')}
{pre(hdfs, 'pequeno')}
"""]

    partes.append(f"""
<div class="salto"></div>
<h2>4. Bitácora de diagnóstico y resolución de problemas</h2>
{md_a_html(trouble)}

<h2>5. Conjunto de datos (Sample)</h2>
{pre(dataset)}
<p>El Excel es la fuente exigida por el enunciado y el CSV es su exportación: Hadoop no lee
archivos <code>.xlsx</code> de forma nativa, necesita texto delimitado. Por el límite de
1,048,576 filas por hoja del formato XLSX, los 2 millones de registros se reparten en <b>2 hojas</b>
y el conversor las une en un solo CSV. El identificador de cliente se almacena como hash SHA-1
truncado para no exponer números de teléfono reales.</p>

<h2>6. Carga en HDFS (Explore)</h2>
{pre(hdfs)}
<div class="caja">El bloque se replica en los dos DataNodes (factor 2), de modo que la lectura
puede hacerse desde cualquier nodo y el clúster sigue funcionando si uno cae.</div>

<h2>7. Modelado: trabajos MapReduce con Hadoop Streaming</h2>
<p>Se emplea <b>Hadoop Streaming</b>, la interfaz oficial de Hadoop que permite usar scripts
Python como <i>mapper</i> y <i>reducer</i>. YARN sigue siendo quien lanza, monitoriza y reintenta
las tareas; los datos nunca salen de HDFS. Se descartó Java para mantener un único lenguaje en
todo el proyecto (generación, jobs y análisis).</p>
<table>
<tr><th>Job</th><th>Pregunta de negocio</th><th>Clave</th><th>Reducers</th></tr>
<tr><td>A</td><td>¿Cuánto tráfico y facturación hay por departamento y tecnología?</td><td>departamento|tecnología</td><td>2</td></tr>
<tr><td>B1 + B2</td><td>¿Cuáles son las 10 celdas con más tráfico?</td><td>celda → TOP</td><td>2 + 1</td></tr>
<tr><td>C</td><td>¿Qué operador y hora concentran más fallos?</td><td>operador|hora</td><td>2</td></tr>
<tr><td>D</td><td>¿Cuál es el ticket promedio por plan y departamento?</td><td>plan|departamento</td><td>2</td></tr>
</table>
<h3>Código del job A (mapper y reducer)</h3>
{pre((ROOT/'jobs'/'streaming'/'mapper_agg.py').read_text(encoding='utf-8'))}
{pre((ROOT/'jobs'/'streaming'/'reducer_sum.py').read_text(encoding='utf-8'))}
<h3>Comando de ejecución</h3>
{pre('yarn jar $HADOOP_HOME/share/hadoop/tools/lib/hadoop-streaming-3.4.1.jar \\\n  -D mapreduce.job.reduces=2 \\\n  -files mapper_agg.py,reducer_sum.py \\\n  -mapper "python3 mapper_agg.py" \\\n  -combiner "python3 reducer_sum.py" \\\n  -reducer "python3 reducer_sum.py" \\\n  -input /data/raw/consumo_telefonia.csv \\\n  -output /data/out/jobA_consumo_depto_tec')}
<h3>Salida / contadores del Job A</h3>
{pre(jobA)}
{pre(yarn)}
""")

    partes.append(f"""
<div class="salto"></div>
<h2>8. Resultados y hallazgos de negocio (Assess)</h2>
{img('consumo_por_departamento.png', 'Tráfico total por departamento')}
{img('consumo_por_tecnologia.png', 'Tráfico por tecnología de acceso')}
{img('top10_celdas.png', 'Top 10 de celdas por tráfico')}
{img('fallos_por_hora.png', 'Tasa de fallos por operador y hora')}
{img('ticket_por_plan.png', 'Ticket promedio por plan')}
{pre(resumen)}

<h2>9. Justificación frente a otras alternativas (benchmark)</h2>
{pre(benchmark)}
{pre('Tiempos medidos (segundos):\\n' + tiempos)}
<div class="caja"><b>Decisión:</b> para este volumen Pandas es más rápido, pero Hadoop resulta
la opción correcta porque el dataset es mensual y creciente, necesita tolerancia a fallos y
reproducibilidad, y el procesamiento se reparte entre nodos. Para consultas interactivas de
pocos GB se recomendaría Pandas o SQL; para cientos de GB o TB, Hadoop/Spark.</div>

<h2>10. Impacto, ética y desarrollo sostenible (criterio 4)</h2>
<h3>Beneficios</h3>
<ul>
<li><b>Eficiencia energética:</b> la compresión Gzip de las salidas reduce bytes escritos y,
por tanto, E/S y energía de disco. El combiner disminuye el tráfico de red del shuffle.</li>
<li><b>Gestión de recursos:</b> los bloques se distribuyen entre los dos DataNodes y el
trabajo se coloca cerca de los datos (<i>data locality</i>), evitando mover 200 MB por la red.</li>
<li><b>Salud pública:</b> los datos de movilidad agregados (sin identificar personas) pueden
apoyar la vigilancia epidemiológica y la respuesta a emergencias: detectar desplazamientos
hacia zonas con brotes, estimar afluencia en hospitales y dimensionar campañas de vacunación.</li>
<li><b>Transformación digital:</b> la operadora pasa de reportes manuales a análisis repetibles
sobre el volumen completo de registros, no sobre una muestra.</li>
</ul>
<h3>Desafíos éticos y sociales</h3>
<ul>
<li><b>Privacidad:</b> incluso un hash de MSISDN es seudónimo: al cruzarlo con otros datos
podría reidentificarse. Por eso solo se publican agregados por departamento/operador/hora.</li>
<li><b>Sesgo y equidad:</b> Lima concentra el mayor tráfico; optimizar solo esa región puede
dejar sin inversión a zonas rurales. El análisis debe complementarse con métricas de cobertura.</li>
<li><b>Costo ambiental del hardware:</b> un clúster consume más energía que un servidor único;
se recomienda apagar los contenedores cuando no se usan, usar discos eficientes y hardware
reacondicionado, y compactar archivos pequeños para evitar presión innecesaria sobre el NameNode.</li>
<li><b>Transparencia:</b> las decisiones de red deben explicarse a los clientes y reguladores.</li>
</ul>
<h3>Propuestas de mejora</h3>
<ul>
<li>Migrar el formato intermedio a Parquet/Orc para comprimir mejor y leer solo las columnas necesarias.</li>
<li>Agregar un tercer DataNode y probar la tolerancia a fallos deteniendo un contenedor en vivo.</li>
<li>Reutilizar esta arquitectura para un dataset de salud pública agregado por distrito, con
gobernanza de datos y consentimiento explícito.</li>
</ul>

<h2>11. Cuadro de cumplimiento de la rúbrica</h2>
<table>
<tr><th>Criterio (rúbrica)</th><th>Lo que exige la máxima puntuación</th><th>Evidencia en este documento</th></tr>
<tr><td>Instalación y configuración de Hadoop (5 pts)</td><td>Diagnosticar y resolver problemas complejos, optimizar configuración y justificar decisiones</td><td>Secciones 3 y 4: XML justificados, <code>jps</code>, <code>dfsadmin -report</code>, bitácora real</td></tr>
<tr><td>Comprensión de la arquitectura distribuida (5 pts)</td><td>Descomponer HDFS/YARN/MapReduce, comparar roles y explicar su interacción</td><td>Sección 2: diagrama + tabla de roles + <code>fsck</code> con bloques en 2 nodos</td></tr>
<tr><td>Análisis de aplicabilidad en datos masivos (5 pts)</td><td>Evaluar escenarios complejos, proponer soluciones y justificar frente a alternativas</td><td>Secciones 7, 8 y 9: 4 jobs, resultados de negocio y benchmark Hadoop vs Pandas</td></tr>
<tr><td>Reflexión crítica sobre el impacto en el desarrollo sostenible (5 pts)</td><td>Analizar beneficios y desafíos éticos/sociales y proponer mejoras</td><td>Sección 10: eficiencia energética, gestión de recursos, salud pública, privacidad y mejoras</td></tr>
</table>
<p class="pequeno">Evidencias adicionales: <code>docs/CHECKLIST_CAPTURAS.md</code> indica qué
capturas de pantalla deben adjuntarse desde las interfaces web (9870, 8088, 19888).
Todas las salidas de consola están en <code>docs/salidas/</code> y el código en
<code>jobs/streaming/</code>, <code>docker/</code>, <code>scripts/</code> y <code>analysis/</code>.</p>

</body></html>
""")

    ruta_html = DOCS / "informe.html"
    ruta_html.write_text("\n".join(partes), encoding="utf-8")
    print(f"HTML generado: {ruta_html}")

    edge = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
    pdf = DOCS / "Informe_Laboratorio15_Hadoop.pdf"
    if edge.exists():
        perfil = ROOT / "tmp" / "edge-profile-informe"
        perfil.mkdir(parents=True, exist_ok=True)
        pdf.unlink(missing_ok=True)
        comando = [
            str(edge), "--headless", "--disable-gpu", "--no-first-run",
            "--no-default-browser-check", f"--user-data-dir={perfil}",
            "--allow-file-access-from-files", "--no-pdf-header-footer",
            f"--print-to-pdf={pdf}", ruta_html.as_uri(),
        ]
        subprocess.run(comando, timeout=180, check=False,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        # Edge puede delegar la impresión a un proceso en segundo plano y retornar
        # antes de que el archivo aparezca en disco.
        for _ in range(30):
            if pdf.exists() and pdf.stat().st_size > 0:
                break
            time.sleep(0.5)
        if pdf.exists():
            print(f"PDF generado: {pdf} ({pdf.stat().st_size/1024/1024:.1f} MB)")
        else:
            print("Edge no generó el PDF; abre informe.html e imprímelo a PDF.")
    else:
        print("Edge no encontrado; abre informe.html e imprímelo a PDF.")


if __name__ == "__main__":
    main()
