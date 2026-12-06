from flask import Blueprint, flash, redirect, render_template, request, url_for

from app.services import evento_service
from app.services import inscripcion_service as servicio
from app.services import validaciones_inscripcion as val
from app.services.evento_service import ReglaNegocioError
from app.utils.auth import (ROLES_GESTION, rol_requerido, usuario_actual_id,
                            usuario_actual_rol, validar_csrf)

ROL_PARTICIPANTE = "Participante"

inscripciones_bp = Blueprint("inscripciones", __name__, url_prefix="/inscripciones")


@inscripciones_bp.before_request
def proteger_formularios():
    if request.method == "POST":
        validar_csrf()


# Catálogo mínimo para que el participante llegue a inscribirse -------------
@inscripciones_bp.route("/disponibles")
@rol_requerido(ROL_PARTICIPANTE)
def disponibles():
    eventos, ids_inscrito = servicio.listar_eventos_disponibles(usuario_actual_id())
    return render_template("inscripciones/disponibles.html",
                           eventos=eventos, ids_inscrito=ids_inscrito)


# INS-01 / INS-02 / INS-03 ---------------------------------------------------
@inscripciones_bp.route("/evento/<int:id_evento>/inscribirse", methods=["POST"])
@rol_requerido(ROL_PARTICIPANTE)
def inscribirse(id_evento):
    try:
        servicio.inscribir(usuario_actual_id(), id_evento)
    except ReglaNegocioError as error:
        flash(str(error), "error")
        return redirect(url_for("eventos.detalle", id_evento=id_evento))
    flash("¡Inscripción realizada! Su espacio quedó reservado.", "exito")
    return redirect(url_for("inscripciones.mis_inscripciones"))


# INS-04 ---------------------------------------------------------------------
@inscripciones_bp.route("/mis-inscripciones")
@rol_requerido(ROL_PARTICIPANTE)
def mis_inscripciones():
    texto = request.args.get("q", "")
    estado = request.args.get("estado", "")
    inscripciones = servicio.listar_mis_inscripciones(
        usuario_actual_id(), texto, estado
    )
    return render_template(
        "inscripciones/mis_inscripciones.html",
        inscripciones=inscripciones,
        resumen=val.resumen_inscripciones(inscripciones),
        estados=val.ESTADOS_INSCRIPCION,
        q=texto,
        estado_filtro=estado,
    )


# INS-05 ---------------------------------------------------------------------
@inscripciones_bp.route("/<int:id_inscripcion>/cancelar", methods=["POST"])
@rol_requerido(ROL_PARTICIPANTE)
def cancelar(id_inscripcion):
    try:
        servicio.cancelar_inscripcion(id_inscripcion, usuario_actual_id())
    except ReglaNegocioError as error:
        flash(str(error), "error")
    else:
        flash("Inscripción cancelada. El cupo quedó disponible.", "exito")
    return redirect(url_for("inscripciones.mis_inscripciones"))


# INS-06 ---------------------------------------------------------------------
@inscripciones_bp.route("/evento/<int:id_evento>/participantes")
@rol_requerido(*ROLES_GESTION)
def participantes(id_evento):
    evento = evento_service.obtener_evento_gestionable(
        id_evento, usuario_actual_id(), usuario_actual_rol()
    )
    texto = request.args.get("q", "")
    estado = request.args.get("estado", "")
    inscripciones = servicio.listar_participantes(evento, texto, estado)
    return render_template(
        "inscripciones/participantes.html",
        evento=evento,
        inscripciones=inscripciones,
        resumen=val.resumen_inscripciones(evento.inscripciones),
        estados=val.ESTADOS_INSCRIPCION,
        q=texto,
        estado_filtro=estado,
    )
