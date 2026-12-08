from flask import (
    Blueprint, render_template, request,
    redirect, url_for, session, flash, abort
)

from app.services import usuario_service as servicio
from app.services import validaciones_usuario as val

from app.utils.auth import (
    login_requerido,
    rol_requerido,
    usuario_actual_id,
    validar_csrf
)


auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


# Protección de formularios
@auth_bp.before_request
def proteger_formularios():
    if request.method == "POST":
        validar_csrf()


# US-01: Registro de usuarios
@auth_bp.route("/registro", methods=["GET", "POST"])
def registro():

    if usuario_actual_id() is not None:
        return redirect(url_for("inicio"))

    if request.method == "POST":

        nombre = request.form.get("nombre", "")
        correo = request.form.get("correo", "")
        contrasena = request.form.get("contrasena", "")
        confirmacion = request.form.get("confirmacion", "")

        try:
            servicio.registrar_usuario(
                nombre,
                correo,
                contrasena,
                confirmacion
            )

            flash(
                "Usuario registrado correctamente.",
                "exito"
            )

            return redirect(url_for("auth.login"))

        except servicio.UsuarioError as error:
            flash(str(error), "error")

    return render_template("auth/registro.html")


# US-02: Inicio de sesión
@auth_bp.route("/login", methods=["GET", "POST"])
def login():

    if usuario_actual_id() is not None:
        return redirect(url_for("inicio"))

    if request.method == "POST":

        correo = request.form.get("correo", "")
        contrasena = request.form.get("contrasena", "")

        try:
            usuario = servicio.autenticar_usuario(
                correo,
                contrasena
            )

            session.clear()

            session["usuario_id"] = usuario.id_usuario
            session["nombre"] = usuario.nombre
            session["rol"] = usuario.rol

            flash(
                f"Bienvenido, {usuario.nombre}.",
                "exito"
            )

            return redirect(url_for("inicio"))

        except servicio.UsuarioError as error:
            flash(str(error), "error")

    return render_template("auth/login.html")


# US-03: Cierre de sesión
@auth_bp.route("/logout", methods=["POST"])
@login_requerido
def logout():

    session.clear()

    flash("Sesión cerrada correctamente.", "exito")

    return redirect(url_for("auth.login"))


# US-04: Consultar perfil
@auth_bp.route("/perfil")
@login_requerido
def perfil():

    usuario = servicio.obtener_usuario(
        usuario_actual_id()
    )

    if usuario is None:
        abort(404)

    return render_template(
        "auth/perfil.html",
        usuario=usuario
    )


# US-05: Editar perfil
@auth_bp.route("/perfil/editar", methods=["GET", "POST"])
@login_requerido
def editar_perfil():

    usuario = servicio.obtener_usuario(
        usuario_actual_id()
    )

    if usuario is None:
        abort(404)

    if request.method == "POST":

        nombre = request.form.get("nombre", "")
        correo = request.form.get("correo", "")

        try:
            usuario = servicio.actualizar_perfil(
                usuario.id_usuario,
                nombre,
                correo
            )

            session["nombre"] = usuario.nombre

            flash(
                "Perfil actualizado correctamente.",
                "exito"
            )

            return redirect(url_for("auth.perfil"))

        except servicio.UsuarioError as error:
            flash(str(error), "error")

    return render_template(
        "auth/editar_perfil.html",
        usuario=usuario
    )


# US-06: Administración de usuarios
@auth_bp.route("/usuarios")
@rol_requerido("Administrador")
def usuarios():

    lista = servicio.listar_usuarios()

    return render_template(
        "auth/usuarios.html",
        usuarios=lista,
        roles=val.ROLES_VALIDOS
    )


# US-06: Cambiar rol
@auth_bp.route(
    "/usuarios/<int:id_usuario>/rol",
    methods=["POST"]
)
@rol_requerido("Administrador")
def cambiar_rol(id_usuario):

    nuevo_rol = request.form.get("rol", "")

    try:
        servicio.cambiar_rol(
            usuario_actual_id(),
            id_usuario,
            nuevo_rol
        )

        flash(
            "Rol actualizado correctamente.",
            "exito"
        )

    except servicio.UsuarioError as error:
        flash(str(error), "error")

    return redirect(url_for("auth.usuarios"))