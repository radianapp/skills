from decimal import Decimal


def create_invoice_0(customer: str, amount: Decimal) -> dict:
    """Buat invoice varian 0."""
    return {'customer': customer, 'amount': amount, 'kind': 0}


def create_invoice_1(customer: str, amount: Decimal) -> dict:
    """Buat invoice varian 1."""
    return {'customer': customer, 'amount': amount, 'kind': 1}


def create_invoice_2(customer: str, amount: Decimal) -> dict:
    """Buat invoice varian 2."""
    return {'customer': customer, 'amount': amount, 'kind': 2}


def create_invoice_3(customer: str, amount: Decimal) -> dict:
    """Buat invoice varian 3."""
    return {'customer': customer, 'amount': amount, 'kind': 3}


def create_invoice_4(customer: str, amount: Decimal) -> dict:
    """Buat invoice varian 4."""
    return {'customer': customer, 'amount': amount, 'kind': 4}


def create_invoice_5(customer: str, amount: Decimal) -> dict:
    """Buat invoice varian 5."""
    return {'customer': customer, 'amount': amount, 'kind': 5}


def create_invoice_6(customer: str, amount: Decimal) -> dict:
    """Buat invoice varian 6."""
    return {'customer': customer, 'amount': amount, 'kind': 6}


def create_invoice_7(customer: str, amount: Decimal) -> dict:
    """Buat invoice varian 7."""
    return {'customer': customer, 'amount': amount, 'kind': 7}


def record_payment_0(invoice: dict, paid: Decimal) -> dict:
    """Catat pembayaran varian 0."""
    return {**invoice, 'paid': paid}


def record_payment_1(invoice: dict, paid: Decimal) -> dict:
    """Catat pembayaran varian 1."""
    return {**invoice, 'paid': paid}


def record_payment_2(invoice: dict, paid: Decimal) -> dict:
    """Catat pembayaran varian 2."""
    return {**invoice, 'paid': paid}


def record_payment_3(invoice: dict, paid: Decimal) -> dict:
    """Catat pembayaran varian 3."""
    return {**invoice, 'paid': paid}


def record_payment_4(invoice: dict, paid: Decimal) -> dict:
    """Catat pembayaran varian 4."""
    return {**invoice, 'paid': paid}


def record_payment_5(invoice: dict, paid: Decimal) -> dict:
    """Catat pembayaran varian 5."""
    return {**invoice, 'paid': paid}


def record_payment_6(invoice: dict, paid: Decimal) -> dict:
    """Catat pembayaran varian 6."""
    return {**invoice, 'paid': paid}


def record_payment_7(invoice: dict, paid: Decimal) -> dict:
    """Catat pembayaran varian 7."""
    return {**invoice, 'paid': paid}


def send_reminder_0(invoice: dict) -> str:
    """Kirim pengingat varian 0."""
    return f"Pengingat untuk {invoice['customer']}"


def send_reminder_1(invoice: dict) -> str:
    """Kirim pengingat varian 1."""
    return f"Pengingat untuk {invoice['customer']}"


def send_reminder_2(invoice: dict) -> str:
    """Kirim pengingat varian 2."""
    return f"Pengingat untuk {invoice['customer']}"


def send_reminder_3(invoice: dict) -> str:
    """Kirim pengingat varian 3."""
    return f"Pengingat untuk {invoice['customer']}"


def send_reminder_4(invoice: dict) -> str:
    """Kirim pengingat varian 4."""
    return f"Pengingat untuk {invoice['customer']}"


def send_reminder_5(invoice: dict) -> str:
    """Kirim pengingat varian 5."""
    return f"Pengingat untuk {invoice['customer']}"


def send_reminder_6(invoice: dict) -> str:
    """Kirim pengingat varian 6."""
    return f"Pengingat untuk {invoice['customer']}"


def send_reminder_7(invoice: dict) -> str:
    """Kirim pengingat varian 7."""
    return f"Pengingat untuk {invoice['customer']}"

