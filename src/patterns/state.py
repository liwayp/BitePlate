from abc import ABC, abstractmethod


class InventoryState(ABC):
    @abstractmethod
    def can_use(self, quantity: int) -> bool:
        pass

    @abstractmethod
    def get_status(self) -> str:
        pass

    @abstractmethod
    def get_color(self) -> str:
        pass


class InStockState(InventoryState):
    def __init__(self, quantity: int, low_threshold: int):
        self._quantity = quantity
        self._low_threshold = low_threshold

    def can_use(self, quantity: int) -> bool:
        return self._quantity >= quantity

    def get_status(self) -> str:
        return "In Stock"

    def get_color(self) -> str:
        return "green"


class LowStockState(InventoryState):
    def __init__(self, quantity: int):
        self._quantity = quantity

    def can_use(self, quantity: int) -> bool:
        return self._quantity >= quantity

    def get_status(self) -> str:
        return "Low Stock"

    def get_color(self) -> str:
        return "yellow"


class OutOfStockState(InventoryState):
    def can_use(self, quantity: int) -> bool:
        return False

    def get_status(self) -> str:
        return "Out of Stock"

    def get_color(self) -> str:
        return "red"
