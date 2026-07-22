from __future__ import annotations

from pydantic import BaseModel
from pydantic import EmailStr
from pydantic import Field


class Customer(BaseModel):
    name: str | None = None
    email: EmailStr | None = None
    phone: str | None = None


class Store(BaseModel):
    name: str = Field(min_length=1)
    tagline: str | None = None
    postal_address: str | None = None
    phone_number: str | None = None
    website_url: str | None = None
    logo_url: str | None = None


class InvoiceItem(BaseModel):
    name: str = Field(min_length=1)
    quantity: int = Field(gt=0)
    unit_price: str
    total_price: str
    description: str | None = None


class Tax(BaseModel):
    name: str = Field(min_length=1)
    amount: float | int = Field(ge=0)


class Actions(BaseModel):
    cancel_url: str | None = None
    return_url: str | None = None
    callback_url: str | None = None
