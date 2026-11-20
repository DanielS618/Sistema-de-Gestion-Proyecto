/*===Creacion de la base===*/

IF DB_ID(N'SistemaGestionEventos') IS NULL
BEGIN
    CREATE DATABASE SistemaGestionEventos;
END;
GO

USE SistemaGestionEventos;
GO

SELECT DB_NAME() AS BaseDeDatosActual;

USE SistemaGestionEventos;
GO
-------------------------------------------------------


-- TABLA 1: USUARIOS
CREATE TABLE Usuarios (
    id_usuario INT IDENTITY(1,1) PRIMARY KEY,
    nombre NVARCHAR(100) NOT NULL,
    correo NVARCHAR(150) NOT NULL UNIQUE,
    contrasena_hash NVARCHAR(255) NOT NULL,
    rol NVARCHAR(20) NOT NULL DEFAULT 'Participante',
    fecha_registro DATETIME2 NOT NULL DEFAULT SYSDATETIME(),

    CONSTRAINT CK_Usuarios_Rol
        CHECK (rol IN ('Administrador', 'Organizador', 'Participante'))
);
GO

-- TABLA 2: EVENTOS
CREATE TABLE Eventos (
    id_evento INT IDENTITY(1,1) PRIMARY KEY,
    titulo NVARCHAR(150) NOT NULL,
    descripcion NVARCHAR(MAX),
    fecha_inicio DATETIME2 NOT NULL,
    fecha_fin DATETIME2 NOT NULL,
    ubicacion NVARCHAR(200) NOT NULL,
    capacidad INT NOT NULL,
    estado NVARCHAR(20) NOT NULL DEFAULT 'Publicado',
    organizador_id INT NOT NULL,
    fecha_creacion DATETIME2 NOT NULL DEFAULT SYSDATETIME(),

    CONSTRAINT FK_Eventos_Usuarios
        FOREIGN KEY (organizador_id)
        REFERENCES Usuarios(id_usuario),

    CONSTRAINT CK_Eventos_Capacidad
        CHECK (capacidad > 0),

    CONSTRAINT CK_Eventos_Fechas
        CHECK (fecha_fin > fecha_inicio),

    CONSTRAINT CK_Eventos_Estado
        CHECK (estado IN ('Publicado', 'Cancelado', 'Finalizado'))
);
GO

-- TABLA 3: INSCRIPCIONES
CREATE TABLE Inscripciones (
    id_inscripcion INT IDENTITY(1,1) PRIMARY KEY,
    usuario_id INT NOT NULL,
    evento_id INT NOT NULL,
    fecha_inscripcion DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
    estado NVARCHAR(20) NOT NULL DEFAULT 'Activa',

    CONSTRAINT FK_Inscripciones_Usuarios
        FOREIGN KEY (usuario_id)
        REFERENCES Usuarios(id_usuario),

    CONSTRAINT FK_Inscripciones_Eventos
        FOREIGN KEY (evento_id)
        REFERENCES Eventos(id_evento),

    CONSTRAINT UQ_Inscripciones_Usuario_Evento
        UNIQUE (usuario_id, evento_id),

    CONSTRAINT CK_Inscripciones_Estado
        CHECK (estado IN ('Activa', 'Cancelada'))
);
GO
-----------------------------
/*===Confirmar que se crearon las tablas===*/
USE SistemaGestionEventos;
GO

SELECT
    TABLE_NAME AS NombreTabla
FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_TYPE = 'BASE TABLE'
ORDER BY TABLE_NAME;