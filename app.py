from flask import Flask
from extensions import db, login_manager
from flask_login import current_user
from config import Config
from models import User, Role
from blueprints.auth.routes import auth_bp
from blueprints.student.routes import student_bp
from blueprints.faculty.routes import faculty_bp
from blueprints.admin.routes import admin_bp
from flask import render_template, redirect, url_for

def create_app():
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(Config)

    # Ensure instance folder exists
    from os import makedirs
    from os.path import join, exists
    if not exists(app.instance_path):
        makedirs(app.instance_path, exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(student_bp, url_prefix="/student")
    app.register_blueprint(faculty_bp, url_prefix="/faculty")
    app.register_blueprint(admin_bp, url_prefix="/admin")

    @app.route("/")
    def index():
        if current_user.is_authenticated:
            # redirect to role dashboard
            if current_user.role == Role.ADMIN:
                return redirect(url_for("admin.dashboard"))
            if current_user.role == Role.FACULTY:
                return redirect(url_for("faculty.dashboard"))
            return redirect(url_for("student.dashboard"))
        return render_template("index.html")

    # CLI command: init db & seed
    @app.cli.command("db-init")
    def db_init():
        db.create_all()
        if not User.query.filter_by(email="admin@erp.test").first():
            User.create_user("Admin", "admin@erp.test", "admin123", Role.ADMIN)
        if not User.query.filter_by(email="faculty@erp.test").first():
            User.create_user("Dr. Smith", "faculty@erp.test", "faculty123", Role.FACULTY)
        if not User.query.filter_by(email="student@erp.test").first():
            User.create_user("Alice", "student@erp.test", "student123", Role.STUDENT)
        print("Database initialized and users seeded.")

    return app

app = create_app()
