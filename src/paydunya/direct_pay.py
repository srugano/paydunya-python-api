from __future__ import annotations

from paydunya.client import PaydunyaClient


class DirectPay:
    def __init__(self, client: PaydunyaClient) -> None:
        self._client = client

    def pay(self, account_alias: str, amount: float | int) -> dict:
        return self._client.post(
            "direct-pay/credit-account",
            {"account_alias": account_alias, "amount": amount},
        )
