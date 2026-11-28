import csv
import io


def export_rows(rows: list[dict]) -> str:
    """Ubah daftar cuti approved menjadi teks CSV dengan header."""
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=["employee", "start", "end"])
    writer.writeheader()
    for row in rows:
        if row.get("status") == "approved":
            writer.writerow({k: row[k] for k in ("employee", "start", "end")})
    return buf.getvalue()
