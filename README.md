# Sistema de Gestión de Eventos

Sistema web desarrollado en Python con Flask y SQL Server para administrar eventos, usuarios e inscripciones.

## Tecnologías

- Python 3.14
- Flask
- Flask-SQLAlchemy
- SQL Server
- PyODBC (ODBC Driver 17)
- HTML, CSS y JavaScript

## Requisitos

- Python 3.14
- SQL Server
- ODBC Driver 17 for SQL Server
- Git

## Instalación

1. Clonar el repositorio.
2. Crear un entorno virtual:

   `py -3.14 -m venv venv`

3. Activar el entorno virtual en PowerShell:

   `.\venv\Scripts\Activate.ps1`

4. Instalar las dependencias:

   `pip install -r requirements.txt`

5. Crear la base de datos ejecutando `scripts/database.sql` en SQL Server Management Studio.

6. Copiar `.env.example` a `.env` y configurar las variables de entorno.

7. Iniciar la aplicación:

   `python run.py`

8. Acceder a `http://127.0.0.1:5000`.

## Estructura

- `app/database/models/`: modelos de SQLAlchemy.
- `app/templates/`: páginas HTML.
- `app/static/`: archivos CSS y JavaScript.
- `scripts/`: scripts de base de datos.
- `run.py`: punto de entrada de la aplicación.

## Módulos

1. Usuarios y autenticación.
2. Gestión de eventos.
3. Inscripciones.
4. Consultas y búsquedas.
5. Reportes.

## Estado del proyecto

Infraestructura inicial configurada y conexión con SQL Server verificada.

Proyecto académico desarrollado para el curso de Paradigmas de Programación.