from datetime import datetime

from flask import abort
from sqlalchemy import select, update

from app.database.connection import db
from app.database.models import Evento
from app.services import validaciones_evento as val


class ReglaNegocioError(Exception):
    """Se lanza cuando una operación incumple una regla del sistema."""


def puede_gestionar(evento, usuario_id, rol):
    return rol == "Administrador" or evento.organizador_id == usuario_id


def sincronizar_estados(ahora=None):
    """Marca como Finalizado todo evento Publicado cuya fecha de fin ya pasó."""
    ahora = ahora or datetime.now()
    db.session.execute(
        update(Evento)
        .where(Evento.estado == val.ESTADO_PUBLICADO, Evento.fecha_fin < ahora)
        .values(estado=val.ESTADO_FINALIZADO)
    )
    db.session.commit()


# EV-02
def listar_eventos(usuario_id, rol, texto="", estado=""):
    sincronizar_estados()

    consulta = select(Evento)
    if rol != "Administrador":
        consulta = consulta.where(Evento.organizador_id == usuario_id)

    eventos = db.session.execute(consulta).scalars().all()
    eventos = val.filtrar_eventos(eventos, texto, estado)
    return val.ordenar_por_fecha(eventos, descendente=True)


# EV-06
def obtener_evento(id_evento):
    sincronizar_estados()
    evento = db.session.get(Evento, id_evento)
    if evento is None:
        abort(404)
    return evento


def obtener_evento_gestionable(id_evento, usuario_id, rol):
    evento = obtener_evento(id_evento)
    if not puede_gestionar(evento, usuario_id, rol):
        abort(403)
    return evento


# EV-01
def crear_evento(datos, organizador_id):
    evento = Evento(**datos, organizador_id=organizador_id,
                    estado=val.ESTADO_PUBLICADO)
    try:
        db.session.add(evento)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return evento


# EV-03
def modificar_evento(evento, datos):
    if evento.estado == val.ESTADO_FINALIZADO:
        raise ReglaNegocioError("Un evento finalizado no se puede modificar.")
    try:
        for campo, valor in datos.items():
            setattr(evento, campo, valor)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return evento


# EV-05
def cambiar_estado(evento, nuevo_estado, ahora=None):
    ahora = ahora or datetime.now()

    if nuevo_estado not in val.ESTADOS:
        raise ReglaNegocioError("El estado indicado no es válido.")
    if not evento.puede_cambiar_a(nuevo_estado):
        raise ReglaNegocioError(
            f"No se puede pasar de «{evento.estado}» a «{nuevo_estado}»."
        )
    if nuevo_estado == val.ESTADO_PUBLICADO and evento.fecha_fin <= ahora:
        raise ReglaNegocioError(
            "No se puede volver a publicar un evento cuya fecha de fin ya pasó."
        )

    try:
        evento.estado = nuevo_estado
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return evento


# EV-04
def eliminar_evento(evento):
    """Elimina físicamente solo si nunca tuvo inscripciones.

    Si ya tiene inscripciones se conserva el historial: lo correcto es
    "desactivarlo" pasándolo a Cancelado (ver cambiar_estado).
    """
    if evento.tiene_inscripciones:
        raise ReglaNegocioError(
            "El evento tiene inscripciones y no puede eliminarse. "
            "Cancélelo para dejar de ofrecerlo."
        )
    try:
        db.session.delete(evento)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise


def evento_a_formulario(evento):
    """Convierte un Evento a los valores (texto) que espera el formulario."""
    return {
        "titulo": evento.titulo,
        "descripcion": evento.descripcion or "",
        "fecha_inicio": evento.fecha_inicio.strftime(val.FORMATO_INPUT),
        "fecha_fin": evento.fecha_fin.strftime(val.FORMATO_INPUT),
        "ubicacion": evento.ubicacion,
        "capacidad": str(evento.capacidad),
    }
