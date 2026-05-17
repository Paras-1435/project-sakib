from __future__ import annotations

from functools import wraps

from flask import Blueprint, redirect, render_template, session, url_for


pages_bp = Blueprint("pages", __name__)


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "admin" not in session:
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)

    return wrapped


@pages_bp.route("/")
def index():
    if "admin" in session:
        return redirect(url_for("pages.dashboard"))
    return redirect(url_for("auth.login"))


@pages_bp.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html", active_page="dashboard", admin=session.get("admin"))


@pages_bp.route("/add-student")
@login_required
def add_student():
    return render_template("add_student.html", active_page="add_student", admin=session.get("admin"))


@pages_bp.route("/attendance")
@login_required
def attendance():
    return render_template("attendance.html", active_page="attendance", admin=session.get("admin"))


@pages_bp.route("/view-attendance")
@login_required
def view_attendance():
    return render_template("view_attendance.html", active_page="view_attendance", admin=session.get("admin"))


@pages_bp.route("/manage-students")
@login_required
def manage_students():
    return render_template("manage_students.html", active_page="manage_students", admin=session.get("admin"))
