from datetime import datetime, timedelta

from flask import Blueprint, flash, redirect, render_template, url_for
from flask_login import current_user, login_required, login_user, logout_user
from werkzeug.security import check_password_hash, generate_password_hash

from extensions import db
from forms import CambiarPasswordForm, LoginForm
from models import Usuario

auth_bp = Blueprint("auth", __name__)

MAX_INTENTOS = 5
BLOQUEO = timedelta(minutes=15)
MIN_LONGITUD_PASSWORD = 10
# Por usuario y en memoria: basta para un solo proceso; detrás del túnel todas las IP llegan como 127.0.0.1
_fallidos = {}


def _bloqueado_hasta(nombre):
    _, hasta = _fallidos.get(nombre, (0, None))
    if hasta and hasta > datetime.now():
        return hasta
    if hasta:
        _fallidos.pop(nombre, None)
    return None


def _registrar_fallo(nombre):
    intentos, _ = _fallidos.get(nombre, (0, None))
    intentos += 1
    _fallidos[nombre] = (intentos, datetime.now() + BLOQUEO if intentos >= MAX_INTENTOS else None)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("pacientes.dashboard"))

    form = LoginForm()
    if form.validate_on_submit():
        nombre = form.username.data.strip().lower()
        hasta = _bloqueado_hasta(nombre)
        if hasta:
            minutos = max(1, int((hasta - datetime.now()).total_seconds() // 60) + 1)
            flash(f"Demasiados intentos fallidos. Intenta de nuevo en {minutos} min.", "error")
            return render_template("login.html", form=form)

        usuario = Usuario.query.filter_by(username=nombre).first()
        if usuario and check_password_hash(usuario.password_hash, form.password.data):
            _fallidos.pop(nombre, None)
            login_user(usuario)
            return redirect(url_for("pacientes.dashboard"))
        _registrar_fallo(nombre)
        flash("Usuario o contraseña incorrectos.", "error")

    return render_template("login.html", form=form)


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.login"))


@auth_bp.route("/cambiar-password", methods=["GET", "POST"])
@login_required
def cambiar_password():
    form = CambiarPasswordForm()
    if form.validate_on_submit():
        if not check_password_hash(current_user.password_hash, form.actual.data):
            flash("La contraseña actual no es correcta.", "error")
        elif form.nueva.data != form.confirmar.data:
            flash("La confirmación no coincide con la nueva contraseña.", "error")
        elif len(form.nueva.data) < MIN_LONGITUD_PASSWORD:
            flash(f"La nueva contraseña debe tener al menos {MIN_LONGITUD_PASSWORD} caracteres.", "error")
        else:
            current_user.password_hash = generate_password_hash(form.nueva.data, method="pbkdf2:sha256")
            db.session.commit()
            flash("Contraseña actualizada.", "success")
            return redirect(url_for("pacientes.dashboard"))

    return render_template("cambiar_password.html", form=form)
