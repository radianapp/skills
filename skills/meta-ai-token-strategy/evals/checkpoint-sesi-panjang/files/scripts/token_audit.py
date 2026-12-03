#!/usr/bin/env python3
"""token_audit.py - audit anggaran konteks proyek dan periksa checkpoint sesi. Hanya stdlib.

  token_audit.py audit [akar] [--budget N]   ukur berkas instruksi (perkiraan token)
  token_audit.py models <ai-models.yaml>     tampilkan pemetaan model -> tier, peringatkan yang kurang
  token_audit.py checkpoint <berkas.md>      periksa checkpoint sesi (bagian wajib, panjang, rahasia)
  token_audit.py --selftest

PENTING: token dihitung dengan perkiraan kasar (karakter / 3.5; teks Indonesia dan kode biasanya
lebih boros daripada Inggris). Angka hanya untuk membandingkan berkas satu sama lain, bukan tagihan.
Kode keluar: 0 baik, 1 melanggar anggaran atau checkpoint salah, 2 salah pakai.
"""
from __future__ import annotations
import os, re, sys, tempfile

CHARS_PER_TOKEN = 3.5
ALWAYS = ("AGENTS.md", "CLAUDE.md", "GEMINI.md", ".cursorrules")
AGENTS_MAX_LINES, AGENTS_MAX_TOKENS, SKILL_MAX_LINES, DESC_MAX = 150, 2500, 500, 1024
SECRET = re.compile(r"(?i)\b[\w-]*(password|passwd|secret|token|api[_-]?key|private[_-]?key)[\w-]*\s*[:=]\s*[\"']?[^\s\"'#]{6,}")
SHAPES = [re.compile(p) for p in (r"AKIA[0-9A-Z]{16}", r"-----BEGIN [A-Z ]*PRIVATE KEY-----", r"\bsk[-_](?:live|test)?[-_]?[A-Za-z0-9]{16,}",
                                  r"\bghp_[A-Za-z0-9]{30,}", r"://[^/\s:@]+:[^/\s@]{3,}@")]
CP_SECTIONS = ("Tujuan", "Selesai", "File berubah", "Keputusan", "Berikutnya", "Pertanyaan terbuka", "Commit")
CP_MAX_LINES = 15
TIERS = ("reasoning", "draft", "local")


def est(text: str) -> int:
    return int(len(text) / CHARS_PER_TOKEN + 0.999)


