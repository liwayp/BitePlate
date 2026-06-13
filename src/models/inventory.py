from patterns.state import InventoryState, InStockState, LowStockState, OutOfStockState


class InventoryItem:
    def __init__(self, name: str, quantity: int, unit: str = "units", low_threshold: int = 10):
        self._name = name
        self._quantity = quantity
        self._unit = unit
        self._low_threshold = low_threshold
        self._update_state()

    def _update_state(self):
        if self._quantity <= 0:
            self._state = OutOfStockState()
        elif self._quantity <= self._low_threshold:
            self._state = LowStockState(self._quantity)
        else:
            self._state = InStockState(self._quantity, self._low_threshold)

    @property
    def name(self) -> str:
        return self._name

    @property
    def quantity(self) -> int:
        return self._quantity

    @property
    def unit(self) -> str:
        return self._unit

    @property
    def state(self) -> InventoryState:
        return self._state

    def use(self, quantity: int) -> bool:
        if not self._state.can_use(quantity):
            return False
        self._quantity -= quantity
        self._update_state()
        return True

    def restock(self, quantity: int):
        self._quantity += quantity
        self._update_state()

    def get_status(self) -> str:
        return self._state.get_status()

    def get_color(self) -> str:
        return self._state.get_color()

    def to_dict(self) -> dict:
        return {
            "name": self._name,
            "quantity": self._quantity,
            "unit": self._unit,
            "status": self.get_status(),
            "color": self.get_color(),
            "low_threshold": self._low_threshold,
        }
