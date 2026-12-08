from flask import Blueprint, flash, redirect, render_template, request, url_for

from app.services import evento_service
from app.services import inscripcion_service as servicio
from app.services import validaciones_inscripcion as val
from app.services.evento_service import ReglaNegocioError
from app.utils.auth import (ROLES_GESTION, rol_requerido, usuario_actual_id,
                            usuario_actual_rol, validar_csrf)
from app.services import consulta_service
from app.services import filtros_inscripciones
from app.services import filtros_consulta
from app.services import validaciones_evento as val_evento
from app.services import filtros_participantes

ROL_PARTICIPANTE = "Participante"

inscripciones_bp = Blueprint("inscripciones", __name__, url_prefix="/inscripciones")


@inscripciones_bp.before_request
def proteger_formularios():
    if request.method == "POST":
        validar_csrf()


# ---------------- Consultas y búsquedas ----------------

@inscripciones_bp.route("/disponibles")
@rol_requerido(ROL_PARTICIPANTE)
def disponibles():

    texto = request.args.get("q", "")
    desde = request.args.get("desde", "")
    hasta = request.args.get("hasta", "")
    disponibilidad = request.args.get("disponibilidad", "todos")
    orden = request.args.get("orden", "fecha")

    try:

        resultado = consulta_service.consultar_eventos(
            usuario_id=usuario_actual_id(),
            texto=texto,
            desde=desde,
            hasta=hasta,
            disponibilidad=disponibilidad,
            orden=orden
        )

    except consulta_service.ConsultaError as error:

        flash(str(error), "error")

        return redirect(
            url_for("inscripciones.disponibles")
        )

    return render_template(
        "inscripciones/disponibles.html",

        eventos=resultado["eventos"],
        ids_inscrito=resultado["ids_inscrito"],
        resumen=resultado["resumen"],
        total_resultados=resultado["total_resultados"],

        q=texto,
        desde=desde,
        hasta=hasta,
        disponibilidad=disponibilidad,
        orden=orden
    )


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



# INS-04
@inscripciones_bp.route("/mis-inscripciones")
@rol_requerido(ROL_PARTICIPANTE)
def mis_inscripciones():

    texto = request.args.get("q", "")
    estado = request.args.get("estado", "")
    estado_evento = request.args.get("estado_evento", "")
    desde = request.args.get("desde", "")
    hasta = request.args.get("hasta", "")
    orden = request.args.get("orden", "recientes")

    try:

        fecha_desde = filtros_consulta.convertir_fecha(desde)
        fecha_hasta = filtros_consulta.convertir_fecha(hasta)

    except ValueError as error:

        flash(str(error), "error")

        return redirect(
            url_for("inscripciones.mis_inscripciones")
        )

    errores = filtros_inscripciones.validar_filtros(
        fecha_desde,
        fecha_hasta,
        estado,
        estado_evento,
        orden
    )

    if errores:

        for error in errores:
            flash(error, "error")

        return redirect(
            url_for("inscripciones.mis_inscripciones")
        )

    todas = servicio.listar_mis_inscripciones(
        usuario_actual_id()
    )

    resumen = val.resumen_inscripciones(todas)

    completadas = sum(
        i.esta_activa
        and i.evento.estado == "Finalizado"
        for i in todas
    )

    inscripciones = filtros_inscripciones.aplicar_filtros(
        todas,
        texto=texto,
        estado=estado,
        estado_evento=estado_evento,
        desde=fecha_desde,
        hasta=fecha_hasta,
        orden=orden
    )

    return render_template(
        "inscripciones/mis_inscripciones.html",

        inscripciones=inscripciones,
        resumen=resumen,
        completadas=completadas,

        total_inscripciones=len(todas),
        total_resultados=len(inscripciones),

        estados=val.ESTADOS_INSCRIPCION,
        estados_evento=val_evento.ESTADOS,

        q=texto,
        estado_filtro=estado,
        estado_evento_filtro=estado_evento,
        desde=desde,
        hasta=hasta,
        orden=orden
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



# INS-06
@inscripciones_bp.route("/evento/<int:id_evento>/participantes")
@rol_requerido(*ROLES_GESTION)
def participantes(id_evento):

    evento = evento_service.obtener_evento_gestionable(
        id_evento,
        usuario_actual_id(),
        usuario_actual_rol()
    )

    texto = request.args.get("q", "")
    estado = request.args.get("estado", "")
    desde = request.args.get("desde", "")
    hasta = request.args.get("hasta", "")
    orden = request.args.get("orden", "recientes")

    try:

        fecha_desde = filtros_consulta.convertir_fecha(desde)
        fecha_hasta = filtros_consulta.convertir_fecha(hasta)

    except ValueError as error:

        flash(str(error), "error")

        return redirect(url_for(
            "inscripciones.participantes",
            id_evento=id_evento
        ))

    errores = filtros_participantes.validar_filtros(
        fecha_desde,
        fecha_hasta,
        estado,
        orden
    )

    if errores:

        for error in errores:
            flash(error, "error")

        return redirect(url_for(
            "inscripciones.participantes",
            id_evento=id_evento
        ))

    todas = servicio.listar_participantes(evento)

    resumen = val.resumen_inscripciones(todas)

    inscripciones = filtros_participantes.aplicar_filtros(
        todas,
        texto=texto,
        estado=estado,
        desde=fecha_desde,
        hasta=fecha_hasta,
        orden=orden
    )

    porcentaje = round(
        evento.inscritos / evento.capacidad * 100,
        1
    ) if evento.capacidad > 0 else 0

    return render_template(
        "inscripciones/participantes.html",

        evento=evento,
        inscripciones=inscripciones,
        resumen=resumen,

        porcentaje=porcentaje,
        total_participantes=len(todas),
        total_resultados=len(inscripciones),

        estados=val.ESTADOS_INSCRIPCION,

        q=texto,
        estado_filtro=estado,
        desde=desde,
        hasta=hasta,
        orden=orden
    )

