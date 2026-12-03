"""Layanan laporan: ekspor, ringkasan, dan notifikasi."""
import csv
import io
from decimal import Decimal
from pathlib import Path

from reports.mailer import send_mail

TEMPLATE_DIR = Path(__file__).resolve().parent / "templates"


# ---------- ekspor ----------
def export_csv(rows: list[dict]) -> str:
    """Ekspor baris transaksi ke CSV (kolom: id, amount)."""
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=["id", "amount"])
    writer.writeheader()
    for row in rows:
        writer.writerow({"id": row["id"], "amount": row["amount"]})
    return buf.getvalue()


def export_tsv(rows: list[dict]) -> str:
    """Ekspor baris transaksi ke TSV."""
    lines = ["id\tamount"] + [f"{r['id']}\t{r['amount']}" for r in rows]
    return "\n".join(lines) + "\n"


# ---------- ringkasan ----------
def total_amount(rows: list[dict]) -> Decimal:
    return sum((Decimal(str(r["amount"])) for r in rows), Decimal("0"))


def render_summary(rows: list[dict]) -> str:
    template = (TEMPLATE_DIR / "summary.txt").read_text(encoding="utf-8")
    return template.format(count=len(rows), total=total_amount(rows)).strip()


# ---------- notifikasi ----------
def notify_finance(rows: list[dict], to: str = "finance@example.com") -> bool:
    """Kirim ringkasan ke tim finance. Urutan: render dulu, baru kirim."""
    body = render_summary(rows)
    return send_mail(to, "Ringkasan transaksi", body)
