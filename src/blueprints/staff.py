from flask import Blueprint, render_template, request, redirect, url_for, current_app, flash
from blueprints.auth import get_logged_in_staff
from models.staff import Waiter, Chef, Cashier, Manager, StaffRole
from services.staff_permissions import StaffPermissions, PermissionError

staff_bp = Blueprint("staff", __name__)


@staff_bp.route("/staff")
def staff_view():
    staff = get_logged_in_staff(
        current_app.config["WAITERS"],
        current_app.config["CHEFS"],
        current_app.config["CASHIERS"],
        current_app.config["MANAGERS"]
    )
    if not staff:
        return redirect(url_for("auth.index"))
    try:
        StaffPermissions.require(staff.role, "manage_staff")
    except PermissionError as e:
        return str(e), 403

    all_staff = {
        "waiters": current_app.config["WAITERS"],
        "chefs": current_app.config["CHEFS"],
        "cashiers": current_app.config["CASHIERS"],
        "managers": current_app.config["MANAGERS"],
    }
    return render_template("staff.html", staff=staff, all_staff=all_staff)


@staff_bp.route("/staff/add", methods=["POST"])
def staff_add():
    staff = get_logged_in_staff(
        current_app.config["WAITERS"],
        current_app.config["CHEFS"],
        current_app.config["CASHIERS"],
        current_app.config["MANAGERS"]
    )
    if not staff:
        return redirect(url_for("auth.index"))
    try:
        StaffPermissions.require(staff.role, "manage_staff")
    except PermissionError as e:
        return str(e), 403

    name = request.form.get("name", "").strip()
    role = request.form.get("role", "")
    if not name or not role:
        flash("Name and role are required.", "error")
        return redirect(url_for("staff.staff_view"))

    role_map = {
        "waiter": (Waiter, current_app.config["WAITERS"], "W"),
        "chef": (Chef, current_app.config["CHEFS"], "C"),
        "cashier": (Cashier, current_app.config["CASHIERS"], "CA"),
        "manager": (Manager, current_app.config["MANAGERS"], "M"),
    }

    if role not in role_map:
        flash("Invalid role.", "error")
        return redirect(url_for("staff.staff_view"))

    cls, staff_list, prefix = role_map[role]
    new_id = f"{prefix}{len(staff_list) + 1:02d}"
    new_staff = cls(new_id, name)
    staff_list.append(new_staff)
    flash(f"Staff member {name} ({role}) added.", "success")
    return redirect(url_for("staff.staff_view"))


@staff_bp.route("/staff/remove/<role>/<int:idx>", methods=["POST"])
def staff_remove(role: str, idx: int):
    staff = get_logged_in_staff(
        current_app.config["WAITERS"],
        current_app.config["CHEFS"],
        current_app.config["CASHIERS"],
        current_app.config["MANAGERS"]
    )
    if not staff:
        return redirect(url_for("auth.index"))
    try:
        StaffPermissions.require(staff.role, "manage_staff")
    except PermissionError as e:
        return str(e), 403

    role_key_map = {
        "waiter": current_app.config["WAITERS"],
        "chef": current_app.config["CHEFS"],
        "cashier": current_app.config["CASHIERS"],
        "manager": current_app.config["MANAGERS"],
    }

    staff_list = role_key_map.get(role)
    if staff_list and 0 <= idx < len(staff_list):
        removed = staff_list.pop(idx)
        flash(f"Staff member {removed.name} removed.", "success")
    else:
        flash("Staff member not found.", "error")
    return redirect(url_for("staff.staff_view"))
