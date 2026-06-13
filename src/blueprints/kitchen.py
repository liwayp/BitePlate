from flask import Blueprint, render_template, redirect, url_for, jsonify, current_app
from blueprints.auth import get_logged_in_staff
from models.staff import StaffRole
from services.staff_permissions import StaffPermissions, PermissionError

kitchen_bp = Blueprint("kitchen", __name__)


@kitchen_bp.route("/kitchen")
def kitchen_view():
    staff = get_logged_in_staff(
        current_app.config["WAITERS"],
        current_app.config["CHEFS"],
        current_app.config["CASHIERS"],
        current_app.config["MANAGERS"]
    )
    if not staff:
        return redirect(url_for("auth.index"))
    try:
        StaffPermissions.require(staff.role, "view_kitchen_queue")
    except PermissionError as e:
        return str(e), 403

    kitchen_service = current_app.config["KITCHEN_SERVICE"]
    pending = kitchen_service.get_pending()
    preparing = kitchen_service.get_preparing()
    completed = kitchen_service.get_completed()

    return render_template("kitchen.html", staff=staff,
                           pending=pending, preparing=preparing, completed=completed,
                           can_undo=staff.role == StaffRole.MANAGER)


@kitchen_bp.route("/kitchen/undo", methods=["POST"])
def kitchen_undo():
    staff = get_logged_in_staff(
        current_app.config["WAITERS"],
        current_app.config["CHEFS"],
        current_app.config["CASHIERS"],
        current_app.config["MANAGERS"]
    )
    if not staff or staff.role != StaffRole.MANAGER:
        return "Forbidden", 403
    kitchen_service = current_app.config["KITCHEN_SERVICE"]
    try:
        result = kitchen_service.undo_last()
        return jsonify({"result": result})
    except RuntimeError as e:
        return str(e), 400


@kitchen_bp.route("/kitchen/start/<int:table_num>", methods=["POST"])
def kitchen_start(table_num: int):
    staff = get_logged_in_staff(
        current_app.config["WAITERS"],
        current_app.config["CHEFS"],
        current_app.config["CASHIERS"],
        current_app.config["MANAGERS"]
    )
    if not staff:
        return "Unauthorized", 401
    kitchen_service = current_app.config["KITCHEN_SERVICE"]
    from services.order_service import format_ready_time
    order = kitchen_service.start_order(table_num, staff.name)
    if order:
        return jsonify({"ok": True, "ready_time": format_ready_time(order["est_minutes"], order["queued_at"])})
    return "Order not found or already started", 404


@kitchen_bp.route("/kitchen/complete/<int:table_num>", methods=["POST"])
def kitchen_complete(table_num: int):
    staff = get_logged_in_staff(
        current_app.config["WAITERS"],
        current_app.config["CHEFS"],
        current_app.config["CASHIERS"],
        current_app.config["MANAGERS"]
    )
    if not staff:
        return "Unauthorized", 401
    kitchen_service = current_app.config["KITCHEN_SERVICE"]
    order = kitchen_service.complete_order(table_num)
    if order:
        return jsonify({"ok": True})
    return "Order not found or not in progress", 404


@kitchen_bp.route("/kitchen/clear/<int:table_num>", methods=["POST"])
def kitchen_clear(table_num: int):
    staff = get_logged_in_staff(
        current_app.config["WAITERS"],
        current_app.config["CHEFS"],
        current_app.config["CASHIERS"],
        current_app.config["MANAGERS"]
    )
    if not staff:
        return "Unauthorized", 401
    kitchen_service = current_app.config["KITCHEN_SERVICE"]
    kitchen_service.clear_order(table_num)
    return jsonify({"ok": True})
