from datetime import date

from flask import Blueprint, redirect, render_template, url_for
from flask_login import login_required

from extensions import db
from forms import HistoriaClinicaForm
from models import HistoriaClinica, Paciente

historia_bp = Blueprint("historia_clinica", __name__)


@historia_bp.route("/pacientes/<int:paciente_id>/historia/nueva", methods=["GET", "POST"])
@login_required
def nueva(paciente_id):
    paciente = db.get_or_404(Paciente, paciente_id)
    form = HistoriaClinicaForm(fecha=date.today())

    if form.validate_on_submit():
        historia = HistoriaClinica(paciente=paciente)
        form.populate_obj(historia)
        db.session.add(historia)
        db.session.commit()
        return redirect(url_for("pacientes.detalle", paciente_id=paciente.id))

    return render_template("historia_clinica/form.html", form=form, paciente=paciente, historia=None)


@historia_bp.route("/historia/<int:historia_id>/editar", methods=["GET", "POST"])
@login_required
def editar(historia_id):
    historia = db.get_or_404(HistoriaClinica, historia_id)
    form = HistoriaClinicaForm(obj=historia)

    if form.validate_on_submit():
        form.populate_obj(historia)
        db.session.commit()
        return redirect(url_for("pacientes.detalle", paciente_id=historia.paciente_id))

    return render_template(
        "historia_clinica/form.html", form=form, paciente=historia.paciente, historia=historia
    )
