import csv
import io
import json
import re

from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle
)
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from reportlab.graphics.shapes import (
    Drawing,
    String
)
from reportlab.graphics.charts.piecharts import Pie

from openpyxl import Workbook
from openpyxl.styles import (
    Font,
    PatternFill,
    Alignment
)
from openpyxl.chart import BarChart, Reference
from openpyxl.utils import get_column_letter

try:
    from .database import obtener_conexion
    from .reportes import nombre_aspecto
except ImportError:
    from database import obtener_conexion
    from reportes import nombre_aspecto


COLOR_PRINCIPAL = "#1E3A5F"

COLORES_SENTIMIENTOS = {
    "positivo": "#22C55E",
    "negativo": "#EF4444",
    "neutro": "#94A3B8",
    "mixto": "#F59E0B",
    "sin_clasificar": "#64748B"
}

NOMBRES_SENTIMIENTOS = {
    "positivo": "Positivo",
    "negativo": "Negativo",
    "neutro": "Neutro",
    "mixto": "Mixto",
    "sin_clasificar": "Sin clasificar"
}

CAMPOS_OPINIONES = [
    "id",
    "negocio_id",
    "negocio",
    "sector",
    "comentario",
    "sentimiento_original",
    "sentimiento",
    "puntuacion_hibrida",
    "estado_revision",
    "fecha_analisis"
]


def obtener_opiniones_exportacion(
    negocio_id=None,
    fecha_inicio=None,
    fecha_fin=None
):

    filtros = []

    parametros = []

    if negocio_id is not None:

        filtros.append("r.negocio_id = ?")

        parametros.append(negocio_id)

    if fecha_inicio is not None:

        filtros.append(
            "DATE(r.fecha_analisis) >= DATE(?)"
        )

        parametros.append(str(fecha_inicio))

    if fecha_fin is not None:

        filtros.append(
            "DATE(r.fecha_analisis) <= DATE(?)"
        )

        parametros.append(str(fecha_fin))

    consulta = """
        SELECT
            r.id,
            r.negocio_id,
            n.nombre AS negocio,
            COALESCE(r.sector, n.sector) AS sector,
            r.comentario,
            COALESCE(
                c.codigo,
                'sin_clasificar'
            ) AS sentimiento_original,
            COALESCE(
                cc.codigo,
                c.codigo,
                'sin_clasificar'
            ) AS sentimiento,
            r.puntuacion_hibrida,
            r.estado_revision,
            r.fecha_analisis
        FROM resenas r
        INNER JOIN negocios n
            ON n.id = r.negocio_id
        LEFT JOIN categorias c
            ON c.id = r.sentimiento_id
        LEFT JOIN categorias cc
            ON cc.id = r.sentimiento_corregido_id
    """

    if filtros:

        consulta += (
            " WHERE " + " AND ".join(filtros)
        )

    consulta += """
        ORDER BY
            r.fecha_analisis DESC,
            r.id DESC
    """

    conexion = obtener_conexion()

    try:

        filas = conexion.execute(
            consulta,
            parametros
        ).fetchall()

        return [
            dict(fila)
            for fila in filas
        ]

    finally:

        conexion.close()


def obtener_opiniones_reporte(reporte):

    return obtener_opiniones_exportacion(
        negocio_id=reporte["negocio_id"],
        fecha_inicio=reporte["periodo"]["inicio"],
        fecha_fin=reporte["periodo"]["fin"]
    )


def formatear_periodo(periodo):

    inicio = periodo["inicio"]

    fin = periodo["fin"]

    if inicio and fin:

        return f"Desde {inicio} hasta {fin}"

    if inicio:

        return f"Desde {inicio}"

    if fin:

        return f"Hasta {fin}"

    return "Todo el historial"


