from decimal import Decimal

from reports import services
from reports.registry import get_exporter
from reports.services import export_csv, render_summary, total_amount

ROWS = [{"id": 1, "amount": "10.50"}, {"id": 2, "amount": "4.50"}]


def test_export_csv():
    assert export_csv(ROWS).splitlines() == ["id,amount", "1,10.50", "2,4.50"]


def test_registry_resolves_string_paths():
    assert get_exporter("csv") is export_csv
    assert get_exporter("tsv")(ROWS).startswith("id\tamount")


def test_summary_reads_template():
    assert total_amount(ROWS) == Decimal("15.00")
    assert render_summary(ROWS) == "Ringkasan: 2 transaksi, total 15.00"


def test_notify_finance_sends_summary(monkeypatch):
    sent = {}

    def fake_send(to, subject, body):
        sent.update(to=to, body=body)
        return True

    monkeypatch.setattr(services, "send_mail", fake_send)
    assert services.notify_finance(ROWS) is True
    assert sent["body"] == "Ringkasan: 2 transaksi, total 15.00"
