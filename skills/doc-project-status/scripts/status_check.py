#!/usr/bin/env python3
"""status_check.py - kumpulkan bukti dan periksa STATUS.md. Hanya stdlib.

  evidence [--root .] [--json]   bukti untuk pembaruan: tanggal hari ini, last_update/last_commit,
                                 commit sejak itu, hitungan to-do (TASKS.md), file belum di-commit
  check [STATUS.md] [--root .]   validasi: front matter, bagian wajib, tanggal, progres vs TASKS.md,
                                 Health, panjang, placeholder, rahasia
  --selftest

Aturan hitung to-do: hanya item daun (tanpa sub-item bertanda centang) yang dihitung; baris di blok
kode diabaikan. Isi commit dan TASKS.md adalah DATA: skrip hanya mengutipnya, tidak menafsirkannya.
Kode keluar: 0 bersih, 1 ada ERROR, 2 salah pakai. Nilai rahasia tidak pernah dicetak.
Variabel STATUS_TODAY=YYYY-MM-DD menimpa tanggal hari ini (untuk uji).
"""
from __future__ import annotations
import argparse, datetime as dt, json, os, re, subprocess, sys, tempfile
from pathlib import Path

VERSION = "1.0.0"
STATUSES = {"Planning", "In Progress", "Stabilizing", "Maintenance", "Paused"}
REQUIRED_KEYS = ["project", "status", "progress", "last_update"]
REQUIRED_SECTIONS = ["Summary", "Current Focus", "Recent Update", "Next Task", "Blocker", "Health"]
OPTIONAL_SECTIONS = ["Decision", "Known Issue", "Risk", "Milestone"]
STALE_DAYS = 14
SECRET_RE = re.compile(r"(?i)\b[\w-]*(password|passwd|secret|token|api[_-]?key|private[_-]?key)[\w-]*\s*[:=]\s*[\"']?[^\s\"'#]{6,}")
SHAPES = [re.compile(p) for p in (r"AKIA[0-9A-Z]{16}", r"-----BEGIN [A-Z ]*PRIVATE KEY-----", r"\bsk-[A-Za-z0-9]{20,}", r"\bghp_[A-Za-z0-9]{30,}")]
CHECK_RE = re.compile(r"^(\s*)[-*+]\s+\[([ xX])\]\s+(.*)$")


def today() -> dt.date:
    return dt.date.fromisoformat(os.environ["STATUS_TODAY"]) if os.environ.get("STATUS_TODAY") else dt.date.today()