def generar_nombre_archivo(
    reporte,
    extension
):

    negocio = reporte["negocio"].lower()

    negocio = re.sub(
        r"[^\w-]+",
        "_",
        negocio
    ).strip("_")

    negocio = negocio[:80] or "general"

    fecha = reporte[
        "fecha_generacion"
    ][:10]

    extension = extension.lower().lstrip(".")

    if extension not in ["pdf", "xlsx", "csv"]:

        raise ValueError(
            "Formato de exportación no válido."
        )

    return (
        f"resenaia_{negocio}_"
        f"{fecha}.{extension}"
    )


def proteger_texto(valor):

    if isinstance(valor, str):

        if valor.lstrip().startswith(
            ("=", "+", "-", "@")
        ) or valor.startswith(
            ("\t", "\r", "\n")
        ):

            return "'" + valor

    return valor


def limpiar_texto_excel(valor):

    if isinstance(valor, (dict, list)):

        valor = json.dumps(
            valor,
            ensure_ascii=False
        )

    if isinstance(valor, str):

        valor = re.sub(
            r"[\x00-\x08\x0b\x0c\x0e-\x1f]",
            "",
            valor
        )

        valor = proteger_texto(valor)

    return valor


def exportar_csv(reporte, opiniones=None):

    if opiniones is None:

        opiniones = obtener_opiniones_reporte(
            reporte
        )

    memoria = io.StringIO(newline="")

    escritor = csv.DictWriter(
        memoria,
        fieldnames=CAMPOS_OPINIONES,
        delimiter=";",
        extrasaction="ignore"
    )

    escritor.writeheader()

    for opinion in opiniones:

        fila = {
            campo: proteger_texto(
                opinion.get(campo)
            )
            for campo in CAMPOS_OPINIONES
        }

        escritor.writerow(fila)

    return memoria.getvalue().encode(
        "utf-8-sig"
    )


def crear_estilos_pdf():

    estilos = getSampleStyleSheet()

    estilos.add(
        ParagraphStyle(
            name="MarcaResenaia",
            fontName="Helvetica-Bold",
            fontSize=25,
            leading=30,
            textColor=colors.HexColor(
                COLOR_PRINCIPAL
            ),
            spaceAfter=6
        )
    )

    estilos.add(
        ParagraphStyle(
            name="TituloResenaia",
            fontName="Helvetica-Bold",
            fontSize=19,
            leading=24,
            textColor=colors.HexColor(
                "#0F172A"
            ),
            spaceAfter=12
        )
    )

    estilos.add(
        ParagraphStyle(
            name="SeccionResenaia",
            fontName="Helvetica-Bold",
            fontSize=13,
            leading=17,
            textColor=colors.HexColor(
                COLOR_PRINCIPAL
            ),
            spaceBefore=14,
            spaceAfter=8,
            keepWithNext=True
        )
    )

    estilos.add(
        ParagraphStyle(
            name="TextoResenaia",
            fontName="Helvetica",
            fontSize=10,
            leading=15,
            textColor=colors.HexColor(
                "#334155"
            ),
            spaceAfter=8
        )
    )

    estilos.add(
        ParagraphStyle(
            name="NotaResenaia",
            fontName="Helvetica",
            fontSize=8,
            leading=12,
            textColor=colors.HexColor(
                "#64748B"
            ),
            spaceAfter=5
        )
    )

    estilos.add(
        ParagraphStyle(
            name="CeldaResenaia",
            fontName="Helvetica",
            fontSize=9,
            leading=12,
            textColor=colors.HexColor(
                "#334155"
            )
        )
    )

    estilos.add(
        ParagraphStyle(
            name="CabeceraResenaia",
            fontName="Helvetica-Bold",
            fontSize=9,
            leading=12,
            textColor=colors.white
        )
    )

    return estilos


def parrafo_pdf(texto, estilo):

    texto = escape(
        str(texto if texto is not None else "")
    )

    texto = texto.replace(
        "\n",
        "<br/>"
    )

    return Paragraph(
        texto,
        estilo
    )


