from abc import ABC, abstractmethod


class PricingStrategy(ABC):
    @abstractmethod
    def calculate_total(self, subtotal: float) -> float:
        pass


class StandardPricing(PricingStrategy):
    def calculate_total(self, subtotal: float) -> float:
        return subtotal


class HappyHourPricing(PricingStrategy):
    def __init__(self, discount_percent: float = 0.20):
        self._discount_percent = discount_percent

    def calculate_total(self, subtotal: float) -> float:
        return round(subtotal * (1 - self._discount_percent), 2)


class LoyaltyCardPricing(PricingStrategy):
    def __init__(self, discount_percent: float = 0.10, free_drink_price: float = 4.99):
        self._discount_percent = discount_percent
        self._free_drink_price = free_drink_price

    def calculate_total(self, subtotal: float) -> float:
        discounted = subtotal * (1 - self._discount_percent)
        return round(discounted - self._free_drink_price, 2)
