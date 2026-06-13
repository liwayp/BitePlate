from flask import Blueprint, render_template, request, redirect, url_for, current_app, flash
from blueprints.auth import get_logged_in_staff
from models.reservation import Reservation
from datetime import datetime
from db.database import get_db

reservations_bp = Blueprint("reservations", __name__)


@reservations_bp.route("/reservations", methods=["GET", "POST"])
def reservations_view():
    staff = get_logged_in_staff(
        current_app.config["WAITERS"],
        current_app.config["CHEFS"],
        current_app.config["CASHIERS"],
        current_app.config["MANAGERS"]
    )
    if not staff:
        return redirect(url_for("auth.index"))

    reservations = current_app.config["RESERVATIONS"]
    table_service = current_app.config["TABLE_SERVICE"]

    if request.method == "POST":
        customer = request.form["customer"]
        table_num = int(request.form["table_num"])
        party_size = int(request.form["party_size"])
        time_str = request.form["time"]
        try:
            res_time = datetime.fromisoformat(time_str)
        except ValueError:
            res_time = datetime.now()
        rid = f"RES-{res_time.strftime('%Y%m%d%H%M')}-{table_num}"
        res = Reservation(rid, customer, table_num, party_size, res_time)
        reservations.append(res)
        try:
            table_service.reserve(table_num)
        except RuntimeError:
            pass
        db = get_db()
        db.execute(
            "INSERT INTO reservations (reservation_id, customer_name, table_number, party_size, reservation_time, notified, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (rid, customer, table_num, party_size, res_time.isoformat(), 0, datetime.now().isoformat())
        )
        flash(f"Reservation {rid} created for {customer}.", "success")
        return redirect(url_for("reservations.reservations_view"))

    return render_template("reservations.html", staff=staff, reservations=reservations)
