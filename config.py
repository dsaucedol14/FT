import os
import secrets

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
INSTANCE_DIR = os.path.join(BASE_DIR, "instance")


def _clave_secreta():
    """Clave aleatoria propia de esta instalación; se crea una vez y vive fuera de Git."""
    if os.environ.get("SECRET_KEY"):
        return os.environ["SECRET_KEY"]
    os.makedirs(INSTANCE_DIR, exist_ok=True)
    ruta = os.path.join(INSTANCE_DIR, "secret_key")
    if not os.path.exists(ruta):
        with open(os.open(ruta, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as f:
            f.write(secrets.token_hex(32))
    with open(ruta) as f:
        return f.read().strip()


class Config:
    SECRET_KEY = _clave_secreta()
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    REMEMBER_COOKIE_HTTPONLY = True
    SQLALCHEMY_DATABASE_URI = os.environ.get("FT_DATABASE_URL") or "sqlite:///" + os.path.join(INSTANCE_DIR, "ft.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # Fotos y estudios: fuera de static/, solo se sirven con sesión iniciada
    ARCHIVOS_DIR = os.environ.get("FT_ARCHIVOS_DIR") or os.path.join(INSTANCE_DIR, "archivos")
    MAX_CONTENT_LENGTH = 80 * 1024 * 1024  # por envío (varias fotos o un estudio grande)

    # Datos de la clínica, usados en encabezados de pantallas y PDFs
    CLINICA_NOMBRE = "Consultorio de Rehabilitación - Sandra Cruz Hernández"
    CLINICA_TERAPEUTA = "LTF. Sandra Cruz Hernández"
    CLINICA_CEDULA = "12304509"
    CLINICA_CERT_KINESIOTAPE = "MX-1-141-6158"
    CLINICA_CERT_OSTEOPATIA = "TOEXPU111916"
