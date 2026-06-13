from flask import Blueprint, render_template, request, redirect, url_for, jsonify, current_app, flash
from blueprints.auth import get_logged_in_staff
from models.table import TableStatus
from services.staff_permissions import StaffPermissions, PermissionError
from schemas.validation import TipRequest, SplitRequest, ValidationError

billing_bp = Blueprint("billing", __name__)


@billing_bp.route("/billing/<int:table_num>")
def billing_view(table_num: int):
    staff = get_logged_in_staff(
        current_app.config["WAITERS"],
        current_app.config["CHEFS"],
        current_app.config["CASHIERS"],
        current_app.config["MANAGERS"]
    )
    if not staff:
        return redirect(url_for("auth.index"))
    try:
        StaffPermissions.require(staff.role, "view_bill")
    except PermissionError as e:
        return str(e), 403

    billing_service = current_app.config["BILLING_SERVICE"]
    orders = current_app.config["ORDERS"]

    if not billing_service.get_bill(table_num) and table_num in orders:
        billing_service.create_bill_from_order(table_num, orders[table_num])

    bill = billing_service.get_bill(table_num)
    return render_template("billing.html", staff=staff, bill=bill, table_num=table_num)


@billing_bp.route("/billing/<int:table_num>/pay", methods=["POST"])
def bill_pay(table_num: int):
    staff = get_logged_in_staff(
        current_app.config["WAITERS"],
        current_app.config["CHEFS"],
        current_app.config["CASHIERS"],
        current_app.config["MANAGERS"]
    )
    if not staff:
        return redirect(url_for("auth.index"))

    billing_service = current_app.config["BILLING_SERVICE"]
    table_service = current_app.config["TABLE_SERVICE"]

    billing_service.mark_paid(table_num)
    try:
        table_service.clear(table_num)
    except RuntimeError:
        pass
    try:
        table_service.reset(table_num)
    except RuntimeError:
        pass
    flash(f"Table {table_num} — bill paid. Table is now free.", "success")
    return redirect(url_for("dashboard.dashboard_view"))


@billing_bp.route("/billing/<int:table_num>/tip", methods=["POST"])
def bill_tip(table_num: int):
    data = request.get_json()
    try:
        tip_req = TipRequest.from_dict(data)
    except ValidationError as e:
        return jsonify({"error": str(e)}), 400

    billing_service = current_app.config["BILLING_SERVICE"]
    bill = billing_service.add_tip(table_num, tip_req.amount)
    if bill:
        return jsonify({"total": bill.total, "tip": bill.tip, "tax": bill.tax, "subtotal": bill.subtotal})
    return "Not found", 404


@billing_bp.route("/billing/<int:table_num>/split", methods=["POST"])
def bill_split(table_num: int):
    data = request.get_json()
    try:
        split_req = SplitRequest.from_dict(data)
    except ValidationError as e:
        return jsonify({"error": str(e)}), 400

    billing_service = current_app.config["BILLING_SERVICE"]
    shares = billing_service.split_bill(table_num, split_req.guests)
    if shares:
        return jsonify({"shares": shares})
    return "Not found", 404


@billing_bp.route("/billing-dashboard")
def billing_dashboard():
    staff = get_logged_in_staff(
        current_app.config["WAITERS"],
        current_app.config["CHEFS"],
        current_app.config["CASHIERS"],
        current_app.config["MANAGERS"]
    )
    if not staff:
        return redirect(url_for("auth.index"))

    table_service = current_app.config["TABLE_SERVICE"]
    billing_service = current_app.config["BILLING_SERVICE"]

    table_data = table_service.get_all_dicts()
    unpaid_tables = [t for t in table_service.get_all() if t.status == TableStatus.AWAITING_BILL]
    return render_template("billing_dashboard.html", staff=staff, tables=table_data,
                           bills_by_table=billing_service.get_all_bills(),
                           no_bills=len(unpaid_tables) == 0)


@billing_bp.route("/api/bill/<int:table_num>")
def api_bill(table_num: int):
    billing_service = current_app.config["BILLING_SERVICE"]
    bill = billing_service.get_bill(table_num)
    if not bill:
        return jsonify(None)
    return jsonify({
        "subtotal": bill.subtotal,
        "tax": bill.tax,
        "tip": bill.tip,
        "total": bill.total,
        "paid": bill.paid,
        "line_items": [{"name": li.name, "qty": li.quantity,
                        "unit_price": li.unit_price, "total": li.total}
                       for li in bill.line_items],
    })
