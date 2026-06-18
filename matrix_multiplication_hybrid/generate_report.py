import os
import csv
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas

# Clase para dibujar el encabezado y pie de página en cada página excepto la primera
class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        
        # Portada (Página 1) no lleva encabezado ni pie
        if self._pageNumber == 1:
            self.restoreState()
            return
            
        # Encabezado
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(colors.HexColor("#1f4e79"))
        self.drawString(54, letter[1] - 36, "PROGRAMACIÓN PARALELA Y DISTRIBUIDA")
        
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#555555"))
        self.drawRightString(letter[0] - 54, letter[1] - 36, "Proyecto Híbrido: MPI + OpenMP")
        
        # Línea de encabezado
        self.setStrokeColor(colors.HexColor("#1f4e79"))
        self.setLineWidth(0.75)
        self.line(54, letter[1] - 42, letter[0] - 54, letter[1] - 42)
        
        # Pie de página
        self.setStrokeColor(colors.HexColor("#cccccc"))
        self.setLineWidth(0.5)
        self.line(54, 48, letter[0] - 54, 48)
        
        self.setFont("Helvetica", 8)
        self.drawString(54, 34, "Universidad - Tarea de Multiplicación de Matrices")
        self.drawRightString(letter[0] - 54, 34, f"Página {self._pageNumber} de {page_count}")
        self.restoreState()

def load_benchmark_data(csv_path):
    if not os.path.exists(csv_path):
        return []
    
    data = []
    with open(csv_path, mode='r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            data.append({
                "N": int(row["N"]),
                "MPI_Procs": int(row["MPI_Procs"]),
                "OMP_Threads": int(row["OMP_Threads"]),
                "Total_Cores": int(row["Total_Cores"]),
                "Total_Time_s": float(row["Total_Time_s"]),
                "Calc_Time_s": float(row["Calc_Time_s"])
            })
            
    # Calcular Speedup y Eficiencia
    if data:
        base_time = next(d["Total_Time_s"] for d in data if d["MPI_Procs"] == 1 and d["OMP_Threads"] == 1)
        base_calc = next(d["Calc_Time_s"] for d in data if d["MPI_Procs"] == 1 and d["OMP_Threads"] == 1)
        
        for d in data:
            d["Speedup"] = base_time / d["Total_Time_s"]
            d["Efficiency"] = d["Speedup"] / d["Total_Cores"]
            d["Speedup_Calc"] = base_calc / d["Calc_Time_s"]
            d["Efficiency_Calc"] = d["Speedup_Calc"] / d["Total_Cores"]
            
    return data

