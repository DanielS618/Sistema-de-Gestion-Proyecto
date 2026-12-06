from flask import Flask, render_template
from sqlalchemy import text

from app.config import Config
from app.database.connection import db

from app.database import models
from app.routes.dev import dev_bp
from app.routes.eventos import eventos_bp
from app.routes.inscripciones import inscripciones_bp
from app.routes.reportes import reportes_bp
from app.utils.auth import generar_token_csrf

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    app.jinja_env.globals["csrf_token"] = generar_token_csrf

    app.register_blueprint(eventos_bp)
    app.register_blueprint(inscripciones_bp)
    app.register_blueprint(reportes_bp)
    app.register_blueprint(dev_bp)

    @app.route("/")
    def inicio():
        return render_template("index.html")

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