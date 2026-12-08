from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError

from app.database.connection import db
from app.database.models.usuario import Usuario
from app.services import validaciones_usuario as val


class UsuarioError(Exception):
    pass


def obtener_usuario(id_usuario):
    return db.session.get(Usuario, id_usuario)


def obtener_usuario_por_correo(correo):
    correo = val.normalizar_correo(correo)

    consulta = select(Usuario).where(
        func.lower(Usuario.correo) == correo
    )

    return db.session.execute(consulta).scalar_one_or_none()


def listar_usuarios():
    consulta = select(Usuario).order_by(Usuario.nombre)

    return db.session.execute(consulta).scalars().all()


def guardar_cambios():
    try:
        db.session.commit()

    except IntegrityError as error:
        db.session.rollback()

        raise UsuarioError(
            "No fue posible guardar los datos. "
            "Verifique que el correo no esté registrado."
        ) from error


def registrar_usuario(nombre, correo, contrasena, confirmacion):
    errores = val.validar_registro(
        nombre, correo, contrasena, confirmacion
    )

    if errores:
        raise UsuarioError(" ".join(errores))

    correo = val.normalizar_correo(correo)

    if obtener_usuario_por_correo(correo):
        raise UsuarioError(
            "El correo electrónico ya está registrado."
        )

    usuario = Usuario(
        nombre=nombre.strip(),
        correo=correo,
        rol="Participante"
    )

    usuario.establecer_contrasena(contrasena)

    db.session.add(usuario)
    guardar_cambios()

    return usuario


def autenticar_usuario(correo, contrasena):
    usuario = obtener_usuario_por_correo(correo)

    if usuario is None:
        raise UsuarioError("Correo o contraseña incorrectos.")

    if not usuario.verificar_contrasena(contrasena):
        raise UsuarioError("Correo o contraseña incorrectos.")

    return usuario


def actualizar_perfil(id_usuario, nombre, correo):
    usuario = obtener_usuario(id_usuario)

    if usuario is None:
        raise UsuarioError("Usuario no encontrado.")

    errores = val.validar_perfil(nombre, correo)

    if errores:
        raise UsuarioError(" ".join(errores))

    correo = val.normalizar_correo(correo)
    usuario_existente = obtener_usuario_por_correo(correo)

    if (
        usuario_existente is not None
        and usuario_existente.id_usuario != id_usuario
    ):
        raise UsuarioError(
            "El correo electrónico ya está registrado."
        )

    usuario.nombre = nombre.strip()
    usuario.correo = correo

    guardar_cambios()

    return usuario


def cambiar_rol(id_administrador, id_usuario, nuevo_rol):
    administrador = obtener_usuario(id_administrador)

    if administrador is None or administrador.rol != "Administrador":
        raise UsuarioError("No tiene permisos para cambiar roles.")

    if not val.validar_rol(nuevo_rol):
        raise UsuarioError("El rol seleccionado no es válido.")

    if id_administrador == id_usuario:
        raise UsuarioError("No puede modificar su propio rol.")

    usuario = obtener_usuario(id_usuario)

    if usuario is None:
        raise UsuarioError("Usuario no encontrado.")

    usuario.rol = nuevo_rol

    guardar_cambios()

    return usuario