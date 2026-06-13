from flask import Blueprint, jsonify, current_app

api_bp = Blueprint("api", __name__)


@api_bp.route("/api/tables")
def api_tables():
    table_service = current_app.config["TABLE_SERVICE"]
    return jsonify(table_service.get_all_dicts())
