from abc import ABC, abstractmethod


class Observer(ABC):
    @abstractmethod
    def update(self, subject: 'Subject') -> None:
        pass


class Subject(ABC):
    @abstractmethod
    def attach(self, observer: Observer) -> None:
        pass

    @abstractmethod
    def detach(self, observer: Observer) -> None:
        pass

    @abstractmethod
    def notify(self) -> None:
        pass


class AllergyAlertSubject(Subject):
    def __init__(self):
        self._observers: list[Observer] = []
        self._allergen: str = ""
        self._item_name: str = ""
        self._table_number: int = 0

    def attach(self, observer: Observer) -> None:
        self._observers.append(observer)

    def detach(self, observer: Observer) -> None:
        self._observers.remove(observer)

    def notify(self) -> None:
        for observer in self._observers:
            observer.update(self)

    def trigger_alert(self, allergen: str, item_name: str, table_number: int):
        self._allergen = allergen
        self._item_name = item_name
        self._table_number = table_number
        self.notify()

    @property
    def allergen(self) -> str:
        return self._allergen

    @property
    def item_name(self) -> str:
        return self._item_name

    @property
    def table_number(self) -> int:
        return self._table_number


class WaiterNotifier(Observer):
    def __init__(self, waiter_name: str):
        self._waiter_name = waiter_name
        self._last_alert: str = ""

    def update(self, subject: Subject) -> None:
        if isinstance(subject, AllergyAlertSubject):
            self._last_alert = (
                f"[WAITER {self._waiter_name}] ALERT: Table {subject.table_number} "
                f"ordered '{subject.item_name}' containing {subject.allergen}. "
                f"Please check with customer."
            )

    @property
    def last_alert(self) -> str:
        return self._last_alert

    def __str__(self) -> str:
        return self._last_alert


class KitchenNotifier(Observer):
    def __init__(self, chef_name: str):
        self._chef_name = chef_name
        self._last_alert: str = ""

    def update(self, subject: Subject) -> None:
        if isinstance(subject, AllergyAlertSubject):
            self._last_alert = (
                f"[KITCHEN {self._chef_name}] ALERT: {subject.item_name} contains "
                f"{subject.allergen} (Table {subject.table_number}). "
                f"Use separate utensils and area."
            )

    @property
    def last_alert(self) -> str:
        return self._last_alert

    def __str__(self) -> str:
        return self._last_alert


class ManagerNotifier(Observer):
    def __init__(self, manager_name: str):
        self._manager_name = manager_name
        self._last_alert: str = ""

    def update(self, subject: Subject) -> None:
        if isinstance(subject, AllergyAlertSubject):
            self._last_alert = (
                f"[MANAGER {self._manager_name}] ALERT: Potential allergy incident "
                f"at Table {subject.table_number} - {subject.item_name} ({subject.allergen}). "
                f"Logged for compliance."
            )

    @property
    def last_alert(self) -> str:
        return self._last_alert

    def __str__(self) -> str:
        return self._last_alert
