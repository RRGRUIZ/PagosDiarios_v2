from flask import Blueprint, render_template, request
from flask_login import login_required, current_user
from .models import Cliente, User
from . import db

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
@login_required
def dashboard():
    total_clientes = Cliente.query.count()
    total_prestado = db.session.query(db.func.sum(Cliente.monto)).scalar() or 0
    return render_template('dashboard.html', total_clientes=total_clientes, total_prestado=total_prestado)

@main_bp.route('/buscar')
@login_required
def buscar():
    q = request.args.get('q','').strip()
    results = []
    if q:
        qlike = f"%{q}%"
        results = Cliente.query.filter(
            db.or_(
                Cliente.nombre.ilike(qlike),
                Cliente.telefono.ilike(qlike),
                Cliente.correo.ilike(qlike)
            )
        ).all()
    return render_template('buscar.html', q=q, results=results)
