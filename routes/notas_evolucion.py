from datetime import date

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required
from sqlalchemy import func

import archivos
from extensions import db
from forms import NotaEvolucionForm
from models import NotaEvolucion, Paciente

notas_bp = Blueprint("notas_evolucion", __name__)


@notas_bp.route("/pacientes/<int:paciente_id>/notas/nueva", methods=["GET", "POST"])
@login_required
def nueva(paciente_id):
    paciente = db.get_or_404(Paciente, paciente_id)
    ultimo = db.session.query(func.max(NotaEvolucion.numero_sesion)).filter_by(
        paciente_id=paciente.id
    ).scalar() or 0

    form = NotaEvolucionForm(numero_sesion=ultimo + 1, fecha=date.today())

    if form.validate_on_submit():
        nota = NotaEvolucion(paciente=paciente)
        form.populate_obj(nota)
        nota.escala_dolor = int(form.escala_dolor.data)
        db.session.add(nota)
        db.session.flush()
        guardados, errores = archivos.guardar_varios(
            request.files.getlist("fotos"), paciente, "foto", nota=nota
        )
        db.session.add_all(guardados)
        for e in errores:
            flash(e, "error")
        db.session.commit()
        flash(f"Nota de la sesión {nota.numero_sesion} guardada.", "success")
        return redirect(url_for("pacientes.detalle", paciente_id=paciente.id, _anchor="evolucion"))

    ultima_nota = paciente.notas_evolucion[-1] if paciente.notas_evolucion else None
    return render_template(
        "notas_evolucion/form.html", form=form, paciente=paciente, ultima_nota=ultima_nota
    )
