
from datetime import date, datetime
from types import SimpleNamespace

import pytest

from app.services.filtros_inscripciones import (
    aplicar_filtros,
    validar_filtros,
    ordenar_inscripciones
)


@pytest.fixture
def inscripciones():

    datos = [

        (
            "Torneo de voleibol",
            "San José",
            "Publicado",
            datetime(2026, 12, 12),
            "Activa",
            datetime(2026, 12, 1)
        ),

        (
            "Taller de programación",
            "Heredia",
            "Publicado",
            datetime(2026, 12, 15),
            "Cancelada",
            datetime(2026, 12, 5)
        ),

        (
            "Conferencia tecnológica",
            "San Pedro",
            "Finalizado",
            datetime(2026, 12, 1),
            "Activa",
            datetime(2026, 11, 20)
        )

    ]

    return [

        SimpleNamespace(

            evento=SimpleNamespace(
                titulo=titulo,
                ubicacion=ubicacion,
                estado=estado_evento,
                fecha_inicio=fecha_evento
            ),

            estado=estado,

            fecha_inscripcion=fecha_registro

        )

        for (
            titulo,
            ubicacion,
            estado_evento,
            fecha_evento,
            estado,
            fecha_registro
        ) in datos

    ]


def test_buscar_evento(inscripciones):

    resultado = aplicar_filtros(
        inscripciones,
        texto="voleibol"
    )

    assert len(resultado) == 1


def test_buscar_ubicacion(inscripciones):

    resultado = aplicar_filtros(
        inscripciones,
        texto="Heredia"
    )

    assert resultado[0].evento.titulo == "Taller de programación"


def test_inscripciones_activas(inscripciones):

    resultado = aplicar_filtros(
        inscripciones,
        estado="Activa"
    )

    assert len(resultado) == 2


def test_inscripciones_canceladas(inscripciones):

    resultado = aplicar_filtros(
        inscripciones,
        estado="Cancelada"
    )

    assert len(resultado) == 1


def test_eventos_publicados(inscripciones):

    resultado = aplicar_filtros(
        inscripciones,
        estado_evento="Publicado"
    )

    assert len(resultado) == 2


def test_eventos_finalizados(inscripciones):

    resultado = aplicar_filtros(
        inscripciones,
        estado_evento="Finalizado"
    )

    assert len(resultado) == 1


def test_rango_fechas(inscripciones):

    resultado = aplicar_filtros(
        inscripciones,
        desde=date(2026, 12, 10),
        hasta=date(2026, 12, 14)
    )

    assert len(resultado) == 1


def test_orden_recientes(inscripciones):

    resultado = ordenar_inscripciones(
        inscripciones,
        "recientes"
    )

    assert resultado[0].evento.titulo == "Taller de programación"


def test_orden_proximos(inscripciones):

    resultado = ordenar_inscripciones(
        inscripciones,
        "proximos"
    )

    assert resultado[0].evento.titulo == "Conferencia tecnológica"


def test_orden_nombre(inscripciones):

    resultado = ordenar_inscripciones(
        inscripciones,
        "nombre"
    )

    assert resultado[0].evento.titulo == "Conferencia tecnológica"


def test_orden_registro(inscripciones):

    resultado = ordenar_inscripciones(
        inscripciones,
        "registro"
    )

    assert resultado[0].fecha_inscripcion == datetime(2026, 12, 5)


def test_filtros_combinados(inscripciones):

    resultado = aplicar_filtros(
        inscripciones,
        estado="Activa",
        estado_evento="Publicado",
        texto="San"
    )

    assert len(resultado) == 1

    assert resultado[0].evento.titulo == "Torneo de voleibol"


def test_sin_resultados(inscripciones):

    assert aplicar_filtros(
        inscripciones,
        texto="No existe"
    ) == []


def test_fechas_invalidas():

    errores = validar_filtros(
        date(2026, 12, 20),
        date(2026, 12, 10),
        "",
        "",
        "nombre"
    )

    assert len(errores) == 1


def test_estado_inscripcion_invalido():

    errores = validar_filtros(
        None,
        None,
        "Invalido",
        "",
        "nombre"
    )

    assert len(errores) == 1


def test_estado_evento_invalido():

    errores = validar_filtros(
        None,
        None,
        "",
        "Invalido",
        "nombre"
    )

    assert len(errores) == 1


def test_orden_invalido():

    errores = validar_filtros(
        None,
        None,
        "",
        "",
        "invalido"
    )

    assert len(errores) == 1
