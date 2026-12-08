
from datetime import datetime

from sqlalchemy import select, func
from sqlalchemy.orm import selectinload

from app.database.connection import db
from app.database.models import Usuario, Evento, Inscripcion
from app.services.evento_service import sincronizar_estados


def calcular_ocupacion(eventos):

    capacidad = sum(e.capacidad for e in eventos)

    inscritos = sum(e.inscritos for e in eventos)

    return round(inscritos / capacidad * 100, 1) if capacidad else 0


def obtener_proximos(eventos, ahora=None, limite=5):

    ahora = ahora or datetime.now()

    publicados = filter(
        lambda e: (
            e.estado == "Publicado"
            and e.fecha_inicio > ahora
        ),
        eventos
    )

    return sorted(
        publicados,
        key=lambda e: e.fecha_inicio
    )[:limite]


def contar_estados(eventos):

    return {
        estado: sum(
            e.estado == estado for e in eventos
        )
        for estado in (
            "Publicado",
            "Finalizado",
            "Cancelado"
        )
    }


def preparar_grafico(eventos):

    seleccionados = sorted(
        eventos,
        key=lambda e: e.inscritos,
        reverse=True
    )[:6]

    return {
        "etiquetas": [
            e.titulo for e in seleccionados
        ],
        "inscritos": [
            e.inscritos for e in seleccionados
        ],
        "capacidad": [
            e.capacidad for e in seleccionados
        ]
    }


def dashboard_gestion(usuario_id, rol):

    consulta = select(Evento).options(
        selectinload(Evento.inscripciones)
    )

    if rol == "Organizador":

        consulta = consulta.where(
            Evento.organizador_id == usuario_id
        )

    eventos = db.session.execute(
        consulta
    ).scalars().all()

    estados = contar_estados(eventos)

    activos = [
        e for e in eventos
        if e.estado == "Publicado"
    ]

    datos = {

        "total_eventos": len(eventos),

        "publicados": estados["Publicado"],

        "finalizados": estados["Finalizado"],

        "cancelados": estados["Cancelado"],

        "inscritos": sum(
            e.inscritos for e in eventos
        ),

        "ocupacion": calcular_ocupacion(activos),

        "proximos": obtener_proximos(eventos),

        "grafico": preparar_grafico(activos),

        "estados": estados

    }

    if rol == "Administrador":

        consulta_roles = (
            select(
                Usuario.rol,
                func.count(Usuario.id_usuario)
            )
            .group_by(Usuario.rol)
        )

        roles = dict(
            db.session.execute(
                consulta_roles
            ).all()
        )

        datos["total_usuarios"] = sum(
            roles.values()
        )

        datos["roles"] = {
            rol_usuario: roles.get(rol_usuario, 0)
            for rol_usuario in (
                "Administrador",
                "Organizador",
                "Participante"
            )
        }

    return datos


def dashboard_participante(usuario_id):

    ahora = datetime.now()

    consulta_eventos = (
        select(Evento)
        .options(
            selectinload(Evento.inscripciones)
        )
        .where(
            Evento.estado == "Publicado",
            Evento.fecha_inicio > ahora
        )
    )

    eventos = db.session.execute(
        consulta_eventos
    ).scalars().all()

    consulta_inscripciones = (
        select(Inscripcion)
        .options(
            selectinload(Inscripcion.evento)
        )
        .where(
            Inscripcion.usuario_id == usuario_id
        )
    )

    inscripciones = db.session.execute(
        consulta_inscripciones
    ).scalars().all()

    activas = [
        i for i in inscripciones
        if i.estado == "Activa"
    ]

    ids_inscrito = {
        i.evento_id for i in activas
    }

    disponibles = [
        e for e in eventos
        if not e.esta_lleno
        and e.id_evento not in ids_inscrito
    ]

    proximas_inscripciones = sorted(
        [
            i.evento for i in activas
            if i.evento.estado == "Publicado"
            and i.evento.fecha_inicio > ahora
        ],
        key=lambda e: e.fecha_inicio
    )

    completados = sum(
        i.evento.estado == "Finalizado"
        for i in activas
    )

    return {

        "disponibles": len(disponibles),

        "inscripciones": len(activas),

        "total_inscripciones": len(inscripciones),

        "proximas_inscripciones": proximas_inscripciones[:5],

        "total_proximas": len(proximas_inscripciones),

        "completados": completados,

        "proximos": obtener_proximos(disponibles, ahora)

    }


def obtener_dashboard(usuario_id, rol):

    sincronizar_estados()

    if rol in ("Administrador", "Organizador"):

        return dashboard_gestion(
            usuario_id,
            rol
        )

    if rol == "Participante":

        return dashboard_participante(
            usuario_id
        )

    return {}
