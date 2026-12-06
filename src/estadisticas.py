
try:
    from .database import obtener_conexion
except ImportError:
    from database import obtener_conexion


CATEGORIAS = [
    "positivo",
    "negativo",
    "neutro",
    "mixto",
    "sin_clasificar"
]


def consultar(consulta, parametros=()):

    conexion = obtener_conexion()

    try:
        filas = conexion.execute(
            consulta,
            parametros
        ).fetchall()

        return [dict(fila) for fila in filas]

    finally:
        conexion.close()


def construir_filtros(
    negocio_id=None,
    fecha_inicio=None,
    fecha_fin=None
):

    condiciones = []
    parametros = []

    if negocio_id is not None:
        condiciones.append("r.negocio_id = ?")
        parametros.append(negocio_id)

    if fecha_inicio is not None:
        condiciones.append(
            "DATE(r.fecha_analisis) >= DATE(?)"
        )
        parametros.append(str(fecha_inicio))

    if fecha_fin is not None:
        condiciones.append(
            "DATE(r.fecha_analisis) <= DATE(?)"
        )
        parametros.append(str(fecha_fin))

    condicion = (
        " WHERE " + " AND ".join(condiciones)
        if condiciones
        else ""
    )

    return condicion, parametros


def obtener_distribucion_sentimientos(
    negocio_id=None,
    fecha_inicio=None,
    fecha_fin=None
):

    condicion, parametros = construir_filtros(
        negocio_id,
        fecha_inicio,
        fecha_fin
    )

    consulta = """
        SELECT
            COALESCE(
                cc.codigo,
                c.codigo,
                'sin_clasificar'
            ) AS sentimiento,
            COUNT(*) AS cantidad
        FROM resenas r
        LEFT JOIN categorias c
            ON r.sentimiento_id = c.id
        LEFT JOIN categorias cc
            ON r.sentimiento_corregido_id = cc.id
    """

    consulta += condicion

    consulta += """
        GROUP BY COALESCE(
            cc.codigo,
            c.codigo,
            'sin_clasificar'
        )
    """

    filas = consultar(consulta, parametros)

    distribucion = {
        categoria: 0
        for categoria in CATEGORIAS
    }

    for fila in filas:
        distribucion[fila["sentimiento"]] = fila["cantidad"]

    total = sum(distribucion.values())

    return [
        {
            "sentimiento": sentimiento,
            "cantidad": cantidad,
            "porcentaje": round(
                cantidad / total * 100, 2
            ) if total else 0.0
        }
        for sentimiento, cantidad
        in distribucion.items()
    ]


