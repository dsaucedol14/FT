import os
import webbrowser
from threading import Timer
from urllib.parse import urlparse

from flask import Flask, flash, redirect, request, url_for
from werkzeug.security import generate_password_hash

import archivos
import formato
from config import Config, INSTANCE_DIR
from extensions import csrf, db, login_manager
from models import CITA_ESTADOS, ENFERMEDADES_FIELDS, ESCALA_DANIELS, Usuario

DEFAULT_USERNAME = "sandra"
DEFAULT_PASSWORD = "fisio2026"


def create_app():
    os.makedirs(INSTANCE_DIR, exist_ok=True)

    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    app.jinja_env.globals.update(
        ENFERMEDADES_FIELDS=ENFERMEDADES_FIELDS,
        ESCALA_DANIELS=ESCALA_DANIELS,
        CITA_ESTADOS=CITA_ESTADOS,
        ACEPTA_FOTOS=archivos.ACEPTA_FOTOS,
        ACEPTA_ESTUDIOS=archivos.ACEPTA_ESTUDIOS,
    )
    app.jinja_env.filters.update(
        fecha_larga=formato.fecha_larga,
        fecha_corta=formato.fecha_corta,
        dia_corto=formato.dia_corto,
        iniciales=formato.iniciales,
        estado_cita=formato.estado_cita,
        tamano=archivos.tamano_legible,
    )

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(Usuario, int(user_id))

    from routes.auth import auth_bp
    from routes.pacientes import pacientes_bp
    from routes.historia_clinica import historia_bp
    from routes.notas_evolucion import notas_bp
    from routes.citas import citas_bp
    from routes.pdf import pdf_bp
    from routes.archivos import archivos_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(pacientes_bp)
    app.register_blueprint(historia_bp)
    app.register_blueprint(notas_bp)
    app.register_blueprint(citas_bp)
    app.register_blueprint(pdf_bp)
    app.register_blueprint(archivos_bp)

    @app.errorhandler(413)
    def demasiado_grande(_):
        limite = app.config["MAX_CONTENT_LENGTH"] // (1024 * 1024)
        flash(f"Los archivos pesan demasiado (máximo {limite} MB por envío). Súbelos en partes.", "error")
        anterior = urlparse(request.referrer or "")
        destino = anterior.path + (f"?{anterior.query}" if anterior.query else "")
        return redirect(formato.destino_seguro(destino, url_for("pacientes.dashboard")))

    with app.app_context():
        db.create_all()
        if not db.session.query(Usuario).first():
            admin = Usuario(
                username=DEFAULT_USERNAME,
                password_hash=generate_password_hash(DEFAULT_PASSWORD, method="pbkdf2:sha256"),
            )
            db.session.add(admin)
            db.session.commit()
            print(
                f"Usuario creado -> usuario: {DEFAULT_USERNAME}  contraseña: {DEFAULT_PASSWORD}"
                "  (cámbiala desde 'Cambiar contraseña' al entrar)"
            )

    return app


app = create_app()


if __name__ == "__main__":
    from waitress import serve

    port = 5050
    if os.environ.get("FT_NO_BROWSER") != "1":
        Timer(1.2, lambda: webbrowser.open(f"http://127.0.0.1:{port}")).start()
    print(f"Sistema del consultorio en http://127.0.0.1:{port}")
    serve(app, host="127.0.0.1", port=port, threads=4)
