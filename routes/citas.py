from datetime import date, datetime, timedelta

from flask import Blueprint, redirect, render_template, request, url_for
from flask_login import login_required

from extensions import db
from forms import CitaForm
from models import Cita, Paciente

citas_bp = Blueprint("citas", __name__)


def _parse_fecha(valor, default):
    if not valor:
        return default
    try:
        return datetime.strptime(valor, "%Y-%m-%d").date()
    except ValueError:
        return default


@citas_bp.route("/agenda")
@login_required
def agenda():
    dia = _parse_fecha(request.args.get("fecha"), date.today())
    citas_del_dia = (
        Cita.query.filter_by(fecha=dia).order_by(Cita.hora).all()
    )
    return render_template(
        "citas/agenda.html",
        citas=citas_del_dia,
        dia=dia,
        dia_anterior=dia - timedelta(days=1),
        dia_siguiente=dia + timedelta(days=1),
    )


@citas_bp.route("/pacientes/<int:paciente_id>/citas/nueva", methods=["GET", "POST"])
@login_required
def nueva(paciente_id):
    paciente = db.get_or_404(Paciente, paciente_id)
    form = CitaForm(fecha=date.today())

    if form.validate_on_submit():
        cita = Cita(paciente=paciente)
        form.populate_obj(cita)
        db.session.add(cita)
        db.session.commit()
        return redirect(url_for("citas.agenda", fecha=cita.fecha.isoformat()))

    return render_template("citas/form.html", form=form, paciente=paciente, cita=None)


@citas_bp.route("/citas/<int:cita_id>/editar", methods=["GET", "POST"])
@login_required
def editar(cita_id):
    cita = db.get_or_404(Cita, cita_id)
    form = CitaForm(obj=cita)

    if form.validate_on_submit():
        form.populate_obj(cita)
        db.session.commit()
        return redirect(url_for("citas.agenda", fecha=cita.fecha.isoformat()))

    return render_template("citas/form.html", form=form, paciente=cita.paciente, cita=cita)


@citas_bp.route("/citas/<int:cita_id>/cancelar", methods=["POST"])
@login_required
def cancelar(cita_id):
    cita = db.get_or_404(Cita, cita_id)
    cita.estado = "cancelada"
    db.session.commit()
    return redirect(url_for("citas.agenda", fecha=cita.fecha.isoformat()))
