from flask import (Blueprint, flash, redirect, render_template, request,
                   url_for)

from app.services import evento_service as servicio
from app.services import validaciones_evento as val
from app.services.evento_service import ReglaNegocioError
from app.utils.auth import (ROLES_GESTION, login_requerido, rol_requerido,
                            usuario_actual_id, usuario_actual_rol,
                            validar_csrf)
from app.services import filtros_gestion
from app.services import filtros_consulta

eventos_bp = Blueprint("eventos", __name__, url_prefix="/eventos")


@eventos_bp.before_request
def proteger_formularios():
    if request.method == "POST":
        validar_csrf()


@eventos_bp.app_template_filter("fecha_hora")
def filtro_fecha_hora(valor):
    return valor.strftime(val.FORMATO_VISTA) if valor else ""



# EV-02
@eventos_bp.route("/")
@rol_requerido(*ROLES_GESTION)
def lista():

    texto = request.args.get("q", "")

    estado = request.args.get("estado", "")

    desde = request.args.get("desde", "")

    hasta = request.args.get("hasta", "")

    disponibilidad = request.args.get(
        "disponibilidad",
        "todos"
    )

    orden = request.args.get(
        "orden",
        "recientes"
    )


    try:

        fecha_desde = filtros_consulta.convertir_fecha(
            desde
        )

        fecha_hasta = filtros_consulta.convertir_fecha(
            hasta
        )

    except ValueError as error:

        flash(str(error), "error")

        return redirect(
            url_for("eventos.lista")
        )


    errores = filtros_gestion.validar_filtros_gestion(

        fecha_desde,

        fecha_hasta,

        estado,

        disponibilidad,

        orden

    )


    if errores:

        for error in errores:

            flash(error, "error")

        return redirect(
            url_for("eventos.lista")
        )


    todos_eventos = servicio.listar_eventos(

        usuario_actual_id(),

        usuario_actual_rol()

    )


    resumen = val.resumen_por_estado(
        todos_eventos
    )


    eventos = filtros_gestion.aplicar_filtros_gestion(

        todos_eventos,

        texto=texto,

        estado=estado,

        desde=fecha_desde,

        hasta=fecha_hasta,

        disponibilidad=disponibilidad,

        orden=orden

    )


    return render_template(

        "eventos/lista.html",

        eventos=eventos,

        resumen=resumen,

        total_eventos=len(todos_eventos),

        total_resultados=len(eventos),

        estados=val.ESTADOS,

        q=texto,

        estado_filtro=estado,

        desde=desde,

        hasta=hasta,

        disponibilidad=disponibilidad,

        orden=orden

    )



# EV-01
@eventos_bp.route("/nuevo", methods=["GET", "POST"])
@rol_requerido(*ROLES_GESTION)
def nuevo():
    errores = []
    valores = {}
    if request.method == "POST":
        valores = request.form
        datos, errores = val.validar_datos_evento(request.form)
        if not errores:
            evento = servicio.crear_evento(datos, usuario_actual_id())
            flash("Evento creado y publicado correctamente.", "exito")
            return redirect(url_for("eventos.detalle", id_evento=evento.id_evento))
    return render_template("eventos/formulario.html", modo="crear",
                           valores=valores, errores=errores)


# EV-06
@eventos_bp.route("/<int:id_evento>")
@login_requerido
def detalle(id_evento):
    evento = servicio.obtener_evento(id_evento)
    es_gestor = servicio.puede_gestionar(
        evento, usuario_actual_id(), usuario_actual_rol()
    )
    return render_template("eventos/detalle.html", evento=evento,
                           es_gestor=es_gestor)


# EV-03
@eventos_bp.route("/<int:id_evento>/editar", methods=["GET", "POST"])
@rol_requerido(*ROLES_GESTION)
def editar(id_evento):
    evento = servicio.obtener_evento_gestionable(
        id_evento, usuario_actual_id(), usuario_actual_rol()
    )
    if evento.estado == val.ESTADO_FINALIZADO:
        flash("Un evento finalizado no se puede modificar.", "error")
        return redirect(url_for("eventos.detalle", id_evento=id_evento))

    errores = []
    if request.method == "POST":
        valores = request.form
        datos, errores = val.validar_datos_evento(
            request.form,
            minimo_capacidad=evento.inscritos,
            fecha_inicio_actual=evento.fecha_inicio,
        )
        if not errores:
            try:
                servicio.modificar_evento(evento, datos)
            except ReglaNegocioError as error:
                errores.append(str(error))
            else:
                flash("Evento actualizado correctamente.", "exito")
                return redirect(url_for("eventos.detalle", id_evento=id_evento))
    else:
        valores = servicio.evento_a_formulario(evento)

    return render_template("eventos/formulario.html", modo="editar",
                           evento=evento, valores=valores, errores=errores)


# EV-05
@eventos_bp.route("/<int:id_evento>/estado", methods=["POST"])
@rol_requerido(*ROLES_GESTION)
def estado(id_evento):
    evento = servicio.obtener_evento_gestionable(
        id_evento, usuario_actual_id(), usuario_actual_rol()
    )
    nuevo_estado = request.form.get("estado", "")
    try:
        servicio.cambiar_estado(evento, nuevo_estado)
    except ReglaNegocioError as error:
        flash(str(error), "error")
    else:
        flash(f"El evento ahora está «{nuevo_estado}».", "exito")
    return redirect(request.referrer or url_for("eventos.detalle", id_evento=id_evento))


# EV-04
@eventos_bp.route("/<int:id_evento>/eliminar", methods=["POST"])
@rol_requerido(*ROLES_GESTION)
def eliminar(id_evento):
    evento = servicio.obtener_evento_gestionable(
        id_evento, usuario_actual_id(), usuario_actual_rol()
    )
    try:
        servicio.eliminar_evento(evento)
    except ReglaNegocioError as error:
        flash(str(error), "error")
        return redirect(url_for("eventos.detalle", id_evento=id_evento))
    flash("Evento eliminado correctamente.", "exito")
    return redirect(url_for("eventos.lista"))
