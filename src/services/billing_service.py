from datetime import datetime
from models.bill import Bill
from db.database import get_db


class BillingService:
    def __init__(self):
        self._bills: dict[int, Bill] = {}

    def get_bill(self, table_num: int) -> Bill | None:
        return self._bills.get(table_num)

    def create_bill_from_order(self, table_num: int, order) -> Bill:
        if table_num in self._bills:
            return self._bills[table_num]
        bill = Bill(table_num)
        for oi in order.items:
            bill.add_item(oi.menu_item.name, oi.quantity, oi.menu_item.price)
        self._bills[table_num] = bill
        self._save_to_db(bill)
        return bill

    def add_tip(self, table_num: int, amount: float) -> Bill | None:
        bill = self._bills.get(table_num)
        if bill:
            bill.add_tip(amount)
            self._update_in_db(bill)
        return bill

    def split_bill(self, table_num: int, num_guests: int) -> list[float] | None:
        bill = self._bills.get(table_num)
        if not bill:
            return None
        return bill.split_bill(num_guests)

    def mark_paid(self, table_num: int) -> bool:
        bill = self._bills.get(table_num)
        if not bill:
            return False
        bill.mark_paid()
        self._update_in_db(bill)
        return True

    def get_all_bills(self) -> dict[int, Bill]:
        return self._bills

    def _save_to_db(self, bill: Bill):
        db = get_db()
        db.execute(
            "INSERT OR REPLACE INTO bills (table_number, subtotal, tax, tip, total, paid, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (bill.table_number, bill.subtotal, bill.tax, bill.tip, bill.total,
             int(bill.paid), datetime.now().isoformat())
        )
        bill_row = db.fetch_one("SELECT id FROM bills WHERE table_number = ?", (bill.table_number,))
        if bill_row:
            bill_id = bill_row["id"]
            db.execute("DELETE FROM bill_items WHERE bill_id = ?", (bill_id,))
            for li in bill.line_items:
                db.execute(
                    "INSERT INTO bill_items (bill_id, name, quantity, unit_price) VALUES (?, ?, ?, ?)",
                    (bill_id, li.name, li.quantity, li.unit_price)
                )

    def _update_in_db(self, bill: Bill):
        db = get_db()
        db.execute(
            "UPDATE bills SET subtotal=?, tax=?, tip=?, total=?, paid=? WHERE table_number=?",
            (bill.subtotal, bill.tax, bill.tip, bill.total, int(bill.paid), bill.table_number)
        )

    def load_from_db(self):
        db = get_db()
        rows = db.fetch_all("SELECT * FROM bills WHERE paid = 0")
        for row in rows:
            bill = Bill(row["table_number"])
            bill._tip = row["tip"]
            items = db.fetch_all("SELECT * FROM bill_items WHERE bill_id = ?", (row["id"],))
            for item in items:
                bill.add_item(item["name"], item["quantity"], item["unit_price"])
            self._bills[row["table_number"]] = bill
