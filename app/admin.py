from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from .models import User
from . import db

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/usuarios')
@login_required
def usuarios():
    if current_user.role not in ('SUDO','ADMIN','MODERATOR'):
        flash('No tienes permiso', 'danger')
        return redirect(url_for('main.dashboard'))
    users = User.query.all()
    return render_template('admin_users.html', users=users)

@admin_bp.route('/usuario/<int:user_id>/promote', methods=['POST'])
@login_required
def promote(user_id):
    if current_user.role not in ('SUDO','ADMIN'):
        flash('No autorizado', 'danger'); return redirect(url_for('admin.usuarios'))
    target = User.query.get_or_404(user_id)
    newrole = request.form.get('role')
    confirm_pw = request.form.get('confirm_pw','')
    if newrole == 'ADMIN':
        if not current_user.check_password(confirm_pw):
            flash('Contraseña incorrecta para promover a ADMIN', 'danger'); return redirect(url_for('admin.usuarios'))
    target.role = newrole
    db.session.commit()
    flash('Rol actualizado', 'success')
    return redirect(url_for('admin.usuarios'))

@admin_bp.route('/usuario/<int:user_id>/delete', methods=['POST'])
@login_required
def delete_user(user_id):
    if current_user.role not in ('SUDO','ADMIN'):
        flash('No autorizado', 'danger'); return redirect(url_for('admin.usuarios'))
    target = User.query.get_or_404(user_id)
    if target.role == 'SUDO' and current_user.role != 'SUDO':
        flash('No puedes eliminar un SUDO', 'danger'); return redirect(url_for('admin.usuarios'))
    db.session.delete(target)
    db.session.commit()
    flash('Usuario eliminado', 'success')
    return redirect(url_for('admin.usuarios'))