def obtener_resumen_general(
    negocio_id=None,
    fecha_inicio=None,
    fecha_fin=None
):

    condicion, parametros = construir_filtros(
        negocio_id,
        fecha_inicio,
        fecha_fin
    )

    consulta = """
        SELECT
            COUNT(*) AS total_resenas,

            COALESCE(SUM(
                CASE WHEN COALESCE(
                    cc.codigo, c.codigo
                ) = 'positivo'
                THEN 1 ELSE 0 END
            ), 0) AS positivas,

            COALESCE(SUM(
                CASE WHEN COALESCE(
                    cc.codigo, c.codigo
                ) = 'negativo'
                THEN 1 ELSE 0 END
            ), 0) AS negativas,

            COALESCE(SUM(
                CASE WHEN COALESCE(
                    cc.codigo, c.codigo
                ) = 'neutro'
                THEN 1 ELSE 0 END
            ), 0) AS neutras,

            COALESCE(SUM(
                CASE WHEN COALESCE(
                    cc.codigo, c.codigo
                ) = 'mixto'
                THEN 1 ELSE 0 END
            ), 0) AS mixtas,

            COALESCE(SUM(
                CASE WHEN r.estado_revision = 'pendiente'
                THEN 1 ELSE 0 END
            ), 0) AS pendientes_revision,

            COALESCE(SUM(
                CASE WHEN r.estado_revision = 'revisada'
                THEN 1 ELSE 0 END
            ), 0) AS revisadas,

            AVG(
                r.puntuacion_hibrida
            ) AS promedio_puntuacion

        FROM resenas r

        LEFT JOIN categorias c
            ON r.sentimiento_id = c.id

        LEFT JOIN categorias cc
            ON r.sentimiento_corregido_id = cc.id
    """

    resumen = consultar(
        consulta + condicion,
        parametros
    )[0]

    consulta_negocios = """
        SELECT
            COUNT(*) AS total_negocios,

            COALESCE(SUM(
                CASE WHEN activo = 1
                THEN 1 ELSE 0 END
            ), 0) AS negocios_activos,

            COALESCE(SUM(
                CASE WHEN activo = 0
                THEN 1 ELSE 0 END
            ), 0) AS negocios_inactivos

        FROM negocios
    """

    parametros_negocios = []

    if negocio_id is not None:
        consulta_negocios += " WHERE id = ?"
        parametros_negocios.append(negocio_id)

    negocios = consultar(
        consulta_negocios,
        parametros_negocios
    )[0]

    resumen.update(negocios)

    total = resumen["total_resenas"]

    for categoria in [
        "positivas",
        "negativas",
        "neutras",
        "mixtas"
    ]:

        resumen[f"porcentaje_{categoria}"] = round(
            resumen[categoria] / total * 100, 2
        ) if total else 0.0

    resumen["sin_clasificar"] = total - sum(
        resumen[categoria]
        for categoria in [
            "positivas",
            "negativas",
            "neutras",
            "mixtas"
        ]
    )

    promedio = resumen["promedio_puntuacion"]

    resumen["promedio_puntuacion"] = (
        round(promedio, 4)
        if promedio is not None
        else None
    )

    return resumen


def obtener_evolucion_temporal(
    negocio_id=None,
    fecha_inicio=None,
    fecha_fin=None,
    agrupacion="dia"
):

    formatos = {
        "dia": "%Y-%m-%d",
        "mes": "%Y-%m"
    }

    if agrupacion not in formatos:
        raise ValueError(
            "Agrupacion temporal no valida."
        )

    formato = formatos[agrupacion]

    condicion, parametros = construir_filtros(
        negocio_id,
        fecha_inicio,
        fecha_fin
    )

    consulta = f"""
        SELECT
            STRFTIME(
                '{formato}',
                r.fecha_analisis
            ) AS periodo,

            COALESCE(
                cc.codigo,
                c.codigo,
                'sin_clasificar'
            ) AS sentimiento,

            COUNT(*) AS cantidad

        FROM resenas r

        LEFT JOIN categorias c
            ON r.sentimiento_id = c.id

        LEFT JOIN categorias cc
            ON r.sentimiento_corregido_id = cc.id
    """

    consulta += condicion

    consulta += """
        GROUP BY periodo, sentimiento
        ORDER BY periodo ASC
    """

    filas = consultar(consulta, parametros)

    periodos = {}

    for fila in filas:

        periodo = fila["periodo"]

        if periodo not in periodos:

            periodos[periodo] = {
                "periodo": periodo,
                "positivo": 0,
                "negativo": 0,
                "neutro": 0,
                "mixto": 0,
                "sin_clasificar": 0,
                "total": 0
            }

        periodos[periodo][
            fila["sentimiento"]
        ] = fila["cantidad"]

        periodos[periodo]["total"] += fila["cantidad"]

    return list(periodos.values())


