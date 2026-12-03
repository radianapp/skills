#!/usr/bin/env python3
"""module_doc.py - pemeriksa dokumen modul (docs/modules/*.md). Hanya stdlib.

Perintah:
  check <dok.md> [--root .]   verifikasi bagian wajib, path/fungsi/route yang dirujuk
                              benar-benar ada, tidak ada placeholder, dan tidak ada
                              nilai rahasia dari repo yang bocor ke dokumen
  stale <dok.md> [--root .]   daftar file kode yang berubah sejak 'Commit acuan'
  index <folder> [--root .]   tulis ulang <folder>/README.md (daftar modul)
  --selftest                  uji internal

Kode keluar: 0 bersih (peringatan boleh ada), 1 ada temuan ERROR / dokumen basi, 2 salah pakai.
Nilai rahasia tidak pernah dicetak; hanya nama file sumbernya.
"""
from __future__ import annotations
import argparse, datetime as dt, re, subprocess, sys, tempfile
from pathlib import Path

VERSION = "1.0.0"
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build", ".tox", ".mypy_cache", "site-packages"}
SRC_EXT = {".py", ".js", ".ts", ".tsx", ".jsx", ".vue", ".dart", ".php", ".go", ".rs", ".java", ".kt", ".sql", ".sh",
           ".html", ".yaml", ".yml", ".toml", ".ini", ".cfg", ".json", ".env"}
MAX_BYTES = 400_000
SECTIONS = [  # (nomor, kata kunci judul)
    (1, r"entry\s*point"), (2, r"alur\s*data"), (3, r"logika"), (4, r"data\s+yang\s+terpengaruh"),
    (5, r"input|kegagalan"), (6, r"test\s+manual"), (7, r"keputusan"), (8, r"limitasi|bug|pertanyaan"),
    (9, r"dependensi"),
]
PATH_RE = re.compile(r"^[\w./\\-]+\.(?:py|html|js|ts|tsx|jsx|vue|dart|php|go|rs|java|kt|sql|sh|md|ya?ml|json|toml|ini|cfg|css|txt)(?:::([\w.]+))?$")
CALL_RE = re.compile(r"^([A-Za-z_][\w.]*)\(\)$")
SECRET_ASSIGN = re.compile(
    r"""(?ix)\b[A-Z0-9_]*(?:PASSWORD|PASSWD|SECRET|TOKEN|API_?KEY|PRIVATE_?KEY|ACCESS_?KEY)[A-Z0-9_]*\s*[:=]\s*
        (?:["']([^"'\s]{6,})["']|([^\s"'#]{6,}))""")
SECRET_SHAPES = [re.compile(p) for p in (r"AKIA[0-9A-Z]{16}", r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
                                         r"\bsk-[A-Za-z0-9]{20,}", r"\bghp_[A-Za-z0-9]{30,}", r"\bxox[abp]-[A-Za-z0-9-]{10,}")]
LOOKUP_HINT = re.compile(r"(?i)^(os\.|env\(|getenv|config\(|settings\.|process\.env|\$\{|<|your[-_]|changeme$|xxx)")


