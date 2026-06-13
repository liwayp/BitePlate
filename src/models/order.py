from datetime import datetime
from .menu_item import MenuItem
from patterns.memento import OrderHistory


class OrderItem:
    def __init__(self, menu_item: MenuItem, quantity: int = 1):
        self._menu_item = menu_item
        self._quantity = quantity
        self._customizations: list[str] = []

    @property
    def menu_item(self) -> MenuItem:
        return self._menu_item

    @property
    def quantity(self) -> int:
        return self._quantity

    @quantity.setter
    def quantity(self, value: int):
        if value < 1:
            raise ValueError("Quantity must be at least 1")
        self._quantity = value

    @property
    def customizations(self) -> list[str]:
        return list(self._customizations)

    def add_customization(self, text: str):
        self._customizations.append(text)

    @property
    def subtotal(self) -> float:
        return round(self._menu_item.price * self._quantity, 2)

    def __str__(self) -> str:
        return f"{self._menu_item.name} x{self._quantity} = ${self.subtotal:.2f}"


class Order:
    def __init__(self, table_number: int, staff_id: str):
        self._order_id = f"ORD-{datetime.now().strftime('%Y%m%d%H%M%S')}-{table_number}"
        self._table_number = table_number
        self._staff_id = staff_id
        self._items: list[OrderItem] = []
        self._created_at = datetime.now()
        self._confirmed = False
        self._history = OrderHistory()

    @property
    def order_id(self) -> str:
        return self._order_id

    @property
    def table_number(self) -> int:
        return self._table_number

    @property
    def staff_id(self) -> str:
        return self._staff_id

    @property
    def created_at(self) -> datetime:
        return self._created_at

    @property
    def confirmed(self) -> bool:
        return self._confirmed

    def confirm(self):
        self._confirmed = True

    def add_item(self, item: OrderItem):
        self._history.save(self._items, self.total)
        self._items.append(item)

    def remove_item(self, item: OrderItem):
        if self._confirmed:
            raise RuntimeError("Cannot modify a confirmed order")
        self._history.save(self._items, self.total)
        self._items.remove(item)

    def undo(self) -> bool:
        if self._confirmed:
            return False
        memento = self._history.undo()
        if memento:
            self._items = memento.items
            return True
        return False

    def redo(self) -> bool:
        if self._confirmed:
            return False
        memento = self._history.redo()
        if memento:
            self._items = memento.items
            return True
        return False

    def can_undo(self) -> bool:
        return not self._confirmed and self._history.can_undo()

    def can_redo(self) -> bool:
        return not self._confirmed and self._history.can_redo()

    @property
    def items(self) -> list[OrderItem]:
        return list(self._items)

    @property
    def total(self) -> float:
        return round(sum(item.subtotal for item in self._items), 2)

    def __str__(self) -> str:
        status = "Confirmed" if self._confirmed else "Pending"
        return f"[{status}] {self._order_id} (Table {self._table_number}) - ${self.total:.2f}"
