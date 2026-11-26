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

from formato import ESTADOS_CITA
from models import CITA_ESTADOS, ENFERMEDADES_FIELDS

OBLIGATORIO = "Este campo es obligatorio."


def requerido():
    return DataRequired(message=OBLIGATORIO)


class LoginForm(FlaskForm):
    username = StringField("Usuario", validators=[requerido()])
    password = PasswordField("Contraseña", validators=[requerido()])


class CambiarPasswordForm(FlaskForm):
    actual = PasswordField("Contraseña actual", validators=[requerido()])
    nueva = PasswordField("Nueva contraseña", validators=[requerido()])
    confirmar = PasswordField("Confirmar nueva contraseña", validators=[requerido()])


class PacienteForm(FlaskForm):
    no_expediente = StringField("No. expediente")
    nombre = StringField("Nombre completo", validators=[requerido()])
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
    email = StringField("Email", validators=[Optional(), Email(message="Escribe un correo válido.")])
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
    fecha = DateField("Fecha", validators=[requerido()])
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
    numero_sesion = IntegerField(
        "No. de sesión",
        validators=[requerido(), NumberRange(min=1, message="Debe ser 1 o mayor.")],
    )
    fecha = DateField("Fecha", validators=[requerido()])
    escala_dolor = SelectField(
        "Escala de dolor",
        choices=[(str(i), str(i)) for i in range(11)],
        validators=[DataRequired(message="Elige un nivel de dolor del 0 al 10.")],
    )
    texto_evolucion = TextAreaField("Evolución de la sesión", validators=[requerido()])


class CitaForm(FlaskForm):
    fecha = DateField("Fecha", validators=[requerido()])
    hora = TimeField("Hora", validators=[requerido()])
    duracion_min = IntegerField(
        "Duración (min)",
        default=60,
        validators=[requerido(), NumberRange(min=5, max=480, message="Entre 5 y 480 minutos.")],
    )
    estado = SelectField("Estado", choices=[(e, ESTADOS_CITA[e]) for e in CITA_ESTADOS], default="agendada")
    notas = TextAreaField("Notas")


class CitaConPacienteForm(CitaForm):
    paciente_id = SelectField(
        "Paciente", coerce=int, validators=[DataRequired(message="Elige un paciente.")]
    )


class ConsentimientoForm(FlaskForm):
    fecha = DateField("Fecha", validators=[requerido()])
    acepta_fotos_video = BooleanField("Autoriza toma de fotos/videos durante las sesiones")
