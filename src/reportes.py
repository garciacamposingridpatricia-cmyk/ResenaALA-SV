
from datetime import datetime, timezone

try:
    from .estadisticas import obtener_dashboard
    from .negocios import obtener_negocio
except ImportError:
    from estadisticas import obtener_dashboard
    from negocios import obtener_negocio


MINIMO_OPINIONES = 10


NOMBRES_ASPECTOS = {
    "comida": "Comida",
    "atencion": "Atención",
    "servicio": "Servicio",
    "precio": "Precio",
    "limpieza": "Limpieza",
    "calidad": "Calidad",
    "ubicacion": "Ubicación",
    "habitacion": "Habitación",
    "instalaciones": "Instalaciones",
    "comunicacion": "Comunicación",
    "construccion": "Construcción",
    "seguridad": "Seguridad"
}


RECOMENDACIONES_ASPECTOS = {
    "comida": (
        "Revisar la preparación, temperatura, "
        "presentación y consistencia de los alimentos."
    ),
    "atencion": (
        "Reforzar la capacitación del personal "
        "en atención al cliente y trato cordial."
    ),
    "servicio": (
        "Evaluar los tiempos de respuesta, "
        "la organización y la calidad del servicio."
    ),
    "precio": (
        "Evaluar la relación entre precio, "
        "calidad y valor percibido por los clientes."
    ),
    "limpieza": (
        "Revisar los protocolos de limpieza "
        "y establecer controles periódicos."
    ),
    "calidad": (
        "Identificar fallas recurrentes y reforzar "
        "los controles de calidad."
    ),
    "ubicacion": (
        "Mejorar las indicaciones de acceso "
        "y la información sobre la ubicación."
    ),
    "habitacion": (
        "Inspeccionar el estado, comodidad "
        "y mantenimiento de las habitaciones."
    ),
    "instalaciones": (
        "Revisar el mantenimiento, comodidad "
        "y funcionamiento de las instalaciones."
    ),
    "comunicacion": (
        "Mejorar la claridad de la información "
        "y los tiempos de respuesta al cliente."
    ),
    "construccion": (
        "Revisar los procesos constructivos "
        "y los controles de calidad de las obras."
    ),
    "seguridad": (
        "Investigar las situaciones reportadas "
        "y revisar los protocolos de seguridad."
    )
}


def nombre_aspecto(aspecto):

    return NOMBRES_ASPECTOS.get(
        aspecto,
        str(aspecto).capitalize()
    )


def evaluar_resultados(resumen):

    total = resumen["total_resenas"]

    positivas = resumen["positivas"]

    negativas = resumen["negativas"]

    neutras = resumen["neutras"]

    mixtas = resumen["mixtas"]

    clasificadas = (
        positivas + negativas + neutras + mixtas
    )

    if total == 0:

        return {
            "nivel": "sin_datos",
            "titulo": "Sin información disponible",
            "muestra_suficiente": False,
            "descripcion": (
                "No existen opiniones registradas "
                "para la selección actual."
            )
        }

    if clasificadas < MINIMO_OPINIONES:

        return {
            "nivel": "muestra_insuficiente",
            "titulo": "Resultados preliminares",
            "muestra_suficiente": False,
            "descripcion": (
                f"Se dispone de {clasificadas} opiniones "
                "clasificadas. Se recomienda recopilar "
                "más información antes de establecer "
                "conclusiones generales."
            )
        }

    porcentaje_positivo = (
        positivas / clasificadas * 100
    )

    porcentaje_negativo = (
        negativas / clasificadas * 100
    )

    if porcentaje_negativo >= 40:

        nivel = "atencion_prioritaria"

        titulo = "Atención prioritaria"

        descripcion = (
            "Existe una proporción considerable "
            "de opiniones negativas que requiere "
            "investigación y seguimiento."
        )

    elif (
        porcentaje_positivo >= 80
        and porcentaje_negativo <= 10
    ):

        nivel = "muy_favorable"

        titulo = "Percepción muy favorable"

        descripcion = (
            "Predominan las opiniones positivas "
            "y existe una proporción reducida "
            "de opiniones negativas."
        )

    elif (
        porcentaje_positivo >= 60
        and porcentaje_negativo <= 25
    ):

        nivel = "favorable"

        titulo = "Percepción favorable"

        descripcion = (
            "La mayoría de las opiniones son "
            "positivas, aunque existen oportunidades "
            "de mejora."
        )

    else:

        nivel = "variable"

        titulo = "Percepción variable"

        descripcion = (
            "Los resultados presentan una distribución "
            "de sentimientos que requiere un análisis "
            "más detallado."
        )

    return {
        "nivel": nivel,
        "titulo": titulo,
        "muestra_suficiente": True,
        "descripcion": descripcion
    }


