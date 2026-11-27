from datetime import date, datetime

from flask_login import UserMixin

from extensions import db

ENFERMEDADES_FIELDS = [
    ("cardiopatias", "Cardiopatías"),
    ("hipertension", "Hipertensión"),
    ("hipotension", "Hipotensión"),
    ("diabetes", "Diabetes"),
    ("cancer", "Cáncer"),
    ("nefropatias", "Nefropatías"),
    ("asma", "Asma"),
    ("epilepsia", "Epilepsia"),
    ("artritis_reumatoide", "Artritis Reumatoide"),
    ("enf_autoinmunes", "Enf. Autoinmunes"),
    ("enf_hematologicas", "Enf. Hematológicas"),
    ("enf_endocrinas", "Enf. Endocrinas"),
    ("otro", "Otro"),
]

ESCALA_DANIELS = [
    (0, "0 - El músculo no se contrae, parálisis completa."),
    (1, "1 - Se contrae pero no hay movimiento (se palpa o visualiza la contracción)."),
    (2, "2 - Efectúa todo el movimiento sin vencer la gravedad (plano horizontal)."),
    (3, "3 - Efectúa el movimiento en contra de la gravedad como única resistencia."),
    (4, "4 - Movimiento completo contra gravedad y resistencia manual moderada."),
    (5, "5 - Movimiento completo contra gravedad y resistencia manual máxima."),
]

CITA_ESTADOS = ["agendada", "completada", "cancelada", "no_asistio"]


class Usuario(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)


