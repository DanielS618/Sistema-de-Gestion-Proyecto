
from app.database.connection import db
from werkzeug.security import generate_password_hash, check_password_hash


class Usuario(db.Model):
    __tablename__ = "Usuarios"

    id_usuario = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.Unicode(100), nullable=False)
    correo = db.Column(db.Unicode(150), unique=True, nullable=False)
    contrasena_hash = db.Column(db.Unicode(255), nullable=False)
    rol = db.Column(
        db.Unicode(20),
        nullable=False,
        server_default="Participante"
    )
    fecha_registro = db.Column(
        db.DateTime,
        nullable=False,
        server_default=db.func.sysdatetime()
    )

    eventos = db.relationship(
        "Evento",
        back_populates="organizador"
    )

    inscripciones = db.relationship(
        "Inscripcion",
        back_populates="usuario"
    )

    def establecer_contrasena(self, contrasena):
        self.contrasena_hash = generate_password_hash(contrasena)

    def verificar_contrasena(self, contrasena):
        return check_password_hash(self.contrasena_hash, contrasena)

    def __repr__(self):
        return f"<Usuario {self.correo}>"
