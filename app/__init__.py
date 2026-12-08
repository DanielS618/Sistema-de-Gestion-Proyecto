from flask import Flask, render_template, session
from sqlalchemy import text

from app.config import Config
from app.database.connection import db
from app.database import models

from app.routes.auth import auth_bp
from app.routes.dev import dev_bp
from app.routes.eventos import eventos_bp
from app.routes.inscripciones import inscripciones_bp
from app.routes.reportes import reportes_bp

from app.utils.auth import generar_token_csrf
from app.services.dashboard_service import obtener_dashboard


def create_app():

    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    app.jinja_env.globals["csrf_token"] = generar_token_csrf

    # Registrar módulos
    app.register_blueprint(auth_bp)
    app.register_blueprint(eventos_bp)
    app.register_blueprint(inscripciones_bp)
    app.register_blueprint(reportes_bp)

    # Habilitar acceso rápido únicamente si se solicita
    if app.config.get("DEV_SIN_LOGIN"):
        app.register_blueprint(dev_bp)

    # Actualizar información de la sesión
    @app.before_request
    def actualizar_sesion():

        id_usuario = session.get("usuario_id")

        if id_usuario is not None:

            usuario = db.session.get(
                models.Usuario,
                id_usuario
            )

            if usuario is None:
                session.clear()

            else:
                session["nombre"] = usuario.nombre
                session["rol"] = usuario.rol

    @app.route("/")
    def inicio():

        usuario_id = session.get("usuario_id")

        if usuario_id is None:

            return render_template("index.html")

        datos = obtener_dashboard(
            usuario_id,
            session.get("rol")
        )

        return render_template(
            "index.html",
            dashboard=datos
        )

    @app.route("/test-db")
    def test_db():

        with db.engine.connect() as conexion:

            resultado = conexion.execute(
                text("SELECT DB_NAME()")
            ).scalar()

        return {
            "estado": "Conectado",
            "base_datos": resultado
        }

    return app