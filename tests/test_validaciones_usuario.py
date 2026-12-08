from app.services import validaciones_usuario as val


def test_nombre_valido():
    assert val.validar_nombre("Daniel Segura")


def test_nombre_invalido():
    assert not val.validar_nombre("")
    assert not val.validar_nombre("A")
    assert not val.validar_nombre(" ")


def test_correo_valido():
    assert val.validar_correo("usuario@correo.com")


def test_correo_invalido():
    assert not val.validar_correo("usuario")
    assert not val.validar_correo("usuario@")
    assert not val.validar_correo("")


def test_normalizar_correo():
    assert val.normalizar_correo(
        "  Usuario@Correo.COM  "
    ) == "usuario@correo.com"


def test_contrasena_valida():
    assert val.validar_contrasena("Prueba123")


def test_contrasena_invalida():
    assert not val.validar_contrasena("123")
    assert not val.validar_contrasena("")
    assert not val.validar_contrasena("a" * 129)


def test_registro_valido():
    errores = val.validar_registro(
        "Daniel Segura",
        "daniel@correo.com",
        "Prueba123",
        "Prueba123"
    )

    assert errores == []


def test_registro_campos_invalidos():
    errores = val.validar_registro(
        "",
        "correo_invalido",
        "123",
        "456"
    )

    assert len(errores) == 4


def test_contrasenas_diferentes():
    errores = val.validar_registro(
        "Daniel Segura",
        "daniel@correo.com",
        "Prueba123",
        "Prueba456"
    )

    assert "Las contraseñas no coinciden." in errores


def test_perfil_valido():
    errores = val.validar_perfil(
        "Daniel Segura",
        "daniel@correo.com"
    )

    assert errores == []


def test_perfil_invalido():
    errores = val.validar_perfil("", "correo_invalido")

    assert len(errores) == 2


def test_roles_validos():
    assert val.validar_rol("Administrador")
    assert val.validar_rol("Organizador")
    assert val.validar_rol("Participante")


def test_rol_invalido():
    assert not val.validar_rol("SuperUsuario")
    assert not val.validar_rol("")