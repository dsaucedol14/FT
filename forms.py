from flask_wtf import FlaskForm
from wtforms import (
    BooleanField,
    DateField,
    IntegerField,
    PasswordField,
    SelectField,
    StringField,
    TextAreaField,
    TimeField,
)
from wtforms.validators import DataRequired, Email, NumberRange, Optional

from models import CITA_ESTADOS, ENFERMEDADES_FIELDS


class LoginForm(FlaskForm):
    username = StringField("Usuario", validators=[DataRequired()])
    password = PasswordField("Contraseña", validators=[DataRequired()])


class CambiarPasswordForm(FlaskForm):
    actual = PasswordField("Contraseña actual", validators=[DataRequired()])
    nueva = PasswordField("Nueva contraseña", validators=[DataRequired()])
    confirmar = PasswordField("Confirmar nueva contraseña", validators=[DataRequired()])


class PacienteForm(FlaskForm):
    no_expediente = StringField("No. Expediente")
    nombre = StringField("Nombre", validators=[DataRequired()])
    fecha_nacimiento = DateField("Fecha de nacimiento", validators=[Optional()])
    lugar_nacimiento = StringField("Lugar de nacimiento")
    sexo = SelectField(
        "Sexo", choices=[("", "—"), ("Femenino", "Femenino"), ("Masculino", "Masculino")],
        validators=[Optional()],
    )
    peso = StringField("Peso")
    ocupacion = StringField("Ocupación")
    escolaridad = StringField("Escolaridad")
    estado_civil = StringField("Estado civil")
    domicilio = StringField("Domicilio")
    telefono = StringField("Teléfono / celular")
    email = StringField("Email", validators=[Optional(), Email()])
    contacto_emergencia_nombre = StringField("Contacto de emergencia")
    contacto_emergencia_telefono = StringField("Tel. de emergencia")
    rfc = StringField("RFC")
    medico_tratante = StringField("Médico tratante")
    diagnostico_bitacora = StringField("Diagnóstico (para bitácora)")

    tratamientos_farmacos = TextAreaField("Tratamientos afines y fármacos")
    alergias = StringField("Alergias")
    tabaquismo = StringField("Tabaquismo")
    alcoholismo = StringField("Alcoholismo")


for _campo, _etiqueta in ENFERMEDADES_FIELDS:
    setattr(PacienteForm, f"heredo_{_campo}", StringField(_etiqueta))
    setattr(PacienteForm, f"personal_{_campo}", StringField(_etiqueta))


class HistoriaClinicaForm(FlaskForm):
    fecha = DateField("Fecha", validators=[DataRequired()])
    motivo_consulta = TextAreaField("Motivo de consulta")
    exploracion_fisica = TextAreaField("Exploración física")
    goniometria_articular = TextAreaField("Goniometría articular")
    fuerza_muscular = TextAreaField("Fuerza muscular (escala de Daniels 0-5)")
    inflamacion = TextAreaField("Inflamación")
    marcha = TextAreaField("Marcha")
    otros = TextAreaField("Otros (valoración postural, edema, sensibilidad, etc.)")
    diagnostico = TextAreaField("Diagnóstico")
    pronostico = TextAreaField("Pronóstico")
    observaciones = TextAreaField("Observaciones")
    tratamiento = TextAreaField("Tratamiento")


class NotaEvolucionForm(FlaskForm):
    numero_sesion = IntegerField("No. de sesión", validators=[DataRequired(), NumberRange(min=1)])
    fecha = DateField("Fecha", validators=[DataRequired()])
    escala_dolor = SelectField(
        "Escala de dolor (0-10)",
        choices=[(str(i), str(i)) for i in range(11)],
        validators=[DataRequired()],
    )
    texto_evolucion = TextAreaField("Notas de evolución", validators=[DataRequired()])


class CitaForm(FlaskForm):
    fecha = DateField("Fecha", validators=[DataRequired()])
    hora = TimeField("Hora", validators=[DataRequired()])
    duracion_min = IntegerField("Duración (min)", default=60, validators=[DataRequired()])
    estado = SelectField("Estado", choices=[(e, e.replace("_", " ").title()) for e in CITA_ESTADOS])
    notas = TextAreaField("Notas")


class ConsentimientoForm(FlaskForm):
    fecha = DateField("Fecha", validators=[DataRequired()])
    acepta_fotos_video = BooleanField("Autoriza toma de fotos/videos durante las sesiones")
