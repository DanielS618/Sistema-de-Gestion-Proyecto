from flask import Blueprint, render_template, request

from app.services import calculos_reporte as calc
from app.services import reporte_service as servicio
from app.services import validaciones_evento as val
from app.utils.auth import (ROLES_GESTION, rol_requerido, usuario_actual_id,
                            usuario_actual_rol)

reportes_bp = Blueprint("reportes", __name__, url_prefix="/reportes")


# REP-04 -------------------------------------------------------------------
@reportes_bp.route("/")
@rol_requerido(*ROLES_GESTION)
def resumen():
    resumen_general, destacados = servicio.datos_resumen(
        usuario_actual_id(), usuario_actual_rol()
    )
    return render_template("reportes/resumen.html",
                           resumen=resumen_general, destacados=destacados)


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
