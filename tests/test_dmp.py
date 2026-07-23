from __future__ import annotations

import json

import pytest
from pydantic import ValidationError

from paydunya.client import DMP_BASE
from paydunya.dmp import DMP
from paydunya.exceptions import APIError


class TestDMP:
    def test_create_minimal(self, client_test, mock_http):
        mock_http.add_response(
            method="POST",
            url=f"{DMP_BASE}/dmp-api",
            json={"response-code": "00", "message": "Payment request created"},
        )

        dmp = DMP(client_test)
        resp = dmp.create(amount=1250, recipient_email="test@example.com")

        assert resp["response-code"] == "00"

        req = mock_http.get_requests()[0]
        payload = json.loads(req.content)
        assert payload["amount"] == 1250
        assert payload["recipient_email"] == "test@example.com"
        assert payload["support_fees"] == 0
        assert payload["send_notification"] == 1

    def test_create_with_phone(self, client_test, mock_http):
        mock_http.add_response(
            method="POST",
            url=f"{DMP_BASE}/dmp-api",
            json={"response-code": "00", "message": "OK"},
        )

        dmp = DMP(client_test)
        resp = dmp.create(amount=500, recipient_phone="771234567")

        assert resp["response-code"] == "00"
        req = mock_http.get_requests()[0]
        payload = json.loads(req.content)
        assert payload["recipient_phone"] == "771234567"

    def test_create_with_both_email_and_phone(self, client_test, mock_http):
        mock_http.add_response(
            method="POST",
            url=f"{DMP_BASE}/dmp-api",
            json={"response-code": "00", "message": "OK"},
        )

        dmp = DMP(client_test)
        dmp.create(
            amount=1000,
            recipient_email="test@example.com",
            recipient_phone="771234567",
        )

        req = mock_http.get_requests()[0]
        payload = json.loads(req.content)
        assert "recipient_email" in payload
        assert "recipient_phone" in payload

    def test_create_with_support_fees(self, client_test, mock_http):
        mock_http.add_response(
            method="POST",
            url=f"{DMP_BASE}/dmp-api",
            json={"response-code": "00"},
        )

        dmp = DMP(client_test)
        dmp.create(amount=1000, recipient_email="a@b.com", support_fees=True)

        req = mock_http.get_requests()[0]
        payload = json.loads(req.content)
        assert payload["support_fees"] == 1

    def test_create_no_notification(self, client_test, mock_http):
        mock_http.add_response(
            method="POST",
            url=f"{DMP_BASE}/dmp-api",
            json={
                "response-code": "00",
                "reference_number": "4190239470044",
                "url": "https://pydu.me/k5Rrrj",
                "description": "Payment request created successfully",
            },
        )

        dmp = DMP(client_test)
        resp = dmp.create(
            amount=1250,
            recipient_email="test@example.com",
            send_notification=False,
        )

        assert resp["reference_number"] == "4190239470044"
        assert resp["url"] == "https://pydu.me/k5Rrrj"

        req = mock_http.get_requests()[0]
        payload = json.loads(req.content)
        assert payload["send_notification"] == 0

    def test_amount_below_minimum(self, client_test):
        dmp = DMP(client_test)
        with pytest.raises(ValidationError, match="greater than or equal to 200"):
            dmp.create(amount=50, recipient_email="a@b.com")

    def test_amount_above_maximum(self, client_test):
        dmp = DMP(client_test)
        with pytest.raises(ValidationError, match="less than or equal to"):
            dmp.create(amount=5_000_000, recipient_email="a@b.com")

    def test_no_recipient(self, client_test):
        dmp = DMP(client_test)
        with pytest.raises(ValidationError, match="recipient"):
            dmp.create(amount=500)

    def test_invalid_email(self, client_test):
        dmp = DMP(client_test)
        with pytest.raises(ValidationError, match="email"):
            dmp.create(amount=500, recipient_email="not-an-email")

    def test_check_status(self, client_test, mock_http):
        mock_http.add_response(
            method="POST",
            url=f"{DMP_BASE}/dmp-api/check-status",
            json={"response-code": "00", "status": "completed"},
        )

        dmp = DMP(client_test)
        resp = dmp.check_status("4190239470044")

        assert resp["status"] == "completed"
        req = mock_http.get_requests()[0]
        payload = json.loads(req.content)
        assert payload["reference_number"] == "4190239470044"

    def test_api_error_4004(self, client_test, mock_http):
        mock_http.add_response(
            method="POST",
            url=f"{DMP_BASE}/dmp-api",
            json={"response-code": "4004", "message": "Payment request not found"},
        )

        dmp = DMP(client_test)
        with pytest.raises(APIError, match="4004"):
            dmp.create(amount=500, recipient_email="a@b.com")
