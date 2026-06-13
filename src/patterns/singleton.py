from datetime import datetime, timedelta
from collections import Counter
from threading import Lock


class OrderRecord:
    def __init__(self, order_id: str, table_number: int, staff_id: str,
                 items: list[str], total: float):
        self._order_id = order_id
        self._table_number = table_number
        self._staff_id = staff_id
        self._items = items
        self._total = total
        self._timestamp = datetime.now()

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
    def items(self) -> list[str]:
        return list(self._items)

    @property
    def total(self) -> float:
        return self._total

    @property
    def timestamp(self) -> datetime:
        return self._timestamp

    def __str__(self) -> str:
        return (
            f"[{self._timestamp.strftime('%Y-%m-%d %H:%M:%S')}] "
            f"Order {self._order_id} (Table {self._table_number}, "
            f"Staff: {self._staff_id}) - ${self._total:.2f}"
        )


class OrderHistoryLog:
    _instance = None
    _lock = Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._records: list[OrderRecord] = []
        return cls._instance

    def append(self, record: OrderRecord):
        self._records.append(record)

    @property
    def records(self) -> list[OrderRecord]:
        return list(self._records)

    def get_orders_in_date_range(self, start: datetime, end: datetime) -> list[OrderRecord]:
        return [r for r in self._records if start <= r.timestamp <= end]

    def get_orders_for_table(self, table_number: int) -> list[OrderRecord]:
        return [r for r in self._records if r.table_number == table_number]

    @property
    def most_frequent_item(self) -> str | None:
        all_items = []
        for record in self._records:
            all_items.extend(record.items)
        if not all_items:
            return None
        counter = Counter(all_items)
        return counter.most_common(1)[0][0]

    def top_items(self, n: int = 10) -> list[tuple[str, int]]:
        all_items = []
        for record in self._records:
            all_items.extend(record.items)
        if not all_items:
            return []
        counter = Counter(all_items)
        return counter.most_common(n)

    @property
    def average_spend_per_table(self) -> float:
        if not self._records:
            return 0.0
        table_totals: dict[int, float] = {}
        for r in self._records:
            table_totals[r.table_number] = table_totals.get(r.table_number, 0) + r.total
        total = sum(table_totals.values())
        return round(total / len(table_totals), 2) if table_totals else 0.0

    @property
    def total_revenue(self) -> float:
        return round(sum(r.total for r in self._records), 2)

    def clear(self):
        self._records.clear()

    def __len__(self) -> int:
        return len(self._records)

    def __iter__(self):
        return iter(self._records)
