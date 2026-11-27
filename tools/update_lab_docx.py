from pathlib import Path
import os

from docx import Document
from docx.enum.text import WD_COLOR_INDEX
from docx.oxml.ns import qn
from docx.shared import Pt, Inches


SOURCE = Path(os.environ["SOURCE_DOCX"])
OUTPUT = Path(os.environ["OUTPUT_DOCX"])


def set_run_font(run, *, bold=False, size=12):
    run.bold = bold
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), "Times New Roman")
    run._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), "Times New Roman")


def insert_paragraph_before(target, text="", *, bold=False, bullet=False, space_after=6):
    paragraph = target._parent.add_paragraph()
    target._p.addprevious(paragraph._p)
    paragraph.style = target.style
    paragraph.paragraph_format.space_after = Pt(space_after)
    paragraph.paragraph_format.line_spacing = 1.15
    if bullet:
        paragraph.paragraph_format.left_indent = Inches(0.25)
        paragraph.paragraph_format.first_line_indent = Inches(-0.18)
        text = f"• {text}"
    run = paragraph.add_run(text)
    set_run_font(run, bold=bold)
    return paragraph


doc = Document(SOURCE)
anchor = next(
    p for p in doc.paragraphs
    if "calificaci" in p.text.lower() and "trabajo" in p.text.lower()
)

insert_paragraph_before(anchor, "2. DESARROLLO DEL PROYECTO", bold=True, space_after=8)

insert_paragraph_before(anchor, "Proyecto implementado", bold=True)
insert_paragraph_before(
    anchor,
    "Se desarrolló una solución de inteligencia de negocios para analizar consumo y "
    "facturación de telefonía mediante Apache Hadoop. El entorno procesa 2,000,000 de "
    "registros sintéticos y permite estudiar tráfico, fallos, ingresos y utilización de "
    "la infraestructura de red.",
)

insert_paragraph_before(anchor, "Metodología SEMMA aplicada", bold=True)
for item in [
    "Sample: generación de un archivo Excel con 2,000,000 de registros y conversión a CSV para su procesamiento en HDFS.",
    "Explore: revisión del esquema, volumen, calidad y distribución de los datos.",
    "Modify: limpieza de cabeceras, validación de campos y construcción de claves compuestas en los mappers.",
    "Model: ejecución de trabajos MapReduce para consumo por departamento y tecnología, tráfico por celda, tasa de fallos e ingresos por plan.",
    "Assess: elaboración de gráficos, hallazgos de negocio y comparación de Hadoop frente a Pandas.",
]:
    insert_paragraph_before(anchor, item, bullet=True, space_after=3)

insert_paragraph_before(anchor, "Arquitectura e implementación", bold=True)
insert_paragraph_before(
    anchor,
    "El clúster distribuido se desplegó con Docker e incluye un NameNode, dos DataNodes, "
    "un ResourceManager, un NodeManager y un MapReduce HistoryServer. HDFS almacena el "
    "dataset en dos bloques de 128 MB con factor de replicación 2; YARN administra los "
    "recursos y Hadoop Streaming ejecuta mappers y reducers escritos en Python.",
)
insert_paragraph_before(anchor, "Configuración técnica", bold=True)
for item in [
    "La imagen utiliza Ubuntu 22.04, OpenJDK 11 y Hadoop 3.4.1; Java 11 dentro de Docker evita incompatibilidades con Java 21 del equipo anfitrión.",
    "HDFS usa bloques de 128 MB y replicación 2. El CSV ocupa 226,264,344 bytes y sus dos bloques tienen réplicas disponibles en los DataNodes.",
    "YARN reserva 2,048 MB para el NodeManager y 768 MB por tarea Map o Reduce. Gzip comprime las salidas y los combiners reducen datos enviados durante el shuffle.",
]:
    insert_paragraph_before(anchor, item, bullet=True, space_after=3)

insert_paragraph_before(anchor, "Procesamiento y resultados", bold=True)
for item in [
    "Se realizaron cuatro análisis: consumo por departamento y tecnología; tráfico por celda y Top 10; fallos por operador y hora; e ingresos por plan y departamento.",
    "Las cinco aplicaciones YARN terminaron SUCCEEDED; el Job A produjo 40 grupos y no tuvo shuffles fallidos.",
    "Se procesaron 2,000,000 de registros, equivalentes a 215.8 MB en formato CSV.",
    "Lima concentró el 28.0 % del tráfico y 4G fue la tecnología dominante con 60.0 %.",
    "La celda CEL-00450 registró el mayor tráfico y la mayor tasa promedio de fallos se observó a las 21:00 horas.",
    "El ingreso total calculado fue de S/ 5,026,995.58 y HDFS finalizó saludable, con dos DataNodes activos y sin bloques perdidos.",
    "El ticket promedio fue cercano a S/ 2.51 en los tres planes. Como el dataset sintético no relaciona el monto con el plan, no se puede afirmar cuál es más rentable.",
]:
    insert_paragraph_before(anchor, item, bullet=True, space_after=3)

insert_paragraph_before(anchor, "Evaluación y sostenibilidad", bold=True)
insert_paragraph_before(
    anchor,
    "Pandas fue más rápido para el volumen de prueba, pero Hadoop ofrece escalabilidad, "
    "replicación, reintento de tareas y procesamiento distribuido para volúmenes crecientes. "
    "La compresión Gzip y el uso de combiners reducen escritura y transferencia de datos. "
    "También se consideran privacidad, sesgo regional, transparencia y consumo energético "
    "como aspectos necesarios para una aplicación responsable.",
)
insert_paragraph_before(anchor, "Benchmark y mejoras propuestas", bold=True)
insert_paragraph_before(
    anchor,
    "Pandas leyó y agrupó los 2 millones de registros en 0.98 s usando 239.1 MB; Hadoop tardó 30 s "
    "incluyendo el arranque del clúster. Para este volumen Pandas fue más rápido; Hadoop se justifica "
    "por crecimiento, distribución, replicación y reintentos. Se propone evaluar Parquet/ORC y probar "
    "tolerancia a fallos con un tercer DataNode.",
)

insert_paragraph_before(anchor, "Más información", bold=True)
insert_paragraph_before(
    anchor,
    "Para consultar la instalación, configuraciones, códigos, evidencias, gráficos, "
    "benchmark y conclusiones completas, revise el informe PDF en el siguiente enlace:",
    space_after=3,
)
link_paragraph = insert_paragraph_before(anchor, "", space_after=10)
link_run = link_paragraph.add_run("ENLACE PDF")
set_run_font(link_run, bold=True)
link_run.underline = True
link_run.font.highlight_color = WD_COLOR_INDEX.YELLOW

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
doc.save(OUTPUT)
print(OUTPUT)
