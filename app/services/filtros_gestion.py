
from app.services import filtros_consulta as filtros
from app.services import validaciones_evento as val


ORDENES_GESTION = (
    "recientes",
    "proximos",
    "nombre",
    "cupos"
)


def validar_filtros_gestion(
    desde,
    hasta,
    estado,
    disponibilidad,
    orden
):

    errores = []

    if desde and hasta and desde > hasta:

        errores.append(
            "La fecha inicial no puede ser posterior "
            "a la fecha final."
        )

    if estado and estado not in val.ESTADOS:

        errores.append(
            "El estado seleccionado no es válido."
        )

    if disponibilidad not in filtros.DISPONIBILIDADES:

        errores.append(
            "La disponibilidad seleccionada no es válida."
        )

    if orden not in ORDENES_GESTION:

        errores.append(
            "El orden seleccionado no es válido."
        )

    return errores


def ordenar_gestion(eventos, orden):

    criterios = {

        "recientes": lambda e: e.fecha_inicio,

        "proximos": lambda e: e.fecha_inicio,

        "nombre": lambda e: e.titulo.casefold(),

        "cupos": lambda e: -e.cupos_disponibles

    }

    return sorted(

        eventos,

        key=criterios.get(
            orden,
            criterios["recientes"]
        ),

        reverse=orden == "recientes"

    )


def aplicar_filtros_gestion(
    eventos,
    texto="",
    estado="",
    desde=None,
    hasta=None,
    disponibilidad="todos",
    orden="recientes"
):

    resultado = val.filtrar_eventos(
        eventos,
        texto,
        estado
    )

    resultado = filtros.filtrar_por_fecha(
        resultado,
        desde,
        hasta
    )

    resultado = filtros.filtrar_por_disponibilidad(
        resultado,
        disponibilidad
    )

    return ordenar_gestion(
        resultado,
        orden
    )
