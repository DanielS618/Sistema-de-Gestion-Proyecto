from dataclasses import dataclass
from datetime import datetime

from app.services.validaciones_evento import (
    ESTADO_PUBLICADO,
    ESTADOS,
)


@dataclass(frozen=True)
class FilaEvento:
    """Una fila de reporte: datos de un evento y sus conteos de inscripciones."""
    id_evento: int
    titulo: str
    fecha_inicio: datetime
    fecha_fin: datetime
    ubicacion: str
    capacidad: int
    estado: str
    inscritos: int        # inscripciones ACTIVAS
    canceladas: int       # inscripciones canceladas (informativo)

    @property
    def espacios_restantes(self):
        return max(self.capacidad - self.inscritos, 0)

    @property
    def esta_completo(self):
        return self.capacidad > 0 and self.inscritos >= self.capacidad

    @property
    def porcentaje_ocupacion(self):
        if self.capacidad <= 0:
            return 0
        return min(round(100 * self.inscritos / self.capacidad), 100)


@dataclass(frozen=True)
class ResumenGeneral:
    total_eventos: int
    eventos_por_estado: dict
    eventos_completos: int
    inscripciones_activas: int
    inscripciones_canceladas: int
    inscripciones_totales: int
    participantes_unicos: int
    # Solo eventos Publicados (los que se están ofreciendo):
    capacidad_publicada: int
    inscritos_publicados: int
    espacios_publicados: int
    ocupacion_publicada: int          # porcentaje 0-100


# criterio -> (etiqueta, función clave, orden descendente)
CRITERIOS_ORDEN = {
    "fecha": ("Fecha de inicio (recientes primero)", lambda f: f.fecha_inicio, True),
    "titulo": ("Título (A-Z)", lambda f: f.titulo.lower(), False),
    "inscritos": ("Más inscritos", lambda f: f.inscritos, True),
    "restantes": ("Menos espacios restantes", lambda f: f.espacios_restantes, False),
    "ocupacion": ("Mayor ocupación", lambda f: f.porcentaje_ocupacion, True),
}


def filtrar_filas(filas, texto="", estado=""):
    """Filtra por título/ubicación y por estado del evento."""
    texto = (texto or "").strip().lower()
    resultado = filas
    if estado in ESTADOS:
        resultado = filter(lambda f: f.estado == estado, resultado)
    if texto:
        resultado = filter(
            lambda f: texto in f.titulo.lower() or texto in f.ubicacion.lower(),
            resultado,
        )
    return list(resultado)


def ordenar_filas(filas, criterio="fecha"):
    _, clave, descendente = CRITERIOS_ORDEN.get(criterio, CRITERIOS_ORDEN["fecha"])
    return sorted(filas, key=clave, reverse=descendente)


def eventos_completos(filas):
    """REP-03: eventos que alcanzaron su capacidad máxima."""
    return list(filter(lambda f: f.esta_completo, filas))


def resumen_general(filas, participantes_unicos=0):
    """REP-04: totales generales a partir de las filas del reporte."""
    por_estado = {
        estado: len(list(filter(lambda f, e=estado: f.estado == e, filas)))
        for estado in ESTADOS
    }
    activas = sum(map(lambda f: f.inscritos, filas))
    canceladas = sum(map(lambda f: f.canceladas, filas))

    publicados = list(filter(lambda f: f.estado == ESTADO_PUBLICADO, filas))
    capacidad = sum(map(lambda f: f.capacidad, publicados))
    inscritos = sum(map(lambda f: f.inscritos, publicados))
    ocupacion = min(round(100 * inscritos / capacidad), 100) if capacidad else 0

    return ResumenGeneral(
        total_eventos=len(filas),
        eventos_por_estado=por_estado,
        eventos_completos=len(eventos_completos(filas)),
        inscripciones_activas=activas,
        inscripciones_canceladas=canceladas,
        inscripciones_totales=activas + canceladas,
        participantes_unicos=participantes_unicos,
        capacidad_publicada=capacidad,
        inscritos_publicados=inscritos,
        espacios_publicados=sum(map(lambda f: f.espacios_restantes, publicados)),
        ocupacion_publicada=ocupacion,
    )
