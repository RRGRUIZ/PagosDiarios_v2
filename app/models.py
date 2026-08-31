from . import db
from datetime import datetime
import uuid
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin

def gen_uuid():
    return uuid.uuid4().hex

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    uuid = db.Column(db.String(32), unique=True, default=gen_uuid)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), default='EMPLOYEE')  # SUDO, ADMIN, MODERATOR, EMPLOYEE
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    clientes = db.relationship('Cliente', backref='empleado', cascade='all, delete-orphan')

    def set_password(self, pw):
        self.password_hash = generate_password_hash(pw)

    def check_password(self, pw):
        return check_password_hash(self.password_hash, pw)

class PasswordReset(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    email = db.Column(db.String(150))
    code = db.Column(db.String(5))
    expires_at = db.Column(db.DateTime)
    used = db.Column(db.Boolean, default=False)

class Cliente(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    uuid = db.Column(db.String(32), unique=True, default=gen_uuid)
    empleado_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    nombre = db.Column(db.String(150))
    telefono = db.Column(db.String(50))
    correo = db.Column(db.String(150))
    monto = db.Column(db.Float, default=0.0)
    moneda = db.Column(db.String(10), default='COP')
    fecha_prestamo = db.Column(db.DateTime, default=datetime.utcnow)
    dias = db.Column(db.Integer, default=0)
    pago_diario = db.Column(db.Float, default=0.0)
    saldo_pendiente = db.Column(db.Float, default=0.0)
    renovado = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    pagos = db.relationship('Pago', backref='cliente', cascade='all, delete-orphan')

    @property
    def total_pagado(self):
        return sum(p.monto for p in self.pagos)

    @property
    def monto_total(self):
        # monto original + intereses está guardado en saldo_pendiente inicialmente,
        # pero mantenemos también una referencia clara: if saldo_pendiente updated by payments, compute original
        return self.saldo_pendiente + self.total_pagado

    @property
    def debe(self):
        return max(0.0, self.monto_total - self.total_pagado)

class Pago(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    cliente_id = db.Column(db.Integer, db.ForeignKey('cliente.id'))
    fecha = db.Column(db.DateTime, default=datetime.utcnow)
    monto = db.Column(db.Float, nullable=False)
