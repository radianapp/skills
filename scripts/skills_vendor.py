#!/usr/bin/env python3
"""Kelola skill eksternal (pihak ketiga) di vendor/ tanpa mengubah isinya.

Perintah:
  python scripts/skills_vendor.py add <path-atau-url-git> [--subdir path/skill] [--ref v1.2.0] [--name nama]
  python scripts/skills_vendor.py list
  python scripts/skills_vendor.py verify            # deteksi perubahan lokal (hash berbeda dari saat impor)
  python scripts/skills_vendor.py update <nama>     # ambil ulang dari sumber & ref di VENDOR.yaml

Setiap impor dipindai keamanan (scripts/skills_check.py); temuan HIGH membatalkan impor
kecuali --allow-risky. Metadata asal disimpan di vendor/<nama>/VENDOR.yaml.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VENDOR = ROOT / "vendor"
IGNORE = shutil.ignore_patterns(".git", "__pycache__", ".DS_Store", "node_modules")
sys.path.insert(0, str(ROOT / "scripts"))
import skills_check  # noqa: E402


def tree_hash(folder: Path) -> str:
    h = hashlib.sha256()
    # urutkan berdasarkan string posix (bukan objek Path) agar sama di Windows dan Linux
    files = [p for p in folder.rglob("*") if p.is_file() and p.name != "VENDOR.yaml" and ".git" not in p.parts]
    for f in sorted(files, key=lambda p: p.relative_to(folder).as_posix()):
        h.update(f.relative_to(folder).as_posix().encode())
        data = f.read_bytes()
        if b"\0" not in data[:2048]:  # teks: abaikan beda akhir baris (CRLF/LF)
            data = data.replace(b"\r\n", b"\n")
        h.update(data)
    return h.hexdigest()


def read_meta(folder: Path) -> dict:
    meta = {}
    f = folder / "VENDOR.yaml"
    if f.is_file():
        for line in f.read_text(encoding="utf-8").splitlines():
            if ":" in line and not line.startswith("#"):
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip().strip('"')
    return meta


def detect_license(folder: Path, root: Path) -> str:
    fm, _, _ = skills_check.read_frontmatter((folder / "SKILL.md").read_text(encoding="utf-8", errors="replace"))
    if fm and fm.get("license"):
        return str(fm["license"])
    for base in (folder, root):
        for name in ("LICENSE", "LICENSE.md", "LICENSE.txt"):
            f = base / name
            if f.is_file():
                first = f.read_text(encoding="utf-8", errors="ignore").strip().splitlines()[:3]
                return " ".join(first)[:80]
    return "TIDAK DIKETAHUI"


def fetch(source: str, ref: str | None, tmp: Path) -> tuple[Path, str]:
    """Kembalikan (folder sumber, commit)."""
    if re.match(r"^(https?://|git@)", source) or source.endswith(".git"):
        cmd = ["git", "clone", "--depth", "1"] + (["--branch", ref] if ref else []) + [source, str(tmp / "src")]
        subprocess.run(cmd, check=True)
        commit = subprocess.run(["git", "-C", str(tmp / "src"), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        return tmp / "src", commit
    return Path(source).expanduser().resolve(), ""


def add(source: str, subdir: str, ref: str | None, name: str | None, allow_risky: bool, force: bool, dry_run: bool = False) -> int:
    with tempfile.TemporaryDirectory() as t:
        root, commit = fetch(source, ref, Path(t))
        skill_src = root / subdir if subdir else root
        if not (skill_src / "SKILL.md").is_file():
            print(f"Tidak ada SKILL.md di {skill_src}. Gunakan --subdir untuk menunjuk folder skill.")
            return 1
        fm, _, err = skills_check.read_frontmatter((skill_src / "SKILL.md").read_text(encoding="utf-8", errors="replace"))
        name = name or (str(fm.get("name")) if fm and fm.get("name") else skill_src.name)
        dest = VENDOR / name
        if dest.exists() and not force:
            print(f"vendor/{name} sudah ada. Pakai 'update {name}' atau --force.")
            return 1
        _, findings = skills_check.scan_skill(skill_src)
        high = [f for f in findings if f["severity"] == "HIGH"]
        for f in findings:
            if f["severity"] in ("HIGH", "MEDIUM"):
                print(f"  {f['severity']:6} {f['rule']:18} {f['file']}:{f['line']} {f['message']}")
        if high and not allow_risky:
            print("Impor dibatalkan karena temuan HIGH. Tinjau isi skill; pakai --allow-risky hanya jika yakin aman.")
            return 1
        license_ = detect_license(skill_src, root)
        if dry_run:
            print(f"[dry-run] akan diimpor ke vendor/{name} (lisensi: {license_}; HIGH {len(high)}, total temuan {len(findings)}). Tidak ada file diubah.")
            return 0
        if dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(skill_src, dest, ignore=IGNORE)
        (dest / "VENDOR.yaml").write_text(
            "# Skill eksternal. Jangan edit isi folder ini; perubahan organisasi ditulis sebagai overlay/skill sendiri.\n"
            f"name: {name}\nsource: \"{source}\"\nsubdir: \"{subdir}\"\nref: \"{ref or ''}\"\ncommit: \"{commit}\"\n"
            f"license: \"{license_}\"\nimported: \"{dt.date.today().isoformat()}\"\nsha256: \"{tree_hash(dest)}\"\n",
            encoding="utf-8")
        print(f"OK  vendor/{name}  (lisensi: {license_}; temuan HIGH {len(high)}, total {len(findings)})")
        if license_ == "TIDAK DIKETAHUI":
            print("    PERHATIAN: lisensi tidak ditemukan; pastikan boleh dipakai sebelum dibagikan.")
    return 0


def list_vendor() -> int:
    if not VENDOR.is_dir() or not any(VENDOR.iterdir()):
        print("Belum ada skill vendor.")
        return 0
    for d in sorted(p for p in VENDOR.iterdir() if p.is_dir()):
        m = read_meta(d)
        print(f"{d.name:28} {m.get('ref') or m.get('commit', '')[:10]:12} {m.get('license', '-')[:20]:20} {m.get('source', '-')}")
    return 0


def verify() -> int:
    bad = 0
    for d in sorted(p for p in VENDOR.iterdir() if p.is_dir()) if VENDOR.is_dir() else []:
        m = read_meta(d)
        ok = m.get("sha256") == tree_hash(d)
        bad += not ok
        print(f"{'OK     ' if ok else 'BERUBAH'} {d.name}")
    if bad:
        print("\nAda skill vendor yang diubah lokal. Kembalikan dengan 'update <nama>' atau jadikan skill sendiri.")
    return 1 if bad else 0


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add")
    a.add_argument("source")
    a.add_argument("--subdir", default="")
    a.add_argument("--ref")
    a.add_argument("--name")
    a.add_argument("--allow-risky", action="store_true")
    a.add_argument("--force", action="store_true")
    a.add_argument("--dry-run", action="store_true", help="pindai saja, jangan salin")
    sub.add_parser("list")
    sub.add_parser("verify")
    u = sub.add_parser("update")
    u.add_argument("name")
    u.add_argument("--allow-risky", action="store_true")
    u.add_argument("--dry-run", action="store_true")
    args = p.parse_args()
    VENDOR.mkdir(exist_ok=True)
    if args.cmd == "add":
        return add(args.source, args.subdir, args.ref, args.name, args.allow_risky, args.force, args.dry_run)
    if args.cmd == "list":
        return list_vendor()
    if args.cmd == "verify":
        return verify()
    m = read_meta(VENDOR / args.name)
    if not m.get("source"):
        print(f"VENDOR.yaml untuk {args.name} tidak ditemukan.")
        return 1
    if not re.match(r"^(https?://|git@)", m["source"]):
        print(f"Sumber '{m['source']}' bukan URL git; perbarui manual dengan 'add <path> --name {args.name} --force'.")
        return 1
    return add(m["source"], m.get("subdir", ""), m.get("ref") or None, args.name, args.allow_risky, True, args.dry_run)


if __name__ == "__main__":
    sys.exit(main())