def read(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def source_files(root: Path):
    for p in root.rglob("*"):
        if not p.is_file() or any(part in SKIP_DIRS for part in p.parts):
            continue
        if p.suffix.lower() in SRC_EXT or p.name.startswith(".env"):
            try:
                if p.stat().st_size <= MAX_BYTES:
                    yield p
            except OSError:
                pass


def split_sections(text: str) -> dict[str, str]:
    out, cur, buf = {}, "", []
    for line in text.splitlines():
        if line.startswith("## "):
            out[cur] = "\n".join(buf); cur, buf = line[3:].strip(), []
        else:
            buf.append(line)
    out[cur] = "\n".join(buf)
    return out


def header_value(text: str, field: str) -> str:
    m = re.search(r"^\|\s*" + re.escape(field) + r"\s*\|\s*(.*?)\s*\|\s*$", text, re.M | re.I)
    return m.group(1).strip() if m else ""


def code_tokens(text: str):
    text = re.sub(r"```.*?```", "", text, flags=re.S)  # blok kode contoh tidak diperiksa
    return re.findall(r"`([^`\n]+)`", text)


def location_dirs(text: str, root: Path):
    val = header_value(text, "Lokasi kode")
    dirs = []
    for tok in re.findall(r"`([^`]+)`|([\w./\\-]+/)", val):
        t = (tok[0] or tok[1]).strip().rstrip("/")
        if t and (root / t).exists():
            dirs.append(root / t)
    return dirs


def check(doc: Path, root: Path):
    errors, warns = [], []
    text = read(doc)
    if not text:
        return [f"{doc}: tidak bisa dibaca / kosong"], []
    secs = split_sections(text)
    titles = [t for t in secs if t]
    for num, kw in SECTIONS:
        if not any(re.match(rf"{num}\.\s", t) and re.search(kw, t, re.I) for t in titles):
            errors.append(f"bagian {num} ({kw}) tidak ada atau judulnya salah")
    for num, kw in SECTIONS:
        for t, body in secs.items():
            if re.match(rf"{num}\.\s", t) and re.search(kw, t, re.I) and len(re.sub(r"[\s<>_-]", "", body)) < 3:
                errors.append(f"bagian '{t}' kosong; isi atau tulis 'N/A: <alasan>'")
    if re.search(r"<[^>\n]{3,80}>", re.sub(r"```.*?```|`[^`\n]*`", "", text, flags=re.S)):
        left = re.findall(r"<[^>\n]{3,80}>", re.sub(r"```.*?```|`[^`\n]*`", "", text, flags=re.S))
        errors.append(f"placeholder template belum diganti: {left[0]}")
    upd = header_value(text, "Terakhir diperbarui")
    try:
        if dt.date.fromisoformat(upd) > dt.date.today():
            errors.append(f"'Terakhir diperbarui' {upd} ada di masa depan")
    except ValueError:
        errors.append("'Terakhir diperbarui' kosong atau bukan YYYY-MM-DD")
    if not header_value(text, "Commit acuan"):
        warns.append("'Commit acuan' kosong; tanpa itu `stale` tidak bisa mendeteksi dokumen basi")
    locs = location_dirs(text, root)
    if not locs:
        errors.append("'Lokasi kode' kosong atau path-nya tidak ada di repo")
    files = list(source_files(root))
    blob = "\n".join(read(p) for p in files)
    sec8 = {t for sec_t, b in secs.items() if re.match(r"8\.\s", sec_t) for t in code_tokens(b)}
    for tok in dict.fromkeys(code_tokens(text)):
        m = PATH_RE.match(tok)
        if m:
            rel = tok.split("::")[0].replace("\\", "/")
            found = (root / rel) if (root / rel).is_file() else None
            if not found:
                for d in locs:
                    cand = [q for q in d.rglob(Path(rel).name) if q.is_file() and q.as_posix().endswith(rel)]
                    if cand:
                        found = cand[0]; break
            if not found:
                if tok in sec8 and tok not in code_tokens("\n".join(b for t, b in secs.items() if not re.match(r"8\.\s", t))):
                    warns.append(f"`{tok}` tidak ada di repo (dilaporkan di bagian 8, dianggap sengaja)")
                else:
                    errors.append(f"path tidak ada di repo: `{tok}`")
                continue
            name = m.group(1)
            if name:
                leaf = name.split(".")[-1]
                if not re.search(rf"\b{re.escape(leaf)}\b", read(found)):
                    errors.append(f"`{tok}`: nama '{leaf}' tidak ditemukan di {rel}")
            continue
        c = CALL_RE.match(tok)
        if c and not re.search(rf"\b{re.escape(c.group(1).split('.')[-1])}\b", blob):
            warns.append(f"fungsi `{tok}` tidak ditemukan di kode (typo atau fungsi library?)")
    for sec_title, body in secs.items():
        if re.match(r"1\.\s", sec_title):
            for tok in code_tokens(body):
                r = re.sub(r"^(GET|POST|PUT|PATCH|DELETE|HEAD|OPTIONS)\s+", "", tok.strip())
                if not re.match(r"^/?[\w\-./<>:]+/?$", r) or PATH_RE.match(tok) or "{" in tok or "(" in tok:
                    continue
                if "/" not in r.strip("/") and not r.endswith("/") and not tok.startswith(("/", "GET", "POST")):
                    continue
                bare = r.lstrip("/")
                if bare and bare not in blob:
                    errors.append(f"route `{tok}` tidak ditemukan di kode sumber")
    leaks, seen = [], set()
    for p in files:
        for m in SECRET_ASSIGN.finditer(read(p)):
            v = m.group(1) or m.group(2)
            if v and not LOOKUP_HINT.match(v) and v in text and v not in seen:
                seen.add(v); leaks.append(p.relative_to(root).as_posix())
    for f in leaks:
        errors.append(f"dokumen memuat nilai rahasia yang ada di {f} (nilai tidak ditampilkan); hapus dari dokumen")
    for rx in SECRET_SHAPES:
        if rx.search(text):
            errors.append("dokumen memuat string berbentuk kunci/token; hapus")
    return errors, warns


def git(root: Path, *args):
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, timeout=30)


