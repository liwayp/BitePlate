from datetime import datetime
from patterns.command import PrepareOrderCommand, KitchenQueue
from services.order_service import estimate_prep_minutes, format_ready_time, format_elapsed, remaining_minutes
from db.database import get_db


class KitchenService:
    def __init__(self):
        self._kitchen_queue = KitchenQueue()
        self._orders: list[dict] = []

    def add_order(self, table_num: int, order_id: str, order_items: list[dict],
                  items_summary: str, staff_name: str, item_objects: list) -> dict:
        est_minutes = estimate_prep_minutes(item_objects)
        now = datetime.now()
        order = {
            "table_num": table_num,
            "order_id": order_id,
            "order_items": order_items,
            "items_summary": items_summary,
            "status": "pending",
            "queued_at": now,
            "started_at": None,
            "completed_at": None,
            "staff_name": staff_name,
            "est_minutes": est_minutes,
        }
        self._orders.append(order)
        self._save_to_db(order)
        return order

    def start_order(self, table_num: int, chef_name: str) -> dict | None:
        for o in self._orders:
            if o["table_num"] == table_num and o["status"] == "pending":
                o["status"] = "preparing"
                o["started_at"] = datetime.now()
                cmd = PrepareOrderCommand(chef_name, o["order_id"], o["items_summary"])
                self._kitchen_queue.execute_command(cmd)
                self._update_in_db(o)
                return o
        return None

    def complete_order(self, table_num: int) -> dict | None:
        for o in self._orders:
            if o["table_num"] == table_num and o["status"] == "preparing":
                o["status"] = "completed"
                o["completed_at"] = datetime.now()
                self._update_in_db(o)
                return o
        return None

    def clear_order(self, table_num: int) -> bool:
        new_list = [o for o in self._orders if not (o["table_num"] == table_num and o["status"] == "completed")]
        if len(new_list) < len(self._orders):
            self._orders.clear()
            self._orders.extend(new_list)
            db = get_db()
            db.execute("DELETE FROM kitchen_orders WHERE table_num = ? AND status = 'completed'", (table_num,))
            return True
        return False

    def undo_last(self) -> str:
        return self._kitchen_queue.undo_last()

    def can_undo(self) -> bool:
        return self._kitchen_queue.history_size > 0

    def get_pending(self) -> list[dict]:
        return [self._enrich(o) for o in self._orders if o["status"] == "pending"]

    def get_preparing(self) -> list[dict]:
        return [self._enrich(o) for o in self._orders if o["status"] == "preparing"]

    def get_completed(self) -> list[dict]:
        return [self._enrich(o) for o in self._orders if o["status"] == "completed"]

    def get_all(self) -> list[dict]:
        return self._orders

    def _enrich(self, o: dict) -> dict:
        elapsed = format_elapsed(o["queued_at"])
        ready_time = format_ready_time(o["est_minutes"], o["queued_at"])
        remaining = remaining_minutes(o["est_minutes"], o["queued_at"])
        return {**o, "elapsed": elapsed, "ready_time": ready_time, "remaining": remaining}

    def _save_to_db(self, order: dict):
        db = get_db()
        db.execute(
            "INSERT INTO kitchen_orders (order_id, table_num, items_summary, status, queued_at, "
            "started_at, completed_at, staff_name, est_minutes) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (order["order_id"], order["table_num"], order["items_summary"],
             order["status"], order["queued_at"].isoformat(),
             order["started_at"].isoformat() if order["started_at"] else None,
             order["completed_at"].isoformat() if order["completed_at"] else None,
             order["staff_name"], order["est_minutes"])
        )

    def _update_in_db(self, order: dict):
        db = get_db()
        db.execute(
            "UPDATE kitchen_orders SET status=?, started_at=?, completed_at=? WHERE order_id=?",
            (order["status"],
             order["started_at"].isoformat() if order["started_at"] else None,
             order["completed_at"].isoformat() if order["completed_at"] else None,
             order["order_id"])
        )

    def load_from_db(self):
        db = get_db()
        rows = db.fetch_all("SELECT * FROM kitchen_orders WHERE status != 'completed'")
        for row in rows:
            self._orders.append({
                "table_num": row["table_num"],
                "order_id": row["order_id"],
                "order_items": [],
                "items_summary": row["items_summary"],
                "status": row["status"],
                "queued_at": datetime.fromisoformat(row["queued_at"]),
                "started_at": datetime.fromisoformat(row["started_at"]) if row["started_at"] else None,
                "completed_at": datetime.fromisoformat(row["completed_at"]) if row["completed_at"] else None,
                "staff_name": row["staff_name"],
                "est_minutes": row["est_minutes"],
            })
