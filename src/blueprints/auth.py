from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models.staff import Staff, StaffRole
from services.staff_permissions import PermissionError

auth_bp = Blueprint("auth", __name__)


def get_staff_for_role(waiters, chefs, cashiers, managers, role_idx: int) -> list[Staff]:
    return [waiters, chefs, cashiers, managers][role_idx - 1]


def get_logged_in_staff(waiters, chefs, cashiers, managers) -> Staff | None:
    staff_data = session.get("staff")
    if not staff_data:
        return None
    role_idx = staff_data.get("role_idx")
    idx = staff_data.get("idx")
    return get_staff_for_role(waiters, chefs, cashiers, managers, role_idx)[idx]


@auth_bp.route("/")
def index():
    from flask import current_app
    staff = get_logged_in_staff(
        current_app.config["WAITERS"],
        current_app.config["CHEFS"],
        current_app.config["CASHIERS"],
        current_app.config["MANAGERS"]
    )
    if not staff:
        return render_template("login.html",
                               roles=[("Waiter", "👨‍🍳"), ("Chef", "👩‍🍳"), ("Cashier", "💳"), ("Manager", "👔")])
    return redirect(url_for("dashboard.dashboard_view"))


@auth_bp.route("/login", methods=["POST"])
def login():
    from flask import current_app
    role_idx = int(request.form["role_idx"])
    staff_idx = int(request.form.get("staff_idx", 0))
    staff_list = get_staff_for_role(
        current_app.config["WAITERS"],
        current_app.config["CHEFS"],
        current_app.config["CASHIERS"],
        current_app.config["MANAGERS"],
        role_idx
    )
    staff_idx = min(staff_idx, len(staff_list) - 1)
    staff = staff_list[staff_idx]
    session["staff"] = {"role_idx": role_idx, "idx": staff_idx}
    flash(f"Welcome, {staff.name}!", "success")
    role_redirects = {1: "dashboard.dashboard_view", 2: "kitchen.kitchen_view",
                      3: "billing.billing_dashboard", 4: "dashboard.dashboard_view"}
    return redirect(url_for(role_redirects.get(role_idx, "dashboard.dashboard_view")))


@auth_bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.index"))


@auth_bp.errorhandler(403)
def forbidden(e):
    from flask import current_app
    staff = get_logged_in_staff(
        current_app.config["WAITERS"],
        current_app.config["CHEFS"],
        current_app.config["CASHIERS"],
        current_app.config["MANAGERS"]
    )
    return render_template("403.html", staff=staff), 403
