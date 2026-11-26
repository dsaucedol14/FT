import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
INSTANCE_DIR = os.path.join(BASE_DIR, "instance")


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY") or "cambia-esta-clave-en-produccion"
    SQLALCHEMY_DATABASE_URI = os.environ.get("FT_DATABASE_URL") or "sqlite:///" + os.path.join(INSTANCE_DIR, "ft.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Datos de la clínica, usados en encabezados de pantallas y PDFs
    CLINICA_NOMBRE = "Consultorio de Rehabilitación - Sandra Cruz Hernández"
    CLINICA_TERAPEUTA = "LTF. Sandra Cruz Hernández"
    CLINICA_CEDULA = "12304509"
    CLINICA_CERT_KINESIOTAPE = "MX-1-141-6158"
    CLINICA_CERT_OSTEOPATIA = "TOEXPU111916"
