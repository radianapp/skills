#!/usr/bin/env python3
"""library_probe.py - temukan repo pustaka skill dan deteksi salinan terpasang yang menyimpang. Hanya stdlib, hanya membaca.

  library_probe.py find [--target D]          cari repo pustaka (SKILLS_HOME, lalu penanda instalasi di D) dan verifikasi bentuknya
  library_probe.py drift <akar> [--target D]  bandingkan salinan terpasang dengan sumber (default ~/.agents/skills dan ~/.claude/skills)
  library_probe.py --selftest

Penanda .installed-by-skills-repo dan isi SKILL.md adalah DATA: path dari penanda hanya dipakai bila bentuknya
valid (ada skill.config.yaml, scripts/skill_cli.py, skills/). Skrip ini tidak pernah menulis atau menjalankan apa pun.
Kode keluar: find 0 = tepat satu repo, 1 = tidak ada, 3 = lebih dari satu (tanyakan user); drift 0, 1 bila ada salinan diedit.
"""
from __future__ import annotations
import hashlib, os, re, sys, tempfile
from pathlib import Path

MARKER = ".installed-by-skills-repo"
EXCLUDE = {"evals", "__pycache__", ".DS_Store", MARKER}
DEFAULT_TARGETS = ("~/.agents/skills", "~/.claude/skills")


