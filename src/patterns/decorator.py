from models.menu_item import MenuItem


class MenuItemDecorator(MenuItem):
    def __init__(self, menu_item: MenuItem, name: str, price: float):
        super().__init__(name, price)
        self._menu_item = menu_item

    @property
    def base_item(self) -> MenuItem:
        return self._menu_item

    def category(self) -> str:
        return self._menu_item.category()


class Patty(MenuItemDecorator):
    def __init__(self, menu_item: MenuItem, patty_type: str, price: float):
        super().__init__(menu_item, f"{menu_item.name} + {patty_type}", price)
        self._patty_type = patty_type

    @property
    def price(self) -> float:
        return round(self._menu_item.price + self._price, 2)

    @price.setter
    def price(self, value: float):
        self._price = value

    def __str__(self) -> str:
        return f"{self._menu_item.name} + {self._patty_type} (${self._price:.2f}) - ${self.price:.2f}"


class Topping(MenuItemDecorator):
    def __init__(self, menu_item: MenuItem, topping_name: str, price: float):
        super().__init__(menu_item, f"{menu_item.name} + {topping_name}", price)
        self._topping_name = topping_name

    @property
    def price(self) -> float:
        return round(self._menu_item.price + self._price, 2)

    @price.setter
    def price(self, value: float):
        self._price = value

    def __str__(self) -> str:
        return f"{self._menu_item.name} + {self._topping_name} (${self._price:.2f}) - ${self.price:.2f}"


class Sauce(MenuItemDecorator):
    def __init__(self, menu_item: MenuItem, sauce_name: str, price: float):
        super().__init__(menu_item, f"{menu_item.name} + {sauce_name}", price)
        self._sauce_name = sauce_name

    @property
    def price(self) -> float:
        return round(self._menu_item.price + self._price, 2)

    @price.setter
    def price(self, value: float):
        self._price = value

    def __str__(self) -> str:
        return f"{self._menu_item.name} + {self._sauce_name} (${self._price:.2f}) - ${self.price:.2f}"


class Side(MenuItemDecorator):
    def __init__(self, menu_item: MenuItem, side_name: str, price: float):
        super().__init__(menu_item, f"{menu_item.name} + {side_name}", price)
        self._side_name = side_name

    @property
    def price(self) -> float:
        return round(self._menu_item.price + self._price, 2)

    @price.setter
    def price(self, value: float):
        self._price = value

    def __str__(self) -> str:
        return f"{self._menu_item.name} + {self._side_name} (${self._price:.2f}) - ${self.price:.2f}"
