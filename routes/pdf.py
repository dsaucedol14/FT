import io
from datetime import date

from flask import Blueprint, current_app, render_template, request
from flask_login import login_required
from xhtml2pdf import pisa

from extensions import db
from models import Consentimiento, HistoriaClinica, Paciente

pdf_bp = Blueprint("pdf", __name__)


def _clinica_ctx():
    c = current_app.config
    return {
        "clinica_terapeuta": c["CLINICA_TERAPEUTA"],
        "clinica_cedula": c["CLINICA_CEDULA"],
        "clinica_cert_kinesiotape": c["CLINICA_CERT_KINESIOTAPE"],
        "clinica_cert_osteopatia": c["CLINICA_CERT_OSTEOPATIA"],
    }


def _pdf_response(html_string, filename):
    buffer = io.BytesIO()
    resultado = pisa.CreatePDF(src=html_string, dest=buffer, encoding="utf-8")
    if resultado.err:
        raise RuntimeError(f"Error generando el PDF '{filename}'")
    return (
        buffer.getvalue(),
        200,
        {
            "Content-Type": "application/pdf",
            "Content-Disposition": f'inline; filename="{filename}"',
        },
    )


@pdf_bp.route("/pacientes/<int:paciente_id>/pdf/consentimiento")
@login_required
def consentimiento(paciente_id):
    paciente = db.get_or_404(Paciente, paciente_id)
    acepta = request.args.get("acepta_fotos_video") == "1"

    registro = Consentimiento(paciente=paciente, fecha=date.today(), acepta_fotos_video=acepta)
    db.session.add(registro)
    db.session.commit()

    html = render_template(
        "pdf/consentimiento.html", paciente=paciente, registro=registro, **_clinica_ctx()
    )
    return _pdf_response(html, f"consentimiento_{paciente.nombre}.pdf")


@pdf_bp.route("/historia/<int:historia_id>/pdf")
@login_required
def historia_clinica(historia_id):
    historia = db.get_or_404(HistoriaClinica, historia_id)
    paciente = historia.paciente
    heredo = paciente.antecedente_por_tipo("heredofamiliar")
    personal = paciente.antecedente_por_tipo("personal")
    no_pat = paciente.antecedente_no_patologico

    html = render_template(
        "pdf/historia_clinica.html",
        paciente=paciente,
        historia=historia,
        heredo=heredo,
        personal=personal,
        no_pat=no_pat,
        notas=paciente.notas_evolucion,
        **_clinica_ctx(),
    )
    return _pdf_response(html, f"historia_clinica_{paciente.nombre}.pdf")


@pdf_bp.route("/pacientes/<int:paciente_id>/pdf/bitacora")
@login_required
def bitacora(paciente_id):
    paciente = db.get_or_404(Paciente, paciente_id)
    html = render_template(
        "pdf/bitacora.html", paciente=paciente, citas=paciente.citas, **_clinica_ctx()
    )
    return _pdf_response(html, f"bitacora_{paciente.nombre}.pdf")
