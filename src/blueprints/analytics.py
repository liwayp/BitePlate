from flask import Blueprint, render_template, redirect, url_for, current_app
from blueprints.auth import get_logged_in_staff
from services.staff_permissions import StaffPermissions, PermissionError

analytics_bp = Blueprint("analytics", __name__)


@analytics_bp.route("/analytics")
def analytics_view():
    staff = get_logged_in_staff(
        current_app.config["WAITERS"],
        current_app.config["CHEFS"],
        current_app.config["CASHIERS"],
        current_app.config["MANAGERS"]
    )
    if not staff:
        return redirect(url_for("auth.index"))
    try:
        StaffPermissions.require(staff.role, "view_analytics")
    except PermissionError as e:
        return str(e), 403

    history = current_app.config["HISTORY"]
    top_items = history.top_items(10)
    items_names = [it[0] for it in top_items]
    items_counts = [it[1] for it in top_items]

    return render_template("analytics.html", staff=staff,
                           total_orders=len(history),
                           total_revenue=history.total_revenue,
                           avg_spend=history.average_spend_per_table,
                           most_frequent=history.most_frequent_item or "N/A",
                           items_names=items_names,
                           items_counts=items_counts)
