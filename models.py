from datetime import datetime
from enum import Enum
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from extensions import db, login_manager

class Role(Enum):
    STUDENT = "STUDENT"
    FACULTY = "FACULTY"
    ADMIN = "ADMIN"

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum(Role), nullable=False)

    @staticmethod
    def create_user(name, email, password, role):
        u = User(name=name, email=email, role=role, password_hash=generate_password_hash(password))
        db.session.add(u)
        db.session.commit()
        return u

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class Announcement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(160), nullable=False)
    body = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_by_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_by = db.relationship('User', backref='announcements')

class Attendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    subject = db.Column(db.String(80), nullable=False)
    status = db.Column(db.String(12), nullable=False)  # Present/Absent
    student = db.relationship('User', backref='attendance_records')

class Timetable(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    program = db.Column(db.String(80), nullable=False)  # e.g., CSE-3A
    day = db.Column(db.String(12), nullable=False)      # Monday..Saturday
    period = db.Column(db.Integer, nullable=False)      # 1..8
    subject = db.Column(db.String(80), nullable=False)
    faculty_name = db.Column(db.String(120), nullable=False)

class Fee(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    term = db.Column(db.String(40), nullable=False)  # 2025-Spring
    amount = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(20), default="PENDING")  # PAID/PENDING
    student = db.relationship('User', backref='fees')
