import secrets
from functools import wraps

from flask import abort, current_app, flash, redirect, request, session, url_for

ROLES_GESTION = ("Organizador", "Administrador")


def usuario_actual_id():
    return session.get("usuario_id")


def usuario_actual_rol():
    return session.get("rol")


def _redirigir_a_login():
    # Cuando exista el módulo de usuarios (blueprint "auth"), se usará su login.
    destino = "auth.login" if "auth.login" in current_app.view_functions else "inicio"
    return redirect(url_for(destino))


def login_requerido(vista):
    @wraps(vista)
    def envoltura(*args, **kwargs):
        if usuario_actual_id() is None:
            flash("Debe iniciar sesión para continuar.", "error")
            return _redirigir_a_login()
        return vista(*args, **kwargs)

    return envoltura


def rol_requerido(*roles):
    def decorador(vista):
        @wraps(vista)
        @login_requerido
        def envoltura(*args, **kwargs):
            if usuario_actual_rol() not in roles:
                abort(403)
            return vista(*args, **kwargs)

        return envoltura

    return decorador


# ---------------- Protección CSRF sencilla ----------------
def generar_token_csrf():
    if "_csrf" not in session:
        session["_csrf"] = secrets.token_hex(16)
    return session["_csrf"]


def validar_csrf():
    enviado = request.form.get("csrf_token", "")
    esperado = session.get("_csrf", "")
    if not esperado or not secrets.compare_digest(enviado, esperado):
        abort(400, "Token CSRF inválido o ausente.")
