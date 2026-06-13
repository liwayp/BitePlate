from flask import Blueprint, render_template, redirect, url_for, current_app
from blueprints.auth import get_logged_in_staff
from models.combo_meal import ComboMeal

menu_bp = Blueprint("menu", __name__)


def get_menu_dict(item, idx: int):
    allergens = item.allergens if hasattr(item, "allergens") else []
    base_price = item.price
    items_inside = []
    if isinstance(item, ComboMeal):
        items_inside = [{"name": i.name, "price": i.price} for i in item.items]
    return {
        "idx": idx,
        "name": item.name,
        "category": item.category(),
        "price": base_price,
        "description": item.description,
        "allergens": allergens,
        "is_combo": isinstance(item, ComboMeal),
        "items_inside": items_inside,
        "discount": item.discount if isinstance(item, ComboMeal) else None,
    }


@menu_bp.route("/menu")
def menu_view():
    staff = get_logged_in_staff(
        current_app.config["WAITERS"],
        current_app.config["CHEFS"],
        current_app.config["CASHIERS"],
        current_app.config["MANAGERS"]
    )
    if not staff:
        return redirect(url_for("auth.index"))
    menu = current_app.config["MENU"]
    categories = sorted(set(item.category() for item in menu))
    menu_data = [get_menu_dict(item, i) for i, item in enumerate(menu)]
    return render_template("menu.html", staff=staff, menu=menu_data, categories=categories)
