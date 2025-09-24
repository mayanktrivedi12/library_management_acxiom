from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime, timedelta

db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)

class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    serial_no = db.Column(db.String(50), unique=True, nullable=False)
    name = db.Column(db.String(200), nullable=False)
    author = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(20), default='Available')  # Available, Issued
    cost = db.Column(db.Float)
    procurement_date = db.Column(db.Date)
    quantity = db.Column(db.Integer, default=1)

class Member(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    membership_id = db.Column(db.String(50), unique=True, nullable=False)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    contact_number = db.Column(db.String(15))
    contact_address = db.Column(db.Text)
    aadhar_card_no = db.Column(db.String(12))
    start_date = db.Column(db.Date)
    end_date = db.Column(db.Date)
    status = db.Column(db.String(20), default='Active')
    amount_pending = db.Column(db.Float, default=0.0)

class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey('book.id'))
    member_id = db.Column(db.Integer, db.ForeignKey('member.id'))
    issue_date = db.Column(db.Date, nullable=False)
    return_date = db.Column(db.Date)
    actual_return_date = db.Column(db.Date)
    fine_amount = db.Column(db.Float, default=0.0)
    fine_paid = db.Column(db.Boolean, default=False)
    status = db.Column(db.String(20), default='Issued')  # Issued, Returned, Overdue
    
    book = db.relationship('Book', backref='transactions')
    member = db.relationship('Member', backref='transactions')