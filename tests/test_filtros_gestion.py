
from datetime import date, datetime
from types import SimpleNamespace

import pytest

from app.services.filtros_gestion import (
    aplicar_filtros_gestion,
    validar_filtros_gestion,
    ordenar_gestion
)


@pytest.fixture
def eventos():

    return [

        SimpleNamespace(
            titulo="Torneo de voleibol",
            ubicacion="San José",
            estado="Publicado",
            fecha_inicio=datetime(2026, 12, 12),
            cupos_disponibles=6
        ),

        SimpleNamespace(
            titulo="Taller de programación",
            ubicacion="Heredia",
            estado="Publicado",
            fecha_inicio=datetime(2026, 12, 15),
            cupos_disponibles=0
        ),

        SimpleNamespace(
            titulo="Conferencia tecnológica",
            ubicacion="San Pedro",
            estado="Finalizado",
            fecha_inicio=datetime(2026, 12, 1),
            cupos_disponibles=25
        )

    ]


def test_buscar_titulo(eventos):

    resultado = aplicar_filtros_gestion(
        eventos,
        texto="voleibol"
    )

    assert len(resultado) == 1


def test_buscar_ubicacion(eventos):

    resultado = aplicar_filtros_gestion(
        eventos,
        texto="Heredia"
    )

    assert resultado[0].titulo == "Taller de programación"


def test_filtrar_estado(eventos):

    resultado = aplicar_filtros_gestion(
        eventos,
        estado="Publicado"
    )

    assert len(resultado) == 2


def test_filtrar_fecha(eventos):

    resultado = aplicar_filtros_gestion(
        eventos,
        desde=date(2026, 12, 10),
        hasta=date(2026, 12, 14)
    )

    assert len(resultado) == 1


def test_filtrar_cupos_libres(eventos):

    resultado = aplicar_filtros_gestion(
        eventos,
        disponibilidad="libres"
    )

    assert len(resultado) == 2


def test_filtrar_llenos(eventos):

    resultado = aplicar_filtros_gestion(
        eventos,
        disponibilidad="llenos"
    )

    assert len(resultado) == 1


def test_orden_recientes(eventos):

    resultado = ordenar_gestion(
        eventos,
        "recientes"
    )

    assert resultado[0].titulo == "Taller de programación"


def test_orden_proximos(eventos):

    resultado = ordenar_gestion(
        eventos,
        "proximos"
    )

    assert resultado[0].titulo == "Conferencia tecnológica"


def test_orden_nombre(eventos):

    resultado = ordenar_gestion(
        eventos,
        "nombre"
    )

    assert resultado[0].titulo == "Conferencia tecnológica"


def test_orden_cupos(eventos):

    resultado = ordenar_gestion(
        eventos,
        "cupos"
    )

    assert resultado[0].cupos_disponibles == 25


def test_filtros_combinados(eventos):

    resultado = aplicar_filtros_gestion(
        eventos,
        estado="Publicado",
        disponibilidad="libres",
        texto="San"
    )

    assert len(resultado) == 1

    assert resultado[0].titulo == "Torneo de voleibol"


def test_filtros_sin_resultados(eventos):

    assert aplicar_filtros_gestion(
        eventos,
        texto="No existe"
    ) == []


def test_validacion_correcta():

    assert validar_filtros_gestion(
        None,
        None,
        "Publicado",
        "todos",
        "nombre"
    ) == []


def test_validacion_fechas():

    errores = validar_filtros_gestion(
        date(2026, 12, 20),
        date(2026, 12, 10),
        "",
        "todos",
        "nombre"
    )

    assert len(errores) == 1


def test_validacion_estado():

    errores = validar_filtros_gestion(
        None,
        None,
        "Invalido",
        "todos",
        "nombre"
    )

    assert len(errores) == 1


def test_validacion_disponibilidad():

    errores = validar_filtros_gestion(
        None,
        None,
        "",
        "invalido",
        "nombre"
    )

    assert len(errores) == 1


def test_validacion_orden():

    errores = validar_filtros_gestion(
        None,
        None,
        "",
        "todos",
        "invalido"
    )

    assert len(errores) == 1