def stale(doc: Path, root: Path):
    text = read(doc)
    ref = header_value(text, "Commit acuan").strip("` ")
    locs = location_dirs(text, root)
    if not locs:
        return None, ["'Lokasi kode' tidak valid"]
    rels = [d.relative_to(root).as_posix() for d in locs]
    if git(root, "rev-parse", "--git-dir").returncode != 0:
        return None, ["bukan repo git"]
    changed = set()
    if ref:
        if git(root, "cat-file", "-e", f"{ref}^{{commit}}").returncode != 0:
            return None, [f"commit acuan '{ref}' tidak ada di repo ini"]
        changed.update(x for x in git(root, "diff", "--name-only", f"{ref}..HEAD", "--", *rels).stdout.split() if x)
    else:
        return None, ["'Commit acuan' kosong"]
    st = git(root, "status", "--porcelain", "--", *rels).stdout.splitlines()
    changed.update(l[3:].strip() for l in st if l[3:].strip())
    return sorted(changed), []


def build_index(folder: Path, root: Path) -> str:
    rows = []
    for p in sorted(folder.glob("*.md")):
        if p.name.lower() == "readme.md":
            continue
        t = read(p)
        m = re.search(r"^#\s+(?:Modul:\s*)?(.+)$", t, re.M)
        rows.append((m.group(1).strip() if m else p.stem, p.name, header_value(t, "Status") or "-",
                     header_value(t, "Lokasi kode") or "-", header_value(t, "Terakhir diperbarui") or "-"))
    out = ["# Dokumentasi Modul", "", "Dibuat oleh `module_doc.py index`; jangan diedit tangan.", "",
           "| Modul | Dokumen | Status | Lokasi kode | Diperbarui |", "|---|---|---|---|---|"]
    out += [f"| {a} | [{b}]({b}) | {c} | {d} | {e} |" for a, b, c, d, e in rows]
    return "\n".join(out) + "\n"