def generar_resumen_ejecutivo(
    resumen,
    evaluacion,
    fortalezas,
    debilidades
):

    total = resumen["total_resenas"]

    if total == 0:

        return (
            "Durante el período seleccionado no se "
            "encontraron opiniones registradas. "
            "No es posible establecer conclusiones "
            "sobre la percepción de los clientes."
        )

    parrafos = []

    parrafos.append(
        f"Se analizaron {total} opiniones. "
        f"Del total, {resumen['porcentaje_positivas']:.2f}% "
        "fueron positivas, "
        f"{resumen['porcentaje_negativas']:.2f}% negativas, "
        f"{resumen['porcentaje_neutras']:.2f}% neutras y "
        f"{resumen['porcentaje_mixtas']:.2f}% mixtas."
    )

    if resumen["sin_clasificar"]:

        parrafos.append(
            f"Existen {resumen['sin_clasificar']} "
            "opiniones sin clasificar."
        )

    parrafos.append(
        evaluacion["descripcion"]
    )

    if fortalezas:

        principal = fortalezas[0]

        parrafos.append(
            "El aspecto con mayor cantidad de "
            "valoraciones positivas fue "
            f"{nombre_aspecto(principal['aspecto']).lower()}, "
            f"con {principal['positivas']} opiniones "
            "positivas."
        )

    if debilidades:

        principal = debilidades[0]

        parrafos.append(
            "El aspecto con mayor cantidad de "
            "valoraciones negativas fue "
            f"{nombre_aspecto(principal['aspecto']).lower()}, "
            f"con {principal['negativas']} opiniones "
            "negativas."
        )

    if resumen["pendientes_revision"]:

        parrafos.append(
            f"Actualmente existen "
            f"{resumen['pendientes_revision']} opiniones "
            "pendientes de revisión humana, por lo "
            "que los resultados podrían cambiar."
        )

    return "\n\n".join(parrafos)


def generar_recomendaciones(
    resumen,
    evaluacion,
    fortalezas,
    debilidades
):

    recomendaciones = []

    def agregar(
        titulo,
        descripcion,
        prioridad,
        aspecto=None
    ):

        recomendaciones.append({
            "titulo": titulo,
            "descripcion": descripcion,
            "prioridad": prioridad,
            "aspecto": aspecto
        })

    if resumen["total_resenas"] == 0:

        agregar(
            "Recopilar opiniones",
            "Solicitar retroalimentación a los clientes "
            "para comenzar a identificar tendencias.",
            "media"
        )

        return recomendaciones

    if resumen["pendientes_revision"] > 0:

        agregar(
            "Completar las revisiones pendientes",
            "Validar las opiniones señaladas por el "
            "sistema antes de tomar decisiones.",
            "alta"
        )

    if resumen["sin_clasificar"] > 0:

        agregar(
            "Clasificar opiniones pendientes",
            "Revisar las opiniones que todavía "
            "no tienen un sentimiento asignado.",
            "media"
        )

    if not evaluacion["muestra_suficiente"]:

        agregar(
            "Ampliar la cantidad de opiniones",
            "Recopilar más comentarios de diferentes "
            "clientes para reducir el riesgo de "
            "generalizar resultados aislados.",
            "media"
        )

    if resumen["negativas"] > 0:

        agregar(
            "Dar seguimiento a opiniones negativas",
            "Examinar los comentarios negativos "
            "y verificar las situaciones reportadas.",
            "alta"
            if evaluacion["nivel"] == "atencion_prioritaria"
            else "media"
        )

    for aspecto in debilidades[:5]:

        codigo = aspecto["aspecto"]

        descripcion = RECOMENDACIONES_ASPECTOS.get(
            codigo,
            "Investigar las situaciones reportadas "
            "e identificar oportunidades de mejora."
        )

        prioridad = (
            "alta"
            if (
                aspecto["negativas"] >= 3
                and aspecto["porcentaje_negativo"] >= 40
            )
            else "media"
        )

        agregar(
            f"Revisar: {nombre_aspecto(codigo)}",
            descripcion,
            prioridad,
            codigo
        )

    for aspecto in fortalezas[:3]:

        codigo = aspecto["aspecto"]

        agregar(
            f"Conservar: {nombre_aspecto(codigo)}",
            "Identificar las prácticas que generan "
            "valoraciones positivas y procurar "
            "mantener su calidad.",
            "baja",
            codigo
        )

    agregar(
        "Monitorear los resultados periódicamente",
        "Comparar las estadísticas de períodos "
        "posteriores para evaluar los cambios.",
        "media"
    )

    prioridades = {
        "alta": 0,
        "media": 1,
        "baja": 2
    }

    return sorted(
        recomendaciones,
        key=lambda item: prioridades[
            item["prioridad"]
        ]
    )


