
from datetime import date, datetime

import pytest

from app.services import calculos_reporte as calc
from app.services import filtros_reportes as filtros


@pytest.fixture
def filas():

    datos = [

        (
            1,
            "Torneo de voleibol",
            "San José",
            datetime(2026, 12, 12),
            "Publicado",
            40,
            35,
            2
        ),

        (
            2,
            "Taller de programación",
            "Heredia",
            datetime(2026, 12, 15),
            "Publicado",
            30,
            30,
            1
        ),

        (
            3,
            "Conferencia tecnológica",
            "San Pedro",
            datetime(2026, 12, 1),
            "Finalizado",
            100,
            65,
            3
        ),

        (
            4,
            "Feria universitaria",
            "Cartago",
            datetime(2026, 12, 20),
            "Cancelado",
            50,
            0,
            5
        )

    ]

    return [

        calc.FilaEvento(

            id_evento=id_evento,
            titulo=titulo,
            ubicacion=ubicacion,
            fecha_inicio=fecha,
            fecha_fin=fecha.replace(hour=18),
            estado=estado,
            capacidad=capacidad,
            inscritos=inscritos,
            canceladas=canceladas

        )

        for (
            id_evento,
            titulo,
            ubicacion,
            fecha,
            estado,
            capacidad,
            inscritos,
            canceladas
        ) in datos

    ]


def test_buscar_titulo(filas):

    resultado = filtros.aplicar_filtros(
        filas,
        texto="voleibol"
    )

    assert len(resultado) == 1


def test_buscar_ubicacion(filas):

    resultado = filtros.aplicar_filtros(
        filas,
        texto="Heredia"
    )

    assert resultado[0].id_evento == 2


def test_buscar_mayusculas(filas):

    resultado = filtros.aplicar_filtros(
        filas,
        texto="VOLEIBOL"
    )

    assert len(resultado) == 1


def test_filtrar_estado(filas):

    resultado = filtros.aplicar_filtros(
        filas,
        estado="Publicado"
    )

    assert len(resultado) == 2


def test_fecha_desde(filas):

    resultado = filtros.aplicar_filtros(
        filas,
        desde=date(2026, 12, 12)
    )

    assert len(resultado) == 3


def test_fecha_hasta(filas):

    resultado = filtros.aplicar_filtros(
        filas,
        hasta=date(2026, 12, 12)
    )

    assert len(resultado) == 2


def test_rango_fechas(filas):

    resultado = filtros.aplicar_filtros(
        filas,
        desde=date(2026, 12, 10),
        hasta=date(2026, 12, 16)
    )

    assert len(resultado) == 2


def test_orden_inscritos(filas):

    resultado = filtros.aplicar_filtros(
        filas,
        orden="inscritos"
    )

    assert resultado[0].inscritos == 65


def test_orden_ocupacion(filas):

    resultado = filtros.aplicar_filtros(
        filas,
        orden="ocupacion"
    )

    assert resultado[0].id_evento == 2


def test_filtros_combinados(filas):

    resultado = filtros.aplicar_filtros(
        filas,
        estado="Publicado",
        texto="Heredia",
        desde=date(2026, 12, 10)
    )

    assert len(resultado) == 1


def test_sin_resultados(filas):

    assert filtros.aplicar_filtros(
        filas,
        texto="No existe"
    ) == []


def test_fechas_invalidas():

    errores = filtros.validar_filtros(
        date(2026, 12, 20),
        date(2026, 12, 10),
        "",
        "fecha"
    )

    assert len(errores) == 1


def test_estado_invalido():

    errores = filtros.validar_filtros(
        None,
        None,
        "Invalido",
        "fecha"
    )

    assert len(errores) == 1


def test_orden_invalido():

    errores = filtros.validar_filtros(
        None,
        None,
        "",
        "invalido"
    )

    assert len(errores) == 1


def test_destacados_solo_publicados(filas):

    resultado = filtros.obtener_destacados(filas)

    assert len(resultado) == 2

    assert all(
        f.estado == "Publicado"
        for f in resultado
    )


def test_destacados_ordenados(filas):

    resultado = filtros.obtener_destacados(filas)

    assert resultado[0].id_evento == 2


def test_limite_destacados(filas):

    resultado = filtros.obtener_destacados(
        filas,
        limite=1
    )

    assert len(resultado) == 1


def test_datos_grafico_inscripciones(filas):

    resumen = calc.resumen_general(filas)

    datos = filtros.preparar_graficos(
        filas,
        resumen
    )

    assert datos["inscripciones"]["inscritos"] == [
        65, 35, 30, 0
    ]

    assert datos["inscripciones"]["capacidad"] == [
        100, 40, 30, 50
    ]


def test_datos_grafico_ocupacion(filas):

    resumen = calc.resumen_general(filas)

    datos = filtros.preparar_graficos(
        filas,
        resumen
    )

    assert datos["ocupacion"]["inscritos"] == 65
    assert datos["ocupacion"]["disponibles"] == 5
    assert datos["ocupacion"]["porcentaje"] == 93


def test_graficos_sin_eventos():

    resumen = calc.resumen_general([])

    datos = filtros.preparar_graficos(
        [],
        resumen
    )

    assert datos["inscripciones"]["etiquetas"] == []
    assert datos["ocupacion"]["porcentaje"] == 0
    assert sum(datos["estados"]["cantidades"]) == 0
