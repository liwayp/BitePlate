from enum import Enum


class TableStatus(Enum):
    FREE = "Free"
    RESERVED = "Reserved"
    OCCUPIED = "Occupied"
    AWAITING_BILL = "Awaiting Bill"
    CLEARED = "Cleared"


class Table:
    def __init__(self, number: int, capacity: int):
        self._number = number
        self._capacity = capacity
        self._status = TableStatus.FREE

    @property
    def number(self) -> int:
        return self._number

    @property
    def capacity(self) -> int:
        return self._capacity

    @property
    def status(self) -> TableStatus:
        return self._status

    def seat(self):
        if self._status not in (TableStatus.FREE, TableStatus.RESERVED):
            raise RuntimeError(f"Cannot seat table {self._number}: current status is {self._status.value}")
        self._status = TableStatus.OCCUPIED

    def request_bill(self):
        if self._status != TableStatus.OCCUPIED:
            raise RuntimeError(f"Table {self._number} is not occupied")
        self._status = TableStatus.AWAITING_BILL

    def clear(self):
        if self._status != TableStatus.AWAITING_BILL:
            raise RuntimeError(f"Table {self._number} is not awaiting bill")
        self._status = TableStatus.CLEARED

    def reset(self):
        self._status = TableStatus.FREE

    def reserve(self):
        if self._status != TableStatus.FREE:
            raise RuntimeError(f"Cannot reserve table {self._number}: current status is {self._status.value}")
        self._status = TableStatus.RESERVED

    def __str__(self) -> str:
        return f"Table {self._number} (Cap: {self._capacity}) [{self._status.value}]"
