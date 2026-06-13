from datetime import datetime


class AllergyAlert:
    def __init__(self, allergen: str, item_name: str, table_number: int, staff_name: str):
        self.allergen = allergen
        self.item_name = item_name
        self.table_number = table_number
        self.staff_name = staff_name
        self.timestamp = datetime.now()
        self.acknowledged = False

    def acknowledge(self):
        self.acknowledged = True

    def to_dict(self):
        return {
            "allergen": self.allergen,
            "item_name": self.item_name,
            "table_number": self.table_number,
            "staff_name": self.staff_name,
            "timestamp": self.timestamp.isoformat(),
            "acknowledged": self.acknowledged,
        }


class AllergyAlertService:
    def __init__(self):
        self._alerts: list[AllergyAlert] = []

    def check_order(self, items: list, table_number: int, staff_name: str) -> list[AllergyAlert]:
        new_alerts = []
        for item in items:
            if hasattr(item, 'allergens') and item.allergens:
                for allergen in item.allergens:
                    alert = AllergyAlert(allergen, item.name, table_number, staff_name)
                    new_alerts.append(alert)
                    self._alerts.append(alert)
        return new_alerts

    def get_alerts(self, limit: int = 10) -> list[AllergyAlert]:
        return self._alerts[-limit:]

    def get_unacknowledged(self) -> list[AllergyAlert]:
        return [a for a in self._alerts if not a.acknowledged]

    def acknowledge(self, index: int):
        if 0 <= index < len(self._alerts):
            self._alerts[index].acknowledge()
