from app.services import filtros_consulta as filtros
from app.services import inscripcion_service


class ConsultaError(Exception):
    pass


def consultar_eventos(
    usuario_id,
    texto="",
    desde="",
    hasta="",
    disponibilidad="todos",
    orden="fecha"
):

    try:

        fecha_desde = filtros.convertir_fecha(desde)
        fecha_hasta = filtros.convertir_fecha(hasta)

    except ValueError as error:

        raise ConsultaError(str(error)) from error


    errores = filtros.validar_filtros(
        fecha_desde,
        fecha_hasta,
        disponibilidad,
        orden
    )

    if errores:
        raise ConsultaError(" ".join(errores))


    # Reutilizar la consulta existente del módulo 3
    eventos, ids_inscrito = (
        inscripcion_service.listar_eventos_disponibles(
            usuario_id
        )
    )

    # Resumen general antes de aplicar los filtros
    resumen = filtros.resumir_eventos(eventos)

    # CON-03: Buscar por nombre
    eventos = filtros.filtrar_por_nombre(
        eventos,
        texto
    )

    # CON-04: Filtrar por fechas
    eventos = filtros.filtrar_por_fecha(
        eventos,
        fecha_desde,
        fecha_hasta
    )

    # CON-05: Filtrar por disponibilidad
    eventos = filtros.filtrar_por_disponibilidad(
        eventos,
        disponibilidad
    )

    # Ordenar resultados
    eventos = filtros.ordenar_eventos(
        eventos,
        orden
    )

    return {
        "eventos": eventos,
        "ids_inscrito": ids_inscrito,
        "resumen": resumen,
        "total_resultados": len(eventos)
    }