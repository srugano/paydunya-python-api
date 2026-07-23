from __future__ import annotations

import json

from paydunya.client import TEST_BASE
from paydunya.direct_pay import DirectPay


def test_direct_pay_posts_correct_payload(client_test, mock_http):
    mock_http.add_response(
        method="POST",
        url=f"{TEST_BASE}/direct-pay/credit-account",
        json={
            "response_code": "00",
            "response_text": "Transaction completed successfully",
            "transaction_id": "TEST000001",
        },
    )

    dp = DirectPay(client_test)
    resp = dp.pay(account_alias="774563209", amount=4500)

    assert resp["transaction_id"] == "TEST000001"

    req = mock_http.get_requests()[0]
    payload = json.loads(req.content)
    assert payload["account_alias"] == "774563209"
    assert payload["amount"] == 4500
