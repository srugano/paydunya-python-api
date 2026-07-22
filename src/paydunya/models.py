from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class Customer:
    name: str = ""
    email: str = ""
    phone: str = ""

    def asdict(self) -> dict[str, str]:
        return {k: v for k, v in self.__dict__.items() if v}


@dataclass
class Store:
    name: str
    tagline: str = ""
    postal_address: str = ""
    phone_number: str = ""
    website_url: str = ""
    logo_url: str = ""

    def asdict(self) -> dict[str, str]:
        return {k: v for k, v in self.__dict__.items() if v}


@dataclass
class InvoiceItem:
    name: str
    quantity: int
    unit_price: str
    total_price: str
    description: str = ""

    def asdict(self) -> dict[str, str]:
        return {
            "name": self.name,
            "quantity": str(self.quantity),
            "unit_price": self.unit_price,
            "total_price": self.total_price,
            "description": self.description,
        }


@dataclass
class Actions:
    cancel_url: str = ""
    return_url: str = ""
    callback_url: str = ""

    def asdict(self) -> dict[str, str]:
        return {k: v for k, v in self.__dict__.items() if v}


@dataclass
class Tax:
    name: str
    amount: float | int

    def asdict(self) -> dict[str, Any]:
        return {"name": self.name, "amount": self.amount}
