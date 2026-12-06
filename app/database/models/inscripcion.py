from app.database.connection import db
from app.services.validaciones_inscripcion import (
    INSCRIPCION_ACTIVA,
    motivo_rechazo_cancelacion,
)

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

    @property
    def esta_activa(self):
        return self.estado == INSCRIPCION_ACTIVA

    @property
    def motivo_no_cancelable(self):
        """None si la inscripción se puede cancelar; si no, el motivo."""
        return motivo_rechazo_cancelacion(
            self.estado, self.evento.estado, self.evento.fecha_inicio
        )

    @property
    def puede_cancelarse(self):
        return self.motivo_no_cancelable is None

    def __repr__(self):
        return f"<Inscripcion {self.id_inscripcion}>"