def normalizar_fecha(fecha):

    if fecha is None:
        return None

    try:

        return datetime.strptime(
            str(fecha),
            "%Y-%m-%d"
        ).date().isoformat()

    except (ValueError, TypeError):

        raise ValueError(
            "La fecha debe tener el formato AAAA-MM-DD."
        ) from None


def generar_reporte(
    negocio_id=None,
    fecha_inicio=None,
    fecha_fin=None,
    agrupacion="dia"
):

    fecha_inicio = normalizar_fecha(
        fecha_inicio
    )

    fecha_fin = normalizar_fecha(
        fecha_fin
    )

    if (
        fecha_inicio is not None
        and fecha_fin is not None
        and fecha_inicio > fecha_fin
    ):

        raise ValueError(
            "La fecha inicial no puede ser "
            "posterior a la fecha final."
        )

    negocio = None

    if negocio_id is not None:

        if (
            isinstance(negocio_id, bool)
            or not isinstance(negocio_id, int)
            or negocio_id <= 0
        ):

            raise ValueError(
                "El identificador del negocio "
                "no es valido."
            )

        negocio = obtener_negocio(
            negocio_id
        )

        if negocio is None:

            raise ValueError(
                "El negocio seleccionado no existe."
            )

    datos = obtener_dashboard(
        negocio_id=negocio_id,
        fecha_inicio=fecha_inicio,
        fecha_fin=fecha_fin,
        agrupacion=agrupacion
    )

    resumen = datos["resumen"]

    fortalezas = datos["fortalezas"]

    debilidades = datos["debilidades"]

    evaluacion = evaluar_resultados(
        resumen
    )

    resumen_ejecutivo = generar_resumen_ejecutivo(
        resumen,
        evaluacion,
        fortalezas,
        debilidades
    )

    recomendaciones = generar_recomendaciones(
        resumen,
        evaluacion,
        fortalezas,
        debilidades
    )

    nombre_negocio = (
        negocio["nombre"]
        if negocio is not None
        else "Todos los negocios"
    )

    return {
        "titulo": "Reporte de análisis de opiniones",
        "sistema": "RESEÑAIA 2.0",
        "tipo": (
            "individual"
            if negocio is not None
            else "general"
        ),
        "negocio": nombre_negocio,
        "negocio_id": negocio_id,
        "fecha_generacion": datetime.now(
            timezone.utc
        ).strftime("%Y-%m-%d %H:%M:%S"),
        "zona_horaria": "UTC",
        "periodo": {
            "inicio": fecha_inicio,
            "fin": fecha_fin,
            "agrupacion": agrupacion
        },
        "evaluacion": evaluacion,
        "resumen_ejecutivo": resumen_ejecutivo,
        "recomendaciones": recomendaciones,
        "resumen": resumen,
        "distribucion": datos["distribucion"],
        "evolucion": datos["evolucion"],
        "comparacion": datos["comparacion"],
        "aspectos": datos["aspectos"],
        "fortalezas": fortalezas,
        "debilidades": debilidades,
        "opiniones_recientes": datos[
            "opiniones_recientes"
        ],
        "alertas": datos["alertas"],
        "limitaciones": [
            "Los resultados dependen de las opiniones "
            "registradas en el sistema.",
            "La evaluación general utiliza el "
            "sentimiento corregido cuando existe.",
            "Los aspectos corresponden al análisis "
            "automático original.",
            "La puntuación híbrida no representa "
            "la precisión del modelo.",
            "Las recomendaciones son orientativas "
            "y se generan mediante reglas.",
            "El mínimo de opiniones es un criterio "
            "operativo, no una garantía estadística "
            "de representatividad."
        ]
    }