def obtener_comparacion_negocios(
    fecha_inicio=None,
    fecha_fin=None,
    solo_activos=False
):

    condiciones_union = [
        "r.negocio_id = n.id"
    ]

    parametros = []

    if fecha_inicio is not None:
        condiciones_union.append(
            "DATE(r.fecha_analisis) >= DATE(?)"
        )
        parametros.append(str(fecha_inicio))

    if fecha_fin is not None:
        condiciones_union.append(
            "DATE(r.fecha_analisis) <= DATE(?)"
        )
        parametros.append(str(fecha_fin))

    union = " AND ".join(condiciones_union)

    consulta = f"""
        SELECT
            n.id AS negocio_id,
            n.nombre AS negocio,
            n.sector,
            n.activo,

            COUNT(r.id) AS total,

            SUM(CASE WHEN COALESCE(
                cc.codigo, c.codigo
            ) = 'positivo'
            THEN 1 ELSE 0 END) AS positivas,

            SUM(CASE WHEN COALESCE(
                cc.codigo, c.codigo
            ) = 'negativo'
            THEN 1 ELSE 0 END) AS negativas,

            SUM(CASE WHEN COALESCE(
                cc.codigo, c.codigo
            ) = 'neutro'
            THEN 1 ELSE 0 END) AS neutras,

            SUM(CASE WHEN COALESCE(
                cc.codigo, c.codigo
            ) = 'mixto'
            THEN 1 ELSE 0 END) AS mixtas,

            SUM(CASE WHEN r.estado_revision = 'pendiente'
            THEN 1 ELSE 0 END) AS pendientes_revision

        FROM negocios n

        LEFT JOIN resenas r
            ON {union}

        LEFT JOIN categorias c
            ON r.sentimiento_id = c.id

        LEFT JOIN categorias cc
            ON r.sentimiento_corregido_id = cc.id
    """

    if solo_activos:
        consulta += " WHERE n.activo = 1"

    consulta += """
        GROUP BY
            n.id,
            n.nombre,
            n.sector,
            n.activo

        ORDER BY total DESC, n.nombre ASC
    """

    filas = consultar(consulta, parametros)

    for fila in filas:

        total = fila["total"]

        fila["porcentaje_positivo"] = round(
            fila["positivas"] / total * 100, 2
        ) if total else 0.0

        fila["porcentaje_negativo"] = round(
            fila["negativas"] / total * 100, 2
        ) if total else 0.0

    return filas


def obtener_estadisticas_aspectos(
    negocio_id=None,
    fecha_inicio=None,
    fecha_fin=None
):

    condicion, parametros = construir_filtros(
        negocio_id,
        fecha_inicio,
        fecha_fin
    )

    consulta = """
        SELECT
            a.aspecto,

            COUNT(*) AS total,

            SUM(a.menciones) AS menciones,

            SUM(CASE WHEN c.codigo = 'positivo'
            THEN 1 ELSE 0 END) AS positivas,

            SUM(CASE WHEN c.codigo = 'negativo'
            THEN 1 ELSE 0 END) AS negativas,

            SUM(CASE WHEN c.codigo = 'neutro'
            THEN 1 ELSE 0 END) AS neutras,

            SUM(CASE WHEN c.codigo = 'mixto'
            THEN 1 ELSE 0 END) AS mixtas,

            AVG(a.puntuacion) AS puntuacion_promedio

        FROM resena_aspectos a

        JOIN resenas r
            ON a.resena_id = r.id

        JOIN categorias c
            ON a.sentimiento_id = c.id
    """

    consulta += condicion

    consulta += """
        GROUP BY a.aspecto
        ORDER BY total DESC, a.aspecto ASC
    """

    filas = consultar(consulta, parametros)

    for fila in filas:

        total = fila["total"]

        fila["porcentaje_positivo"] = round(
            fila["positivas"] / total * 100, 2
        ) if total else 0.0

        fila["porcentaje_negativo"] = round(
            fila["negativas"] / total * 100, 2
        ) if total else 0.0

        fila["puntuacion_promedio"] = round(
            fila["puntuacion_promedio"], 2
        )

    return filas


def obtener_opiniones_recientes(
    negocio_id=None,
    fecha_inicio=None,
    fecha_fin=None,
    limite=10
):

    if limite < 1:
        raise ValueError(
            "El limite debe ser mayor que cero."
        )

    condicion, parametros = construir_filtros(
        negocio_id,
        fecha_inicio,
        fecha_fin
    )

    consulta = """
        SELECT
            r.id,
            r.negocio_id,
            n.nombre AS negocio,
            r.sector,
            r.comentario,

            c.codigo AS sentimiento_original,

            COALESCE(
                cc.codigo,
                c.codigo,
                'sin_clasificar'
            ) AS sentimiento,

            r.puntuacion_hibrida,
            r.estado_revision,
            r.fecha_analisis

        FROM resenas r

        JOIN negocios n
            ON r.negocio_id = n.id

        LEFT JOIN categorias c
            ON r.sentimiento_id = c.id

        LEFT JOIN categorias cc
            ON r.sentimiento_corregido_id = cc.id
    """

    consulta += condicion

    consulta += """
        ORDER BY
            r.fecha_analisis DESC,
            r.id DESC
        LIMIT ?
    """

    parametros.append(limite)

    return consultar(consulta, parametros)