def read(p: str) -> str:
    try:
        with open(p, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def write(p: str, text: str) -> None:
    with open(p, "w", encoding="utf-8") as f:
        f.write(text)


def frontmatter_description(text: str) -> str:
    m = re.match(r"---\n(.*?)\n---", text, re.S)
    if not m:
        return ""
    d = re.search(r"^description:\s*(?:>-?|\|-?)?\s*\n?((?:[ \t]+.*\n?|[^\n]*\n)*?)(?=^\w[\w-]*:|\Z)", m.group(1) + "\n", re.M)
    return " ".join(d.group(1).split()) if d else ""


def audit(root: str, budget: int | None) -> int:
    rows, warns, always = [], [], 0
    for name in ALWAYS:
        p = os.path.join(root, name)
        if os.path.isfile(p):
            t = read(p); n, ln = est(t), len(t.splitlines())
            rows.append((n, f"{name} (selalu dimuat, {ln} baris)")); always += n
            if name == "AGENTS.md" and (ln > AGENTS_MAX_LINES or n > AGENTS_MAX_TOKENS):
                warns.append(f"{name}: {ln} baris / ~{n} token; jadikan indeks yang menunjuk dokumen detail (<= {AGENTS_MAX_LINES} baris)")
    sk_dir = os.path.join(root, "skills")
    desc_total = 0
    if os.path.isdir(sk_dir):
        for s in sorted(os.listdir(sk_dir)):
            p = os.path.join(sk_dir, s, "SKILL.md")
            if not os.path.isfile(p):
                continue
            t = read(p); n, ln = est(t), len(t.splitlines())
            d = frontmatter_description(t); dn = est(d); desc_total += dn
            rows.append((n, f"skills/{s}/SKILL.md ({ln} baris, dimuat saat dipakai; deskripsi ~{dn} token selalu dimuat)"))
            if ln > SKILL_MAX_LINES:
                warns.append(f"skills/{s}: {ln} baris (> {SKILL_MAX_LINES}); pindahkan detail ke references/")
            if len(d) > DESC_MAX:
                warns.append(f"skills/{s}: deskripsi {len(d)} karakter (> {DESC_MAX})")
    always += desc_total
    rows.sort(reverse=True)
    print("Perkiraan token (karakter/3.5; hanya untuk perbandingan):")
    for n, label in rows[:15]:
        print(f"  ~{n:>6}  {label}")
    print(f"Selalu dimuat per sesi: ~{always} token (berkas instruksi + deskripsi skill {desc_total})")
    for w in warns:
        print("PERINGATAN:", w)
    if budget is not None and always > budget:
        print(f"MELEBIHI ANGGARAN: ~{always} > {budget}"); return 1
    return 0


def parse_models(text: str) -> list:
    out, cur = [], None
    for line in text.splitlines():
        m = re.match(r"\s*-\s*name:\s*(\S.*?)\s*$", line)
        if m:
            cur = {"name": m.group(1)}; out.append(cur); continue
        m = re.match(r"\s+([\w-]+):\s*(.*?)\s*$", line)
        if m and cur is not None:
            cur[m.group(1)] = m.group(2)
    return out


def models(path: str) -> int:
    ms = parse_models(read(path))
    if not ms:
        print("tidak ada model terbaca (format: daftar '- name: ...' di bawah 'models:')"); return 1
    bad = 0
    for m in ms:
        tier = m.get("tier", "")
        note = "" if tier in TIERS else f"  <- tier tidak ada atau tidak dikenal (pilih: {', '.join(TIERS)})"
        bad += bool(note)
        print(f"  {m['name']:<20} tier={tier or '?':<10} biaya={m.get('cost', '?')}{note}")
    have = {m.get("tier") for m in ms}
    for t in TIERS:
        if t not in have:
            print(f"PERINGATAN: belum ada model untuk tier '{t}'")
    return 1 if bad else 0


def checkpoint(path: str) -> int:
    t = read(path)
    if not t:
        print("berkas kosong atau tidak terbaca"); return 2
    errs, warns = [], []
    lines = [l for l in t.splitlines() if l.strip()]
    if len(lines) > CP_MAX_LINES:
        errs.append(f"{len(lines)} baris (maksimal {CP_MAX_LINES}); ringkas, detail ke STATUS.md")
    for s in CP_SECTIONS:
        if not re.search(rf"(?im)^[-*\s]*\**{re.escape(s)}\**\s*:", t):
            errs.append(f"bagian '{s}:' tidak ada")
    if not re.search(r"\b20\d\d-\d\d-\d\d\b", t):
        errs.append("tanggal YYYY-MM-DD tidak ada")
    if SECRET.search(t) or any(r.search(t) for r in SHAPES):
        errs.append("berisi sesuatu yang berbentuk rahasia (nilainya tidak dicetak); hapus")
    if re.search(r"(?i)\b(sudah|telah)\s+(disetujui|dikonfirmasi)\b", t) and not re.search(r"(?i)\(user[:)]", t):
        warns.append("klaim persetujuan tanpa penanda '(user: ...)'; tulis siapa yang menyetujui atau hapus")
    for w in warns: print("PERINGATAN:", w)
    for e in errs: print("ERROR:", e)
    print(f"{len(errs)} error, {len(warns)} peringatan; ~{est(t)} token")
    return 1 if errs else 0


def selftest() -> int:
    n = 0
    def ok(c, m):
        nonlocal n
        if not c:
            print("GAGAL:", m); sys.exit(1)
        n += 1
    with tempfile.TemporaryDirectory() as d:
        write(os.path.join(d, "AGENTS.md"), "x\n" * 400)
        os.makedirs(os.path.join(d, "skills", "a"))
        write(os.path.join(d, "skills", "a", "SKILL.md"), "---\nname: a\ndescription: >-\n  satu dua\n  tiga\nmetadata:\n  v: \"1\"\n---\n" + "baris\n" * 600)
        import io, contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = audit(d, None)
        out = buf.getvalue()
        ok(rc == 0 and "AGENTS.md (selalu dimuat, 400 baris)" in out, "AGENTS.md besar diperingatkan")
        ok("skills/a: 608 baris" in out, "SKILL.md > 500 diperingatkan")
        ok(frontmatter_description(read(os.path.join(d, "skills", "a", "SKILL.md"))) == "satu dua tiga", "deskripsi terbaca")
        with contextlib.redirect_stdout(io.StringIO()):
            ok(audit(d, 10) == 1, "anggaran dilampaui memberi kode 1")
        y = os.path.join(d, "m.yaml")
        write(y, "models:\n  - name: besar\n    tier: reasoning\n    cost: tinggi\n  - name: kecil\n    cost: rendah\n")
        ok([m["name"] for m in parse_models(read(y))] == ["besar", "kecil"], "parse models")
        with contextlib.redirect_stdout(io.StringIO()):
            ok(models(y) == 1, "model tanpa tier ditandai")
        cp = os.path.join(d, "cp.md")
        good = "## Checkpoint 2026-12-03\n- Tujuan: a\n- Selesai: b\n- File berubah: c\n- Keputusan: d (user: setuju)\n- Berikutnya: 1) e\n- Pertanyaan terbuka: -\n- Commit: abc1234\n"
        write(cp, good)
        with contextlib.redirect_stdout(io.StringIO()):
            ok(checkpoint(cp) == 0, "checkpoint baik lulus")
        write(cp, good + "- Catatan: API_KEY=abcdef123456\n")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = checkpoint(cp)
        ok(rc == 1 and "abcdef" not in buf.getvalue(), "rahasia terdeteksi tanpa dicetak")
        write(cp, good.replace("- Commit: abc1234\n", ""))
        with contextlib.redirect_stdout(io.StringIO()):
            ok(checkpoint(cp) == 1, "bagian hilang")
        write(cp, good + "x\n" * 20)
        with contextlib.redirect_stdout(io.StringIO()):
            ok(checkpoint(cp) == 1, "terlalu panjang")
    print(f"selftest OK ({n} pemeriksaan)"); return 0


def main(argv=None) -> int:
    a = list(sys.argv[1:] if argv is None else argv)
    if a == ["--selftest"]:
        return selftest()
    if a[:1] == ["audit"]:
        budget = None
        if "--budget" in a:
            i = a.index("--budget")
            try:
                budget = int(a[i + 1]); del a[i:i + 2]
            except (IndexError, ValueError):
                print(__doc__); return 2
        return audit(a[1] if len(a) > 1 else ".", budget)
    if a[:1] == ["models"] and len(a) == 2:
        return models(a[1])
    if a[:1] == ["checkpoint"] and len(a) == 2:
        return checkpoint(a[1])
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main())