class Paciente(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    no_expediente = db.Column(db.String(32))
    nombre = db.Column(db.String(150), nullable=False)
    fecha_nacimiento = db.Column(db.Date)
    lugar_nacimiento = db.Column(db.String(150))
    sexo = db.Column(db.String(20))
    peso = db.Column(db.String(20))
    ocupacion = db.Column(db.String(150))
    escolaridad = db.Column(db.String(100))
    estado_civil = db.Column(db.String(50))
    domicilio = db.Column(db.String(255))
    telefono = db.Column(db.String(50))
    email = db.Column(db.String(150))
    contacto_emergencia_nombre = db.Column(db.String(150))
    contacto_emergencia_telefono = db.Column(db.String(50))
    rfc = db.Column(db.String(20))
    medico_tratante = db.Column(db.String(150))
    diagnostico_bitacora = db.Column(db.String(255))
    fecha_alta = db.Column(db.DateTime, default=datetime.utcnow)

    antecedentes_patologicos = db.relationship(
        "AntecedentePatologico", backref="paciente", cascade="all, delete-orphan"
    )
    antecedente_no_patologico = db.relationship(
        "AntecedenteNoPatologico",
        backref="paciente",
        uselist=False,
        cascade="all, delete-orphan",
    )
    historias_clinicas = db.relationship(
        "HistoriaClinica",
        backref="paciente",
        cascade="all, delete-orphan",
        order_by="desc(HistoriaClinica.fecha)",
    )
    notas_evolucion = db.relationship(
        "NotaEvolucion",
        backref="paciente",
        cascade="all, delete-orphan",
        order_by="NotaEvolucion.numero_sesion",
    )
    citas = db.relationship(
        "Cita",
        backref="paciente",
        cascade="all, delete-orphan",
        order_by="Cita.fecha, Cita.hora",
    )
    consentimientos = db.relationship(
        "Consentimiento",
        backref="paciente",
        cascade="all, delete-orphan",
        order_by="desc(Consentimiento.fecha)",
    )
    archivos = db.relationship("Archivo", backref="paciente", cascade="all, delete-orphan")

    @property
    def estudios(self):
        return sorted(
            (a for a in self.archivos if a.categoria == "estudio"),
            key=lambda a: (a.fecha_estudio or a.subido_en.date(), a.subido_en),
            reverse=True,
        )

    @property
    def edad(self):
        if not self.fecha_nacimiento:
            return None
        hoy = date.today()
        años = hoy.year - self.fecha_nacimiento.year
        if (hoy.month, hoy.day) < (self.fecha_nacimiento.month, self.fecha_nacimiento.day):
            años -= 1
        return años

    def antecedente_por_tipo(self, tipo):
        for a in self.antecedentes_patologicos:
            if a.tipo == tipo:
                return a
        return None


class AntecedentePatologico(db.Model):
    """Un registro por paciente para 'heredofamiliar' y otro para 'personal'."""

    id = db.Column(db.Integer, primary_key=True)
    paciente_id = db.Column(db.Integer, db.ForeignKey("paciente.id"), nullable=False)
    tipo = db.Column(db.String(20), nullable=False)  # heredofamiliar | personal

    cardiopatias = db.Column(db.String(255))
    hipertension = db.Column(db.String(255))
    hipotension = db.Column(db.String(255))
    diabetes = db.Column(db.String(255))
    cancer = db.Column(db.String(255))
    nefropatias = db.Column(db.String(255))
    asma = db.Column(db.String(255))
    epilepsia = db.Column(db.String(255))
    artritis_reumatoide = db.Column(db.String(255))
    enf_autoinmunes = db.Column(db.String(255))
    enf_hematologicas = db.Column(db.String(255))
    enf_endocrinas = db.Column(db.String(255))
    otro = db.Column(db.String(255))


class AntecedenteNoPatologico(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    paciente_id = db.Column(db.Integer, db.ForeignKey("paciente.id"), nullable=False)
    alergias = db.Column(db.String(255))
    tabaquismo = db.Column(db.String(255))
    alcoholismo = db.Column(db.String(255))
    tratamientos_farmacos = db.Column(db.Text)


class HistoriaClinica(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    paciente_id = db.Column(db.Integer, db.ForeignKey("paciente.id"), nullable=False)
    fecha = db.Column(db.Date, default=date.today)
    motivo_consulta = db.Column(db.Text)
    exploracion_fisica = db.Column(db.Text)
    goniometria_articular = db.Column(db.Text)
    fuerza_muscular = db.Column(db.Text)
    inflamacion = db.Column(db.Text)
    marcha = db.Column(db.Text)
    otros = db.Column(db.Text)
    diagnostico = db.Column(db.Text)
    pronostico = db.Column(db.Text)
    observaciones = db.Column(db.Text)
    tratamiento = db.Column(db.Text)

    fotos = db.relationship("Archivo", order_by="Archivo.subido_en", foreign_keys="Archivo.historia_id")


class NotaEvolucion(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    paciente_id = db.Column(db.Integer, db.ForeignKey("paciente.id"), nullable=False)
    numero_sesion = db.Column(db.Integer, nullable=False)
    fecha = db.Column(db.Date, default=date.today)
    escala_dolor = db.Column(db.Integer)
    texto_evolucion = db.Column(db.Text)

    fotos = db.relationship("Archivo", order_by="Archivo.subido_en", foreign_keys="Archivo.nota_id")


class Cita(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    paciente_id = db.Column(db.Integer, db.ForeignKey("paciente.id"), nullable=False)
    fecha = db.Column(db.Date, nullable=False)
    hora = db.Column(db.Time, nullable=False)
    duracion_min = db.Column(db.Integer, default=60)
    estado = db.Column(db.String(20), default="agendada")
    notas = db.Column(db.Text)


class Consentimiento(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    paciente_id = db.Column(db.Integer, db.ForeignKey("paciente.id"), nullable=False)
    fecha = db.Column(db.Date, default=date.today)
    acepta_fotos_video = db.Column(db.Boolean, default=False)


class Archivo(db.Model):
    """Foto clínica (ligada a una valoración o sesión) o estudio externo del paciente.

    El archivo vive en instance/archivos/<paciente_id>/ y solo se sirve con sesión iniciada.
    """

    id = db.Column(db.Integer, primary_key=True)
    paciente_id = db.Column(db.Integer, db.ForeignKey("paciente.id"), nullable=False, index=True)
    historia_id = db.Column(db.Integer, db.ForeignKey("historia_clinica.id"), index=True)
    nota_id = db.Column(db.Integer, db.ForeignKey("nota_evolucion.id"), index=True)
    categoria = db.Column(db.String(10), nullable=False)  # foto | estudio
    nombre_original = db.Column(db.String(255))
    nombre_guardado = db.Column(db.String(64), nullable=False, unique=True)
    mime = db.Column(db.String(50), nullable=False)
    tamano = db.Column(db.Integer)
    con_miniatura = db.Column(db.Boolean, default=False)
    descripcion = db.Column(db.String(255))
    fecha_estudio = db.Column(db.Date)
    subido_en = db.Column(db.DateTime, default=datetime.now)

    @property
    def es_imagen(self):
        return self.mime.startswith("image/")

    @property
    def nombre_miniatura(self):
        return self.nombre_guardado.rsplit(".", 1)[0] + "_min.jpg"
