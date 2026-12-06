from datetime import datetime

from flask import abort
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from app.database.connection import db
from app.database.models import Evento, Inscripcion
from app.services import validaciones_evento as val_evento
from app.services import validaciones_inscripcion as val
from app.services.evento_service import ReglaNegocioError, sincronizar_estados


def contar_activas(id_evento):
    consulta = (
        select(func.count())
        .select_from(Inscripcion)
        .where(Inscripcion.evento_id == id_evento,
               Inscripcion.estado == val.INSCRIPCION_ACTIVA)
    )
    return db.session.execute(consulta).scalar_one()


def obtener_inscripcion(usuario_id, id_evento):
    consulta = select(Inscripcion).where(
        Inscripcion.usuario_id == usuario_id,
        Inscripcion.evento_id == id_evento,
    )
    return db.session.execute(consulta).scalar_one_or_none()


# ------------------------- INS-01, INS-02, INS-03 -------------------------
def inscribir(usuario_id, id_evento, ahora=None):
    """Inscribe al participante verificando disponibilidad y duplicados.

    La tabla tiene UNIQUE(usuario_id, evento_id); por eso, si el participante
    ya canceló antes, se REACTIVA su fila en vez de insertar otra.
    """
    ahora = ahora or datetime.now()
    sincronizar_estados(ahora)

    try:
        # 1) Bloquear la fila del evento hasta el commit: dos inscripciones
        #    simultáneas no pueden pasar la verificación de cupos a la vez.
        consulta = (
            select(Evento)
            .where(Evento.id_evento == id_evento)
            .with_hint(Evento.__table__, "WITH (UPDLOCK, ROWLOCK)", "mssql")
            .execution_options(populate_existing=True)
        )
        evento = db.session.execute(consulta).scalar_one_or_none()
        if evento is None:
            db.session.rollback()
            abort(404)

        # 2) Consultar el estado actual
        existente = obtener_inscripcion(usuario_id, id_evento)
        ya_inscrito = existente is not None and existente.esta_activa
        cupos = evento.capacidad - contar_activas(id_evento)

        # 3) Validar las reglas (INS-02 e INS-03)
        motivo = val.motivo_rechazo_inscripcion(
            evento.estado, evento.fecha_inicio, cupos, ya_inscrito, ahora
        )
        if motivo:
            db.session.rollback()
            raise ReglaNegocioError(motivo)

        # 4) Registrar
        if existente is not None:
            existente.estado = val.INSCRIPCION_ACTIVA
            existente.fecha_inscripcion = ahora
            inscripcion = existente
        else:
            inscripcion = Inscripcion(usuario_id=usuario_id, evento_id=id_evento,
                                      estado=val.INSCRIPCION_ACTIVA,
                                      fecha_inscripcion=ahora)
            db.session.add(inscripcion)

        db.session.commit()
        return inscripcion

    except ReglaNegocioError:
        raise
    except IntegrityError:
        # Última defensa: la restricción UNIQUE de la base de datos.
        db.session.rollback()
        raise ReglaNegocioError("Ya tiene una inscripción en este evento.")
    except Exception:
        db.session.rollback()
        raise


# ------------------------------- INS-05 ------------------------------------
def cancelar_inscripcion(id_inscripcion, usuario_id, ahora=None):
    sincronizar_estados(ahora)
    inscripcion = db.session.get(Inscripcion, id_inscripcion)
    if inscripcion is None:
        abort(404)
    if inscripcion.usuario_id != usuario_id:
        abort(403)

    motivo = val.motivo_rechazo_cancelacion(
        inscripcion.estado, inscripcion.evento.estado,
        inscripcion.evento.fecha_inicio, ahora
    )
    if motivo:
        raise ReglaNegocioError(motivo)

    try:
        # Al pasar a Cancelada deja de contar como inscrito: el cupo se libera.
        inscripcion.estado = val.INSCRIPCION_CANCELADA
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return inscripcion


# ------------------------------- INS-04 ------------------------------------
def listar_mis_inscripciones(usuario_id, texto="", estado=""):
    sincronizar_estados()
    consulta = select(Inscripcion).where(Inscripcion.usuario_id == usuario_id)
    inscripciones = db.session.execute(consulta).scalars().all()
    inscripciones = val.filtrar_mis_inscripciones(inscripciones, texto, estado)
    return val.ordenar_por_fecha_evento(inscripciones, descendente=True)


def listar_eventos_disponibles(usuario_id, ahora=None):
    """Eventos Publicados que aún no inician + ids donde el usuario ya está inscrito.

    (El buscador completo con filtros avanzados corresponde al Módulo 4.)
    """
    ahora = ahora or datetime.now()
    sincronizar_estados(ahora)

    consulta = (
        select(Evento)
        .where(Evento.estado == val_evento.ESTADO_PUBLICADO,
               Evento.fecha_inicio > ahora)
        .order_by(Evento.fecha_inicio)
    )
    eventos = db.session.execute(consulta).scalars().all()

    consulta_ids = select(Inscripcion.evento_id).where(
        Inscripcion.usuario_id == usuario_id,
        Inscripcion.estado == val.INSCRIPCION_ACTIVA,
    )
    ids_inscrito = set(db.session.execute(consulta_ids).scalars().all())
    return eventos, ids_inscrito


# ------------------------------- INS-06 ------------------------------------
def listar_participantes(evento, texto="", estado=""):
    consulta = select(Inscripcion).where(Inscripcion.evento_id == evento.id_evento)
    inscripciones = db.session.execute(consulta).scalars().all()
    inscripciones = val.filtrar_participantes(inscripciones, texto, estado)
    return val.ordenar_por_fecha_inscripcion(inscripciones)
