from datetime import date


DISPONIBILIDADES = (
    "todos",
    "libres",
    "llenos"
)

ORDENES = (
    "fecha",
    "nombre",
    "cupos"
)


def convertir_fecha(valor):

    if not valor:
        return None

    try:
        return date.fromisoformat(valor)

    except ValueError:
        raise ValueError("La fecha ingresada no es válida.")


def validar_filtros(
    fecha_desde,
    fecha_hasta,
    disponibilidad,
    orden
):

    errores = []

    if fecha_desde and fecha_hasta:
        if fecha_desde > fecha_hasta:
            errores.append(
                "La fecha inicial no puede ser posterior "
                "a la fecha final."
            )

    if disponibilidad not in DISPONIBILIDADES:
        errores.append(
            "El filtro de disponibilidad no es válido."
        )

    if orden not in ORDENES:
        errores.append(
            "El criterio de ordenamiento no es válido."
        )

    return errores


def filtrar_por_nombre(eventos, texto):

    texto = texto.strip().casefold()

    return list(filter(
        lambda evento: texto in evento.titulo.casefold(),
        eventos
    ))


def filtrar_por_fecha(eventos, desde=None, hasta=None):

    return list(filter(
        lambda evento: (
            (desde is None or evento.fecha_inicio.date() >= desde)
            and
            (hasta is None or evento.fecha_inicio.date() <= hasta)
        ),
        eventos
    ))


def filtrar_por_disponibilidad(eventos, disponibilidad):

    if disponibilidad == "libres":

        return list(filter(
            lambda evento: evento.cupos_disponibles > 0,
            eventos
        ))

    if disponibilidad == "llenos":

        return list(filter(
            lambda evento: evento.cupos_disponibles <= 0,
            eventos
        ))

    return list(eventos)


def ordenar_eventos(eventos, orden="fecha"):

    criterios = {
        "fecha": lambda evento: evento.fecha_inicio,

        "nombre": lambda evento: evento.titulo.casefold(),

        "cupos": lambda evento: -evento.cupos_disponibles
    }

    return sorted(
        eventos,
        key=criterios.get(orden, criterios["fecha"])
    )


def resumir_eventos(eventos):

    return {
        "total": len(eventos),

        "disponibles": sum(map(
            lambda evento: evento.cupos_disponibles > 0,
            eventos
        )),

        "llenos": sum(map(
            lambda evento: evento.cupos_disponibles <= 0,
            eventos
        ))
    }