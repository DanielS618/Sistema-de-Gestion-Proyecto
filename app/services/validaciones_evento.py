from collections import Counter
from datetime import datetime

FORMATO_INPUT = "%Y-%m-%dT%H:%M"
FORMATO_VISTA = "%d/%m/%Y %H:%M"

ESTADO_PUBLICADO = "Publicado"
ESTADO_CANCELADO = "Cancelado"
ESTADO_FINALIZADO = "Finalizado"
ESTADOS = (ESTADO_PUBLICADO, ESTADO_CANCELADO, ESTADO_FINALIZADO)

TRANSICIONES = {
    ESTADO_PUBLICADO: (ESTADO_CANCELADO, ESTADO_FINALIZADO),
    ESTADO_CANCELADO: (ESTADO_PUBLICADO,),
    ESTADO_FINALIZADO: (),
}

MAX_TITULO = 150
MAX_UBICACION = 200
MAX_DESCRIPCION = 4000
MAX_CAPACIDAD = 100000


def _parsear_fecha(texto):
    try:
        return datetime.strptime((texto or "").strip(), FORMATO_INPUT)
    except ValueError:
        return None


def validar_datos_evento(formulario, ahora=None, minimo_capacidad=1,
                         fecha_inicio_actual=None):
    """Valida los datos de un evento.

    Devuelve (datos_limpios, errores). Si hay errores, datos_limpios es {}.
    - minimo_capacidad: al editar, no se puede bajar de los inscritos activos.
    - fecha_inicio_actual: al editar, si la fecha de inicio no cambia no se
      exige que sea futura (el evento pudo haber empezado ya).
    """
    ahora = ahora or datetime.now()
    errores = []

    titulo = (formulario.get("titulo") or "").strip()
    descripcion = (formulario.get("descripcion") or "").strip()
    ubicacion = (formulario.get("ubicacion") or "").strip()

    if len(titulo) < 3:
        errores.append("El título es obligatorio y debe tener al menos 3 caracteres.")
    elif len(titulo) > MAX_TITULO:
        errores.append(f"El título no puede superar {MAX_TITULO} caracteres.")

    if len(descripcion) > MAX_DESCRIPCION:
        errores.append(f"La descripción no puede superar {MAX_DESCRIPCION} caracteres.")

    if not ubicacion:
        errores.append("La ubicación es obligatoria.")
    elif len(ubicacion) > MAX_UBICACION:
        errores.append(f"La ubicación no puede superar {MAX_UBICACION} caracteres.")

    fecha_inicio = _parsear_fecha(formulario.get("fecha_inicio"))
    fecha_fin = _parsear_fecha(formulario.get("fecha_fin"))

    if fecha_inicio is None:
        errores.append("La fecha y hora de inicio no son válidas.")
    elif fecha_inicio != fecha_inicio_actual and fecha_inicio <= ahora:
        errores.append("La fecha de inicio debe ser posterior a la fecha y hora actual.")

    if fecha_fin is None:
        errores.append("La fecha y hora de fin no son válidas.")
    elif fecha_inicio is not None and fecha_fin <= fecha_inicio:
        errores.append("La fecha de fin debe ser posterior a la fecha de inicio.")

    try:
        capacidad = int((formulario.get("capacidad") or "").strip())
    except ValueError:
        capacidad = None
        errores.append("La capacidad debe ser un número entero.")
    if capacidad is not None:
        if capacidad < 1:
            errores.append("La capacidad debe ser de al menos 1 participante.")
        elif capacidad > MAX_CAPACIDAD:
            errores.append(f"La capacidad no puede superar {MAX_CAPACIDAD} participantes.")
        elif capacidad < minimo_capacidad:
            errores.append(
                f"La capacidad no puede ser menor que los {minimo_capacidad} "
                "participantes ya inscritos."
            )

    if errores:
        return {}, errores

    return {
        "titulo": titulo,
        "descripcion": descripcion or None,
        "fecha_inicio": fecha_inicio,
        "fecha_fin": fecha_fin,
        "ubicacion": ubicacion,
        "capacidad": capacidad,
    }, []


def transicion_permitida(estado_actual, nuevo_estado):
    return nuevo_estado in TRANSICIONES.get(estado_actual, ())


def filtrar_eventos(eventos, texto="", estado=""):
    """Filtra con predicados (filter + lambda) sin modificar la lista original."""
    texto = (texto or "").strip().lower()
    resultado = eventos
    if estado in ESTADOS:
        resultado = filter(lambda e: e.estado == estado, resultado)
    if texto:
        resultado = filter(
            lambda e: texto in e.titulo.lower() or texto in e.ubicacion.lower(),
            resultado,
        )
    return list(resultado)


def ordenar_por_fecha(eventos, descendente=False):
    return sorted(eventos, key=lambda e: e.fecha_inicio, reverse=descendente)


def resumen_por_estado(eventos):
    """Cantidad de eventos por estado, p. ej. {'Publicado': 3, 'Cancelado': 1}."""
    conteo = Counter(map(lambda e: e.estado, eventos))
    return {estado: conteo.get(estado, 0) for estado in ESTADOS}
