from flask import Blueprint, render_template, request, redirect, url_for, jsonify, current_app
from blueprints.auth import get_logged_in_staff
from blueprints.menu import get_menu_dict
from models.order import Order, OrderItem
from patterns.singleton import OrderRecord
from patterns.strategy import StandardPricing, HappyHourPricing, LoyaltyCardPricing
from services.staff_permissions import StaffPermissions, PermissionError
from schemas.validation import OrderRequest, ValidationError
from services.allergy_service import AllergyAlertService

orders_bp = Blueprint("orders", __name__)


@orders_bp.route("/order/<int:table_num>", methods=["GET", "POST"])
def order_view(table_num: int):
    staff = get_logged_in_staff(
        current_app.config["WAITERS"],
        current_app.config["CHEFS"],
        current_app.config["CASHIERS"],
        current_app.config["MANAGERS"]
    )
    if not staff:
        return redirect(url_for("auth.index"))
    try:
        StaffPermissions.require(staff.role, "take_order")
    except PermissionError as e:
        return str(e), 403

    if request.method == "POST":
        data = request.get_json()
        try:
            order_req = OrderRequest.from_dict(data)
        except ValidationError as e:
            return jsonify({"error": str(e)}), 400

        menu = current_app.config["MENU"]
        history = current_app.config["HISTORY"]
        kitchen_service = current_app.config["KITCHEN_SERVICE"]
        table_service = current_app.config["TABLE_SERVICE"]
        orders = current_app.config["ORDERS"]
        allergy_service = current_app.config["ALLERGY_SERVICE"]

        strategy_map = {
            "standard": StandardPricing(),
            "happy_hour": HappyHourPricing(),
            "loyalty": LoyaltyCardPricing(),
        }
        strat = strategy_map.get(order_req.strategy, StandardPricing())

        order = Order(table_num, staff.staff_id)
        item_objects = []
        for it in order_req.items:
            menu_item = menu[it.idx]
            order.add_item(OrderItem(menu_item, it.qty))
            item_objects.append(menu_item)

        allergy_alerts = allergy_service.check_order(item_objects, table_num, staff.name)

        order.confirm()
        total = strat.calculate_total(order.total)

        record = OrderRecord(
            order.order_id, table_num, staff.staff_id,
            [f"{oi.menu_item.name} x{oi.quantity}" for oi in order.items],
            total,
        )
        history.append(record)

        items_summary = ", ".join(f"{oi.menu_item.name} x{oi.quantity}" for oi in order.items)
        kitchen_service.add_order(
            table_num, order.order_id,
            [{"name": menu[it.idx].name, "qty": it.qty} for it in order_req.items],
            items_summary, staff.name,
            [menu[it.idx] for it in order_req.items]
        )

        t = table_service.get_by_number(table_num)
        if t and t.status.value in ('Free', 'Reserved'):
            table_service.seat(table_num)
        orders[table_num] = order

        return jsonify({
            "order_id": order.order_id,
            "total": total,
            "allergy_alerts": [a.to_dict() for a in allergy_alerts]
        })

    menu = current_app.config["MENU"]
    categories = sorted(set(item.category() for item in menu))
    menu_data = [get_menu_dict(item, i) for i, item in enumerate(menu)]
    return render_template("order.html", staff=staff, menu=menu_data,
                           categories=categories, table_num=table_num)
