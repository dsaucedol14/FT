from datetime import date

from flask import Blueprint, abort, flash, redirect, request, send_file, url_for
from flask_login import login_required

import archivos
from extensions import db
from formato import destino_seguro
from models import Archivo, HistoriaClinica, NotaEvolucion, Paciente

archivos_bp = Blueprint("archivos", __name__)


def avisar(guardados, errores, que="foto"):
    for e in errores:
        flash(e, "error")
    if guardados:
        n = len(guardados)
        flash(f"{n} {que}{'s' if n != 1 else ''} guardad{'a' if que == 'foto' else 'o'}{'s' if n != 1 else ''}.", "success")


@archivos_bp.route("/archivos/<int:archivo_id>")
@login_required
def ver(archivo_id):
    archivo = db.get_or_404(Archivo, archivo_id)
    descargar = request.args.get("descargar") == "1"
    respuesta = send_file(
        archivos.ruta_de(archivo),
        mimetype=archivo.mime,
        as_attachment=descargar,
        download_name=archivo.nombre_original or archivo.nombre_guardado,
        max_age=0,
    )
    respuesta.headers["X-Content-Type-Options"] = "nosniff"
    respuesta.headers["Cache-Control"] = "private, no-store"
    return respuesta


@archivos_bp.route("/archivos/<int:archivo_id>/miniatura")
@login_required
def miniatura(archivo_id):
    archivo = db.get_or_404(Archivo, archivo_id)
    if not archivo.con_miniatura:
        abort(404)
    respuesta = send_file(archivos.ruta_de(archivo, miniatura=True), mimetype="image/jpeg", max_age=0)
    respuesta.headers["X-Content-Type-Options"] = "nosniff"
    respuesta.headers["Cache-Control"] = "private, max-age=3600"
    return respuesta


@archivos_bp.route("/archivos/<int:archivo_id>/eliminar", methods=["POST"])
@login_required
def eliminar(archivo_id):
    archivo = db.get_or_404(Archivo, archivo_id)
    destino = destino_seguro(
        request.form.get("next"), url_for("pacientes.detalle", paciente_id=archivo.paciente_id)
    )
    archivos.borrar_del_disco(archivo)
    db.session.delete(archivo)
    db.session.commit()
    flash("Estudio eliminado." if archivo.categoria == "estudio" else "Foto eliminada.", "success")
    return redirect(destino)


@archivos_bp.route("/historia/<int:historia_id>/fotos", methods=["POST"])
@login_required
def fotos_historia(historia_id):
    historia = db.get_or_404(HistoriaClinica, historia_id)
    guardados, errores = archivos.guardar_varios(
        request.files.getlist("fotos"), historia.paciente, "foto", historia=historia
    )
    db.session.add_all(guardados)
    db.session.commit()
    avisar(guardados, errores)
    return redirect(url_for("pacientes.detalle", paciente_id=historia.paciente_id, _anchor="valoraciones"))


@archivos_bp.route("/notas/<int:nota_id>/fotos", methods=["POST"])
@login_required
def fotos_nota(nota_id):
    nota = db.get_or_404(NotaEvolucion, nota_id)
    guardados, errores = archivos.guardar_varios(
        request.files.getlist("fotos"), nota.paciente, "foto", nota=nota
    )
    db.session.add_all(guardados)
    db.session.commit()
    avisar(guardados, errores)
    return redirect(url_for("pacientes.detalle", paciente_id=nota.paciente_id, _anchor="evolucion"))


@archivos_bp.route("/pacientes/<int:paciente_id>/estudios", methods=["POST"])
@login_required
def subir_estudios(paciente_id):
    paciente = db.get_or_404(Paciente, paciente_id)
    try:
        fecha = date.fromisoformat(request.form.get("fecha_estudio", ""))
    except ValueError:
        fecha = None
    lista = request.files.getlist("estudios")
    if not any(fs.filename for fs in lista):
        flash("Elige al menos un archivo del estudio.", "error")
    else:
        guardados, errores = archivos.guardar_varios(
            lista, paciente, "estudio",
            descripcion=request.form.get("descripcion"), fecha_estudio=fecha,
        )
        db.session.add_all(guardados)
        db.session.commit()
        avisar(guardados, errores, que="archivo")
    return redirect(url_for("pacientes.detalle", paciente_id=paciente.id, _anchor="estudios"))
