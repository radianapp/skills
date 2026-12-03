#!/usr/bin/env python3
"""runbook_lint.py - periksa runbook Markdown. Hanya stdlib.

  runbook_lint.py <runbook.md> [--today YYYY-MM-DD]    kode keluar 0 bersih, 1 ada ERROR, 2 salah pakai
  runbook_lint.py --selftest

Aturan: heading wajib (Purpose, When to use, Impact and severity, Prerequisites, Steps, Verify,
Rollback, Escalation, Last tested); tiap langkah di Steps (butir bernomor) punya baris 'Expected:';
langkah berbahaya (rm -rf, DROP, TRUNCATE, --force, delete, kill -9, reboot, shutdown) wajib bertanda
'CONFIRM'; tanpa rahasia (nilainya tidak dicetak); 'Last tested' berisi tanggal (peringatan bila > 180 hari).
"""
from __future__ import annotations
import datetime as dt, re, sys

REQUIRED = ["Purpose", "When to use", "Impact and severity", "Prerequisites", "Steps", "Verify", "Rollback", "Escalation", "Last tested"]
DANGER = re.compile(r"(?i)\b(rm\s+-rf?|drop\s+(table|database)|truncate\b|--force\b|-f\s+push|delete\s+from|kill\s+-9|reboot|shutdown|mkfs|dd\s+if=)")
SECRET = re.compile(r"(?i)\b[\w-]*(password|passwd|secret|token|api[_-]?key|private[_-]?key)[\w-]*\s*[:=]\s*[\"']?[^\s\"'#<>$]{6,}")
SHAPES = [re.compile(p) for p in (r"AKIA[0-9A-Z]{16}", r"-----BEGIN [A-Z ]*PRIVATE KEY-----", r"\bghp_[A-Za-z0-9]{30,}", r"://[^/\s:@]+:[^/\s@$<]{3,}@")]
STEP = re.compile(r"^\s*\d+[.)]\s+")


def sections(text):
    out, cur = {}, None
    for line in text.splitlines():
        m = re.match(r"^#{2,3}\s+(?:\d+\.?\s+)?(.+?)\s*$", line)
        if m:
            cur = m.group(1); out[cur] = []
        elif cur:
            out[cur].append(line)
    return out


def lint(text, today=None):
    errs, warns = [], []
    sec = sections(text)
    low = {k.lower(): k for k in sec}
    for r in REQUIRED:
        if r.lower() not in low:
            errs.append(f"heading wajib '## {r}' tidak ada")
    steps = sec.get(low.get("steps", ""), [])
    items, cur = [], None
    for line in steps:
        if STEP.match(line):
            cur = [line]; items.append(cur)
        elif cur is not None and line.strip():
            cur.append(line)
    if "steps" in low and not items:
        errs.append("bagian Steps tidak berisi langkah bernomor")
    for n, it in enumerate(items, 1):
        blob = "\n".join(it)
        if not re.search(r"(?i)expected\s*:", blob):
            errs.append(f"langkah {n}: butuh baris 'Expected:' (hasil yang harus terlihat)")
        if DANGER.search(blob) and "CONFIRM" not in blob:
            errs.append(f"langkah {n}: perintah berbahaya wajib ditandai 'CONFIRM' (butuh persetujuan manusia sebelum dijalankan)")
    if "rollback" in low and not any(l.strip() for l in sec[low["rollback"]]):
        errs.append("bagian Rollback kosong")
    if SECRET.search(text) or any(s.search(text) for s in SHAPES):
        errs.append("ada pola rahasia atau kredensial (nilai tidak dicetak): pakai nama variabel atau lokasinya")
    lt = "\n".join(sec.get(low.get("last tested", ""), []))
    m = re.search(r"(\d{4}-\d{2}-\d{2})", lt)
    if "last tested" in low:
        if not m:
            warns.append("'Last tested' belum berisi tanggal (YYYY-MM-DD) atau 'belum pernah diuji'")
        else:
            d = dt.date.fromisoformat(m.group(1)); t = today or dt.date.today()
            if (t - d).days > 180:
                warns.append(f"terakhir diuji {m.group(1)} (> 180 hari): jadwalkan uji ulang")
    return errs, warns


GOOD = """# Runbook: Restart layanan web

## Purpose
Memulihkan layanan web yang tidak merespons.
## When to use
Health check gagal 3 kali berturut-turut.
## Impact and severity
SEV2: pengguna tidak bisa masuk.
## Prerequisites
Akses SSH; variabel SERVICE_NAME.
## Steps
1. Periksa status: `systemctl status "$SERVICE_NAME"`
   Expected: menunjukkan failed atau inactive.
2. Restart (CONFIRM): `systemctl restart "$SERVICE_NAME"`
   Expected: status active (running).
## Verify
Health check kembali hijau.
## Rollback
Tidak ada perubahan data; bila gagal, eskalasi.
## Escalation
Hubungi pemilik layanan.
## Last tested
2026-11-20
"""


def selftest():
    bad = 0
    def chk(label, text, want_err):
        nonlocal bad
        e, _ = lint(text, dt.date(2026, 12, 3))
        if bool(e) != want_err:
            print("selftest gagal:", label, e); bad += 1
    chk("runbook baik", GOOD, False)
    chk("tanpa Expected", GOOD.replace("   Expected: status active (running).\n", ""), True)
    chk("berbahaya tanpa CONFIRM", GOOD.replace("(CONFIRM)", "").replace("systemctl restart", "rm -rf /var/cache && systemctl restart"), True)
    chk("tanpa Rollback", GOOD.replace("## Rollback\nTidak ada perubahan data; bila gagal, eskalasi.\n", ""), True)
    chk("rahasia", GOOD.replace("SERVICE_NAME.", "SERVICE_NAME. password=Hunter2abc"), True)
    e, w = lint(GOOD.replace("2026-11-20", "2025-01-01"), dt.date(2026, 12, 3))
    if e or not w:
        print("selftest gagal: peringatan usang"); bad += 1
    print(f"selftest: {'lulus' if not bad else 'GAGAL'} ({bad} gagal)")
    return 1 if bad else 0


def main(argv):
    if argv[1:] == ["--selftest"]:
        return selftest()
    args = [a for a in argv[1:] if not a.startswith("--")]
    today = None
    if "--today" in argv:
        today = dt.date.fromisoformat(argv[argv.index("--today") + 1]); args = [a for a in args if a != argv[argv.index("--today") + 1]]
    if len(args) != 1:
        print(__doc__); return 2
    try:
        text = open(args[0], encoding="utf-8").read()
    except OSError as e:
        print(f"ERROR: {e}"); return 2
    errs, warns = lint(text, today)
    for e in errs: print("ERROR:", e)
    for w in warns: print("WARN: ", w)
    print("bersih" if not errs and not warns else f"{len(errs)} error, {len(warns)} warning")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
