from __future__ import annotations

from paydunya.client import PaydunyaClient
from paydunya.exceptions import APIError


class DMP:
    def __init__(self, client: PaydunyaClient) -> None:
        self._client = client

    def create(
        self,
        amount: float | int,
        *,
        recipient_email: str | None = None,
        recipient_phone: str | None = None,
        support_fees: bool = False,
        send_notification: bool = True,
    ) -> dict:
        if amount < 200 or amount > 3_000_000:
            raise APIError("4000", "amount must be between 200 and 3,000,000")

        if not recipient_email and not recipient_phone:
            raise APIError("4000", "recipient_email or recipient_phone is required")

        payload: dict = {
            "amount": amount,
            "support_fees": 1 if support_fees else 0,
            "send_notification": 1 if send_notification else 0,
        }
        if recipient_email:
            payload["recipient_email"] = recipient_email
        if recipient_phone:
            payload["recipient_phone"] = recipient_phone

        return self._client.dmp_post("dmp-api", payload)

    def check_status(self, reference_number: str) -> dict:
        return self._client.dmp_post("dmp-api/check-status", {"reference_number": reference_number})
