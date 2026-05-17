from __future__ import annotations

from flask import Blueprint, redirect, render_template, request, session, url_for

from models.admin_model import authenticate_admin


auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    error = ""
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if authenticate_admin(username, password):
            session["admin"] = username
            return redirect(url_for("pages.dashboard"))
        error = "Invalid username or password."
    return render_template("login.html", error=error)


@auth_bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))
