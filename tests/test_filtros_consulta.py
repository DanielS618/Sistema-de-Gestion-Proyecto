from datetime import date, datetime
from types import SimpleNamespace

import pytest

from app.services import filtros_consulta as filtros


# Datos ficticios para las pruebas
@pytest.fixture
def eventos():

    return [
        SimpleNamespace(
            titulo="Torneo de voleibol",
            fecha_inicio=datetime(2026, 12, 12, 10, 0),
            cupos_disponibles=10
        ),

        SimpleNamespace(
            titulo="Taller de programación",
            fecha_inicio=datetime(2026, 12, 15, 14, 0),
            cupos_disponibles=0
        ),

        SimpleNamespace(
            titulo="Conferencia de tecnología",
            fecha_inicio=datetime(2026, 12, 20, 9, 0),
            cupos_disponibles=25
        )
    ]


# CON-03: Búsqueda por nombre

def test_busqueda_nombre(eventos):

    resultado = filtros.filtrar_por_nombre(
        eventos, "Torneo de voleibol"
    )

    assert len(resultado) == 1
    assert resultado[0].titulo == "Torneo de voleibol"


def test_busqueda_parcial(eventos):

    resultado = filtros.filtrar_por_nombre(
        eventos, "programación"
    )

    assert len(resultado) == 1


def test_busqueda_mayusculas(eventos):

    resultado = filtros.filtrar_por_nombre(
        eventos, "VOLEIBOL"
    )

    assert len(resultado) == 1


def test_busqueda_sin_resultados(eventos):

    resultado = filtros.filtrar_por_nombre(
        eventos, "Natación"
    )

    assert resultado == []


def test_busqueda_vacia(eventos):

    resultado = filtros.filtrar_por_nombre(
        eventos, ""
    )

    assert len(resultado) == 3


# CON-04: Filtros por fecha

def test_fecha_desde(eventos):

    resultado = filtros.filtrar_por_fecha(
        eventos,
        desde=date(2026, 12, 15)
    )

    assert len(resultado) == 2


def test_fecha_hasta(eventos):

    resultado = filtros.filtrar_por_fecha(
        eventos,
        hasta=date(2026, 12, 15)
    )

    assert len(resultado) == 2


def test_rango_fechas(eventos):

    resultado = filtros.filtrar_por_fecha(
        eventos,
        desde=date(2026, 12, 13),
        hasta=date(2026, 12, 18)
    )

    assert len(resultado) == 1
    assert resultado[0].titulo == "Taller de programación"


def test_rango_fechas_invalido():

    errores = filtros.validar_filtros(
        date(2026, 12, 20),
        date(2026, 12, 10),
        "todos",
        "fecha"
    )

    assert len(errores) == 1


def test_convertir_fecha_valida():

    assert filtros.convertir_fecha(
        "2026-12-15"
    ) == date(2026, 12, 15)


def test_convertir_fecha_invalida():

    with pytest.raises(ValueError):
        filtros.convertir_fecha("fecha-invalida")


def test_convertir_fecha_vacia():

    assert filtros.convertir_fecha("") is None


# CON-05: Disponibilidad

def test_eventos_con_cupos(eventos):

    resultado = filtros.filtrar_por_disponibilidad(
        eventos, "libres"
    )

    assert len(resultado) == 2

    assert all(
        evento.cupos_disponibles > 0
        for evento in resultado
    )


def test_eventos_llenos(eventos):

    resultado = filtros.filtrar_por_disponibilidad(
        eventos, "llenos"
    )

    assert len(resultado) == 1
    assert resultado[0].cupos_disponibles == 0


def test_todos_los_eventos(eventos):

    resultado = filtros.filtrar_por_disponibilidad(
        eventos, "todos"
    )

    assert len(resultado) == 3


# Ordenamiento

def test_ordenar_por_fecha(eventos):

    resultado = filtros.ordenar_eventos(
        eventos[::-1], "fecha"
    )

    assert resultado[0].titulo == "Torneo de voleibol"


def test_ordenar_por_nombre(eventos):

    resultado = filtros.ordenar_eventos(
        eventos, "nombre"
    )

    assert resultado[0].titulo == "Conferencia de tecnología"


def test_ordenar_por_cupos(eventos):

    resultado = filtros.ordenar_eventos(
        eventos, "cupos"
    )

    assert resultado[0].cupos_disponibles == 25
    assert resultado[-1].cupos_disponibles == 0


# Resumen y validaciones adicionales

def test_resumen_eventos(eventos):

    resultado = filtros.resumir_eventos(eventos)

    assert resultado["total"] == 3
    assert resultado["disponibles"] == 2
    assert resultado["llenos"] == 1


def test_resumen_sin_eventos():

    resultado = filtros.resumir_eventos([])

    assert resultado["total"] == 0
    assert resultado["disponibles"] == 0
    assert resultado["llenos"] == 0


def test_filtros_validos():

    errores = filtros.validar_filtros(
        None, None, "todos", "fecha"
    )

    assert errores == []


def test_disponibilidad_invalida():

    errores = filtros.validar_filtros(
        None, None, "incorrecto", "fecha"
    )

    assert len(errores) == 1


def test_orden_invalido():

    errores = filtros.validar_filtros(
        None, None, "todos", "incorrecto"
    )

    assert len(errores) == 1


def test_filtros_combinados(eventos):

    resultado = filtros.filtrar_por_nombre(
        eventos, "tecnología"
    )

    resultado = filtros.filtrar_por_fecha(
        resultado,
        desde=date(2026, 12, 15)
    )

    resultado = filtros.filtrar_por_disponibilidad(
        resultado, "libres"
    )

    assert len(resultado) == 1
    assert resultado[0].titulo == "Conferencia de tecnología"