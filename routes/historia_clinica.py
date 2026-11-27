from datetime import date

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required

import archivos
from extensions import db
from forms import HistoriaClinicaForm
from models import HistoriaClinica, Paciente

historia_bp = Blueprint("historia_clinica", __name__)


def _guardar_fotos(historia):
    guardados, errores = archivos.guardar_varios(
        request.files.getlist("fotos"), historia.paciente, "foto", historia=historia
    )
    db.session.add_all(guardados)
    for e in errores:
        flash(e, "error")


@historia_bp.route("/pacientes/<int:paciente_id>/historia/nueva", methods=["GET", "POST"])
@login_required
def nueva(paciente_id):
    paciente = db.get_or_404(Paciente, paciente_id)
    form = HistoriaClinicaForm(fecha=date.today())

    if form.validate_on_submit():
        historia = HistoriaClinica(paciente=paciente)
        form.populate_obj(historia)
        db.session.add(historia)
        db.session.flush()
        _guardar_fotos(historia)
        db.session.commit()
        flash("Valoración guardada.", "success")
        return redirect(url_for("pacientes.detalle", paciente_id=paciente.id, _anchor="valoraciones"))

    return render_template("historia_clinica/form.html", form=form, paciente=paciente, historia=None)


@historia_bp.route("/historia/<int:historia_id>/editar", methods=["GET", "POST"])
@login_required
def editar(historia_id):
    historia = db.get_or_404(HistoriaClinica, historia_id)
    form = HistoriaClinicaForm(obj=historia)

    if form.validate_on_submit():
        form.populate_obj(historia)
        _guardar_fotos(historia)
        db.session.commit()
        flash("Valoración actualizada.", "success")
        return redirect(url_for("pacientes.detalle", paciente_id=historia.paciente_id, _anchor="valoraciones"))

    return render_template(
        "historia_clinica/form.html", form=form, paciente=historia.paciente, historia=historia
    )