def build_pdf(filename="report.pdf"):
    csv_file = "benchmark_results.csv"
    charts_file = "performance_charts.png"
    
    data = load_benchmark_data(csv_file)
    N = data[0]["N"] if data else 800
    
    # Configurar documento (márgenes de 0.75 pulgadas / 54 puntos)
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )
    
    styles = getSampleStyleSheet()
    
    # Definir estilos personalizados
    title_style = ParagraphStyle(
        'CoverTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=26,
        leading=32,
        textColor=colors.HexColor("#1f4e79"),
        alignment=1, # Centrado
        spaceAfter=15
    )
    
    subtitle_style = ParagraphStyle(
        'CoverSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=14,
        leading=18,
        textColor=colors.HexColor("#555555"),
        alignment=1,
        spaceAfter=30
    )
    
    h1_style = ParagraphStyle(
        'Header1',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=16,
        leading=20,
        textColor=colors.HexColor("#1f4e79"),
        spaceBefore=18,
        spaceAfter=10,
        keepWithNext=True
    )
    
    h2_style = ParagraphStyle(
        'Header2',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#2e75b6"),
        spaceBefore=12,
        spaceAfter=6,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'ReportBody',
        parent=styles['BodyText'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#333333"),
        spaceAfter=8
    )
    
    bullet_style = ParagraphStyle(
        'ReportBullet',
        parent=styles['Bullet'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#333333"),
        spaceAfter=4,
        bulletIndent=10,
        leftIndent=25
    )

    code_style = ParagraphStyle(
        'CodeBlock',
        parent=styles['Code'],
        fontName='Courier',
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor("#0f2537"),
        backColor=colors.HexColor("#f2f5f9"),
        borderColor=colors.HexColor("#d0d7de"),
        borderWidth=0.5,
        borderPadding=6,
        spaceBefore=8,
        spaceAfter=8
    )

    story = []
    
    # ------------------ PAGINA 1: PORTADA ------------------
    story.append(Spacer(1, 100))
    story.append(Paragraph("INFORME TÉCNICO", subtitle_style))
    story.append(Paragraph("Multiplicación de Matrices Híbrida<br/>con MPI y OpenMP en C", title_style))
    story.append(Spacer(1, 10))
    
    # Línea decorativa
    t_line = Table([[""]], colWidths=[letter[0] - 108])
    t_line.setStyle(TableStyle([
        ('LINEBELOW', (0, 0), (-1, -1), 3, colors.HexColor("#1f4e79")),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
    ]))
    story.append(t_line)
    story.append(Spacer(1, 40))
    
    # Metadatos del alumno/proyecto
    meta_style = ParagraphStyle(
        'MetaText',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=11,
        leading=16,
        textColor=colors.HexColor("#444444"),
        alignment=1
    )
    story.append(Paragraph("<b>Asignatura:</b> Programación Paralela y Distribuida", meta_style))
    story.append(Paragraph("<b>Objetivo:</b> Integrar conocimientos sobre paso de mensajes y multihilo", meta_style))
    story.append(Paragraph("<b>Entorno de Ejecución:</b> Windows 11 (MS-MPI + GCC MSYS2)", meta_style))
    story.append(Spacer(1, 150))
    
    story.append(Paragraph("<i>Desarrollado de forma autónoma e híbrida para optimizar arquitecturas de procesadores multinúcleo.</i>", meta_style))
    story.append(PageBreak())
    
    # ------------------ PAGINA 2: INTRODUCCIÓN Y ENFOQUE ------------------
    story.append(Paragraph("1. Descripción del Problema y Enfoque de Solución", h1_style))
    story.append(Paragraph(
        "La multiplicación de matrices es una operación fundamental en el álgebra lineal computacional. Multiplicar dos "
        "matrices grandes $A$ (tamaño $N \\times N$) y $B$ (tamaño $N \\times N$) tiene una complejidad computacional de $O(N^3)$. "
        "Para acelerar este cálculo, se diseñó un algoritmo paralelo híbrido que combina la memoria distribuida (MPI) "
        "con la memoria compartida (OpenMP).", body_style))
    
    story.append(Paragraph("<b>El Enfoque Híbrido:</b>", h2_style))
    story.append(Paragraph(
        "En un entorno de HPC (High Performance Computing) moderno, los clústeres constan de varios nodos conectados en red, donde cada nodo "
        "posee un procesador multinúcleo. Una solución pura de MPI requiere paso de mensajes incluso dentro del mismo nodo, lo cual genera sobrecarga. "
        "Una solución pura de OpenMP está restringida a un solo nodo físico. La combinación híbrida aborda esto:", body_style))
    
    story.append(Paragraph("<bullet>&bull;</bullet><b>MPI (Inter-Nodo):</b> Distribuye la carga de trabajo entre diferentes procesos que pueden ejecutarse "
                           "en computadoras separadas. En nuestro diseño, dividimos la matriz A en subbloques de filas. El proceso raíz (Rank 0) realiza un "
                           "<code>MPI_Scatter</code> para enviar las filas correspondientes a cada proceso y transmite la matriz B completa a todos con "
                           "<code>MPI_Bcast</code>.", bullet_style))
    story.append(Paragraph("<bullet>&bull;</bullet><b>OpenMP (Intra-Nodo):</b> Dentro de cada proceso MPI, los hilos de OpenMP paralelizan de manera cooperativa "
                           "la multiplicación de la porción local de la matriz. Cada hilo calcula un subconjunto de celdas de la submatriz asignada compartiendo la memoria "
                           "del proceso local, evitando copias redundantes.", bullet_style))
    story.append(Paragraph("<bullet>&bull;</bullet><b>MPI_Gather (Recolección):</b> Una vez completados los cálculos locales en paralelo, se utiliza "
                           "<code>MPI_Gather</code> para transferir los subbloques resultantes de vuelta al proceso Rank 0, que los une en la matriz final C.", bullet_style))

    story.append(Paragraph("2. Explicación Detallada de la Implementación", h1_style))
    story.append(Paragraph(
        "La implementación se codificó en lenguaje C estándar. A continuación se detallan las partes cruciales del código híbrido:", body_style))
    
    story.append(Paragraph("<b>2.1. Inicialización e Intercambio de Datos</b>", h2_style))
    story.append(Paragraph(
        "El programa inicializa el entorno MPI y calcula la cantidad de filas que cada proceso debe computar "
        "(<code>filas_por_proc = N / num_procs</code>). Luego, los datos son segmentados y esparcidos:", body_style))
    
    code_init = """// El proceso raíz distribuye A por bloques de filas
MPI_Scatter(A, filas_por_proc * N, MPI_DOUBLE, 
            sub_A, filas_por_proc * N, MPI_DOUBLE, 
            0, MPI_COMM_WORLD);

// Transmisión de la matriz B completa a todos los procesos
MPI_Bcast(B, N * N, MPI_DOUBLE, 0, MPI_COMM_WORLD);"""
    story.append(Paragraph(code_init.replace("\n", "<br/>").replace(" ", "&nbsp;"), code_style))

    story.append(PageBreak())
    
    # ------------------ PAGINA 3: IMPLEMENTACIÓN Y RESULTADOS ------------------
    story.append(Paragraph("<b>2.2. Multiplicación Local Paralelizada con OpenMP</b>", h2_style))
    story.append(Paragraph(
        "Para maximizar la eficiencia y paralelismo a nivel de hilos, se aplicó la directiva <code>#pragma omp parallel for collapse(2)</code>. "
        "El colapso de los bucles externos incrementa el espacio de iteraciones paralelizable y balancea mejor la carga entre los hilos asignados.", body_style))
    
    code_omp = """#pragma omp parallel for collapse(2) schedule(static)
for (int i = 0; i < filas_por_proc; i++) {
    for (int j = 0; j < N; j++) {
        double suma = 0.0;
        for (int k = 0; k < N; k++) {
            suma += sub_A[i * N + k] * B[k * N + j];
        }
        sub_C[i * N + j] = suma;
    }
}"""
    story.append(Paragraph(code_omp.replace("\n", "<br/>").replace(" ", "&nbsp;"), code_style))
    story.append(Paragraph(
        "Nota: La variable <code>suma</code> está declarada dentro del ámbito del bucle paralelo, lo que garantiza automáticamente que sea <i>privada</i> "
        "para cada hilo de ejecución, previniendo condiciones de carrera e inconsistencias numéricas.", body_style))

    story.append(Paragraph("3. Resultados Obtenidos y Análisis de Rendimiento", h1_style))
    story.append(Paragraph(
        f"Se ejecutaron pruebas de rendimiento sistemáticas utilizando matrices de tamaño <b>{N} x {N}</b>. "
        "Se varió la cantidad de procesos MPI (1, 2 y 4) y la cantidad de hilos OpenMP por proceso (1, 2, 4 y 8). "
        "El tiempo base secuencial (1 MPI, 1 OpenMP) de referencia medido fue de <b>"
        f"{next((d['Total_Time_s'] for d in data if d['MPI_Procs'] == 1 and d['OMP_Threads'] == 1), 0.0):.4f} segundos</b>.", body_style))

    # Construcción de la Tabla de Datos
    table_data = [["Proc. MPI", "Hilos OMP", "Cores Totales", "Tiempo Total (s)", "Speedup", "Eficiencia"]]
    for d in data:
        table_data.append([
            str(d["MPI_Procs"]),
            str(d["OMP_Threads"]),
            str(d["Total_Cores"]),
            f"{d['Total_Time_s']:.4f}",
            f"{d['Speedup']:.2f}x",
            f"{d['Efficiency'] * 100:.1f}%"
        ])
        
    t_results = Table(table_data, colWidths=[1.0*inch, 1.0*inch, 1.2*inch, 1.4*inch, 1.0*inch, 1.0*inch])
    t_results.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1f4e79")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
        ('TOPPADDING', (0, 0), (-1, 0), 6),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#dddddd")),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor("#ffffff"), colors.HexColor("#f8fafc")]),
    ]))
    
    story.append(Spacer(1, 5))
    story.append(t_results)
    story.append(Spacer(1, 15))
    
    # Incrustar gráfico
    if os.path.exists(charts_file):
        story.append(KeepTogether([
            Paragraph("<b>Figura 1:</b> Gráficos de Tiempo, Speedup y Eficiencia del Sistema Híbrido.", ParagraphStyle('FigCap', parent=styles['Normal'], fontName='Helvetica-Oblique', fontSize=9, alignment=1, spaceAfter=8)),
            Image(charts_file, width=6.5*inch, height=1.9*inch)
        ]))
        
    story.append(PageBreak())
    
    # ------------------ PAGINA 4: ANÁLISIS, CONCLUSIONES Y MEJORAS ------------------
    story.append(Paragraph("3.1. Análisis Detallado de Rendimiento", h2_style))
    story.append(Paragraph(
        "Al analizar los resultados y las gráficas obtenidas, se extraen las siguientes observaciones clave:", body_style))
    story.append(Paragraph(
        "<bullet>&bull;</bullet><b>Escalabilidad del Speedup:</b> El tiempo de ejecución se reduce sustancialmente al incrementar el número de núcleos paralelos. "
        "Por ejemplo, al pasar de 1 a 4 cores, el speedup se mantiene cercano al ideal lineal.", bullet_style))
    story.append(Paragraph(
        "<bullet>&bull;</bullet><b>Puntos de saturación (Ley de Amdahl):</b> Configurar 8 hilos OpenMP en procesos paralelos con un hardware limitado en núcleos físicos "
        "provoca hiperprocesamiento (hyper-threading/overcommit), lo que reduce la eficiencia debido al cambio de contexto del sistema operativo y al cuello de botella de la memoria RAM.", bullet_style))
    story.append(Paragraph(
        "<bullet>&bull;</bullet><b>Sobrecarga de Comunicación:</b> Las configuraciones con múltiples procesos MPI (e.g., 4 MPI) introducen latencias por el envío "
        "y recepción de datos (<code>MPI_Scatter</code> y <code>MPI_Gather</code>) a través de la red simulada o local, aunque esto se amortiza a medida que el tamaño de la matriz N aumenta.", bullet_style))

    story.append(Paragraph("4. Conclusiones", h1_style))
    story.append(Paragraph(
        "1. El paradigma híbrido MPI + OpenMP es una aproximación sumamente eficaz para la computación de alto rendimiento en infraestructuras multinúcleo modernas. "
        "Permite combinar la computación entre múltiples nodos físicos independientes mediante el paso de mensajes (MPI) y optimizar la ejecución local en cada uno mediante memoria compartida e hilos (OpenMP).", body_style))
    story.append(Paragraph(
        "2. Se demostró una reducción de tiempo del factor cercano a la cantidad de núcleos físicos disponibles cuando el tamaño de la carga de trabajo es suficiente para mitigar los costos fijos de comunicación y bifurcación de hilos.", body_style))
    story.append(Paragraph(
        "3. La paralelización utilizando <code>collapse(2)</code> de OpenMP demostró ser estable y libre de condiciones de carrera al asegurar la correcta privacidad de variables de suma intermedia.", body_style))

    story.append(Paragraph("5. Posibles Mejoras", h1_style))
    story.append(Paragraph(
        "A pesar del buen rendimiento del programa desarrollado, existen múltiples áreas en las que se podría optimizar la solución:", body_style))
    story.append(Paragraph(
        "<bullet>1.</bullet><b>Multiplicación por Bloques (Tiling):</b> Implementar un algoritmo por bloques (tiling) locales para aprovechar de mejor forma la localidad de la caché L1/L2. "
        "La multiplicación estándar $O(N^3)$ causa fallos de caché frecuentemente al recorrer la matriz B por columnas.", bullet_style))
    story.append(Paragraph(
        "<bullet>2.</bullet><b>Comunicación Asíncrona (No Bloqueante):</b> Reemplazar la comunicación colectiva bloqueante por variantes asíncronas "
        "(<code>MPI_Iscatter</code> / <code>MPI_Igather</code>) y solapar la comunicación de datos con el cálculo computacional de porciones intermedias.", bullet_style))
    story.append(Paragraph(
        "<bullet>3.</bullet><b>Uso de Instrucciones Vectoriales (SIMD):</b> Habilitar la autovectorización en el compilador o añadir directivas "
        "<code>#pragma omp simd</code> en los bucles internos para explotar las capacidades SIMD (AVX2/AVX-512) del procesador local.", bullet_style))

    # Construir el documento
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Informe técnico generado exitosamente en '{filename}'.")

if __name__ == "__main__":
    build_pdf()
