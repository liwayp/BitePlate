from .menu_item import MenuItem


class ComboMeal(MenuItem):
    def __init__(self, name: str, description: str = "", discount: float = 0.0):
        super().__init__(name, 0.0, description)
        self._discount = discount
        self._items: list[MenuItem] = []

    @property
    def price(self) -> float:
        total = sum(item.price for item in self._items)
        return round(total * (1 - self._discount), 2)

    @price.setter
    def price(self, value: float):
        pass

    def add_item(self, item: MenuItem):
        self._items.append(item)

    def remove_item(self, item: MenuItem):
        self._items.remove(item)

    @property
    def items(self) -> list[MenuItem]:
        return list(self._items)

    @property
    def discount(self) -> float:
        return self._discount

    def category(self) -> str:
        return "Combo Meal"

    def __str__(self) -> str:
        item_names = ", ".join(i.name for i in self._items)
        return f"{self._name} [{item_names}] - ${self.price:.2f} ({self._discount * 100:.0f}% off)"
