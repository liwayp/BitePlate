from models.inventory import InventoryItem


class InventoryService:
    def __init__(self):
        self._items: dict[str, InventoryItem] = {}
        self._init_default_inventory()

    def _init_default_inventory(self):
        default_items = [
            ("Beef Patty", 50, "pcs", 15),
            ("Chicken Breast", 40, "pcs", 10),
            ("Salmon Fillet", 30, "pcs", 8),
            ("Pasta", 25, "kg", 5),
            ("Bread", 60, "pcs", 20),
            ("Cheese", 15, "kg", 3),
            ("Lettuce", 20, "heads", 5),
            ("Tomato", 40, "pcs", 10),
            ("Potato", 50, "kg", 10),
            ("Rice", 30, "kg", 5),
            ("Cooking Oil", 20, "liters", 5),
            ("Butter", 10, "kg", 2),
            ("Milk", 25, "liters", 5),
            ("Eggs", 100, "pcs", 20),
            ("Flour", 40, "kg", 10),
            ("Sugar", 20, "kg", 5),
            ("Coffee Beans", 8, "kg", 2),
            ("Orange Juice", 15, "liters", 3),
        ]
        for name, qty, unit, threshold in default_items:
            self._items[name.lower()] = InventoryItem(name, qty, unit, threshold)

    def get_all(self) -> list[InventoryItem]:
        return list(self._items.values())

    def get_item(self, name: str) -> InventoryItem | None:
        return self._items.get(name.lower())

    def use_item(self, name: str, quantity: int) -> bool:
        item = self.get_item(name)
        if not item:
            return False
        return item.use(quantity)

    def restock_item(self, name: str, quantity: int) -> bool:
        item = self.get_item(name)
        if not item:
            return False
        item.restock(quantity)
        return True

    def add_item(self, name: str, quantity: int, unit: str, low_threshold: int) -> InventoryItem:
        item = InventoryItem(name, quantity, unit, low_threshold)
        self._items[name.lower()] = item
        return item

    def remove_item(self, name: str) -> bool:
        if name.lower() in self._items:
            del self._items[name.lower()]
            return True
        return False

    def get_low_stock(self) -> list[InventoryItem]:
        return [item for item in self._items.values() if item.get_status() == "Low Stock"]

    def get_out_of_stock(self) -> list[InventoryItem]:
        return [item for item in self._items.values() if item.get_status() == "Out of Stock"]

    def get_all_dicts(self) -> list[dict]:
        return [item.to_dict() for item in self._items.values()]
