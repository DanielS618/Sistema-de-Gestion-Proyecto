from datetime import datetime, timedelta
from types import SimpleNamespace

from app.services import validaciones_evento as val

AHORA = datetime(2026, 12, 5, 12, 0)


def formulario(**cambios):
    base = {
        "titulo": "Charla de Python",
        "descripcion": "Introducción",
        "fecha_inicio": (AHORA + timedelta(days=2)).strftime(val.FORMATO_INPUT),
        "fecha_fin": (AHORA + timedelta(days=2, hours=2)).strftime(val.FORMATO_INPUT),
        "ubicacion": "Auditorio",
        "capacidad": "50",
    }
    base.update(cambios)
    return base


def test_evento_valido():
    datos, errores = val.validar_datos_evento(formulario(), ahora=AHORA)
    assert errores == []
    assert datos["capacidad"] == 50 and datos["titulo"] == "Charla de Python"


def test_campos_obligatorios():
    _, errores = val.validar_datos_evento(
        formulario(titulo="", ubicacion="", capacidad=""), ahora=AHORA)
    assert len(errores) == 3


def test_fecha_fin_anterior_a_inicio():
    _, errores = val.validar_datos_evento(
        formulario(fecha_fin=(AHORA + timedelta(days=1)).strftime(val.FORMATO_INPUT)),
        ahora=AHORA)
    assert any("fin" in e for e in errores)


def test_fecha_inicio_pasada():
    _, errores = val.validar_datos_evento(
        formulario(fecha_inicio=(AHORA - timedelta(days=1)).strftime(val.FORMATO_INPUT)),
        ahora=AHORA)
    assert any("posterior" in e for e in errores)


def test_fecha_inicio_pasada_permitida_si_no_cambia_al_editar():
    pasada = AHORA - timedelta(days=1)
    datos, errores = val.validar_datos_evento(
        formulario(fecha_inicio=pasada.strftime(val.FORMATO_INPUT),
                   fecha_fin=AHORA.strftime(val.FORMATO_INPUT)),
        ahora=AHORA, fecha_inicio_actual=pasada)
    assert errores == []


def test_capacidad_invalida():
    for malo in ("0", "-3", "abc", "1000000"):
        _, errores = val.validar_datos_evento(formulario(capacidad=malo), ahora=AHORA)
        assert errores, malo


def test_capacidad_menor_que_inscritos():
    _, errores = val.validar_datos_evento(
        formulario(capacidad="5"), ahora=AHORA, minimo_capacidad=10)
    assert any("inscritos" in e for e in errores)


def test_transiciones_de_estado():
    assert val.transicion_permitida("Publicado", "Cancelado")
    assert val.transicion_permitida("Cancelado", "Publicado")
    assert not val.transicion_permitida("Finalizado", "Publicado")
    assert not val.transicion_permitida("Publicado", "Publicado")


def test_filtrar_ordenar_y_resumir():
    e = lambda t, est, d: SimpleNamespace(
        titulo=t, ubicacion="Sala", estado=est, fecha_inicio=AHORA + timedelta(days=d))
    eventos = [e("Taller", "Publicado", 3), e("Charla", "Cancelado", 1), e("Foro", "Publicado", 2)]
    assert [x.titulo for x in val.filtrar_eventos(eventos, estado="Publicado")] == ["Taller", "Foro"]
    assert [x.titulo for x in val.filtrar_eventos(eventos, texto="char")] == ["Charla"]
    assert [x.titulo for x in val.ordenar_por_fecha(eventos)] == ["Charla", "Foro", "Taller"]
    assert val.resumen_por_estado(eventos) == {"Publicado": 2, "Cancelado": 1, "Finalizado": 0}