def crear_tabla_pdf(
    encabezados,
    filas,
    estilos,
    anchos=None
):

    datos = [[
        parrafo_pdf(
            encabezado,
            estilos["CabeceraResenaia"]
        )
        for encabezado in encabezados
    ]]

    for fila in filas:

        datos.append([
            parrafo_pdf(
                valor,
                estilos["CeldaResenaia"]
            )
            for valor in fila
        ])

    tabla = Table(
        datos,
        colWidths=anchos,
        repeatRows=1,
        hAlign="LEFT"
    )

    tabla.setStyle(
        TableStyle([
            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.HexColor(
                    COLOR_PRINCIPAL
                )
            ),
            (
                "ROWBACKGROUNDS",
                (0, 1),
                (-1, -1),
                [
                    colors.white,
                    colors.HexColor("#F1F5F9")
                ]
            ),
            (
                "VALIGN",
                (0, 0),
                (-1, -1),
                "TOP"
            ),
            (
                "BOTTOMPADDING",
                (0, 0),
                (-1, -1),
                8
            ),
            (
                "TOPPADDING",
                (0, 0),
                (-1, -1),
                8
            ),
            (
                "LINEBELOW",
                (0, 0),
                (-1, 0),
                1,
                colors.HexColor(
                    COLOR_PRINCIPAL
                )
            )
        ])
    )

    return tabla


def crear_grafico_sentimientos(
    distribucion
):

    datos = [
        fila
        for fila in distribucion
        if fila["cantidad"] > 0
    ]

    if not datos:

        return None

    dibujo = Drawing(480, 185)

    grafico = Pie()

    grafico.x = 25
    grafico.y = 15
    grafico.width = 150
    grafico.height = 150

    grafico.data = [
        fila["cantidad"]
        for fila in datos
    ]

    grafico.labels = [
        ""
        for fila in datos
    ]

    for indice, fila in enumerate(datos):

        sentimiento = fila["sentimiento"]

        color = COLORES_SENTIMIENTOS.get(
            sentimiento,
            "#64748B"
        )

        grafico.slices[
            indice
        ].fillColor = colors.HexColor(
            color
        )

        grafico.slices[
            indice
        ].strokeColor = colors.white

        grafico.slices[
            indice
        ].strokeWidth = 1

        nombre = NOMBRES_SENTIMIENTOS.get(
            sentimiento,
            sentimiento
        )

        texto = (
            f"{nombre}: "
            f"{fila['cantidad']} "
            f"({fila['porcentaje']:.2f}%)"
        )

        dibujo.add(
            String(
                210,
                150 - indice * 25,
                texto,
                fontName="Helvetica",
                fontSize=10,
                fillColor=colors.HexColor(
                    color
                )
            )
        )

    dibujo.add(grafico)

    return dibujo


def mostrar_pie_pdf(canvas, documento):

    ancho, alto = A4

    canvas.saveState()

    canvas.setStrokeColor(
        colors.HexColor("#CBD5E1")
    )

    canvas.line(
        40,
        38,
        ancho - 40,
        38
    )

    canvas.setFont(
        "Helvetica",
        8
    )

    canvas.setFillColor(
        colors.HexColor("#64748B")
    )

    canvas.drawString(
        40,
        25,
        "RESEÑAIA 2.0 | Reporte empresarial"
    )

    canvas.drawRightString(
        ancho - 40,
        25,
        f"Página {documento.page}"
    )

    canvas.restoreState()


