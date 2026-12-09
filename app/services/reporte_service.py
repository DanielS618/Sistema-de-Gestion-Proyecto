from sqlalchemy import case, distinct, func, select

from app.database.connection import db
from app.database.models import Evento, Inscripcion
from app.services import calculos_reporte as calc
from app.services.evento_service import sincronizar_estados
from app.services.validaciones_inscripcion import (
    INSCRIPCION_ACTIVA,
    INSCRIPCION_CANCELADA,
)

ROL_ADMIN = "Administrador"


def _fila_desde_registro(registro):
    return calc.FilaEvento(
        id_evento=registro.id_evento,
        titulo=registro.titulo,
        fecha_inicio=registro.fecha_inicio,
        fecha_fin=registro.fecha_fin,
        ubicacion=registro.ubicacion,
        capacidad=registro.capacidad,
        estado=registro.estado,
        inscritos=int(registro.inscritos),
        canceladas=int(registro.canceladas),
    )


def obtener_filas(usuario_id, rol):
    """Una fila por evento con sus inscripciones activas y canceladas.

    El organizador solo ve sus eventos; el administrador ve todos.
    Se usa una sola consulta con LEFT JOIN: los eventos sin inscripciones
    también aparecen (con 0 inscritos).
    """
    sincronizar_estados()

    columnas = (
        Evento.id_evento, Evento.titulo, Evento.fecha_inicio, Evento.fecha_fin,
        Evento.ubicacion, Evento.capacidad, Evento.estado,
    )
    inscritos = func.coalesce(
        func.sum(case((Inscripcion.estado == INSCRIPCION_ACTIVA, 1), else_=0)), 0
    ).label("inscritos")
    canceladas = func.coalesce(
        func.sum(case((Inscripcion.estado == INSCRIPCION_CANCELADA, 1), else_=0)), 0
    ).label("canceladas")

    consulta = (
        select(*columnas, inscritos, canceladas)
        .select_from(Evento)
        .outerjoin(Inscripcion, Inscripcion.evento_id == Evento.id_evento)
        .group_by(*columnas)
    )
    if rol != ROL_ADMIN:
        consulta = consulta.where(Evento.organizador_id == usuario_id)

    registros = db.session.execute(consulta).all()
    return list(map(_fila_desde_registro, registros))



def contar_participantes_unicos(
    usuario_id,
    rol,
    ids_eventos=None
):
    """Personas distintas con inscripciones activas."""

    if ids_eventos is not None and not ids_eventos:
        return 0

    consulta = (
        select(func.count(distinct(Inscripcion.usuario_id)))
        .select_from(Inscripcion)
        .join(
            Evento,
            Evento.id_evento == Inscripcion.evento_id
        )
        .where(
            Inscripcion.estado == INSCRIPCION_ACTIVA
        )
    )

    if rol != ROL_ADMIN:

        consulta = consulta.where(
            Evento.organizador_id == usuario_id
        )

    if ids_eventos is not None:

        consulta = consulta.where(
            Evento.id_evento.in_(ids_eventos)
        )

    return db.session.execute(consulta).scalar_one()



def datos_resumen(usuario_id, rol):
    """REP-04: resumen general + los 5 eventos publicados con mayor ocupación."""
    filas = obtener_filas(usuario_id, rol)
    participantes = contar_participantes_unicos(usuario_id, rol)
    resumen = calc.resumen_general(filas, participantes)

    publicados = calc.filtrar_filas(filas, estado="Publicado")
    destacados = calc.ordenar_filas(publicados, "ocupacion")[:5]
    return resumen, destacados
