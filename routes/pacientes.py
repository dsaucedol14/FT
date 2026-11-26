from datetime import date, timedelta

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required

from extensions import db
from forms import PacienteForm
from models import (
    AntecedenteNoPatologico,
    AntecedentePatologico,
    Cita,
    ENFERMEDADES_FIELDS,
    Paciente,
)

pacientes_bp = Blueprint("pacientes", __name__)


@pacientes_bp.route("/")
@login_required
def dashboard():
    hoy = date.today()
    citas_hoy = (
        Cita.query.filter_by(fecha=hoy)
        .filter(Cita.estado != "cancelada")
        .order_by(Cita.hora)
        .all()
    )
    proximas = (
        Cita.query.filter(Cita.fecha > hoy, Cita.fecha <= hoy + timedelta(days=7))
        .filter(Cita.estado == "agendada")
        .order_by(Cita.fecha, Cita.hora)
        .limit(8)
        .all()
    )
    recientes = Paciente.query.order_by(Paciente.fecha_alta.desc()).limit(5).all()
    return render_template(
        "dashboard.html",
        hoy=hoy,
        citas_hoy=citas_hoy,
        proximas=proximas,
        recientes=recientes,
        total_pacientes=Paciente.query.count(),
        pendientes_hoy=sum(1 for c in citas_hoy if c.estado == "agendada"),
    )


@pacientes_bp.route("/pacientes")
@login_required
def listar():
    q = request.args.get("q", "").strip()
    query = Paciente.query
    if q:
        query = query.filter(Paciente.nombre.ilike(f"%{q}%"))
    pacientes = query.order_by(Paciente.nombre).all()
    return render_template("pacientes/list.html", pacientes=pacientes, q=q, hoy=date.today())


def _guardar_antecedentes(paciente, form):
    for tipo in ("heredo", "personal"):
        nombre_tipo = "heredofamiliar" if tipo == "heredo" else "personal"
        antecedente = paciente.antecedente_por_tipo(nombre_tipo)
        if antecedente is None:
            antecedente = AntecedentePatologico(paciente=paciente, tipo=nombre_tipo)
            db.session.add(antecedente)
        for campo, _ in ENFERMEDADES_FIELDS:
            valor = getattr(form, f"{tipo}_{campo}").data
            setattr(antecedente, campo, valor)

    no_pat = paciente.antecedente_no_patologico
    if no_pat is None:
        no_pat = AntecedenteNoPatologico(paciente=paciente)
        db.session.add(no_pat)
    no_pat.alergias = form.alergias.data
    no_pat.tabaquismo = form.tabaquismo.data
    no_pat.alcoholismo = form.alcoholismo.data
    no_pat.tratamientos_farmacos = form.tratamientos_farmacos.data


def _cargar_antecedentes(paciente, form):
    for tipo, prefijo in (("heredofamiliar", "heredo"), ("personal", "personal")):
        antecedente = paciente.antecedente_por_tipo(tipo)
        if antecedente:
            for campo, _ in ENFERMEDADES_FIELDS:
                getattr(form, f"{prefijo}_{campo}").data = getattr(antecedente, campo)

    no_pat = paciente.antecedente_no_patologico
    if no_pat:
        form.alergias.data = no_pat.alergias
        form.tabaquismo.data = no_pat.tabaquismo
        form.alcoholismo.data = no_pat.alcoholismo
        form.tratamientos_farmacos.data = no_pat.tratamientos_farmacos


@pacientes_bp.route("/pacientes/nuevo", methods=["GET", "POST"])
@login_required
def nuevo():
    form = PacienteForm()
    if form.validate_on_submit():
        paciente = Paciente()
        _datos_generales_desde_form(paciente, form)
        db.session.add(paciente)
        _guardar_antecedentes(paciente, form)
        db.session.commit()
        flash(f"Paciente {paciente.nombre} registrado.", "success")
        return redirect(url_for("pacientes.detalle", paciente_id=paciente.id))

    return render_template("pacientes/form.html", form=form, paciente=None)


def _datos_generales_desde_form(paciente, form):
    paciente.no_expediente = form.no_expediente.data
    paciente.nombre = form.nombre.data
    paciente.fecha_nacimiento = form.fecha_nacimiento.data
    paciente.lugar_nacimiento = form.lugar_nacimiento.data
    paciente.sexo = form.sexo.data
    paciente.peso = form.peso.data
    paciente.ocupacion = form.ocupacion.data
    paciente.escolaridad = form.escolaridad.data
    paciente.estado_civil = form.estado_civil.data
    paciente.domicilio = form.domicilio.data
    paciente.telefono = form.telefono.data
    paciente.email = form.email.data
    paciente.contacto_emergencia_nombre = form.contacto_emergencia_nombre.data
    paciente.contacto_emergencia_telefono = form.contacto_emergencia_telefono.data
    paciente.rfc = form.rfc.data
    paciente.medico_tratante = form.medico_tratante.data
    paciente.diagnostico_bitacora = form.diagnostico_bitacora.data


@pacientes_bp.route("/pacientes/<int:paciente_id>")
@login_required
def detalle(paciente_id):
    paciente = db.get_or_404(Paciente, paciente_id)
    return render_template("pacientes/detail.html", paciente=paciente)


@pacientes_bp.route("/pacientes/<int:paciente_id>/editar", methods=["GET", "POST"])
@login_required
def editar(paciente_id):
    paciente = db.get_or_404(Paciente, paciente_id)
    form = PacienteForm(obj=paciente)

    if form.validate_on_submit():
        _datos_generales_desde_form(paciente, form)
        _guardar_antecedentes(paciente, form)
        db.session.commit()
        flash("Datos del paciente actualizados.", "success")
        return redirect(url_for("pacientes.detalle", paciente_id=paciente.id))

    if request.method == "GET":
        _cargar_antecedentes(paciente, form)

    return render_template("pacientes/form.html", form=form, paciente=paciente)
