
from app.database.connection import db


class Inscripcion(db.Model):
    __tablename__ = "Inscripciones"

    id_inscripcion = db.Column(db.Integer, primary_key=True)

    usuario_id = db.Column(
        db.Integer,
        db.ForeignKey("Usuarios.id_usuario"),
        nullable=False
    )

    evento_id = db.Column(
        db.Integer,
        db.ForeignKey("Eventos.id_evento"),
        nullable=False
    )

    fecha_inscripcion = db.Column(
        db.DateTime,
        nullable=False,
        server_default=db.func.sysdatetime()
    )

    estado = db.Column(
        db.Unicode(20),
        nullable=False,
        server_default="Activa"
    )

    usuario = db.relationship(
        "Usuario",
        back_populates="inscripciones"
    )

    evento = db.relationship(
        "Evento",
        back_populates="inscripciones"
    )

    __table_args__ = (
        db.UniqueConstraint(
            "usuario_id",
            "evento_id",
            name="UQ_Inscripciones_Usuario_Evento"
        ),
    )

    def __repr__(self):
        return f"<Inscripcion {self.id_inscripcion}>"
