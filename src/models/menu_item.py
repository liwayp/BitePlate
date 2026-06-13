from abc import ABC, abstractmethod


class MenuItem(ABC):
    def __init__(self, name: str, price: float, description: str = ""):
        self._name = name
        self._price = price
        self._description = description
        self._allergens: list[str] = []

    @property
    def name(self) -> str:
        return self._name

    @property
    def price(self) -> float:
        return self._price

    @price.setter
    def price(self, value: float):
        if value < 0:
            raise ValueError("Price cannot be negative")
        self._price = value

    @property
    def description(self) -> str:
        return self._description

    @property
    def allergens(self) -> list[str]:
        return list(self._allergens)

    def add_allergen(self, allergen: str):
        if allergen not in self._allergens:
            self._allergens.append(allergen)

    @abstractmethod
    def category(self) -> str:
        pass

    def __str__(self) -> str:
        return f"{self._name} ({self.category()}) - ${self._price:.2f}"


class Starter(MenuItem):
    def category(self) -> str:
        return "Starter"


class MainCourse(MenuItem):
    def category(self) -> str:
        return "Main Course"


class Dessert(MenuItem):
    def category(self) -> str:
        return "Dessert"


class Beverage(MenuItem):
    def category(self) -> str:
        return "Beverage"
