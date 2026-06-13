from datetime import datetime
from copy import deepcopy


class OrderMemento:
    def __init__(self, items: list, total: float, timestamp: datetime):
        self._items = deepcopy(items)
        self._total = total
        self._timestamp = timestamp

    @property
    def items(self) -> list:
        return deepcopy(self._items)

    @property
    def total(self) -> float:
        return self._total

    @property
    def timestamp(self) -> datetime:
        return self._timestamp


class OrderHistory:
    def __init__(self):
        self._mementos: list[OrderMemento] = []
        self._current_index: int = -1

    def save(self, items: list, total: float):
        memento = OrderMemento(items, total, datetime.now())
        if self._current_index < len(self._mementos) - 1:
            self._mementos = self._mementos[:self._current_index + 1]
        self._mementos.append(memento)
        self._current_index = len(self._mementos) - 1

    def undo(self) -> OrderMemento | None:
        if self._current_index > 0:
            self._current_index -= 1
            return self._mementos[self._current_index]
        return None

    def redo(self) -> OrderMemento | None:
        if self._current_index < len(self._mementos) - 1:
            self._current_index += 1
            return self._mementos[self._current_index]
        return None

    def can_undo(self) -> bool:
        return self._current_index > 0

    def can_redo(self) -> bool:
        return self._current_index < len(self._mementos) - 1

    def get_current(self) -> OrderMemento | None:
        if 0 <= self._current_index < len(self._mementos):
            return self._mementos[self._current_index]
        return None

    @property
    def history_size(self) -> int:
        return len(self._mementos)
