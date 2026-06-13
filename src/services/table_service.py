from models.table import Table, TableStatus
from services.data_preloader import create_tables


class TableService:
    def __init__(self):
        self._tables: list[Table] = create_tables()

    def get_all(self) -> list[Table]:
        return self._tables

    def get_by_number(self, number: int) -> Table | None:
        return next((t for t in self._tables if t.number == number), None)

    def seat(self, number: int) -> None:
        table = self.get_by_number(number)
        if not table:
            raise RuntimeError(f"Table {number} not found")
        table.seat()

    def request_bill(self, number: int) -> None:
        table = self.get_by_number(number)
        if not table:
            raise RuntimeError(f"Table {number} not found")
        table.request_bill()

    def clear(self, number: int) -> None:
        table = self.get_by_number(number)
        if not table:
            raise RuntimeError(f"Table {number} not found")
        table.clear()

    def reset(self, number: int) -> None:
        table = self.get_by_number(number)
        if not table:
            raise RuntimeError(f"Table {number} not found")
        table.reset()

    def reserve(self, number: int) -> None:
        table = self.get_by_number(number)
        if not table:
            raise RuntimeError(f"Table {number} not found")
        table.reserve()

    def get_table_dict(self, t: Table) -> dict:
        color_map = {
            TableStatus.FREE: "bg-green-500",
            TableStatus.RESERVED: "bg-yellow-500",
            TableStatus.OCCUPIED: "bg-red-500",
            TableStatus.AWAITING_BILL: "bg-orange-500",
            TableStatus.CLEARED: "bg-gray-400",
        }
        return {
            "number": t.number,
            "capacity": t.capacity,
            "status": t.status.value,
            "color": color_map[t.status],
        }

    def get_all_dicts(self) -> list[dict]:
        return [self.get_table_dict(t) for t in self._tables]
