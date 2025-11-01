from flask import Blueprint, render_template, redirect, url_for, request, flash, current_app
from .models import User, PasswordReset
from . import db, login_manager
from flask_login import login_user, logout_user, login_required
from datetime import datetime, timedelta
import random, smtplib, os

auth_bp = Blueprint('auth', __name__)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@auth_bp.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        pw = request.form['password']
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(pw):
            login_user(user)
            return redirect(url_for('main.dashboard'))
        flash('Email o contraseña incorrecta', 'danger')
    return render_template('login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))

@auth_bp.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        pw = request.form['password']
        if User.query.filter_by(email=email).first():
            flash('Email ya registrado', 'warning')
            return redirect(url_for('auth.register'))
        user = User(name=name, email=email)
        user.set_password(pw)
        if User.query.count() == 0:
            user.role = 'SUDO'
        db.session.add(user)
        db.session.commit()
        flash('Registro exitoso. Puedes iniciar sesión.', 'success')
        return redirect(url_for('auth.login'))
    return render_template('register.html')

def send_reset_email(email, code):
    SMTP_HOST = os.environ.get('SMTP_HOST')
    SMTP_PORT = int(os.environ.get('SMTP_PORT', 587))
    SMTP_USER = os.environ.get('SMTP_USER')
    SMTP_PASS = os.environ.get('SMTP_PASS')
    if not SMTP_HOST or not SMTP_USER or not SMTP_PASS:
        current_app.logger.warning('SMTP no configurado: no se puede enviar email')
        return False
    body = f"Tu código de recuperación es: {code}"
    msg = f"From: {SMTP_USER}\r\nTo: {email}\r\nSubject: Recuperación PagoDiarios\r\n\r\n{body}"
    try:
        s = smtplib.SMTP(SMTP_HOST, SMTP_PORT)
        s.starttls()
        s.login(SMTP_USER, SMTP_PASS)
        s.sendmail(SMTP_USER, [email], msg)
        s.quit()
        return True
    except Exception as e:
        current_app.logger.error(f"Error SMTP: {e}")
        return False

@auth_bp.route('/reset', methods=['GET','POST'])
def reset_request():
    if request.method == 'POST':
        email = request.form['email']
        user = User.query.filter_by(email=email).first()
        if not user:
            flash('No existe usuario con ese email', 'warning')
            return redirect(url_for('auth.reset_request'))
        code = f"{random.randint(0,99999):05d}"
        expires = datetime.utcnow() + timedelta(minutes=10)
        pr = PasswordReset(user_id=user.id, email=email, code=code, expires_at=expires)
        db.session.add(pr)
        db.session.commit()
        send_reset_email(email, code)
        flash('Código enviado al correo (si está configurado).', 'info')
        return redirect(url_for('auth.reset_verify'))
    return render_template('reset_request.html')

@auth_bp.route('/reset/verify', methods=['GET','POST'])
def reset_verify():
    if request.method == 'POST':
        email = request.form['email']
        code = request.form['code']
        newpw = request.form['password']
        pr = PasswordReset.query.filter_by(email=email, code=code, used=False).order_by(PasswordReset.expires_at.desc()).first()
        if not pr or pr.expires_at < datetime.utcnow():
            flash('Código inválido o expirado', 'danger')
            return redirect(url_for('auth.reset_request'))
        user = User.query.filter_by(email=email).first()
        if not user:
            flash('Usuario no encontrado', 'danger')
            return redirect(url_for('auth.register'))
        user.set_password(newpw)
        pr.used = True
        db.session.commit()
        flash('Contraseña actualizada. Ya puedes iniciar sesión.', 'success')
        return redirect(url_for('auth.login'))
    return render_template('reset_verify.html')
