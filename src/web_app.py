import os
from flask import Flask
from flask_wtf.csrf import CSRFProtect
from dotenv import load_dotenv

from services.data_preloader import create_menu, create_tables, create_staff
from services.table_service import TableService
from services.billing_service import BillingService
from services.kitchen_service import KitchenService
from services.allergy_service import AllergyAlertService
from services.inventory_service import InventoryService
from patterns.singleton import OrderHistoryLog
from patterns.observer import AllergyAlertSubject
from patterns.adapter import LegacyKitchenDisplay, KitchenDisplayAdapter
from db.database import init_db

from blueprints import (
    auth_bp, dashboard_bp, menu_bp, orders_bp, kitchen_bp,
    billing_bp, analytics_bp, reservations_bp, api_bp, staff_bp, inventory_bp, reports_bp
)

load_dotenv()

csrf = CSRFProtect()


def create_app() -> Flask:
    app = Flask(__name__)
    app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key")

    csrf.init_app(app)

    db = init_db(os.environ.get("DATABASE_PATH", "biteplate.db"))

    menu = create_menu()
    waiters, chefs, cashiers, managers = create_staff()
    table_service = TableService()
    billing_service = BillingService()
    kitchen_service = KitchenService()
    allergy_service = AllergyAlertService()
    inventory_service = InventoryService()
    history = OrderHistoryLog()
    allergy_subject = AllergyAlertSubject()
    legacy_display = KitchenDisplayAdapter(LegacyKitchenDisplay("KDS-001"))

    billing_service.load_from_db()
    kitchen_service.load_from_db()

    app.config["MENU"] = menu
    app.config["WAITERS"] = waiters
    app.config["CHEFS"] = chefs
    app.config["CASHIERS"] = cashiers
    app.config["MANAGERS"] = managers
    app.config["TABLE_SERVICE"] = table_service
    app.config["BILLING_SERVICE"] = billing_service
    app.config["KITCHEN_SERVICE"] = kitchen_service
    app.config["ALLERGY_SERVICE"] = allergy_service
    app.config["INVENTORY_SERVICE"] = inventory_service
    app.config["HISTORY"] = history
    app.config["ALLERGY_SUBJECT"] = allergy_subject
    app.config["LEGACY_DISPLAY"] = legacy_display
    app.config["ORDERS"] = {}
    app.config["RESERVATIONS"] = []

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(menu_bp)
    app.register_blueprint(orders_bp)
    app.register_blueprint(kitchen_bp)
    app.register_blueprint(billing_bp)
    app.register_blueprint(analytics_bp)
    app.register_blueprint(reservations_bp)
    app.register_blueprint(api_bp)
    app.register_blueprint(staff_bp)
    app.register_blueprint(inventory_bp)
    app.register_blueprint(reports_bp)

    csrf.exempt(orders_bp)
    csrf.exempt(kitchen_bp)
    csrf.exempt(billing_bp)
    csrf.exempt(api_bp)
    csrf.exempt(inventory_bp)

    return app


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    debug = os.environ.get("DEBUG", "True").lower() == "true"
    app = create_app()
    app.run(debug=debug, port=port)
