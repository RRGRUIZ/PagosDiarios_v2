from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from .models import Cliente, Pago
from . import db
from datetime import datetime

employee_bp = Blueprint('employee', __name__)

@employee_bp.route('/clientes')
@login_required
def clientes():
    if current_user.role in ('SUDO', 'ADMIN', 'MODERATOR'):
        clientes = Cliente.query.all()
    else:
        clientes = Cliente.query.filter_by(empleado_id=current_user.id).all()

    datos = []
    for c in clientes:
        total_pagado = c.total_pagado
        debe = max(0, c.saldo_pendiente - total_pagado)
        datos.append({
            'cliente': c,
            'total_pagado': total_pagado,
            'debe': debe
        })

    return render_template('employee_clientes.html', datos=datos)


@employee_bp.route('/cliente/nuevo', methods=['GET', 'POST'])
@login_required
def nuevo_cliente():
    if request.method == 'POST':
        nombre = request.form['nombre']
        telefono = request.form['telefono']
        correo = request.form['correo']
        monto = float(request.form['monto'])
        dias = int(request.form['dias'])
        tasa = float(request.form.get('tasa',20.0))
        interes_total = monto * (tasa / 100.0) * dias
        monto_total = monto + interes_total
        pago_diario = monto_total / max(dias, 1)

        cliente = Cliente(
            empleado_id=current_user.id,
            nombre=nombre,
            telefono=telefono,
            correo=correo,
            monto=monto,
            dias=dias,
            pago_diario=pago_diario,
            saldo_pendiente=monto_total
        )
        db.session.add(cliente)
        db.session.commit()
        flash('Cliente creado exitosamente', 'success')
        return redirect(url_for('employee.clientes'))

    return render_template('employee_nuevo.html')


@employee_bp.route('/cliente/<int:c_id>/pago', methods=['POST'])
@login_required
def registrar_pago(c_id):
    cliente = Cliente.query.get_or_404(c_id)
    monto = float(request.form['monto'])
    pago = Pago(cliente_id=cliente.id, monto=monto)
    db.session.add(pago)
    # restar del saldo_pendiente
    cliente.saldo_pendiente = max(0.0, cliente.saldo_pendiente - monto)
    db.session.commit()
    flash('Pago registrado correctamente', 'success')
    return redirect(url_for('employee.clientes'))


@employee_bp.route('/cliente/<int:c_id>/eliminar', methods=['POST'])
@login_required
def eliminar_cliente(c_id):
    cliente = Cliente.query.get_or_404(c_id)
    if current_user.role not in ('SUDO', 'ADMIN'):
        flash('No tienes permiso para eliminar clientes.', 'danger')
        return redirect(url_for('employee.clientes'))

    db.session.delete(cliente)
    db.session.commit()
    flash('Cliente eliminado correctamente', 'success')
    return redirect(url_for('employee.clientes'))


@employee_bp.route('/cliente/<int:c_id>')
@login_required
def cliente_perfil(c_id):
    cliente = Cliente.query.get_or_404(c_id)
    pagos = cliente.pagos
    total_pagado = cliente.total_pagado
    monto_total = cliente.monto_total
    debe = max(0.0, monto_total - total_pagado)
    return render_template('employee_perfil.html', cliente=cliente, pagos=pagos, total_pagado=total_pagado, monto_total=monto_total, debe=debe)