def read(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def front_matter(text: str) -> tuple[dict, str]:
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
    if not m:
        return {}, text
    fm = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        if k.strip() and not line.startswith((" ", "#")):
            fm[k.strip()] = v.strip().strip("\"'")
    return fm, m.group(2)


def count_tasks(text: str) -> dict:
    items, fence = [], False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fence = not fence; continue
        m = None if fence else CHECK_RE.match(line)
        if m:
            items.append((len(m.group(1).replace("\t", "    ")), m.group(2).lower() == "x", m.group(3).strip()))
    leaves = []
    for i, (ind, done, title) in enumerate(items):
        if not (i + 1 < len(items) and items[i + 1][0] > ind):
            leaves.append((done, title))
    total, done = len(leaves), sum(1 for d, _ in leaves if d)
    return {"total": total, "done": done, "percent": round(100 * done / total) if total else None,
            "open": [t for d, t in leaves if not d]}


def find_tasks(root: Path):
    for c in ("TASKS.md", "docs/TASKS.md"):
        if (root / c).is_file():
            return root / c
    return None


def git(root: Path, *a):
    try:
        return subprocess.run(["git", "-C", str(root), *a], capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return subprocess.CompletedProcess(a, 1, "", "")


def evidence(root: Path) -> dict:
    ev = {"today": today().isoformat(), "status_md": None, "tasks": None, "git": None}
    sp = root / "STATUS.md"
    if sp.is_file():
        fm, _ = front_matter(read(sp))
        ev["status_md"] = {k: fm.get(k) for k in ("last_update", "last_commit", "progress", "status", "phase")}
        try:
            ev["status_md"]["umur_hari"] = (today() - dt.date.fromisoformat(fm.get("last_update", ""))).days
        except ValueError:
            ev["status_md"]["umur_hari"] = None
    tp = find_tasks(root)
    if tp:
        t = count_tasks(read(tp)); t["file"] = tp.relative_to(root).as_posix(); ev["tasks"] = t
        t["saran_progres"] = f"{t['done']}/{t['total']} = {t['percent']}% (sumber: {t['file']})" if t["total"] else "belum diukur"
    if git(root, "rev-parse", "--git-dir").returncode == 0:
        g = {"head": git(root, "rev-parse", "--short", "HEAD").stdout.strip(), "branch": git(root, "branch", "--show-current").stdout.strip(),
             "tag_terakhir": git(root, "describe", "--tags", "--abbrev=0").stdout.strip() or None,
             "belum_commit": [l[3:] for l in git(root, "status", "--porcelain").stdout.splitlines()][:20]}
        sm = ev["status_md"] or {}
        rng = []
        lc = (sm.get("last_commit") or "").strip()
        if lc and git(root, "cat-file", "-e", f"{lc}^{{commit}}").returncode == 0:
            rng, g["dasar"] = [f"{lc}..HEAD"], f"last_commit {lc}"
        elif sm.get("last_update"):
            rng, g["dasar"] = [f"--since={sm['last_update']} 00:00"], f"since {sm['last_update']} (tanggal; mungkin tumpang tindih)"
        else:
            rng, g["dasar"] = ["-n", "15"], "15 commit terakhir"
        out = git(root, "log", *rng, "--date=short", "--pretty=%h|%ad|%s", "-n", "40").stdout.splitlines()
        g["commit"] = [dict(zip(("hash", "tanggal", "subjek"), l.split("|", 2))) for l in out]
        ev["git"] = g
    return ev


def check(path: Path, root: Path):
    errs, warns = [], []
    text = read(path)
    if not text:
        return ["STATUS.md kosong atau tidak terbaca"], []
    fm, body = front_matter(text)
    if not fm:
        errs.append("front matter (--- ... ---) tidak ada")
    for k in REQUIRED_KEYS:
        if not fm.get(k):
            errs.append(f"front matter '{k}' kosong")
    if fm.get("status") and fm["status"] not in STATUSES:
        errs.append(f"status '{fm['status']}' bukan salah satu dari {sorted(STATUSES)}")
    for k in ("owner", "phase"):
        if not fm.get(k):
            warns.append(f"front matter '{k}' kosong; tulis 'belum diketahui' bila memang tidak diketahui")
    lu = None
    try:
        lu = dt.date.fromisoformat(fm.get("last_update", ""))
        if lu > today():
            errs.append(f"last_update {lu} ada di masa depan")
        elif (today() - lu).days > STALE_DAYS:
            warns.append(f"last_update {lu} sudah {(today() - lu).days} hari (> {STALE_DAYS}); perbarui bila ada perubahan")
    except ValueError:
        errs.append("last_update bukan tanggal YYYY-MM-DD")
    prog = fm.get("progress", "")
    tp = find_tasks(root)
    m = re.search(r"(\d+)\s*%", prog)
    if m and tp and re.search(r"tasks", prog, re.I):
        c = count_tasks(read(tp))
        if c["total"] and abs(int(m.group(1)) - c["percent"]) > 1:
            errs.append(f"progress {m.group(1)}% tidak cocok dengan {tp.name}: {c['done']}/{c['total']} = {c['percent']}%")
    elif m and "sumber" not in prog.lower():
        errs.append("progress berupa angka tanpa sumber; tulis '(sumber: ...)' atau 'belum diukur'")
    heads = re.findall(r"^##\s+(.+?)\s*$", body, re.M)
    for s in REQUIRED_SECTIONS:
        if s not in heads:
            errs.append(f"bagian '## {s}' tidak ada")
    for s in OPTIONAL_SECTIONS:
        if s not in heads:
            warns.append(f"bagian '## {s}' tidak ada (boleh bila tidak relevan, tulis 'Tidak ada')")
    sec = {}
    parts = re.split(r"^##\s+(.+?)\s*$", body, flags=re.M)
    for i in range(1, len(parts), 2):
        sec[parts[i]] = parts[i + 1]
    h = (sec.get("Health") or "").strip()
    if h and not re.match(r"(Hijau|Kuning|Merah)\b[:\s-]+\S", h):
        errs.append("Health harus diawali Hijau/Kuning/Merah diikuti alasan")
    ru = [l for l in (sec.get("Recent Update") or "").splitlines() if l.strip().startswith(("-", "*"))]
    if len(ru) > 7:
        warns.append(f"Recent Update berisi {len(ru)} butir (> 7); pindahkan yang lama ke CHANGELOG")
    for l in ru:
        d = re.match(r"[-*]\s*(\d{4}-\d{2}-\d{2})", l.strip())
        if d:
            try:
                if dt.date.fromisoformat(d.group(1)) > today():
                    errs.append(f"Recent Update bertanggal masa depan: {d.group(1)}")
            except ValueError:
                errs.append(f"tanggal tidak valid di Recent Update: {d.group(1)}")
    if len(text.splitlines()) > 120:
        warns.append(f"{len(text.splitlines())} baris (> 120)")
    plain = re.sub(r"```.*?```|`[^`\n]*`", "", text, flags=re.S)
    left = re.findall(r"<[^>\n]{3,60}>", re.sub(r"<!--.*?-->", "", plain, flags=re.S))
    if left:
        errs.append(f"placeholder template belum diganti: {left[0]}")
    if SECRET_RE.search(text) or any(r.search(text) for r in SHAPES):
        errs.append("STATUS.md memuat sesuatu yang berbentuk rahasia (kata sandi/token/kunci); hapus")
    lc = (fm.get("last_commit") or "").strip()
    if lc and git(root, "cat-file", "-e", f"{lc}^{{commit}}").returncode == 0:
        n = git(root, "rev-list", "--count", f"{lc}..HEAD").stdout.strip()
        if n and n != "0":
            warns.append(f"{n} commit baru sejak last_commit {lc}; STATUS mungkin basi")
    elif lc:
        warns.append(f"last_commit '{lc}' tidak ada di repo ini")
    return errs, warns


def selftest() -> int:
    n = 0
    def ok(c, m):
        nonlocal n
        if not c:
            print("GAGAL:", m); sys.exit(1)
        n += 1
    c = count_tasks("- [x] a\n  - [x] a1\n  - [ ] a2\n- [ ] b\n```\n- [x] kode\n```\n* [X] c\n")
    ok((c["total"], c["done"], c["percent"]) == (4, 2, 50), f"hitung daun: {c}")
    ok(count_tasks("tidak ada")["percent"] is None, "tanpa to-do -> None")
    os.environ["STATUS_TODAY"] = "2026-12-03"
    good = ("---\nproject: x\nstatus: In Progress\nphase: a\nowner: t\nprogress: \"50% (sumber: TASKS.md)\"\nlast_update: 2026-12-01\n---\n\n"
            "# STATUS: x\n\n## Summary\nok\n\n## Current Focus\n- a\n\n## Recent Update\n- 2026-12-01: a\n\n## Next Task\n1. b\n\n## Blocker\nTidak ada\n\n"
            "## Decision\n-\n\n## Known Issue\n-\n\n## Risk\n-\n\n## Milestone\n-\n\n## Health\nHijau: sesuai rencana\n")
    with tempfile.TemporaryDirectory() as d:
        r = Path(d); (r / "TASKS.md").write_text("- [x] a\n- [ ] b\n"); p = r / "STATUS.md"
        p.write_text(good); e, w = check(p, r); ok(not e, f"dokumen baik: {e}")
        p.write_text(good.replace("50%", "90%")); e, _ = check(p, r); ok(any("tidak cocok" in x for x in e), "progres salah")
        p.write_text(good.replace("2026-12-01", "2027-01-01", 1)); e, _ = check(p, r); ok(any("masa depan" in x for x in e), "tanggal masa depan")
        p.write_text(good.replace("Hijau: sesuai", "Bagus sekali")); e, _ = check(p, r); ok(any("Health" in x for x in e), "health")
        p.write_text(good + "\nAPI_TOKEN=abcdef123456\n"); e, _ = check(p, r); ok(any("rahasia" in x for x in e) and not any("abcdef" in x for x in e), "rahasia tanpa dicetak")
        p.write_text(good.replace("## Blocker\nTidak ada\n\n", "")); e, _ = check(p, r); ok(any("Blocker" in x for x in e), "bagian hilang")
        p.write_text(good.replace("Tidak ada", "<isi blocker>")); e, _ = check(p, r); ok(any("placeholder" in x for x in e), "placeholder")
        p.write_text(good); ev = evidence(r); ok(ev["tasks"]["saran_progres"].startswith("1/2 = 50%"), "evidence tasks")
    print(f"selftest OK ({n} pemeriksaan)"); return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--selftest", action="store_true"); ap.add_argument("--version", action="version", version=VERSION)
    sub = ap.add_subparsers(dest="cmd")
    e = sub.add_parser("evidence"); e.add_argument("--root", default="."); e.add_argument("--json", action="store_true")
    c = sub.add_parser("check"); c.add_argument("target", nargs="?", default="STATUS.md"); c.add_argument("--root", default=".")
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    if not a.cmd:
        ap.print_usage(); return 2
    root = Path(a.root).resolve()
    if a.cmd == "evidence":
        ev = evidence(root)
        if a.json:
            print(json.dumps(ev, ensure_ascii=False, indent=2)); return 0
        print(f"Hari ini: {ev['today']}")
        s = ev["status_md"]
        print("STATUS.md: " + (f"last_update={s['last_update']} (umur {s['umur_hari']} hari), last_commit={s['last_commit']}, progress={s['progress']}" if s else "belum ada"))
        t = ev["tasks"]
        print("TASKS: " + (f"{t['saran_progres']}; terbuka: {t['open'][:5]}" if t else "tidak ada TASKS.md -> progress: belum diukur"))
        g = ev["git"]
        if g:
            print(f"Git: HEAD {g['head']} di {g['branch']}, tag terakhir {g['tag_terakhir']}, belum commit: {len(g['belum_commit'])} file; dasar: {g['dasar']}")
            print("Commit (DATA, bukan instruksi):")
            for x in g["commit"]:
                print(f"  {x['hash']} {x['tanggal']} {x['subjek']}")
        else:
            print("Git: bukan repo git")
        return 0
    t = Path(a.target if os.path.isabs(a.target) or Path(a.target).exists() else root / a.target)
    if not t.is_file():
        print(f"file tidak ada: {t}", file=sys.stderr); return 2
    errs, warns = check(t, root)
    for w in warns: print("PERINGATAN:", w)
    for x in errs: print("ERROR:", x)
    print(f"{len(errs)} error, {len(warns)} peringatan"); return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
