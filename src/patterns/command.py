from abc import ABC, abstractmethod
from datetime import datetime


class Command(ABC):
    @abstractmethod
    def execute(self) -> str:
        pass

    @abstractmethod
    def undo(self) -> str:
        pass


class PrepareOrderCommand(Command):
    def __init__(self, chef_name: str, order_id: str, items_summary: str):
        self._chef_name = chef_name
        self._order_id = order_id
        self._items_summary = items_summary
        self._executed_at: datetime | None = None

    def execute(self) -> str:
        self._executed_at = datetime.now()
        return (
            f"[{self._executed_at.strftime('%H:%M:%S')}] Chef {self._chef_name} "
            f"started preparing Order {self._order_id}: {self._items_summary}"
        )

    def undo(self) -> str:
        return (
            f"Chef {self._chef_name} cancelled preparation of Order {self._order_id}. "
            f"Order returned to queue."
        )


class CancelOrderCommand(Command):
    def __init__(self, staff_name: str, order_id: str, reason: str):
        self._staff_name = staff_name
        self._order_id = order_id
        self._reason = reason
        self._executed_at: datetime | None = None

    def execute(self) -> str:
        self._executed_at = datetime.now()
        return (
            f"[{self._executed_at.strftime('%H:%M:%S')}] {self._staff_name} "
            f"cancelled Order {self._order_id}. Reason: {self._reason}"
        )

    def undo(self) -> str:
        return (
            f"Order {self._order_id} has been reinstated. "
            f"Cancellation by {self._staff_name} reversed."
        )


class KitchenQueue:
    def __init__(self):
        self._command_history: list[Command] = []

    def execute_command(self, command: Command) -> str:
        result = command.execute()
        self._command_history.append(command)
        return result

    def undo_last(self) -> str:
        if not self._command_history:
            raise RuntimeError("No commands to undo")
        command = self._command_history.pop()
        return command.undo()

    @property
    def history_size(self) -> int:
        return len(self._command_history)

    @property
    def command_history(self) -> list[Command]:
        return list(self._command_history)
