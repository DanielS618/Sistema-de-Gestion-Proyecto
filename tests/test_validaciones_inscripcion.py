from datetime import datetime, timedelta
from types import SimpleNamespace

from app.services import validaciones_inscripcion as val

AHORA = datetime(2026, 12, 5, 12, 0)
FUTURO = AHORA + timedelta(days=3)
PASADO = AHORA - timedelta(hours=1)


def test_inscripcion_permitida():
    assert val.motivo_rechazo_inscripcion("Publicado", FUTURO, 5, False, AHORA) is None


def test_rechaza_sin_cupos():                       # INS-02
    assert "cupos" in val.motivo_rechazo_inscripcion("Publicado", FUTURO, 0, False, AHORA)


def test_rechaza_duplicada():                       # INS-03
    assert "activa" in val.motivo_rechazo_inscripcion("Publicado", FUTURO, 5, True, AHORA)


def test_rechaza_evento_cancelado_finalizado_o_iniciado():
    assert val.motivo_rechazo_inscripcion("Cancelado", FUTURO, 5, False, AHORA)
    assert val.motivo_rechazo_inscripcion("Finalizado", FUTURO, 5, False, AHORA)
    assert val.motivo_rechazo_inscripcion("Publicado", PASADO, 5, False, AHORA)


def test_cancelacion():                             # INS-05
    assert val.motivo_rechazo_cancelacion("Activa", "Publicado", FUTURO, AHORA) is None
    assert val.motivo_rechazo_cancelacion("Cancelada", "Publicado", FUTURO, AHORA)
    assert val.motivo_rechazo_cancelacion("Activa", "Finalizado", FUTURO, AHORA)
    assert val.motivo_rechazo_cancelacion("Activa", "Publicado", PASADO, AHORA)


def _insc(nombre, correo, estado, dias, titulo="Taller"):
    return SimpleNamespace(
        estado=estado, fecha_inscripcion=AHORA + timedelta(days=dias),
        usuario=SimpleNamespace(nombre=nombre, correo=correo),
        evento=SimpleNamespace(titulo=titulo, ubicacion="Sala",
                               fecha_inicio=AHORA + timedelta(days=dias)),
    )


def test_filtros_orden_y_resumen():                 # INS-04 / INS-06
    datos = [_insc("Ana Mora", "ana@x.com", "Activa", 2),
             _insc("Luis Paz", "luis@x.com", "Cancelada", 1),
             _insc("Marta Ruiz", "marta@x.com", "Activa", 3)]
    assert [i.usuario.nombre for i in val.filtrar_participantes(datos, estado="Activa")] == ["Ana Mora", "Marta Ruiz"]
    assert [i.usuario.nombre for i in val.filtrar_participantes(datos, texto="LUIS")] == ["Luis Paz"]
    assert [i.usuario.nombre for i in val.ordenar_por_fecha_inscripcion(datos)] == ["Luis Paz", "Ana Mora", "Marta Ruiz"]
    assert len(val.filtrar_mis_inscripciones(datos, texto="taller")) == 3
    assert val.resumen_inscripciones(datos) == {"Activa": 2, "Cancelada": 1}
