
from app.services import validaciones_inscripcion as val


ORDENES = (
    "recientes",
    "antiguos",
    "nombre",
    "correo"
)


def validar_filtros(desde, hasta, estado, orden):

    errores = []

    if desde and hasta and desde > hasta:
        errores.append(
            "La fecha inicial no puede ser posterior "
            "a la fecha final."
        )

    if estado and estado not in val.ESTADOS_INSCRIPCION:
        errores.append(
            "El estado seleccionado no es válido."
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
            or i.fecha_inscripcion.date() >= desde
        ) and (
            hasta is None
            or i.fecha_inscripcion.date() <= hasta
        ),
        inscripciones
    ))


def ordenar_participantes(inscripciones, orden="recientes"):

    criterios = {
        "recientes": lambda i: i.fecha_inscripcion,
        "antiguos": lambda i: i.fecha_inscripcion,
        "nombre": lambda i: i.usuario.nombre.casefold(),
        "correo": lambda i: i.usuario.correo.casefold()
    }

    return sorted(
        inscripciones,
        key=criterios.get(
            orden,
            criterios["recientes"]
        ),
        reverse=orden == "recientes"
    )


def aplicar_filtros(
    inscripciones,
    texto="",
    estado="",
    desde=None,
    hasta=None,
    orden="recientes"
):

    resultado = val.filtrar_participantes(
        inscripciones,
        texto,
        estado
    )

    resultado = filtrar_por_fecha(
        resultado,
        desde,
        hasta
    )

    return ordenar_participantes(
        resultado,
        orden
    )
