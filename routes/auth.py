from flask import Blueprint, flash, redirect, render_template, url_for
from flask_login import current_user, login_required, login_user, logout_user
from werkzeug.security import check_password_hash, generate_password_hash

from extensions import db
from forms import CambiarPasswordForm, LoginForm
from models import Usuario

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("pacientes.dashboard"))

    form = LoginForm()
    if form.validate_on_submit():
        usuario = Usuario.query.filter_by(username=form.username.data.strip().lower()).first()
        if usuario and check_password_hash(usuario.password_hash, form.password.data):
            login_user(usuario)
            return redirect(url_for("pacientes.dashboard"))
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
        else:
            current_user.password_hash = generate_password_hash(form.nueva.data, method="pbkdf2:sha256")
            db.session.commit()
            flash("Contraseña actualizada.", "success")
            return redirect(url_for("pacientes.dashboard"))

    return render_template("cambiar_password.html", form=form)