def exportar_pdf(reporte):

    memoria = io.BytesIO()

    documento = SimpleDocTemplate(
        memoria,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=55,
        title=reporte["titulo"],
        author="RESEÑAIA 2.0"
    )

    estilos = crear_estilos_pdf()

    elementos = []

    resumen = reporte["resumen"]

    def texto(contenido):

        elementos.append(
            parrafo_pdf(
                contenido,
                estilos["TextoResenaia"]
            )
        )

    def seccion(titulo):

        elementos.append(
            parrafo_pdf(
                titulo,
                estilos["SeccionResenaia"]
            )
        )

    elementos.append(
        parrafo_pdf(
            "RESEÑAIA 2.0",
            estilos["MarcaResenaia"]
        )
    )

    elementos.append(
        parrafo_pdf(
            reporte["titulo"],
            estilos["TituloResenaia"]
        )
    )

    texto(
        f"Negocio: {reporte['negocio']}"
    )

    texto(
        "Período: "
        + formatear_periodo(
            reporte["periodo"]
        )
    )

    texto(
        "Generado: "
        + reporte["fecha_generacion"]
        + " UTC"
    )

    elementos.append(Spacer(1, 8))

    seccion("01. Indicadores generales")

    total = resumen["total_resenas"]

    filas = [
        [
            "Opiniones analizadas",
            total
        ],
        [
            "Opiniones positivas",
            resumen["positivas"]
        ],
        [
            "Opiniones negativas",
            resumen["negativas"]
        ],
        [
            "Opiniones neutras",
            resumen["neutras"]
        ],
        [
            "Opiniones mixtas",
            resumen["mixtas"]
        ],
        [
            "Sin clasificar",
            resumen["sin_clasificar"]
        ],
        [
            "Pendientes de revisión",
            resumen["pendientes_revision"]
        ],
        [
            "Opiniones revisadas",
            resumen["revisadas"]
        ],
        [
            "Porcentaje positivo",
            (
                f"{resumen['porcentaje_positivas']:.2f}%"
                if total else "Sin datos"
            )
        ],
        [
            "Porcentaje negativo",
            (
                f"{resumen['porcentaje_negativas']:.2f}%"
                if total else "Sin datos"
            )
        ]
    ]

    elementos.append(
        crear_tabla_pdf(
            ["Indicador", "Resultado"],
            filas,
            estilos,
            [350, 155]
        )
    )

    seccion("02. Evaluación empresarial")

    texto(
        reporte["evaluacion"]["titulo"]
    )

    texto(
        reporte["evaluacion"]["descripcion"]
    )

    seccion("03. Resumen ejecutivo")

    for parrafo in reporte[
        "resumen_ejecutivo"
    ].split("\n\n"):

        texto(parrafo)

    seccion("04. Distribución de sentimientos")

    grafico = crear_grafico_sentimientos(
        reporte["distribucion"]
    )

    if grafico is not None:

        elementos.append(grafico)

    else:

        texto(
            "No existen opiniones "
            "para generar el gráfico."
        )

    filas = [
        [
            NOMBRES_SENTIMIENTOS.get(
                fila["sentimiento"],
                fila["sentimiento"]
            ),
            fila["cantidad"],
            (
                f"{fila['porcentaje']:.2f}%"
                if total else "Sin datos"
            )
        ]
        for fila in reporte["distribucion"]
    ]

    elementos.append(
        crear_tabla_pdf(
            [
                "Sentimiento",
                "Opiniones",
                "Porcentaje"
            ],
            filas,
            estilos,
            [245, 130, 130]
        )
    )

    seccion("05. Principales fortalezas")

    if reporte["fortalezas"]:

        filas = [
            [
                nombre_aspecto(
                    fila["aspecto"]
                ),
                fila["positivas"],
                fila["total"],
                f"{fila['porcentaje_positivo']:.2f}%"
            ]
            for fila in reporte["fortalezas"][:5]
        ]

        elementos.append(
            crear_tabla_pdf(
                [
                    "Aspecto",
                    "Positivas",
                    "Total",
                    "Porcentaje"
                ],
                filas,
                estilos,
                [205, 100, 100, 100]
            )
        )

    else:

        texto(
            "No se identificaron fortalezas "
            "en la selección actual."
        )

    seccion("06. Oportunidades de mejora")

    if reporte["debilidades"]:

        filas = [
            [
                nombre_aspecto(
                    fila["aspecto"]
                ),
                fila["negativas"],
                fila["total"],
                f"{fila['porcentaje_negativo']:.2f}%"
            ]
            for fila in reporte["debilidades"][:5]
        ]

        elementos.append(
            crear_tabla_pdf(
                [
                    "Aspecto",
                    "Negativas",
                    "Total",
                    "Porcentaje"
                ],
                filas,
                estilos,
                [205, 100, 100, 100]
            )
        )

    else:

        texto(
            "No se identificaron aspectos "
            "negativos en la selección actual."
        )

    seccion("07. Recomendaciones")

    for indice, recomendacion in enumerate(
        reporte["recomendaciones"],
        start=1
    ):

        titulo = (
            f"{indice}. "
            f"{recomendacion['titulo']} "
            f"| Prioridad: "
            f"{recomendacion['prioridad'].capitalize()}"
        )

        elementos.append(
            parrafo_pdf(
                titulo,
                estilos["SeccionResenaia"]
            )
        )

        texto(
            recomendacion["descripcion"]
        )

    seccion("08. Metodología y limitaciones")

    for limitacion in reporte["limitaciones"]:

        elementos.append(
            parrafo_pdf(
                "- " + limitacion,
                estilos["NotaResenaia"]
            )
        )

    documento.build(
        elementos,
        onFirstPage=mostrar_pie_pdf,
        onLaterPages=mostrar_pie_pdf
    )

    return memoria.getvalue()


