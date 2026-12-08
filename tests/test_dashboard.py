
from datetime import datetime
from types import SimpleNamespace

import pytest

from app.services.dashboard_service import (
    calcular_ocupacion,
    obtener_proximos,
    contar_estados,
    preparar_grafico
)


@pytest.fixture
def eventos():

    return [

        SimpleNamespace(
            titulo="Torneo de voleibol",
            capacidad=30,
            inscritos=15,
            estado="Publicado",
            fecha_inicio=datetime(2026, 12, 12)
        ),

        SimpleNamespace(
            titulo="Taller de programación",
            capacidad=20,
            inscritos=20,
            estado="Publicado",
            fecha_inicio=datetime(2026, 12, 15)
        ),

        SimpleNamespace(
            titulo="Conferencia",
            capacidad=50,
            inscritos=25,
            estado="Finalizado",
            fecha_inicio=datetime(2026, 12, 1)
        ),

        SimpleNamespace(
            titulo="Feria",
            capacidad=10,
            inscritos=0,
            estado="Cancelado",
            fecha_inicio=datetime(2026, 12, 20)
        )

    ]


def test_ocupacion(eventos):

    assert calcular_ocupacion(eventos[:2]) == 70.0


def test_ocupacion_sin_eventos():

    assert calcular_ocupacion([]) == 0


def test_ocupacion_evento_lleno(eventos):

    assert calcular_ocupacion([eventos[1]]) == 100


def test_proximos_publicados(eventos):

    resultado = obtener_proximos(
        eventos,
        datetime(2026, 12, 8)
    )

    assert len(resultado) == 2


def test_proximos_ordenados(eventos):

    resultado = obtener_proximos(
        list(reversed(eventos)),
        datetime(2026, 12, 8)
    )

    assert resultado[0].titulo == "Torneo de voleibol"


def test_proximos_limite(eventos):

    resultado = obtener_proximos(
        eventos,
        datetime(2026, 12, 8),
        limite=1
    )

    assert len(resultado) == 1


def test_proximos_excluir_pasados(eventos):

    resultado = obtener_proximos(
        eventos,
        datetime(2026, 12, 16)
    )

    assert resultado == []


def test_contar_estados(eventos):

    assert contar_estados(eventos) == {

        "Publicado": 2,
        "Finalizado": 1,
        "Cancelado": 1

    }


def test_contar_estados_vacio():

    assert contar_estados([]) == {

        "Publicado": 0,
        "Finalizado": 0,
        "Cancelado": 0

    }


def test_preparar_grafico(eventos):

    resultado = preparar_grafico(eventos[:2])

    assert resultado["etiquetas"] == [

        "Taller de programación",
        "Torneo de voleibol"

    ]

    assert resultado["inscritos"] == [20, 15]

    assert resultado["capacidad"] == [20, 30]
