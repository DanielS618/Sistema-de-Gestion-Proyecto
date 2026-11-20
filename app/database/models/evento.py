
from app.database.connection import db


class Evento(db.Model):
    __tablename__ = "Eventos"

    id_evento = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.Unicode(150), nullable=False)
    descripcion = db.Column(db.UnicodeText)
    fecha_inicio = db.Column(db.DateTime, nullable=False)
    fecha_fin = db.Column(db.DateTime, nullable=False)
    ubicacion = db.Column(db.Unicode(200), nullable=False)
    capacidad = db.Column(db.Integer, nullable=False)
    estado = db.Column(
        db.Unicode(20),
        nullable=False,
        server_default="Publicado"
    )
    organizador_id = db.Column(
        db.Integer,
        db.ForeignKey("Usuarios.id_usuario"),
        nullable=False
    )
    fecha_creacion = db.Column(
        db.DateTime,
        nullable=False,
        server_default=db.func.sysdatetime()
    )

    organizador = db.relationship(
        "Usuario",
        back_populates="eventos"
    )

    inscripciones = db.relationship(
        "Inscripcion",
        back_populates="evento"
    )

    def __repr__(self):
        return f"<Evento {self.titulo}>"
