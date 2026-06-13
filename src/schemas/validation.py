from dataclasses import dataclass, field
from typing import Literal


class ValidationError(Exception):
    def __init__(self, errors: list[str]):
        self.errors = errors
        super().__init__(f"Validation failed: {'; '.join(errors)}")


@dataclass
class OrderItemRequest:
    idx: int
    qty: int

    def __post_init__(self):
        errors = []
        if self.idx < 0:
            errors.append("idx must be >= 0")
        if self.qty < 1 or self.qty > 99:
            errors.append("qty must be between 1 and 99")
        if errors:
            raise ValidationError(errors)


@dataclass
class OrderRequest:
    items: list[OrderItemRequest]
    strategy: str = "standard"

    def __post_init__(self):
        errors = []
        if not self.items:
            errors.append("items must not be empty")
        if self.strategy not in ("standard", "happy_hour", "loyalty"):
            errors.append("strategy must be standard, happy_hour, or loyalty")
        if errors:
            raise ValidationError(errors)

    @classmethod
    def from_dict(cls, data: dict) -> "OrderRequest":
        items = [OrderItemRequest(idx=it["idx"], qty=it["qty"]) for it in data.get("items", [])]
        return cls(items=items, strategy=data.get("strategy", "standard"))


@dataclass
class TipRequest:
    amount: float

    def __post_init__(self):
        if self.amount < 0:
            raise ValidationError(["amount must be >= 0"])

    @classmethod
    def from_dict(cls, data: dict) -> "TipRequest":
        return cls(amount=float(data.get("amount", 0)))


@dataclass
class SplitRequest:
    guests: int

    def __post_init__(self):
        if self.guests < 1 or self.guests > 50:
            raise ValidationError(["guests must be between 1 and 50"])

    @classmethod
    def from_dict(cls, data: dict) -> "SplitRequest":
        return cls(guests=int(data.get("guests", 1)))


@dataclass
class ReservationRequest:
    customer: str
    table_num: int
    party_size: int
    time: str

    @classmethod
    def from_dict(cls, data: dict) -> "ReservationRequest":
        return cls(
            customer=data.get("customer", ""),
            table_num=int(data.get("table_num", 0)),
            party_size=int(data.get("party_size", 0)),
            time=data.get("time", "")
        )


@dataclass
class LoginRequest:
    role_idx: int
    staff_idx: int = 0

    @classmethod
    def from_dict(cls, data: dict) -> "LoginRequest":
        return cls(role_idx=int(data.get("role_idx", 1)), staff_idx=int(data.get("staff_idx", 0)))
