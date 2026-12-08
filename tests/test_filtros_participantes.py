
from datetime import date, datetime
from types import SimpleNamespace

import pytest

from app.services.filtros_participantes import (
    aplicar_filtros,
    validar_filtros,
    ordenar_participantes
)


@pytest.fixture
def participantes():

    datos = [

        (
            "Daniel Segura",
            "daniel@example.com",
            "Activa",
            datetime(2026, 12, 1)
        ),

        (
            "Carlos Cruz",
            "carlos@example.com",
            "Activa",
            datetime(2026, 12, 5)
        ),

        (
            "Andrea Mora",
            "andrea@example.com",
            "Cancelada",
            datetime(2026, 12, 3)
        )

    ]

    return [

        SimpleNamespace(

            usuario=SimpleNamespace(
                nombre=nombre,
                correo=correo
            ),

            estado=estado,

            fecha_inscripcion=fecha

        )

        for nombre, correo, estado, fecha in datos

    ]


def test_buscar_nombre(participantes):

    resultado = aplicar_filtros(
        participantes,
        texto="Daniel"
    )

    assert len(resultado) == 1


def test_buscar_correo(participantes):

    resultado = aplicar_filtros(
        participantes,
        texto="carlos@example.com"
    )

    assert resultado[0].usuario.nombre == "Carlos Cruz"


def test_buscar_mayusculas(participantes):

    resultado = aplicar_filtros(
        participantes,
        texto="DANIEL"
    )

    assert len(resultado) == 1


def test_filtrar_activas(participantes):

    resultado = aplicar_filtros(
        participantes,
        estado="Activa"
    )

    assert len(resultado) == 2


def test_filtrar_canceladas(participantes):

    resultado = aplicar_filtros(
        participantes,
        estado="Cancelada"
    )

    assert len(resultado) == 1


def test_fecha_desde(participantes):

    resultado = aplicar_filtros(
        participantes,
        desde=date(2026, 12, 3)
    )

    assert len(resultado) == 2


def test_fecha_hasta(participantes):

    resultado = aplicar_filtros(
        participantes,
        hasta=date(2026, 12, 3)
    )

    assert len(resultado) == 2


def test_rango_fechas(participantes):

    resultado = aplicar_filtros(
        participantes,
        desde=date(2026, 12, 2),
        hasta=date(2026, 12, 4)
    )

    assert len(resultado) == 1

    assert resultado[0].usuario.nombre == "Andrea Mora"


def test_orden_recientes(participantes):

    resultado = ordenar_participantes(
        participantes,
        "recientes"
    )

    assert resultado[0].usuario.nombre == "Carlos Cruz"


def test_orden_antiguos(participantes):

    resultado = ordenar_participantes(
        participantes,
        "antiguos"
    )

    assert resultado[0].usuario.nombre == "Daniel Segura"


def test_orden_nombre(participantes):

    resultado = ordenar_participantes(
        participantes,
        "nombre"
    )

    assert resultado[0].usuario.nombre == "Andrea Mora"


def test_orden_correo(participantes):

    resultado = ordenar_participantes(
        participantes,
        "correo"
    )

    assert resultado[0].usuario.correo == "andrea@example.com"


def test_filtros_combinados(participantes):

    resultado = aplicar_filtros(
        participantes,
        texto="Carlos",
        estado="Activa",
        desde=date(2026, 12, 3)
    )

    assert len(resultado) == 1


def test_sin_resultados(participantes):

    assert aplicar_filtros(
        participantes,
        texto="No existe"
    ) == []


def test_fechas_invalidas():

    errores = validar_filtros(
        date(2026, 12, 20),
        date(2026, 12, 10),
        "",
        "nombre"
    )

    assert len(errores) == 1


def test_estado_invalido():

    errores = validar_filtros(
        None,
        None,
        "Invalido",
        "nombre"
    )

    assert len(errores) == 1


def test_orden_invalido():

    errores = validar_filtros(
        None,
        None,
        "",
        "invalido"
    )

    assert len(errores) == 1
