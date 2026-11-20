
from app import create_app
from app.database.connection import db
from app.database.models import Usuario, Evento, Inscripcion

app = create_app()

with app.app_context():
    print("Probando modelos SQLAlchemy...")

    print("Usuarios:", db.session.query(Usuario).count())
    print("Eventos:", db.session.query(Evento).count())
    print("Inscripciones:", db.session.query(Inscripcion).count())

    print("Modelos conectados correctamente.")
