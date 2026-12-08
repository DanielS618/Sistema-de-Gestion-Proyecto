import re

ROLES_VALIDOS = (
    "Administrador",
    "Organizador",
    "Participante"
)


def normalizar_correo(correo):
    return correo.strip().lower()


def validar_nombre(nombre):
    nombre = nombre.strip()
    return 2 <= len(nombre) <= 100


def validar_correo(correo):
    correo = normalizar_correo(correo)
    patron = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

    return (
        len(correo) <= 150
        and re.fullmatch(patron, correo) is not None
    )


def validar_contrasena(contrasena):
    return 8 <= len(contrasena) <= 128


def validar_rol(rol):
    return rol in ROLES_VALIDOS


def validar_registro(nombre, correo, contrasena, confirmacion):
    errores = []

    if not validar_nombre(nombre):
        errores.append(
            "El nombre debe contener entre 2 y 100 caracteres."
        )

    if not validar_correo(correo):
        errores.append("El correo electrónico no es válido.")

    if not validar_contrasena(contrasena):
        errores.append(
            "La contraseña debe contener entre 8 y 128 caracteres."
        )

    if contrasena != confirmacion:
        errores.append("Las contraseñas no coinciden.")

    return errores


def validar_perfil(nombre, correo):
    errores = []

    if not validar_nombre(nombre):
        errores.append(
            "El nombre debe contener entre 2 y 100 caracteres."
        )

    if not validar_correo(correo):
        errores.append("El correo electrónico no es válido.")

    return errores