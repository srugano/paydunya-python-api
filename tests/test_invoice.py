from __future__ import annotations

import json

from paydunya.client import TEST_BASE
from paydunya.invoice import Invoice
from paydunya.models import InvoiceItem
from paydunya.models import Store


class TestInvoicePayload:
    def test_items_are_keyed_as_item_0(self, client_test, mock_http):
        store = Store(name="Test Shop")
        items = [
            InvoiceItem(
                name="Product A",
                quantity=2,
                unit_price="5000",
                total_price="10000",
                description="Desc A",
            )
        ]
        invoice = Invoice(client_test, store)
        invoice.add_items(items)
        invoice.set_total_amount(10000)

        mock_http.add_response(
            method="POST",
            url=f"{TEST_BASE}/checkout-invoice/create",
            json={"response_code": "00", "response_text": "OK"},
        )

        invoice.create()

        req = mock_http.get_requests()[0]
        payload = json.loads(req.content)

        assert "item_0" in payload["invoice"]["items"]
        assert payload["invoice"]["items"]["item_0"]["name"] == "Product A"
        assert payload["invoice"]["items"]["item_0"]["quantity"] == "2"

    def test_multiple_items_sequential_keys(self, client_test, mock_http):
        store = Store(name="Test Shop")
        items = [
            InvoiceItem(name="A", quantity=1, unit_price="10", total_price="10"),
            InvoiceItem(name="B", quantity=1, unit_price="20", total_price="20"),
            InvoiceItem(name="C", quantity=1, unit_price="30", total_price="30"),
        ]
        invoice = Invoice(client_test, store)
        invoice.add_items(items)
        invoice.set_total_amount(60)

        mock_http.add_response(
            method="POST",
            url=f"{TEST_BASE}/checkout-invoice/create",
            json={"response_code": "00"},
        )

        invoice.create()

        req = mock_http.get_requests()[0]
        payload = json.loads(req.content)

        assert list(payload["invoice"]["items"].keys()) == ["item_0", "item_1", "item_2"]

    def test_taxes_keyed_as_tax_0(self, client_test, mock_http):
        store = Store(name="Test Shop")
        invoice = Invoice(client_test, store)
        invoice.add_tax("TVA", 6300)
        invoice.set_total_amount(6300)

        mock_http.add_response(
            method="POST",
            url=f"{TEST_BASE}/checkout-invoice/create",
            json={"response_code": "00"},
        )

        invoice.create()

        req = mock_http.get_requests()[0]
        payload = json.loads(req.content)

        assert "tax_0" in payload["invoice"]["taxes"]
        assert payload["invoice"]["taxes"]["tax_0"]["name"] == "TVA"

    def test_empty_items_not_included_in_payload(self, client_test, mock_http):
        store = Store(name="Test Shop")
        invoice = Invoice(client_test, store)
        invoice.set_total_amount(500)
        invoice.set_description("Test invoice")

        mock_http.add_response(
            method="POST",
            url=f"{TEST_BASE}/checkout-invoice/create",
            json={"response_code": "00"},
        )

        invoice.create()

        req = mock_http.get_requests()[0]
        payload = json.loads(req.content)

        assert "items" not in payload["invoice"]

    def test_customer_node_in_payload(self, client_test, mock_http):
        store = Store(name="Test Shop")
        invoice = Invoice(client_test, store)
        invoice.set_total_amount(5000)
        invoice.set_customer(name="John Doe", email="john@example.com", phone="771111111")

        mock_http.add_response(
            method="POST",
            url=f"{TEST_BASE}/checkout-invoice/create",
            json={"response_code": "00"},
        )

        invoice.create()

        req = mock_http.get_requests()[0]
        payload = json.loads(req.content)

        assert "customer" in payload["invoice"]
        assert payload["invoice"]["customer"]["name"] == "John Doe"
        assert payload["invoice"]["customer"]["email"] == "john@example.com"
        assert payload["invoice"]["customer"]["phone"] == "771111111"

    def test_customer_not_included_when_empty(self, client_test, mock_http):
        store = Store(name="Test Shop")
        invoice = Invoice(client_test, store)
        invoice.set_total_amount(5000)

        mock_http.add_response(
            method="POST",
            url=f"{TEST_BASE}/checkout-invoice/create",
            json={"response_code": "00"},
        )

        invoice.create()

        req = mock_http.get_requests()[0]
        payload = json.loads(req.content)

        assert "customer" not in payload["invoice"]

    def test_channels_in_payload(self, client_test, mock_http):
        store = Store(name="Test Shop")
        invoice = Invoice(client_test, store)
        invoice.set_total_amount(5000)
        invoice.add_channels(["card", "wave-senegal"])

        mock_http.add_response(
            method="POST",
            url=f"{TEST_BASE}/checkout-invoice/create",
            json={"response_code": "00"},
        )

        invoice.create()

        req = mock_http.get_requests()[0]
        payload = json.loads(req.content)

        assert payload["invoice"]["channels"] == ["card", "wave-senegal"]

    def test_actions_in_payload(self, client_test, mock_http):
        store = Store(name="Test Shop")
        invoice = Invoice(client_test, store)
        invoice.set_total_amount(5000)
        invoice.set_cancel_url("https://example.com/cancel")
        invoice.set_return_url("https://example.com/return")
        invoice.set_callback_url("https://example.com/cb")

        mock_http.add_response(
            method="POST",
            url=f"{TEST_BASE}/checkout-invoice/create",
            json={"response_code": "00"},
        )

        invoice.create()

        req = mock_http.get_requests()[0]
        payload = json.loads(req.content)

        assert payload["actions"]["cancel_url"] == "https://example.com/cancel"
        assert payload["actions"]["return_url"] == "https://example.com/return"
        assert payload["actions"]["callback_url"] == "https://example.com/cb"

    def test_actions_not_included_when_empty(self, client_test, mock_http):
        store = Store(name="Test Shop")
        invoice = Invoice(client_test, store)
        invoice.set_total_amount(5000)

        mock_http.add_response(
            method="POST",
            url=f"{TEST_BASE}/checkout-invoice/create",
            json={"response_code": "00"},
        )

        invoice.create()

        req = mock_http.get_requests()[0]
        payload = json.loads(req.content)

        assert "actions" not in payload

    def test_custom_data_in_payload(self, client_test, mock_http):
        store = Store(name="Test Shop")
        invoice = Invoice(client_test, store)
        invoice.set_total_amount(5000)
        invoice.add_custom_data({"cart_id": 123, "coupon": "SUMMER"})

        mock_http.add_response(
            method="POST",
            url=f"{TEST_BASE}/checkout-invoice/create",
            json={"response_code": "00"},
        )

        invoice.create()

        req = mock_http.get_requests()[0]
        payload = json.loads(req.content)

        assert payload["custom_data"]["cart_id"] == 123
        assert payload["custom_data"]["coupon"] == "SUMMER"

    def test_confirm_is_get_request(self, client_test, mock_http):
        mock_http.add_response(
            method="GET",
            url=f"{TEST_BASE}/checkout-invoice/confirm/test_token_123",
            json={
                "response_code": "00",
                "response_text": "Transaction Found",
                "status": "completed",
            },
        )

        store = Store(name="Test Shop")
        invoice = Invoice(client_test, store)
        resp = invoice.confirm("test_token_123")

        assert resp["status"] == "completed"
        assert mock_http.get_requests()[0].method == "GET"

    def test_calculate_total(self, client_test):
        store = Store(name="Test Shop")
        items = [
            InvoiceItem(name="A", quantity=1, unit_price="100", total_price="100"),
            InvoiceItem(name="B", quantity=2, unit_price="200", total_price="400"),
        ]
        invoice = Invoice(client_test, store)
        invoice.add_items(items)

        assert invoice.calculate_total() == 500.0

    def test_total_amount_falls_back_to_calculated(self, client_test, mock_http):
        store = Store(name="Test Shop")
        items = [
            InvoiceItem(name="A", quantity=1, unit_price="100", total_price="150"),
        ]
        invoice = Invoice(client_test, store)
        invoice.add_items(items)

        mock_http.add_response(
            method="POST",
            url=f"{TEST_BASE}/checkout-invoice/create",
            json={"response_code": "00"},
        )

        invoice.create()

        req = mock_http.get_requests()[0]
        payload = json.loads(req.content)

        assert payload["invoice"]["total_amount"] == 150.0
