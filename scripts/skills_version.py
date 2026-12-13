#!/usr/bin/env python3
"""Versioning skill dan repo (SemVer): status, naikkan versi, rilis.

  python scripts/skills_version.py status                    versi repo + skill yang berubah tapi versinya belum naik
  python scripts/skills_version.py bump <nama...> [patch|minor|major | --to X.Y.Z] [--note "..."]
  python scripts/skills_version.py bump --changed [patch|minor|major] [--note "..."]
  python scripts/skills_version.py release [patch|minor|major | X.Y.Z] [--tag]

Dua tingkat versi:
  - skill : metadata.version di skills/<nama>/SKILL.md (+ last-reviewed ikut diperbarui)
  - repo  : berkas VERSION; rilis memindahkan isi "## [Unreleased]" CHANGELOG.md ke "## [x.y.z] - tanggal"

"Berubah" dibandingkan dengan git HEAD: file apa pun di skills/<nama>/ yang diubah. Skill baru
(belum pernah di-commit) tidak perlu dinaikkan. Semua perintah yang menulis mendukung --dry-run.
Setelah bump jalankan: skill summarize <nama>, lalu python scripts/skills_catalog.py build.
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
VERSION_FILE = ROOT / "VERSION"
CHANGELOG = ROOT / "CHANGELOG.md"
SEMVER = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")
LEVELS = ("patch", "minor", "major")
VER_LINE = re.compile(r"(?m)^([ \t]+version:[ \t]*)([\"']?)([^\"'\r\n#]*?)\2([ \t]*(?:#[^\r\n]*)?\r?)$")
REV_LINE = re.compile(r"(?m)^([ \t]+last-reviewed:[ \t]*)([\"']?)[^\"'\r\n#]*\2([ \t]*(?:#[^\r\n]*)?\r?)$")


def read(p: Path) -> str:
    with p.open(encoding="utf-8", newline="") as f:  # newline="" menjaga CRLF/LF asli
        return f.read()


def write(p: Path, text: str) -> None:
    with p.open("w", encoding="utf-8", newline="") as f:
        f.write(text)


def git(*args: str) -> str:
    r = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, encoding="utf-8")
    return r.stdout if r.returncode == 0 else ""


def split_frontmatter(text: str) -> tuple[str, str]:
    m = re.match(r"^---\r?\n[\s\S]*?\r?\n---", text)
    return (text[:m.end()], text[m.end():]) if m else ("", text)


def parse_version(text: str) -> str:
    fm, _ = split_frontmatter(text)
    m = VER_LINE.search(fm)
    return m.group(3).strip() if m else ""


def bump_semver(cur: str, level: str) -> str:
    m = SEMVER.match(cur or "")
    if not m:
        sys.exit(f"Versi '{cur}' bukan SemVer X.Y.Z; pakai --to X.Y.Z.")
    a, b, c = map(int, m.groups())
    return {"major": f"{a + 1}.0.0", "minor": f"{a}.{b + 1}.0", "patch": f"{a}.{b}.{c + 1}"}[level]


def sv(v: str) -> tuple[int, int, int]:
    m = SEMVER.match(v or "")
    return tuple(map(int, m.groups())) if m else (0, 0, 0)  # type: ignore[return-value]


def skill_names() -> list[str]:
    return sorted(p.name for p in SKILLS.iterdir() if (p / "SKILL.md").is_file()) if SKILLS.is_dir() else []


def skill_state(name: str) -> dict:
    """version sekarang, version di HEAD, dan apakah isinya berubah."""
    cur = parse_version(read(SKILLS / name / "SKILL.md"))
    head_text = git("show", f"HEAD:skills/{name}/SKILL.md")
    head = parse_version(head_text) if head_text else ""
    dirty = bool(git("status", "--porcelain", "--", f"skills/{name}").strip())
    if not head_text:
        state = "baru"
    elif not dirty:
        state = "bersih"
    elif cur == head:
        state = "PERLU NAIK"
    else:
        state = "sudah naik"
    return {"name": name, "cur": cur, "head": head, "state": state}


def set_skill_version(name: str, new: str, dry: bool) -> None:
    p = SKILLS / name / "SKILL.md"
    text = read(p)
    fm, body = split_frontmatter(text)
    if not fm or not VER_LINE.search(fm):
        sys.exit(f"metadata.version tidak ditemukan di skills/{name}/SKILL.md.")
    fm = VER_LINE.sub(lambda m: f'{m.group(1)}"{new}"{m.group(4)}', fm, count=1)
    fm = REV_LINE.sub(lambda m: f'{m.group(1)}"{dt.date.today().isoformat()}"{m.group(3)}', fm, count=1)
    if not dry:
        write(p, fm + body)


def changelog_note(name: str, version: str, note: str, dry: bool) -> None:
    """Tambah '#### nama versi' + bullet di bagian Unreleased > Skill pada CHANGELOG.md."""
    if not CHANGELOG.is_file():
        return
    text = read(CHANGELOG)
    nl = "\r\n" if "\r\n" in text else "\n"
    text = text.replace("\r\n", "\n")
    m = re.search(r"(?m)^## \[Unreleased\][ \t]*$", text)
    if not m:
        print("  CATATAN CHANGELOG.md tidak punya '## [Unreleased]'; catatan dilewati.")
        return
    nxt = re.search(r"(?m)^## \[", text[m.end():])
    end = m.end() + nxt.start() if nxt else len(text)
    block = text[m.end():end]
    entry = f"#### {name} {version}\n\n- {note or 'Diperbarui (lihat riwayat git).'}\n"
    sk = re.search(r"(?m)^### Skill[ \t]*$", block)
    if sk:
        after = re.search(r"(?m)^### (?!#)", block[sk.end():])
        ins = sk.end() + after.start() if after else len(block)
        head, tail = block[:ins].rstrip("\n"), block[ins:]
        block = head + "\n\n" + entry + ("\n" + tail.lstrip("\n") if tail.strip() else "\n")
    else:
        block = block.rstrip("\n") + "\n\n### Skill\n\n" + entry + "\n"
    new = text[:m.end()] + block + text[end:]
    if not dry:
        write(CHANGELOG, new.replace("\n", nl))


def repo_version() -> str:
    return read(VERSION_FILE).strip() if VERSION_FILE.is_file() else ""


def cmd_status(_a) -> int:
    print(f"Versi repo : {repo_version() or '-'}  (berkas VERSION)")
    rows = [skill_state(n) for n in skill_names()]
    flagged = [r for r in rows if r["state"] == "PERLU NAIK"]
    notes = {"baru": "skill baru, belum di-commit", "sudah naik": "versi sudah dinaikkan", "bersih": "tidak berubah"}
    print(f"\n{'Skill':34} {'HEAD':8} {'Sekarang':9} Status")
    for r in rows:
        if r["state"] in ("bersih",):
            continue
        print(f"{r['name']:34} {r['head'] or '-':8} {r['cur']:9} {r['state']} ({notes.get(r['state'], 'isi berubah, versi sama')})")
    print(f"\n{len(rows)} skill; {sum(r['state'] == 'bersih' for r in rows)} tidak berubah; {len(flagged)} perlu naik versi.")
    if flagged:
        print("Naikkan dengan: python scripts/skills_version.py bump --changed [patch|minor|major]")
    return 1 if flagged else 0


def cmd_bump(a) -> int:
    if a.changed:
        targets = [r["name"] for r in map(skill_state, skill_names()) if r["state"] == "PERLU NAIK"]
        if not targets:
            print("Tidak ada skill yang berubah tanpa kenaikan versi.")
            return 0
    else:
        targets = a.names
        for n in targets:
            if not (SKILLS / n / "SKILL.md").is_file():
                sys.exit(f"Skill '{n}' tidak ditemukan di skills/.")
    if not targets:
        sys.exit("Sebutkan nama skill atau pakai --changed.")
    if a.to and len(targets) != 1:
        sys.exit("--to hanya untuk satu skill.")
    if a.to and not SEMVER.match(a.to):
        sys.exit("--to harus berformat X.Y.Z.")
    for n in targets:
        cur = parse_version(read(SKILLS / n / "SKILL.md"))
        new = a.to or bump_semver(cur, a.level)
        if sv(new) <= sv(cur):
            sys.exit(f"{n}: versi baru {new} harus lebih besar dari {cur}.")
        print(f"{'[dry-run] ' if a.dry_run else ''}{n}: {cur} -> {new}")
        set_skill_version(n, new, a.dry_run)
        if not a.no_changelog:
            changelog_note(n, new, a.note, a.dry_run)
    if not a.dry_run:
        print("\nLangkah berikut: skill summarize <nama> (bila isi berubah), lalu python scripts/skills_catalog.py build")
    return 0


def cmd_release(a) -> int:
    cur = repo_version()
    new = a.to if SEMVER.match(a.to or "") else bump_semver(cur, a.to or "minor")
    if sv(new) <= sv(cur):
        sys.exit(f"Versi baru {new} harus lebih besar dari {cur}.")
    text = read(CHANGELOG).replace("\r\n", "\n") if CHANGELOG.is_file() else ""
    m = re.search(r"(?m)^## \[Unreleased\][ \t]*$", text)
    if not m:
        sys.exit("CHANGELOG.md tidak punya '## [Unreleased]'.")
    nxt = re.search(r"(?m)^## \[", text[m.end():])
    body = text[m.end(): m.end() + nxt.start()] if nxt else text[m.end():]
    if not body.strip():
        sys.exit("Bagian [Unreleased] kosong; tidak ada yang dirilis.")
    today = dt.date.today().isoformat()
    print(f"{'[dry-run] ' if a.dry_run else ''}Rilis repo: {cur or '-'} -> {new} ({today})")
    if a.dry_run:
        return 0
    out = text[:m.end()] + f"\n\n## [{new}] - {today}" + text[m.end():]
    crlf = "\r\n" in read(CHANGELOG)
    write(CHANGELOG, out.replace("\n", "\r\n") if crlf else out)
    write(VERSION_FILE, new + "\n")
    print(f"VERSION dan CHANGELOG.md diperbarui. Entri [Unreleased] kini kosong dan siap diisi.")
    if a.tag:
        r = subprocess.run(["git", "-C", str(ROOT), "tag", f"v{new}"], capture_output=True, text=True)
        print(f"Tag v{new} dibuat." if r.returncode == 0 else f"Tag gagal: {r.stderr.strip()}")
    else:
        print(f"Commit lalu beri tag: git tag v{new}")
    print("Lalu: python scripts/skills_catalog.py build")
    return 0


def main() -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass
    p = argparse.ArgumentParser(prog="skills_version", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status", help="tampilkan versi dan skill yang perlu naik").set_defaults(func=cmd_status)
    b = sub.add_parser("bump", help="naikkan versi skill")
    b.add_argument("names", nargs="*", help="nama skill")
    b.add_argument("--level", choices=LEVELS, default="patch")
    b.add_argument("--to", metavar="X.Y.Z", help="set versi eksplisit (satu skill)")
    b.add_argument("--changed", action="store_true", help="semua skill yang berubah tapi versinya belum naik")
    b.add_argument("--note", default="", help="catatan untuk CHANGELOG [Unreleased]")
    b.add_argument("--no-changelog", action="store_true")
    b.add_argument("--dry-run", action="store_true")
    b.set_defaults(func=cmd_bump)
    r = sub.add_parser("release", help="rilis repo: VERSION + CHANGELOG")
    r.add_argument("to", nargs="?", default="minor", help="patch|minor|major atau X.Y.Z (default minor)")
    r.add_argument("--tag", action="store_true", help="buat git tag vX.Y.Z")
    r.add_argument("--dry-run", action="store_true")
    r.set_defaults(func=cmd_release)
    a = p.parse_args()
    # izinkan "bump nama minor": token level di posisi nama dipindah ke --level
    if a.cmd == "bump" and a.names and a.names[-1] in LEVELS:
        a.level = a.names.pop()
    return a.func(a)


if __name__ == "__main__":
    sys.exit(main())
