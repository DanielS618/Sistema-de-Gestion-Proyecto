
from app.services import validaciones_inscripcion as val
from app.services import validaciones_evento as val_evento


ORDENES = (
    "recientes",
    "proximos",
    "nombre",
    "registro"
)


def validar_filtros(
    desde,
    hasta,
    estado,
    estado_evento,
    orden
):

    errores = []

    if desde and hasta and desde > hasta:
        errores.append(
            "La fecha inicial no puede ser posterior "
            "a la fecha final."
        )

    if estado and estado not in val.ESTADOS_INSCRIPCION:
        errores.append(
            "El estado de inscripción no es válido."
        )

    if estado_evento and estado_evento not in val_evento.ESTADOS:
        errores.append(
            "El estado del evento no es válido."
        )

    if orden not in ORDENES:
        errores.append(
            "El criterio de ordenamiento no es válido."
        )

    return errores


def filtrar_por_fecha(inscripciones, desde=None, hasta=None):

    return list(filter(
        lambda i: (
            desde is None
            or i.evento.fecha_inicio.date() >= desde
        ) and (
            hasta is None
            or i.evento.fecha_inicio.date() <= hasta
        ),
        inscripciones
    ))


def filtrar_estado_evento(inscripciones, estado=""):

    if not estado:
        return list(inscripciones)

    return list(filter(
        lambda i: i.evento.estado == estado,
        inscripciones
    ))


def ordenar_inscripciones(inscripciones, orden="recientes"):

    criterios = {
        "recientes": lambda i: i.evento.fecha_inicio,
        "proximos": lambda i: i.evento.fecha_inicio,
        "nombre": lambda i: i.evento.titulo.casefold(),
        "registro": lambda i: i.fecha_inscripcion
    }

    return sorted(
        inscripciones,
        key=criterios.get(
            orden,
            criterios["recientes"]
        ),
        reverse=orden in ("recientes", "registro")
    )


def aplicar_filtros(
    inscripciones,
    texto="",
    estado="",
    estado_evento="",
    desde=None,
    hasta=None,
    orden="recientes"
):

    resultado = val.filtrar_mis_inscripciones(
        inscripciones,
        texto,
        estado
    )

    resultado = filtrar_por_fecha(
        resultado,
        desde,
        hasta
    )

    resultado = filtrar_estado_evento(
        resultado,
        estado_evento
    )

    return ordenar_inscripciones(
        resultado,
        orden
    )
