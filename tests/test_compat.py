from __future__ import annotations

import json

import pytest
from pydantic import ValidationError

from paydunya import Invoice
from paydunya import InvoiceItem
from paydunya import Store
from paydunya.client import TEST_BASE
from paydunya.models import Actions
from paydunya.models import Customer
from paydunya.models import Tax


def test_invoice_with_module_level_api(client_test, mock_http):
    store = Store(name="Test Store")
    items = [
        InvoiceItem(
            name="Croco shoes",
            quantity=3,
            unit_price="10000",
            total_price="30000",
            description="Shoes",
        )
    ]
    invoice = Invoice(client_test, store)
    invoice.add_items(items)
    invoice.set_total_amount(30000)

    mock_http.add_response(
        method="POST",
        url=f"{TEST_BASE}/checkout-invoice/create",
        json={
            "response_code": "00",
            "response_text": "OK",
            "token": "test_token_abc",
        },
    )

    resp = invoice.create()
    assert resp["response_code"] == "00"
    assert resp["token"] == "test_token_abc"


def test_taxes_via_add_tax(client_test, mock_http):
    store = Store(name="Test Store")
    invoice = Invoice(client_test, store)
    invoice.set_total_amount(10000)
    invoice.add_tax("TVA (18%)", 1800)
    invoice.add_tax("Livraison", 1000)

    mock_http.add_response(
        method="POST",
        url=f"{TEST_BASE}/checkout-invoice/create",
        json={"response_code": "00"},
    )

    invoice.create()

    req = mock_http.get_requests()[0]
    payload = json.loads(req.content)
    taxes = payload["invoice"]["taxes"]
    assert taxes["tax_0"]["name"] == "TVA (18%)"
    assert taxes["tax_1"]["name"] == "Livraison"


def test_store_asdict_in_payload(client_test, mock_http):
    store = Store(
        name="Sandra's Store",
        tagline="Elegance is priceless",
        phone_number="336530583",
    )
    invoice = Invoice(client_test, store)
    invoice.set_total_amount(1000)

    mock_http.add_response(
        method="POST",
        url=f"{TEST_BASE}/checkout-invoice/create",
        json={"response_code": "00"},
    )

    invoice.create()

    req = mock_http.get_requests()[0]
    payload = json.loads(req.content)

    assert payload["store"]["name"] == "Sandra's Store"
    assert payload["store"]["tagline"] == "Elegance is priceless"
    assert payload["store"]["phone_number"] == "336530583"


def test_model_dump():
    item = InvoiceItem(name="X", quantity=1, unit_price="10", total_price="10")
    assert item.model_dump(exclude_none=True)["quantity"] == 1

    customer = Customer(name="John")
    assert customer.model_dump(exclude_none=True)["name"] == "John"
    assert "email" not in customer.model_dump(exclude_none=True)

    store = Store(name="Shop")
    assert store.model_dump(exclude_none=True) == {"name": "Shop"}

    tax = Tax(name="VAT", amount=18)
    assert tax.model_dump(exclude_none=True)["amount"] == 18

    actions = Actions()
    assert actions.model_dump(exclude_none=True) == {}


class TestModelValidation:
    def test_store_name_required(self):
        with pytest.raises(ValidationError):
            Store(name="")

    def test_invoice_item_quantity_positive(self):
        with pytest.raises(ValidationError):
            InvoiceItem(name="X", quantity=0, unit_price="10", total_price="10")

    def test_invoice_item_negative_quantity(self):
        with pytest.raises(ValidationError):
            InvoiceItem(name="X", quantity=-1, unit_price="10", total_price="10")

    def test_customer_invalid_email(self):
        with pytest.raises(ValidationError):
            Customer(email="not-an-email")

    def test_tax_negative_amount(self):
        with pytest.raises(ValidationError):
            Tax(name="VAT", amount=-1)

    def test_store_empty_optional_fields_excluded(self):
        store = Store(name="Shop")
        dumped = store.model_dump(exclude_none=True)
        assert dumped == {"name": "Shop"}
        assert "tagline" not in dumped
        assert "website_url" not in dumped
