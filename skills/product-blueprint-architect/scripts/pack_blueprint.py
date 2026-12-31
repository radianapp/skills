#!/usr/bin/env python3
"""Validasi dan kemas folder blueprint menjadi satu ZIP.

Pemakaian:
    python pack_blueprint.py <folder-blueprint> -o <nama>.zip [--allow-todo]

Menolak (exit 1) bila: berkas wajib hilang, ada penanda TODO/TBD/lorem,
atau ada pola rahasia umum. Menulis MANIFEST.txt (daftar berkas + SHA-256)
ke dalam ZIP. Hanya membaca folder sumber; tidak mengubahnya.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
import zipfile
from pathlib import Path

REQUIRED_PLAN = [
    "README.md",
    "docs/plan/00-vision.md",
    "docs/plan/01-prd.md",
    "docs/plan/02-user-stories.md",
    "docs/plan/03-adr.md",
    "docs/plan/04-wireframe.md",
    "docs/plan/06-database.md",
    "docs/plan/07-qa-uat.md",
    "docs/plan/08-deployment.md",
    "docs/plan/09-legal.md",
]
REQUIRED_LEGACY = [
    "README.md",
    "docs/01-VISION-MISSION.md",
    "docs/02-PRD.md",
    "docs/03-USER-STORIES.md",
    "docs/04-ADR.md",
    "docs/05-WIREFRAME.md",
    "docs/06-DATABASE-DESIGN.md",
    "docs/07-QA-UAT.md",
    "docs/08-DEPLOYMENT-CICD.md",
    "docs/09-LEGAL-COMPLIANCE.md",
]
TEXT_EXT = {".md", ".html", ".txt", ".yaml", ".yml", ".json", ".svg"}
PLACEHOLDER = re.compile(r"\b(TODO|TBD|lorem ipsum)\b", re.IGNORECASE)
SECRETS = [
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bsk-[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b"),
    re.compile(r"(?i)\b(password|passwd|secret|api[_-]?key|token)\s*[:=]\s*['\"][^'\"\s]{8,}['\"]"),
]
SKIP_DIRS = {".git", "__pycache__", "node_modules"}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder")
    ap.add_argument("-o", "--output", required=True)
    ap.add_argument("--allow-todo", action="store_true", help="izinkan TODO (draf)")
    args = ap.parse_args()

    root = Path(args.folder).resolve()
    if not root.is_dir():
        print(f"Folder tidak ditemukan: {root}", file=sys.stderr)
        return 1

    problems: list[str] = []
    required = REQUIRED_PLAN if (root / "docs/plan").is_dir() else REQUIRED_LEGACY
    for rel in required:
        if not (root / rel).is_file():
            problems.append(f"berkas wajib hilang: {rel}")

    files = sorted(
        p for p in root.rglob("*")
        if p.is_file() and not (set(p.relative_to(root).parts) & SKIP_DIRS)
    )
    out = Path(args.output).resolve()
    files = [p for p in files if p != out]

    for p in files:
        if p.suffix.lower() not in TEXT_EXT:
            continue
        rel = p.relative_to(root).as_posix()
        text = p.read_text(encoding="utf-8", errors="replace")
        if not args.allow_todo and PLACEHOLDER.search(text):
            problems.append(f"placeholder (TODO/TBD) di {rel}")
        for pat in SECRETS:
            if pat.search(text):
                problems.append(f"pola rahasia di {rel}")
                break

    if problems:
        print("Paket ditolak:", file=sys.stderr)
        for item in problems:
            print(f"  - {item}", file=sys.stderr)
        return 1

    lines = []
    for p in files:
        digest = hashlib.sha256(p.read_bytes()).hexdigest()[:16]
        lines.append(f"{digest}  {p.relative_to(root).as_posix()}")
    manifest = "\n".join(lines) + "\n"

    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in files:
            zf.write(p, p.relative_to(root).as_posix())
        zf.writestr("MANIFEST.txt", manifest)
    print(f"OK: {len(files)} berkas -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
