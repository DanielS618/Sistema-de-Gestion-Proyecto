
from app.services import calculos_reporte as calc
from app.services import validaciones_evento as val


def validar_filtros(desde, hasta, estado, orden):
    errores = []

    if desde and hasta and desde > hasta:
        errores.append(
            "La fecha inicial no puede ser posterior "
            "a la fecha final."
        )

    if estado and estado not in val.ESTADOS:
        errores.append("El estado seleccionado no es válido.")

    if orden not in calc.CRITERIOS_ORDEN:
        errores.append("El criterio de ordenamiento no es válido.")

    return errores


def filtrar_por_fecha(filas, desde=None, hasta=None):

    return list(filter(
        lambda f: (
            desde is None
            or f.fecha_inicio.date() >= desde
        ) and (
            hasta is None
            or f.fecha_inicio.date() <= hasta
        ),
        filas
    ))


def aplicar_filtros(
    filas,
    texto="",
    estado="",
    desde=None,
    hasta=None,
    orden="fecha"
):

    resultado = calc.filtrar_filas(
        filas,
        texto,
        estado
    )

    resultado = filtrar_por_fecha(
        resultado,
        desde,
        hasta
    )

    return calc.ordenar_filas(
        resultado,
        orden
    )


def obtener_destacados(filas, limite=5):

    publicados = calc.filtrar_filas(
        filas,
        estado="Publicado"
    )

    return calc.ordenar_filas(
        publicados,
        "ocupacion"
    )[:limite]


def preparar_graficos(filas, resumen, limite=10):

    principales = calc.ordenar_filas(
        filas,
        "inscritos"
    )[:limite]

    return {

        "inscripciones": {

            "etiquetas": list(map(
                lambda f: f.titulo,
                principales
            )),

            "inscritos": list(map(
                lambda f: f.inscritos,
                principales
            )),

            "capacidad": list(map(
                lambda f: f.capacidad,
                principales
            ))

        },

        "ocupacion": {

            "inscritos": resumen.inscritos_publicados,

            "disponibles": resumen.espacios_publicados,

            "porcentaje": resumen.ocupacion_publicada

        },

        "estados": {

            "etiquetas": list(
                resumen.eventos_por_estado.keys()
            ),

            "cantidades": list(
                resumen.eventos_por_estado.values()
            )

        }

    }
