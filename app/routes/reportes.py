from flask import (
    Blueprint,
    render_template,
    request,
    flash,
    redirect,
    url_for
)

from app.services import calculos_reporte as calc
from app.services import reporte_service as servicio
from app.services import validaciones_evento as val
from app.utils.auth import (ROLES_GESTION, rol_requerido, usuario_actual_id,
                            usuario_actual_rol)
from app.services import filtros_reportes
from app.services import filtros_consulta

reportes_bp = Blueprint("reportes", __name__, url_prefix="/reportes")



# REP-04
@reportes_bp.route("/")
@rol_requerido(*ROLES_GESTION)
def resumen():

    texto = request.args.get("q", "")
    estado = request.args.get("estado", "")
    desde = request.args.get("desde", "")
    hasta = request.args.get("hasta", "")
    orden = request.args.get("orden", "fecha")

    try:

        fecha_desde = filtros_consulta.convertir_fecha(desde)
        fecha_hasta = filtros_consulta.convertir_fecha(hasta)

    except ValueError as error:

        flash(str(error), "error")

        return redirect(
            url_for("reportes.resumen")
        )

    errores = filtros_reportes.validar_filtros(
        fecha_desde,
        fecha_hasta,
        estado,
        orden
    )

    if errores:

        for error in errores:
            flash(error, "error")

        return redirect(
            url_for("reportes.resumen")
        )

    usuario_id = usuario_actual_id()
    rol = usuario_actual_rol()

    todas = servicio.obtener_filas(
        usuario_id,
        rol
    )

    filas = filtros_reportes.aplicar_filtros(
        todas,
        texto=texto,
        estado=estado,
        desde=fecha_desde,
        hasta=fecha_hasta,
        orden=orden
    )

    ids_eventos = list(map(
        lambda f: f.id_evento,
        filas
    ))

    participantes = servicio.contar_participantes_unicos(
        usuario_id,
        rol,
        ids_eventos=ids_eventos
    )

    resumen_general = calc.resumen_general(
        filas,
        participantes
    )

    destacados = filtros_reportes.obtener_destacados(
        filas
    )

    graficos = filtros_reportes.preparar_graficos(
        filas,
        resumen_general
    )

    return render_template(
        "reportes/resumen.html",

        resumen=resumen_general,
        destacados=destacados,
        graficos=graficos,
        filas=filas,

        total_eventos=len(todas),
        total_resultados=len(filas),

        estados=val.ESTADOS,
        criterios=calc.CRITERIOS_ORDEN,

        q=texto,
        estado_filtro=estado,
        desde=desde,
        hasta=hasta,
        orden=orden
    )



# REP-01 y REP-02 ----------------------------------------------------------
@reportes_bp.route("/ocupacion")
@rol_requerido(*ROLES_GESTION)
def ocupacion():
    texto = request.args.get("q", "")
    estado = request.args.get("estado", "")
    orden = request.args.get("orden", "fecha")
    if orden not in calc.CRITERIOS_ORDEN:
        orden = "fecha"

    filas = servicio.obtener_filas(usuario_actual_id(), usuario_actual_rol())
    filas = calc.ordenar_filas(calc.filtrar_filas(filas, texto, estado), orden)

    return render_template(
        "reportes/ocupacion.html",
        filas=filas,
        estados=val.ESTADOS,
        criterios=calc.CRITERIOS_ORDEN,
        q=texto, estado_filtro=estado, orden=orden,
    )


# REP-03 -------------------------------------------------------------------
@reportes_bp.route("/completos")
@rol_requerido(*ROLES_GESTION)
def completos():
    estado = request.args.get("estado", "")
    filas = servicio.obtener_filas(usuario_actual_id(), usuario_actual_rol())
    filas = calc.ordenar_filas(
        calc.eventos_completos(calc.filtrar_filas(filas, estado=estado)), "fecha"
    )
    return render_template("reportes/completos.html", filas=filas,
                           estados=val.ESTADOS, estado_filtro=estado)
