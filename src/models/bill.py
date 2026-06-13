from .menu_item import MenuItem


class BillLineItem:
    def __init__(self, name: str, quantity: int, unit_price: float):
        self._name = name
        self._quantity = quantity
        self._unit_price = unit_price

    @property
    def name(self) -> str:
        return self._name

    @property
    def quantity(self) -> int:
        return self._quantity

    @property
    def unit_price(self) -> float:
        return self._unit_price

    @property
    def total(self) -> float:
        return round(self._unit_price * self._quantity, 2)

    def __str__(self) -> str:
        return f"{self._name} x{self._quantity} @ ${self._unit_price:.2f} = ${self.total:.2f}"


class Bill:
    def __init__(self, table_number: int):
        self._table_number = table_number
        self._line_items: list[BillLineItem] = []
        self._tip: float = 0.0
        self._tax_rate: float = 0.08
        self._paid = False

    @property
    def table_number(self) -> int:
        return self._table_number

    @property
    def paid(self) -> bool:
        return self._paid

    def add_item(self, name: str, quantity: int, unit_price: float):
        self._line_items.append(BillLineItem(name, quantity, unit_price))

    @property
    def line_items(self) -> list[BillLineItem]:
        return list(self._line_items)

    @property
    def subtotal(self) -> float:
        return round(sum(item.total for item in self._line_items), 2)

    @property
    def tip(self) -> float:
        return self._tip

    def add_tip(self, amount: float):
        if amount < 0:
            raise ValueError("Tip cannot be negative")
        self._tip = round(amount, 2)

    @property
    def tax(self) -> float:
        return round(self.subtotal * self._tax_rate, 2)

    @property
    def total(self) -> float:
        return round(self.subtotal + self.tax + self._tip, 2)

    def mark_paid(self):
        self._paid = True

    def split_bill(self, num_guests: int) -> list[float]:
        if num_guests < 1:
            raise ValueError("Number of guests must be at least 1")
        per_person = round(self.total / num_guests, 2)
        shares = [per_person] * num_guests
        remainder = round(self.total - per_person * num_guests, 2)
        shares[-1] += remainder
        return shares

    def __str__(self) -> str:
        status = "PAID" if self._paid else "UNPAID"
        lines = "\n".join(f"  {li}" for li in self._line_items)
        return (
            f"Bill (Table {self._table_number}) [{status}]\n"
            f"{lines}\n"
            f"Subtotal: ${self.subtotal:.2f}\n"
            f"Tax ({(self._tax_rate * 100):.0f}%): ${self.tax:.2f}\n"
            f"Tip: ${self._tip:.2f}\n"
            f"Total: ${self.total:.2f}"
        )
