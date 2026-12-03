from decimal import Decimal

from billing.services import create_invoice_0, record_payment_0, send_reminder_0


def test_flow():
    inv = create_invoice_0("A", Decimal("10"))
    assert record_payment_0(inv, Decimal("10"))["paid"] == Decimal("10")
    assert "A" in send_reminder_0(inv)
