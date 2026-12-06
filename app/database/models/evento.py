from app.database.connection import db
from app.services.validaciones_evento import (
    ESTADO_PUBLICADO,
    transicion_permitida,
)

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

    @property
    def inscripciones_activas(self):
        return [i for i in self.inscripciones if i.estado == "Activa"]

    @property
    def inscritos(self):
        return len(self.inscripciones_activas)

    @property
    def cupos_disponibles(self):
        return max(self.capacidad - self.inscritos, 0)

    @property
    def esta_lleno(self):
        return self.cupos_disponibles == 0

    @property
    def tiene_inscripciones(self):
        """True si existe cualquier inscripción (activa o cancelada)."""
        return len(self.inscripciones) > 0

    def puede_cambiar_a(self, nuevo_estado):
        return transicion_permitida(self.estado, nuevo_estado)

    def __repr__(self):
        return f"<Evento {self.titulo}>"
