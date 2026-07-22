from __future__ import annotations

from pydantic import BaseModel
from pydantic import EmailStr
from pydantic import Field
from pydantic import model_validator

from paydunya.client import PaydunyaClient


class _DMPRequest(BaseModel):
    amount: float | int = Field(ge=200, le=3_000_000)
    recipient_email: EmailStr | None = None
    recipient_phone: str | None = None
    support_fees: bool = False
    send_notification: bool = True

    @model_validator(mode="after")
    def _check_recipient(self) -> _DMPRequest:
        if not self.recipient_email and not self.recipient_phone:
            raise ValueError("recipient_email or recipient_phone is required")
        return self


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
        req = _DMPRequest(
            amount=amount,
            recipient_email=recipient_email,
            recipient_phone=recipient_phone,
            support_fees=support_fees,
            send_notification=send_notification,
        )

        payload: dict = {
            "amount": req.amount,
            "support_fees": 1 if req.support_fees else 0,
            "send_notification": 1 if req.send_notification else 0,
        }
        if req.recipient_email:
            payload["recipient_email"] = req.recipient_email
        if req.recipient_phone:
            payload["recipient_phone"] = req.recipient_phone

        return self._client.dmp_post("dmp-api", payload)

    def check_status(self, reference_number: str) -> dict:
        return self._client.dmp_post("dmp-api/check-status", {"reference_number": reference_number})
