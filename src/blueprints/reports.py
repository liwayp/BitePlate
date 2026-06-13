from flask import Blueprint, render_template, redirect, url_for, current_app, Response
from blueprints.auth import get_logged_in_staff
from services.staff_permissions import StaffPermissions, PermissionError
from patterns.template_method import CSVReportGenerator, TextReportGenerator
from datetime import datetime

reports_bp = Blueprint("reports", __name__)


@reports_bp.route("/reports")
def reports_view():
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

    return render_template("reports.html", staff=staff)


@reports_bp.route("/reports/download/<format>")
def reports_download(format: str):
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

    report_data = {
        "summary": {
            "Total Orders": len(history),
            "Total Revenue": f"${history.total_revenue:.2f}",
            "Avg Spend Per Table": f"${history.average_spend_per_table:.2f}",
            "Most Frequent Item": history.most_frequent_item or "N/A",
        },
        "orders": [
            {
                "order_id": r.order_id,
                "table_number": r.table_number,
                "staff_id": r.staff_id,
                "total": r.total,
                "timestamp": r.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            }
            for r in history.records
        ],
        "top_items": history.top_items(10),
    }

    generators = {
        "csv": CSVReportGenerator(),
        "txt": TextReportGenerator(),
    }

    generator = generators.get(format)
    if not generator:
        return "Unsupported format. Use 'csv' or 'txt'.", 400

    content = generator.generate(report_data)
    filename = f"biteplate_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{generator.get_extension()}"

    return Response(
        content,
        mimetype=generator.get_content_type(),
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