def aplicar_estilos_excel(hoja):

    hoja.freeze_panes = "A2"

    hoja.sheet_view.showGridLines = False

    for celda in hoja[1]:

        celda.fill = PatternFill(
            fill_type="solid",
            fgColor="1E3A5F"
        )

        celda.font = Font(
            bold=True,
            color="FFFFFF"
        )

        celda.alignment = Alignment(
            vertical="center",
            wrap_text=True
        )

    hoja.row_dimensions[1].height = 30

    for fila in hoja.iter_rows(min_row=2):

        for celda in fila:

            celda.alignment = Alignment(
                vertical="top",
                wrap_text=True
            )

            if celda.row % 2 == 0:

                celda.fill = PatternFill(
                    fill_type="solid",
                    fgColor="F1F5F9"
                )

    for columna in hoja.columns:

        indice = columna[0].column

        longitud = max(
            (
                len(str(celda.value))
                if celda.value is not None
                else 0
                for celda in columna
            ),
            default=0
        )

        hoja.column_dimensions[
            get_column_letter(indice)
        ].width = min(
            max(longitud + 3, 15),
            65
        )

    hoja.auto_filter.ref = hoja.dimensions


def agregar_hoja_excel(
    libro,
    nombre,
    registros,
    campos
):

    hoja = libro.create_sheet(nombre)

    hoja.append(campos)

    for registro in registros:

        hoja.append([
            limpiar_texto_excel(
                registro.get(campo)
            )
            for campo in campos
        ])

    aplicar_estilos_excel(hoja)

    return hoja


