from datetime import date, datetime, timedelta

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required
from sqlalchemy import func

from extensions import db
from formato import ESTADOS_CITA, destino_seguro
from forms import CitaConPacienteForm, CitaForm
from models import CITA_ESTADOS, Cita, Paciente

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
    lunes = dia - timedelta(days=dia.weekday())
    semana = [lunes + timedelta(days=i) for i in range(7)]
    conteos = dict(
        db.session.query(Cita.fecha, func.count(Cita.id))
        .filter(Cita.fecha.between(semana[0], semana[-1]), Cita.estado != "cancelada")
        .group_by(Cita.fecha)
        .all()
    )
    citas_del_dia = Cita.query.filter_by(fecha=dia).order_by(Cita.hora).all()
    return render_template(
        "citas/agenda.html",
        citas=citas_del_dia,
        dia=dia,
        hoy=date.today(),
        semana=semana,
        conteos=conteos,
        semana_anterior=lunes - timedelta(days=7),
        semana_siguiente=lunes + timedelta(days=7),
    )


def _guardar_nueva(cita, form):
    form.populate_obj(cita)
    db.session.add(cita)
    db.session.commit()
    flash(f"Cita agendada para el {cita.fecha.day}/{cita.fecha.month} a las {cita.hora.strftime('%H:%M')}.", "success")
    return redirect(url_for("citas.agenda", fecha=cita.fecha.isoformat()))


@citas_bp.route("/citas/nueva", methods=["GET", "POST"])
@login_required
def nueva_general():
    pacientes = Paciente.query.order_by(Paciente.nombre).all()
    if not pacientes:
        flash("Primero registra un paciente para poder agendarle una cita.", "info")
        return redirect(url_for("pacientes.nuevo"))

    form = CitaConPacienteForm(fecha=_parse_fecha(request.args.get("fecha"), date.today()))
    form.paciente_id.choices = [(0, "Selecciona un paciente…")] + [(p.id, p.nombre) for p in pacientes]

    if form.validate_on_submit():
        return _guardar_nueva(Cita(), form)

    return render_template("citas/form.html", form=form, paciente=None, cita=None)


@citas_bp.route("/pacientes/<int:paciente_id>/citas/nueva", methods=["GET", "POST"])
@login_required
def nueva(paciente_id):
    paciente = db.get_or_404(Paciente, paciente_id)
    form = CitaForm(fecha=date.today())

    if form.validate_on_submit():
        return _guardar_nueva(Cita(paciente=paciente), form)

    return render_template("citas/form.html", form=form, paciente=paciente, cita=None)


@citas_bp.route("/citas/<int:cita_id>/editar", methods=["GET", "POST"])
@login_required
def editar(cita_id):
    cita = db.get_or_404(Cita, cita_id)
    form = CitaForm(obj=cita)

    if form.validate_on_submit():
        form.populate_obj(cita)
        db.session.commit()
        flash("Cita actualizada.", "success")
        return redirect(url_for("citas.agenda", fecha=cita.fecha.isoformat()))

    return render_template("citas/form.html", form=form, paciente=cita.paciente, cita=cita)


@citas_bp.route("/citas/<int:cita_id>/estado", methods=["POST"])
@login_required
def cambiar_estado(cita_id):
    cita = db.get_or_404(Cita, cita_id)
    estado = request.form.get("estado")
    if estado in CITA_ESTADOS:
        cita.estado = estado
        db.session.commit()
        flash(f"{cita.paciente.nombre}: cita marcada como «{ESTADOS_CITA[estado]}».", "success")
    destino = destino_seguro(
        request.form.get("next"), url_for("citas.agenda", fecha=cita.fecha.isoformat())
    )
    return redirect(destino)