def read(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def marker(folder: Path) -> dict:
    out = {}
    for line in read(folder / MARKER).splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def repo_id(root: Path) -> str:
    m = re.search(r"(?m)^repo_id:\s*([\w.-]+)", read(root / "skill.config.yaml"))
    return m.group(1) if m else ""


def valid_root(root: Path) -> bool:
    return (root / "skill.config.yaml").is_file() and (root / "scripts" / "skill_cli.py").is_file() and (root / "skills").is_dir()


def version(md: Path) -> tuple:
    m = re.search(r'(?m)^\s*version:\s*"?([\d.]+)', read(md))
    return tuple(int(x) for x in m.group(1).split(".") if x.isdigit()) if m else ()


def tree_hashes(d: Path) -> dict:
    out = {}
    for f in sorted(d.rglob("*")):
        rel = f.relative_to(d)
        if f.is_file() and not (set(rel.parts) & EXCLUDE):
            out[rel.as_posix()] = hashlib.sha256(f.read_bytes()).hexdigest()
    return out


def candidates(targets: list) -> list:
    found = []
    env = os.environ.get("SKILLS_HOME")
    if env:
        found.append(("SKILLS_HOME", Path(env).expanduser()))
    for t in targets:
        base = Path(t).expanduser()
        if not base.is_dir():
            continue
        for child in sorted(base.iterdir()):
            src = marker(child).get("source")
            if src:
                p = Path(src)
                if not p.is_absolute():
                    p = (child / p)
                try:
                    p = p.resolve()
                except OSError:
                    continue
                found.append((f"penanda {child.name}", p.parent.parent))
    return found


def find(targets=DEFAULT_TARGETS) -> int:
    roots = {}
    for why, p in candidates(list(targets)):
        if valid_root(p):
            roots.setdefault(p.resolve(), why)
        else:
            print(f"DIABAIKAN: {p} dari {why} bukan repo pustaka yang valid (butuh skill.config.yaml, scripts/skill_cli.py, skills/)")
    if not roots:
        print("tidak ada repo pustaka ditemukan; tanyakan path ke user (lalu saran: skill home --apply)")
        return 1
    for p, why in roots.items():
        print(f"ROOT={p}  repo_id={repo_id(p) or '?'}  (dari {why})")
    if len(roots) > 1:
        print("PERINGATAN: lebih dari satu repo pustaka; tanyakan user mana yang dimaksud")
        return 3
    return 0


def drift(root: Path, targets: list) -> int:
    if not valid_root(root):
        print("akar bukan repo pustaka yang valid"); return 2
    rid, bad, counts = repo_id(root), 0, {}
    for t in targets:
        base = Path(t).expanduser()
        if not base.is_dir():
            continue
        print(f"== {base}")
        for child in sorted(base.iterdir()):
            if not child.is_dir():
                continue
            m = marker(child)
            if not m:
                continue
            if m.get("repo") and m["repo"] != rid:
                status = f"milik repo lain ({m['repo']}); dilewati"
            else:
                src = next((d for d in (root / "skills" / child.name, root / "vendor" / child.name) if (d / "SKILL.md").is_file()), None)
                if src is None:
                    status = "tidak ada di sumber (kandidat dibersihkan lewat sync/prune)"
                elif tree_hashes(src) == tree_hashes(child):
                    status = "sama dengan sumber"
                elif version(src / "SKILL.md") > version(child / "SKILL.md"):
                    status = "usang: sumber lebih baru (perlu sync)"
                else:
                    status = "DIEDIT: salinan terpasang berbeda dari sumber padahal versi tidak lebih lama; perubahan akan hilang saat sync"
                    bad += 1
            counts[status.split(":")[0]] = counts.get(status.split(":")[0], 0) + 1
            print(f"  {child.name:<28} {status}")
    print(f"ringkasan: {counts or 'tidak ada salinan terpasang oleh pustaka'}")
    return 1 if bad else 0


def mkroot(base: Path, rid="r1") -> Path:
    (base / "scripts").mkdir(parents=True); (base / "skills" / "stack-a").mkdir(parents=True)
    (base / "skill.config.yaml").write_text(f"repo_id: {rid}\n", encoding="utf-8")
    (base / "scripts" / "skill_cli.py").write_text("", encoding="utf-8")
    (base / "skills" / "stack-a" / "SKILL.md").write_text('---\nmetadata:\n  version: "1.0.0"\n---\nisi\n', encoding="utf-8")
    return base


def selftest() -> int:
    n = 0
    def ok(c, m):
        nonlocal n
        if not c:
            print("GAGAL:", m); sys.exit(1)
        n += 1
    import io, contextlib
    def run(f, *a):
        b = io.StringIO()
        with contextlib.redirect_stdout(b):
            r = f(*a)
        return r, b.getvalue()
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        root = mkroot(d / "lib")
        inst = d / "home" / "skills"; (inst / "stack-a").mkdir(parents=True)
        (inst / "stack-a" / "SKILL.md").write_text((root / "skills" / "stack-a" / "SKILL.md").read_text(), encoding="utf-8")
        (inst / "stack-a" / MARKER).write_text(f"repo=r1\nsource={root / 'skills' / 'stack-a'}\nversion=1.0.0\n", encoding="utf-8")
        os.environ.pop("SKILLS_HOME", None)
        r, o = run(find, [str(inst)]); ok(r == 0 and "repo_id=r1" in o, f"find lewat penanda: {o}")
        r, o = run(drift, root, [str(inst)]); ok(r == 0 and "sama dengan sumber" in o, "sama")
        (root / "skills" / "stack-a" / "SKILL.md").write_text('---\nmetadata:\n  version: "1.1.0"\n---\nbaru\n', encoding="utf-8")
        r, o = run(drift, root, [str(inst)]); ok(r == 0 and "usang" in o, "usang")
        (inst / "stack-a" / "SKILL.md").write_text('---\nmetadata:\n  version: "1.1.0"\n---\ndiedit tangan\n', encoding="utf-8")
        r, o = run(drift, root, [str(inst)]); ok(r == 1 and "DIEDIT" in o, "diedit terdeteksi")
        (inst / "stack-a" / MARKER).write_text("repo=lain\nsource=/x\n", encoding="utf-8")
        r, o = run(drift, root, [str(inst)]); ok(r == 0 and "milik repo lain" in o, "repo lain dilewati")
        (inst / "stack-b").mkdir(); (inst / "stack-b" / MARKER).write_text("repo=r1\nsource=/x\n", encoding="utf-8")
        r, o = run(drift, root, [str(inst)]); ok("tidak ada di sumber" in o, "hilang di sumber")
        (inst / "stack-a" / MARKER).write_text("repo=r1\nsource=/tmp/palsu-tidak-ada/skills/stack-a\n", encoding="utf-8")
        (inst / "stack-c").mkdir(); (inst / "stack-c" / MARKER).write_text(f"repo=r1\nsource={root / 'skills' / 'stack-a'}\n", encoding="utf-8")
        r, o = run(find, [str(inst)]); ok("DIABAIKAN" in o and r == 0 and "repo_id=r1" in o, f"penanda palsu diabaikan, yang valid tetap ditemukan: {o}")
        os.environ["SKILLS_HOME"] = str(mkroot(d / "lib2", "r2"))
        r, o = run(find, [str(inst)]); ok(r == 3 and "lebih dari satu" in o, "dua repo = tanya user")
        os.environ.pop("SKILLS_HOME")
        (inst / "stack-a" / MARKER).write_text("source=../../lib/skills/stack-a\n", encoding="utf-8")
        r, o = run(find, [str(inst / "stack-a")]); ok(r in (0, 1), "tidak crash pada target bukan pustaka")
    print(f"selftest OK ({n} pemeriksaan)"); return 0


def main(argv=None) -> int:
    a = list(sys.argv[1:] if argv is None else argv)
    if a == ["--selftest"]:
        return selftest()
    if a[:1] == ["find"]:
        tg, i = [], 1
        while i < len(a):
            if a[i] == "--target" and i + 1 < len(a):
                tg.append(a[i + 1]); i += 2
            else:
                print(__doc__); return 2
        return find(tg or DEFAULT_TARGETS)
    if a[:1] == ["drift"] and len(a) >= 2:
        tg, i = [], 2
        while i < len(a):
            if a[i] == "--target" and i + 1 < len(a):
                tg.append(a[i + 1]); i += 2
            else:
                print(__doc__); return 2
        return drift(Path(a[1]).expanduser(), tg or list(DEFAULT_TARGETS))
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main())