def exportar_excel(reporte, opiniones=None):

    if opiniones is None:

        opiniones = obtener_opiniones_reporte(
            reporte
        )

    memoria = io.BytesIO()

    libro = Workbook()

    resumen = libro.active

    resumen.title = "Resumen"

    resumen.append([
        "Indicador",
        "Resultado"
    ])

    resumen.append([
        "Sistema",
        reporte["sistema"]
    ])

    resumen.append([
        "Negocio",
        limpiar_texto_excel(
            reporte["negocio"]
        )
    ])

    resumen.append([
        "Período",
        formatear_periodo(
            reporte["periodo"]
        )
    ])

    resumen.append([
        "Fecha de generación (UTC)",
        reporte["fecha_generacion"]
    ])

    resumen.append([
        "Evaluación",
        reporte["evaluacion"]["titulo"]
    ])

    for campo, valor in reporte[
        "resumen"
    ].items():

        resumen.append([
            campo.replace("_", " ").capitalize(),
            valor
        ])

    resumen.append([
        "Resumen ejecutivo",
        limpiar_texto_excel(
            reporte["resumen_ejecutivo"]
        )
    ])

    resumen.append([
        "Cantidad de opiniones exportadas",
        len(opiniones)
    ])

    aplicar_estilos_excel(resumen)

    resumen.column_dimensions["B"].width = 65

    sentimientos = agregar_hoja_excel(
        libro,
        "Sentimientos",
        reporte["distribucion"],
        [
            "sentimiento",
            "cantidad",
            "porcentaje"
        ]
    )

    if reporte["resumen"]["total_resenas"] > 0:

        grafico = BarChart()

        grafico.title = (
            "Distribución de sentimientos"
        )

        grafico.y_axis.title = "Opiniones"

        grafico.x_axis.title = "Sentimiento"

        grafico.style = 10

        datos = Reference(
            sentimientos,
            min_col=2,
            min_row=1,
            max_row=sentimientos.max_row
        )

        categorias = Reference(
            sentimientos,
            min_col=1,
            min_row=2,
            max_row=sentimientos.max_row
        )

        grafico.add_data(
            datos,
            titles_from_data=True
        )

        grafico.set_categories(
            categorias
        )

        grafico.width = 19

        grafico.height = 10

        sentimientos.add_chart(
            grafico,
            "E2"
        )

    agregar_hoja_excel(
        libro,
        "Evolución",
        reporte["evolucion"],
        [
            "periodo",
            "positivo",
            "negativo",
            "neutro",
            "mixto",
            "sin_clasificar",
            "total"
        ]
    )

    agregar_hoja_excel(
        libro,
        "Negocios",
        reporte["comparacion"],
        [
            "negocio_id",
            "negocio",
            "sector",
            "activo",
            "total",
            "positivas",
            "negativas",
            "neutras",
            "mixtas",
            "porcentaje_positivo",
            "porcentaje_negativo",
            "pendientes_revision"
        ]
    )

    campos_aspectos = [
        "aspecto",
        "total",
        "menciones",
        "positivas",
        "negativas",
        "neutras",
        "mixtas",
        "porcentaje_positivo",
        "porcentaje_negativo",
        "puntuacion_promedio"
    ]

    agregar_hoja_excel(
        libro,
        "Aspectos",
        reporte["aspectos"],
        campos_aspectos
    )

    agregar_hoja_excel(
        libro,
        "Fortalezas",
        reporte["fortalezas"],
        campos_aspectos
    )

    agregar_hoja_excel(
        libro,
        "Debilidades",
        reporte["debilidades"],
        campos_aspectos
    )

    agregar_hoja_excel(
        libro,
        "Recomendaciones",
        reporte["recomendaciones"],
        [
            "titulo",
            "descripcion",
            "prioridad",
            "aspecto"
        ]
    )

    hoja_opiniones = agregar_hoja_excel(
        libro,
        "Opiniones",
        opiniones,
        CAMPOS_OPINIONES
    )

    hoja_opiniones.column_dimensions[
        "E"
    ].width = 65

    agregar_hoja_excel(
        libro,
        "Alertas",
        reporte["alertas"],
        [
            "id",
            "negocio",
            "comentario",
            "sentimiento",
            "estado_revision",
            "puntuacion_hibrida",
            "fecha_analisis",
            "tipos_alerta"
        ]
    )

    metodologia = [
        {
            "numero": indice,
            "descripcion": limitacion
        }
        for indice, limitacion in enumerate(
            reporte["limitaciones"],
            start=1
        )
    ]

    metodologia.append({
        "numero": len(metodologia) + 1,
        "descripcion": (
            "Los porcentajes se expresan "
            "en una escala de 0 a 100."
        )
    })

    metodologia.append({
        "numero": len(metodologia) + 1,
        "descripcion": (
            "La hoja Alertas contiene hasta "
            "10 alertas priorizadas."
        )
    })

    agregar_hoja_excel(
        libro,
        "Metodología",
        metodologia,
        [
            "numero",
            "descripcion"
        ]
    )

    libro.save(memoria)

    libro.close()

    return memoria.getvalue()
