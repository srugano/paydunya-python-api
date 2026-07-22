from __future__ import annotations

from typing import Any

from paydunya.client import PaydunyaClient
from paydunya.models import Actions
from paydunya.models import Customer
from paydunya.models import InvoiceItem
from paydunya.models import Store
from paydunya.models import Tax


class Invoice:
    def __init__(
        self,
        client: PaydunyaClient,
        store: Store | None = None,
    ) -> None:
        self._client = client
        self.store = store or Store(name="")

        self.items: list[InvoiceItem] = []
        self.taxes: list[Tax] = []
        self.customer = Customer()
        self.channels: list[str] = []
        self.actions = Actions()

        self.total_amount: float = 0
        self.description: str = ""
        self.custom_data: dict[str, Any] = {}

    def set_total_amount(self, amount: float) -> None:
        self.total_amount = amount

    def set_description(self, description: str) -> None:
        self.description = description

    def set_cancel_url(self, url: str) -> None:
        self.actions.cancel_url = url

    def set_return_url(self, url: str) -> None:
        self.actions.return_url = url

    def set_callback_url(self, url: str) -> None:
        self.actions.callback_url = url

    def set_customer(self, name: str = "", email: str = "", phone: str = "") -> None:
        self.customer = Customer(name=name or None, email=email or None, phone=phone or None)

    def add_item(self, item: InvoiceItem) -> None:
        self.items.append(item)

    def add_items(self, items: list[InvoiceItem]) -> None:
        self.items.extend(items)

    def add_tax(self, name: str, amount: float | int) -> None:
        self.taxes.append(Tax(name=name, amount=amount))

    def add_custom_data(self, data: dict[str, Any]) -> None:
        self.custom_data.update(data)

    def add_channel(self, channel: str) -> None:
        self.channels.append(channel)

    def add_channels(self, channels: list[str]) -> None:
        self.channels.extend(channels)

    def calculate_total(self) -> float:
        return sum(float(item.total_price) for item in self.items)

    def _build_payload(self) -> dict[str, Any]:
        total = self.total_amount or self.calculate_total()

        items_dict: dict[str, Any] = {}
        for idx, item in enumerate(self.items):
            items_dict[f"item_{idx}"] = item.model_dump(exclude_none=True)

        taxes_dict: dict[str, Any] = {}
        for idx, tax in enumerate(self.taxes):
            taxes_dict[f"tax_{idx}"] = tax.model_dump(exclude_none=True)

        invoice_data: dict[str, Any] = {
            "total_amount": total,
            "description": self.description,
        }

        if items_dict:
            invoice_data["items"] = items_dict
        if taxes_dict:
            invoice_data["taxes"] = taxes_dict
        if self.channels:
            invoice_data["channels"] = self.channels

        customer_data = self.customer.model_dump(exclude_none=True)
        if customer_data:
            invoice_data["customer"] = customer_data

        payload: dict[str, Any] = {
            "invoice": invoice_data,
            "store": self.store.model_dump(exclude_none=True),
        }

        if self.custom_data:
            payload["custom_data"] = self.custom_data

        actions_data = self.actions.model_dump(exclude_none=True)
        if actions_data:
            payload["actions"] = actions_data

        return payload

    def create(self) -> dict[str, Any]:
        payload = self._build_payload()
        return self._client.post("checkout-invoice/create", payload)

    def confirm(self, token: str) -> dict[str, Any]:
        return self._client.get(f"checkout-invoice/confirm/{token}")