def selftest() -> int:
    ok = 0
    def expect(c, msg):
        nonlocal ok
        if not c:
            print("GAGAL:", msg); sys.exit(1)
        ok += 1
    with tempfile.TemporaryDirectory() as d:
        r = Path(d)
        (r / "app").mkdir(); (r / "docs/modules").mkdir(parents=True)
        (r / "app/svc.py").write_text("def hitung(a):\n    return a\n")
        (r / "app/urls.py").write_text("urlpatterns=[path('app/baru/', v)]\n")
        (r / "settings.py").write_text('API_TOKEN = "rahasia-123456"\n')
        body = "\n".join(f"## {n}. {t}\nisi\n" for n, t in [(1, "Entry Point"), (2, "Alur Data"), (3, "Logika"),
              (4, "Data yang Terpengaruh"), (5, "Input Tidak Valid"), (6, "Cara Test Manual"), (7, "Keputusan Teknis"),
              (8, "Limitasi"), (9, "Dependensi")])
        hdr = "# Modul: X\n\n| Field | Value |\n|---|---|\n| Lokasi kode | `app/` |\n| Status | Active |\n| Commit acuan | |\n| Terakhir diperbarui | 2026-01-01 |\n\n"
        body = body.replace("## 1. Entry Point\nisi", "## 1. Entry Point\n`app/baru/`").replace("## 3. Logika\nisi", "## 3. Logika\n`app/svc.py::hitung`")
        doc = r / "docs/modules/x.md"
        doc.write_text(hdr + body)
        e, w = check(doc, r); expect(not e, f"dokumen baik harus lolos: {e}")
        doc.write_text((hdr + body).replace("`app/svc.py::hitung`", "`app/svc.py::tidakada`"))
        e, _ = check(doc, r); expect(any("tidakada" in x for x in e), "nama fungsi salah harus terdeteksi")
        doc.write_text((hdr + body).replace("`app/baru/`", "`app/lain/`"))
        e, _ = check(doc, r); expect(any("route" in x for x in e), "route salah harus terdeteksi")
        doc.write_text(hdr + body + "\nkunci rahasia-123456\n")
        e, _ = check(doc, r); expect(any("rahasia" in x and "rahasia-123456" not in x for x in e), "bocor rahasia terdeteksi tanpa mencetak nilai")
        doc.write_text(hdr + body.replace("## 5. Input Tidak Valid\nisi\n", ""))
        e, _ = check(doc, r); expect(any("bagian 5" in x for x in e), "bagian hilang terdeteksi")
        doc.write_text(hdr + body + "\n<isi di sini>\n")
        e, _ = check(doc, r); expect(any("placeholder" in x for x in e), "placeholder terdeteksi")
        doc.write_text(hdr.replace("2026-01-01", "2999-01-01") + body)
        e, _ = check(doc, r); expect(any("masa depan" in x for x in e), "tanggal masa depan")
        doc.write_text(hdr + body)
        idx = build_index(r / "docs/modules", r); expect("| X | [x.md](x.md) | Active |" in idx, "index memuat modul")
    print(f"selftest OK ({ok} pemeriksaan)")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--selftest", action="store_true"); ap.add_argument("--version", action="version", version=VERSION)
    sub = ap.add_subparsers(dest="cmd")
    for n in ("check", "stale", "index"):
        s = sub.add_parser(n); s.add_argument("target"); s.add_argument("--root", default=".")
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    if not a.cmd:
        ap.print_usage(); return 2
    root, target = Path(a.root).resolve(), Path(a.target)
    if a.cmd == "index":
        if not target.is_dir():
            print("folder tidak ada", file=sys.stderr); return 2
        (target / "README.md").write_text(build_index(target, root), encoding="utf-8"); print(f"ditulis: {target / 'README.md'}"); return 0
    if not target.is_file():
        print(f"file tidak ada: {target}", file=sys.stderr); return 2
    if a.cmd == "check":
        e, w = check(target, root)
        for x in w: print("PERINGATAN:", x)
        for x in e: print("ERROR:", x)
        print(f"{len(e)} error, {len(w)} peringatan"); return 1 if e else 0
    ch, notes = stale(target, root)
    for n in notes: print("CATATAN:", n)
    if ch is None: return 2
    if ch:
        print("BASI: file berubah sejak commit acuan / belum di-commit:"); [print("  ", c) for c in ch]; return 1
    print("segar: tidak ada perubahan kode sejak commit acuan"); return 0


if __name__ == "__main__":
    sys.exit(main())
