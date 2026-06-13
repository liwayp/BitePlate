from flask import Blueprint, render_template, redirect, url_for, flash
from blueprints.auth import get_logged_in_staff
from services.staff_permissions import PermissionError
from flask import current_app

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/dashboard")
def dashboard_view():
    staff = get_logged_in_staff(
        current_app.config["WAITERS"],
        current_app.config["CHEFS"],
        current_app.config["CASHIERS"],
        current_app.config["MANAGERS"]
    )
    if not staff:
        return redirect(url_for("auth.index"))
    table_service = current_app.config["TABLE_SERVICE"]
    table_data = table_service.get_all_dicts()
    return render_template("dashboard.html", staff=staff, tables=table_data)


@dashboard_bp.route("/tables/<int:num>/<action>")
def table_action(num: int, action: str):
    staff = get_logged_in_staff(
        current_app.config["WAITERS"],
        current_app.config["CHEFS"],
        current_app.config["CASHIERS"],
        current_app.config["MANAGERS"]
    )
    if not staff:
        return redirect(url_for("auth.index"))
    table_service = current_app.config["TABLE_SERVICE"]
    try:
        if action == "seat":
            from services.staff_permissions import StaffPermissions
            StaffPermissions.require(staff.role, "seat_table")
            table_service.seat(num)
            flash(f"Table {num} — customer seated.", "success")
        elif action == "request_bill":
            from services.staff_permissions import StaffPermissions
            StaffPermissions.require(staff.role, "view_bill")
            table_service.request_bill(num)
            flash(f"Table {num} — bill requested.", "info")
        elif action == "clear":
            from services.staff_permissions import StaffPermissions
            StaffPermissions.require(staff.role, "close_bill")
            table_service.clear(num)
            flash(f"Table {num} — cleared.", "success")
        elif action == "reset":
            from services.staff_permissions import StaffPermissions
            StaffPermissions.require(staff.role, "manage_staff")
            table_service.reset(num)
            flash(f"Table {num} — reset to free.", "success")
    except (RuntimeError, PermissionError) as e:
        flash(str(e), "error")
        return redirect(url_for("dashboard.dashboard_view"))
    return redirect(url_for("dashboard.dashboard_view"))
