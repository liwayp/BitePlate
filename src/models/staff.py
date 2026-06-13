from abc import ABC
from enum import Enum


class StaffRole(Enum):
    WAITER = "Waiter"
    CHEF = "Chef"
    CASHIER = "Cashier"
    MANAGER = "Manager"


class Staff(ABC):
    def __init__(self, staff_id: str, name: str, role: StaffRole):
        self._staff_id = staff_id
        self._name = name
        self._role = role

    @property
    def staff_id(self) -> str:
        return self._staff_id

    @property
    def name(self) -> str:
        return self._name

    @property
    def role(self) -> StaffRole:
        return self._role

    def __str__(self) -> str:
        return f"{self._name} ({self._role.value})"


class Waiter(Staff):
    def __init__(self, staff_id: str, name: str):
        super().__init__(staff_id, name, StaffRole.WAITER)


class Chef(Staff):
    def __init__(self, staff_id: str, name: str):
        super().__init__(staff_id, name, StaffRole.CHEF)


class Cashier(Staff):
    def __init__(self, staff_id: str, name: str):
        super().__init__(staff_id, name, StaffRole.CASHIER)


class Manager(Staff):
    def __init__(self, staff_id: str, name: str):
        super().__init__(staff_id, name, StaffRole.MANAGER)
