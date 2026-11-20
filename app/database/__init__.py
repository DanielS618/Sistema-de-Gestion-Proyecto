from flask import Flask, render_template
from sqlalchemy import text

from app.config import Config
from app.database.connection import db


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    @app.route("/")
    def inicio():
        return render_template("index.html")

    @app.route("/test-db")
    def test_db():
        try:
            with db.engine.connect() as conexion:
                resultado = conexion.execute(
                    text("SELECT DB_NAME()")
                ).scalar()

            return {
                "estado": "Conectado",
                "base_datos": resultado
            }

        except Exception:
            app.logger.exception("Error al conectar con SQL Server")
            return {"estado": "Error de conexion"}, 500

    return app