def obtener_alertas(
    negocio_id=None,
    fecha_inicio=None,
    fecha_fin=None,
    limite=10
):

    if limite < 1:
        raise ValueError(
            "El limite debe ser mayor que cero."
        )

    condicion, parametros = construir_filtros(
        negocio_id,
        fecha_inicio,
        fecha_fin
    )

    consulta = """
        SELECT
            r.id,
            n.nombre AS negocio,
            r.comentario,

            COALESCE(
                cc.codigo,
                c.codigo,
                'sin_clasificar'
            ) AS sentimiento,

            r.estado_revision,
            r.puntuacion_hibrida,
            r.fecha_analisis

        FROM resenas r

        JOIN negocios n
            ON r.negocio_id = n.id

        LEFT JOIN categorias c
            ON r.sentimiento_id = c.id

        LEFT JOIN categorias cc
            ON r.sentimiento_corregido_id = cc.id
    """

    consulta += condicion

    consulta += (
        " AND " if condicion else " WHERE "
    )

    consulta += """
        (
            r.estado_revision = 'pendiente'
            OR COALESCE(
                cc.codigo, c.codigo
            ) = 'negativo'
        )

        ORDER BY

            CASE WHEN r.estado_revision = 'pendiente'
            THEN 0 ELSE 1 END,

            r.fecha_analisis DESC,
            r.id DESC

        LIMIT ?
    """

    parametros.append(limite)

    filas = consultar(consulta, parametros)

    for fila in filas:

        tipos = []

        if fila["estado_revision"] == "pendiente":
            tipos.append("revision_pendiente")

        if fila["sentimiento"] == "negativo":
            tipos.append("opinion_negativa")

        fila["tipos_alerta"] = tipos

    return filas


def obtener_dashboard(
    negocio_id=None,
    fecha_inicio=None,
    fecha_fin=None,
    agrupacion="dia"
):

    filtros = {
        "negocio_id": negocio_id,
        "fecha_inicio": fecha_inicio,
        "fecha_fin": fecha_fin
    }

    resumen = obtener_resumen_general(
        **filtros
    )

    distribucion = obtener_distribucion_sentimientos(
        **filtros
    )

    evolucion = obtener_evolucion_temporal(
        **filtros,
        agrupacion=agrupacion
    )

    aspectos = obtener_estadisticas_aspectos(
        **filtros
    )

    recientes = obtener_opiniones_recientes(
        **filtros
    )

    alertas = obtener_alertas(
        **filtros
    )

    comparacion = obtener_comparacion_negocios(
        fecha_inicio=fecha_inicio,
        fecha_fin=fecha_fin
    )

    if negocio_id is not None:

        comparacion = [
            negocio
            for negocio in comparacion
            if negocio["negocio_id"] == negocio_id
        ]

    fortalezas = sorted(
        [
            aspecto
            for aspecto in aspectos
            if aspecto["positivas"] > 0
        ],
        key=lambda aspecto: (
            -aspecto["positivas"],
            -aspecto["porcentaje_positivo"]
        )
    )

    debilidades = sorted(
        [
            aspecto
            for aspecto in aspectos
            if aspecto["negativas"] > 0
        ],
        key=lambda aspecto: (
            -aspecto["negativas"],
            -aspecto["porcentaje_negativo"]
        )
    )

    return {
        "resumen": resumen,
        "distribucion": distribucion,
        "evolucion": evolucion,
        "comparacion": comparacion,
        "aspectos": aspectos,
        "fortalezas": fortalezas,
        "debilidades": debilidades,
        "opiniones_recientes": recientes,
        "alertas": alertas
    }
