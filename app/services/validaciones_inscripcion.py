from collections import Counter
from datetime import datetime

from app.services.validaciones_evento import (
    ESTADO_CANCELADO,
    ESTADO_FINALIZADO,
    ESTADO_PUBLICADO,
)

INSCRIPCION_ACTIVA = "Activa"
INSCRIPCION_CANCELADA = "Cancelada"
ESTADOS_INSCRIPCION = (INSCRIPCION_ACTIVA, INSCRIPCION_CANCELADA)


def motivo_rechazo_inscripcion(estado_evento, fecha_inicio, cupos_disponibles,
                               ya_inscrito, ahora=None):
    """Devuelve el motivo por el que NO se puede inscribir, o None si sí se puede.

    INS-03: no se permiten dos inscripciones activas al mismo evento.
    INS-02: no se permite superar la capacidad.
    """
    ahora = ahora or datetime.now()

    if ya_inscrito:
        return "Ya tiene una inscripción activa en este evento."
    if estado_evento == ESTADO_CANCELADO:
        return "El evento fue cancelado y no admite inscripciones."
    if estado_evento == ESTADO_FINALIZADO:
        return "El evento ya finalizó y no admite inscripciones."
    if estado_evento != ESTADO_PUBLICADO:
        return "El evento no está disponible para inscripciones."
    if fecha_inicio <= ahora:
        return "Las inscripciones se cerraron porque el evento ya inició."
    if cupos_disponibles <= 0:
        return "El evento no tiene cupos disponibles."
    return None


def motivo_rechazo_cancelacion(estado_inscripcion, estado_evento, fecha_inicio,
                               ahora=None):
    """Devuelve el motivo por el que NO se puede cancelar, o None si sí se puede."""
    ahora = ahora or datetime.now()

    if estado_inscripcion != INSCRIPCION_ACTIVA:
        return "La inscripción ya está cancelada."
    if estado_evento == ESTADO_FINALIZADO:
        return "No se puede cancelar la inscripción de un evento finalizado."
    if fecha_inicio <= ahora:
        return "No se puede cancelar la inscripción de un evento que ya inició."
    return None


def filtrar_participantes(inscripciones, texto="", estado=""):
    """Filtra inscripciones por nombre/correo del participante y por estado."""
    texto = (texto or "").strip().lower()
    resultado = inscripciones
    if estado in ESTADOS_INSCRIPCION:
        resultado = filter(lambda i: i.estado == estado, resultado)
    if texto:
        resultado = filter(
            lambda i: texto in i.usuario.nombre.lower()
            or texto in i.usuario.correo.lower(),
            resultado,
        )
    return list(resultado)


def filtrar_mis_inscripciones(inscripciones, texto="", estado=""):
    """Filtra inscripciones por título/ubicación del evento y por estado."""
    texto = (texto or "").strip().lower()
    resultado = inscripciones
    if estado in ESTADOS_INSCRIPCION:
        resultado = filter(lambda i: i.estado == estado, resultado)
    if texto:
        resultado = filter(
            lambda i: texto in i.evento.titulo.lower()
            or texto in i.evento.ubicacion.lower(),
            resultado,
        )
    return list(resultado)


def ordenar_por_fecha_inscripcion(inscripciones):
    return sorted(inscripciones, key=lambda i: i.fecha_inscripcion)


def ordenar_por_fecha_evento(inscripciones, descendente=False):
    return sorted(inscripciones, key=lambda i: i.evento.fecha_inicio,
                  reverse=descendente)


def resumen_inscripciones(inscripciones):
    conteo = Counter(map(lambda i: i.estado, inscripciones))
    return {estado: conteo.get(estado, 0) for estado in ESTADOS_INSCRIPCION}
