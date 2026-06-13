from flask import Blueprint, render_template, request, redirect, url_for, current_app, flash, jsonify
from blueprints.auth import get_logged_in_staff
from services.staff_permissions import StaffPermissions, PermissionError

inventory_bp = Blueprint("inventory", __name__)


@inventory_bp.route("/inventory")
def inventory_view():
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

    inventory_service = current_app.config["INVENTORY_SERVICE"]
    items = inventory_service.get_all_dicts()
    low_stock = len(inventory_service.get_low_stock())
    out_of_stock = len(inventory_service.get_out_of_stock())

    return render_template("inventory.html", staff=staff, items=items,
                           low_stock=low_stock, out_of_stock=out_of_stock)


@inventory_bp.route("/inventory/restock/<name>", methods=["POST"])
def inventory_restock(name: str):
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

    data = request.get_json()
    quantity = int(data.get("quantity", 0))
    if quantity <= 0:
        return jsonify({"error": "Quantity must be positive"}), 400

    inventory_service = current_app.config["INVENTORY_SERVICE"]
    if inventory_service.restock_item(name, quantity):
        flash(f"Restocked {name} (+{quantity})", "success")
        return jsonify({"ok": True})
    return jsonify({"error": "Item not found"}), 404


@inventory_bp.route("/inventory/use/<name>", methods=["POST"])
def inventory_use(name: str):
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

    data = request.get_json()
    quantity = int(data.get("quantity", 0))
    if quantity <= 0:
        return jsonify({"error": "Quantity must be positive"}), 400

    inventory_service = current_app.config["INVENTORY_SERVICE"]
    if inventory_service.use_item(name, quantity):
        flash(f"Used {name} (-{quantity})", "info")
        return jsonify({"ok": True})
    return jsonify({"error": "Not enough stock"}), 400


@inventory_bp.route("/inventory/add", methods=["POST"])
def inventory_add():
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
    quantity = int(request.form.get("quantity", 0))
    unit = request.form.get("unit", "units").strip()
    threshold = int(request.form.get("threshold", 10))

    if not name or quantity < 0:
        flash("Name and valid quantity are required.", "error")
        return redirect(url_for("inventory.inventory_view"))

    inventory_service = current_app.config["INVENTORY_SERVICE"]
    inventory_service.add_item(name, quantity, unit, threshold)
    flash(f"Added {name} to inventory.", "success")
    return redirect(url_for("inventory.inventory_view"))
