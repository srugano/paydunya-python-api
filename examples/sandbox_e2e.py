"""End-to-end sandbox test for PayDunya PAR API.

Usage:
    Set your test API keys as environment variables, then run:

        PAYDUNYA_MASTER_KEY="..."  \\
        PAYDUNYA_PRIVATE_KEY="test_private_..."  \\
        PAYDUNYA_TOKEN="..." \\
        python examples/sandbox_e2e.py

The script creates a checkout invoice in test mode, prints the sandbox
payment page URL, and polls for the payment status until the
fictitious-customer payment is completed.
"""

from __future__ import annotations

import os
import sys
import time

from paydunya import Invoice
from paydunya import InvoiceItem
from paydunya import PaydunyaClient
from paydunya import Store


def main() -> None:
    master_key = os.environ.get("PAYDUNYA_MASTER_KEY")
    private_key = os.environ.get("PAYDUNYA_PRIVATE_KEY")
    token = os.environ.get("PAYDUNYA_TOKEN")

    if not all((master_key, private_key, token)):
        print("Missing API keys. Set PAYDUNYA_MASTER_KEY, PAYDUNYA_PRIVATE_KEY, "
              "PAYDUNYA_TOKEN environment variables.")
        sys.exit(1)

    client = PaydunyaClient(
        master_key=master_key,
        private_key=private_key,
        token=token,
        mode="test",
    )

    store = Store(name="Sandbox E2E Shop", tagline="End-to-end test store")
    items = [
        InvoiceItem(
            name="Test Product",
            quantity=1,
            unit_price="5000",
            total_price="5000",
            description="A sample product for sandbox testing",
        ),
    ]

    invoice = Invoice(client, store)
    invoice.add_items(items)
    invoice.set_total_amount(5000)
    invoice.set_description("Sandbox E2E test invoice")
    invoice.set_return_url("https://example.com/thanks")
    invoice.set_cancel_url("https://example.com/cancelled")

    print("Creating sandbox invoice...")
    response = invoice.create()
    payment_url = response.get("response_text", "")
    invoice_token = response.get("token", "")

    if not payment_url:
        print(f"Unexpected response from create: {response}")
        sys.exit(1)

    print(f"\n{'=' * 60}")
    print(" INVOICE CREATED")
    print(f"{'=' * 60}")
    print(f"  Token:       {invoice_token}")
    print(f"  Payment URL: {payment_url}")
    print(f"{'=' * 60}")

    print("""
=== SANDBOX PAYMENT INSTRUCTIONS ===

1. Open the Payment URL above in your browser.
2. On the PayDunya sandbox payment page, pay using your fictitious
   customer account credentials (email or phone number).
3. If you haven't created a fictitious customer yet:
   - Go to https://paydunya.com/integration-setups
   - Click the "Fictitious customers" tab
   - Create one with an email, phone, and a sufficient balance.
4. After payment, return to this terminal — the script will detect
   the completed payment automatically.
""")

    print("Waiting for payment (polling every 5 seconds, 3 min timeout)...")
    deadline = time.monotonic() + 180
    last_status = ""

    while time.monotonic() < deadline:
        try:
            result = invoice.confirm(invoice_token)
        except Exception as exc:
            print(f"  Confirm error: {exc}")
            time.sleep(5)
            continue

        status = result.get("status", "unknown")
        if status != last_status:
            print(f"  Status: {status}")
            last_status = status

        if status == "completed":
            print(f"\n{'=' * 60}")
            print(" PAYMENT CONFIRMED")
            print(f"{'=' * 60}")
            print(f"  Status:      {status}")
            print(f"  Token:       {invoice_token}")
            if "customer" in result:
                c = result["customer"]
                print(f"  Customer:    {c.get('name', '')} <{c.get('email', '')}>")
            if "receipt_url" in result:
                print(f"  Receipt:     {result['receipt_url']}")
            print(f"{'=' * 60}")
            return

        if status in ("cancelled", "failed"):
            print(f"\nPayment {status}. Run again to retry.")
            sys.exit(1)

        time.sleep(5)

    print("\nTimed out waiting for payment (3 minutes). The invoice may have expired.")
    sys.exit(1)


if __name__ == "__main__":
    main()
