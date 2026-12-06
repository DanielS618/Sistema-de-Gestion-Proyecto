from flask import (Blueprint, abort, current_app, redirect, request,
                   session, url_for)
from sqlalchemy import select

from app.database.connection import db
from app.database.models import Usuario

dev_bp = Blueprint("dev", __name__, url_prefix="/dev")

# clave -> (nombre, correo, rol)
USUARIOS_DEV = {
    "organizador": ("Organizador Dev", "dev@local.test", "Organizador"),
    "administrador": ("Administrador Dev", "admin.dev@local.test", "Administrador"),
    "participante1": ("Participante Uno", "participante1@local.test", "Participante"),
    "participante2": ("Participante Dos", "participante2@local.test", "Participante"),
    "participante3": ("Participante Tres", "participante3@local.test", "Participante"),
}
CLAVE_POR_ROL = {
    "Organizador": "organizador",
    "Administrador": "administrador",
    "Participante": "participante1",
}


def _obtener_o_crear(clave):
    nombre, correo, rol = USUARIOS_DEV[clave]
    usuario = db.session.execute(
        select(Usuario).where(Usuario.correo == correo)
    ).scalar_one_or_none()
    if usuario is None:
        usuario = Usuario(nombre=nombre, correo=correo, rol=rol)
        usuario.establecer_contrasena("dev12345")
        db.session.add(usuario)
        db.session.commit()
    return usuario


def _iniciar_sesion(usuario):
    session["usuario_id"] = usuario.id_usuario
    session["nombre"] = usuario.nombre
    session["rol"] = usuario.rol


def _pagina_inicial(rol):
    if rol == "Participante":
        return url_for("inscripciones.disponibles")
    return url_for("eventos.lista")


@dev_bp.before_app_request
def autologin_desarrollo():
    """Si DEV_SIN_LOGIN=1 y debug=True, entra automáticamente como usuario dev."""
    if not (current_app.debug and current_app.config.get("DEV_SIN_LOGIN")):
        return
    if "usuario_id" in session or request.endpoint in (None, "static"):
        return
    if request.blueprint == "dev":
        return

    rol = current_app.config.get("DEV_ROL", "Organizador")
    _iniciar_sesion(_obtener_o_crear(CLAVE_POR_ROL.get(rol, "organizador")))


@dev_bp.route("/usuario/<clave>")
def cambiar_usuario(clave):
    """Cambia de usuario de prueba (organizador, administrador, participante1...)."""
    if not current_app.debug or clave not in USUARIOS_DEV:
        abort(404)
    usuario = _obtener_o_crear(clave)
    _iniciar_sesion(usuario)
    return redirect(_pagina_inicial(usuario.rol))


@dev_bp.route("/login/<int:id_usuario>")
def login_rapido(id_usuario):
    if not current_app.debug:
        abort(404)
    usuario = db.session.get(Usuario, id_usuario)
    if usuario is None:
        abort(404)
    _iniciar_sesion(usuario)
    return redirect(_pagina_inicial(usuario.rol))


@dev_bp.route("/logout")
def logout_rapido():
    if not current_app.debug:
        abort(404)
    session.clear()
    return redirect(url_for("inicio"))
