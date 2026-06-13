from datetime import datetime


class Reservation:
    def __init__(self, reservation_id: str, customer_name: str, table_number: int,
                 party_size: int, time: datetime):
        self._reservation_id = reservation_id
        self._customer_name = customer_name
        self._table_number = table_number
        self._party_size = party_size
        self._time = time
        self._notified = False

    @property
    def reservation_id(self) -> str:
        return self._reservation_id

    @property
    def customer_name(self) -> str:
        return self._customer_name

    @property
    def table_number(self) -> int:
        return self._table_number

    @property
    def party_size(self) -> int:
        return self._party_size

    @property
    def time(self) -> datetime:
        return self._time

    @property
    def notified(self) -> bool:
        return self._notified

    def mark_notified(self):
        self._notified = True

    def __str__(self) -> str:
        return (
            f"Reservation {self._reservation_id}: {self._customer_name} "
            f"for {self._party_size} at Table {self._table_number} "
            f"on {self._time.strftime('%Y-%m-%d %H:%M')}"
        )
