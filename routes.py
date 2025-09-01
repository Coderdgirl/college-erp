from flask import Blueprint, render_template, request, redirect, url_for
from flask_login import login_required
from utils import role_required
from models import Role, User, Timetable, Fee, Announcement
from extensions import db

admin_bp = Blueprint("admin", __name__, template_folder="../../templates")

@admin_bp.route("/dashboard", methods=["GET", "POST"])
@login_required
@role_required(Role.ADMIN)
def dashboard():
    users = User.query.all()
    fees = Fee.query.all()
    timetable = Timetable.query.all()
    anns = Announcement.query.order_by(Announcement.created_at.desc()).all()
    return render_template("admin/dashboard.html", users=users, fees=fees, timetable=timetable, announcements=anns)

@admin_bp.route("/timetable/add", methods=["POST"])
@login_required
@role_required(Role.ADMIN)
def timetable_add():
    program = request.form["program"]
    day = request.form["day"]
    period = int(request.form["period"])
    subject = request.form["subject"]
    faculty_name = request.form["faculty_name"]
    db.session.add(Timetable(program=program, day=day, period=period, subject=subject, faculty_name=faculty_name))
    db.session.commit()
    return redirect(url_for("admin.dashboard"))

@admin_bp.route("/fee/add", methods=["POST"])
@login_required
@role_required(Role.ADMIN)
def fee_add():
    student_id = int(request.form["student_id"])
    term = request.form["term"]
    amount = int(request.form["amount"])
    status = request.form.get("status","PENDING")
    db.session.add(Fee(student_id=student_id, term=term, amount=amount, status=status))
    db.session.commit()
    return redirect(url_for("admin.dashboard"))

@admin_bp.route("/announcement/add", methods=["POST"])
@login_required
@role_required(Role.ADMIN)
def announcement_add():
    title = request.form["title"]
    body = request.form["body"]
    from flask_login import current_user
    ann = Announcement(title=title, body=body, created_by_id=current_user.id)
    db.session.add(ann)
    db.session.commit()
    return redirect(url_for("admin.dashboard"))
