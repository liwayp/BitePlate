from datetime import datetime, timedelta
from models.menu_item import MenuItem
from models.combo_meal import ComboMeal


EST_TIMES = {
    "Starter": 8,
    "Main Course": 18,
    "Dessert": 5,
    "Beverage": 2,
    "Combo Meal": 20,
}


def estimate_prep_minutes(items: list[MenuItem]) -> int:
    if not items:
        return 0
    max_minutes = 0
    for item in items:
        if isinstance(item, ComboMeal):
            combo_minutes = max(
                EST_TIMES.get(i.category(), 10) for i in item.items
            ) if item.items else 20
            max_minutes = max(max_minutes, combo_minutes)
        else:
            max_minutes = max(max_minutes, EST_TIMES.get(item.category(), 10))
    return max_minutes


def format_ready_time(est_minutes: int, queued_at: datetime) -> str:
    ready = queued_at + timedelta(minutes=est_minutes)
    return ready.strftime("%H:%M")


def format_elapsed(since: datetime) -> str:
    diff = datetime.now() - since
    mins = int(diff.total_seconds() // 60)
    if mins < 1:
        return "just now"
    if mins < 60:
        return f"{mins} min ago"
    hours = mins // 60
    return f"{hours}h {mins % 60}m ago"


def remaining_minutes(est_minutes: int, queued_at: datetime) -> int:
    elapsed = (datetime.now() - queued_at).total_seconds() / 60
    return max(0, int(est_minutes - elapsed))
