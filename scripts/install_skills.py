#!/usr/bin/env python3
"""Pasang skill dari repo ini ke folder skill AI agent (copy atau symlink).

Contoh:
  python scripts/install_skills.py --list-targets
  python scripts/install_skills.py --target agents claude                 # scope user, semua skill aktif
  python scripts/install_skills.py --target agents --scope project --project-dir ../aplikasi-cuti
  python scripts/install_skills.py --target claude --skills product-prd arch-adr --mode link
  python scripts/install_skills.py --target agents claude --prune         # hapus skill lama yang sudah tidak ada
  python scripts/install_skills.py --zip dist/                            # paket .zip untuk upload ke claude.ai
  python scripts/install_skills.py --target agents claude --dry-run

Hanya folder yang dipasang oleh script ini (punya file penanda atau symlink ke repo ini)
yang akan ditimpa atau dihapus. Skill lain di folder tujuan tidak disentuh tanpa --force.
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import re
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
VENDOR_DIR = ROOT / "vendor"
MARKER = ".installed-by-skills-repo"
sys.path.insert(0, str(ROOT / "scripts"))
import skills_repo  # noqa: E402
EXCLUDE = {"evals", "__pycache__", ".DS_Store", MARKER}

# nama: (folder scope user, folder scope project, keterangan)
TARGETS = {
    "agents": ("~/.agents/skills", ".agents/skills",
               "Folder standar lintas agen: Codex, Gemini CLI, OpenCode, GitHub Copilot, Cursor, Antigravity (project)"),
    "claude": ("~/.claude/skills", ".claude/skills", "Claude Code (juga dibaca OpenCode dan GitHub Copilot)"),
    "codex": ("~/.agents/skills", ".agents/skills", "OpenAI Codex (lokasi sama dengan 'agents')"),
    "gemini": ("~/.gemini/skills", ".gemini/skills", "Gemini CLI (juga membaca 'agents')"),
    "antigravity": ("~/.gemini/config/skills", ".agents/skills", "Google Antigravity app (global)"),
    "antigravity-cli": ("~/.gemini/antigravity-cli/skills", ".agents/skills", "Google Antigravity CLI (global)"),
    "opencode": ("~/.config/opencode/skills", ".opencode/skills", "OpenCode (juga membaca 'claude' dan 'agents')"),
    "copilot": ("~/.copilot/skills", ".github/skills", "GitHub Copilot / VS Code"),
    "cursor": ("~/.cursor/skills", ".cursor/skills", "Cursor"),
}


def skill_status(skill_md: Path) -> str:
    m = re.search(r"^\s*status:\s*\"?([a-z]+)", skill_md.read_text(encoding="utf-8"), re.M)
    return m.group(1) if m else "active"


def skill_version(skill_md: Path) -> str:
    m = re.search(r"^\s*version:\s*\"?([\d.]+)", skill_md.read_text(encoding="utf-8"), re.M)
    return m.group(1) if m else "?"


def select_skills(names: list[str] | None, include_draft: bool, include_vendor: bool = False) -> list[Path]:
    allowed = {"active", "deprecated"} | ({"draft"} if include_draft else set())
    found = {p.parent.name: p.parent for p in sorted(SKILLS_DIR.glob("*/SKILL.md"))}
    vendor = {p.parent.name: p.parent for p in sorted(VENDOR_DIR.glob("*/SKILL.md"))} if VENDOR_DIR.is_dir() else {}
    if names:
        missing = [n for n in names if n not in found and n not in vendor]
        if missing:
            sys.exit(f"Skill tidak ditemukan: {', '.join(missing)}")
        return [found.get(n) or vendor[n] for n in names]
    chosen = [d for d in found.values() if skill_status(d / "SKILL.md") in allowed]
    return chosen + (list(vendor.values()) if include_vendor else [])


def ours(dest: Path) -> bool:
    """True jika folder tujuan dipasang oleh repo INI (bukan repo skill lain)."""
    if dest.is_symlink():
        try:
            return any(base.resolve() in dest.resolve().parents for base in (SKILLS_DIR, VENDOR_DIR))
        except OSError:
            return False
    return skills_repo.marker_repo(dest) == skills_repo.repo_id()


def owner(dest: Path) -> str:
    return skills_repo.marker_repo(dest) or ("link" if dest.is_symlink() else "manual")


def remove(dest: Path, dry: bool) -> None:
    if dry:
        return
    if dest.is_symlink() or dest.is_file():
        dest.unlink()
    else:
        shutil.rmtree(dest)


def copy_skill(src: Path, dest: Path) -> None:
    shutil.copytree(src, dest, ignore=shutil.ignore_patterns(*EXCLUDE))
    (dest / MARKER).write_text(
        skills_repo.marker_text(src, skill_version(src / 'SKILL.md'), f"{dt.datetime.now():%Y-%m-%d %H:%M}"),
        encoding="utf-8")


def install(skills: list[Path], target_dir: Path, mode: str, force: bool, prune: bool, dry: bool) -> None:
    print(f"\n==> {target_dir}")
    if not dry:
        target_dir.mkdir(parents=True, exist_ok=True)
    for src in skills:
        dest = target_dir / src.name
        if dest.exists() or dest.is_symlink():
            if not ours(dest) and not force:
                print(f"  SKIP   {src.name}: sudah ada, milik '{owner(dest)}' (pakai --force untuk menimpa)")
                continue
            remove(dest, dry)
        action = mode
        if not dry and mode == "link":
            try:
                os.symlink(src, dest, target_is_directory=True)
            except OSError as exc:
                print(f"  WARN   symlink gagal ({exc}); memakai copy. Di Windows aktifkan Developer Mode untuk symlink.")
                copy_skill(src, dest)
                action = "copy"
        elif not dry:
            copy_skill(src, dest)
        print(f"  {action.upper():6} {src.name} v{skill_version(src / 'SKILL.md')}")
    if prune and target_dir.is_dir():
        keep = {s.name for s in skills} | {p.parent.name for p in SKILLS_DIR.glob('*/SKILL.md')} | \
            {p.parent.name for p in VENDOR_DIR.glob('*/SKILL.md')}
        for child in sorted(target_dir.iterdir()):
            if child.name not in keep and ours(child):
                print(f"  PRUNE  {child.name}")
                remove(child, dry)


def make_zips(skills: list[Path], out_dir: Path, dry: bool) -> None:
    print(f"\n==> zip ke {out_dir}")
    if not dry:
        out_dir.mkdir(parents=True, exist_ok=True)
    for src in skills:
        zip_path = out_dir / f"{src.name}.zip"
        if not dry:
            with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
                for f in sorted(src.rglob("*")):
                    rel = f.relative_to(src)
                    if f.is_file() and not (set(rel.parts) & EXCLUDE):
                        zf.write(f, Path(src.name) / rel)
        print(f"  ZIP    {zip_path.name}")


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--target", nargs="+", choices=sorted(TARGETS), help="AI agent tujuan (boleh lebih dari satu)")
    p.add_argument("--scope", choices=["user", "project"], default="user", help="user = semua project; project = satu repo")
    p.add_argument("--project-dir", type=Path, default=Path.cwd(), help="root project untuk --scope project")
    p.add_argument("--skills", nargs="+", help="hanya skill tertentu (default: semua yang active/deprecated)")
    p.add_argument("--mode", choices=["copy", "link"], default="copy", help="copy (default) atau symlink ke repo")
    p.add_argument("--include-draft", action="store_true", help="ikutkan skill berstatus draft")
    p.add_argument("--include-vendor", action="store_true", help="ikutkan skill eksternal di vendor/")
    p.add_argument("--prune", action="store_true", help="hapus skill yang dulu dipasang script ini tapi sudah tidak ada di repo")
    p.add_argument("--force", action="store_true", help="timpa folder dengan nama sama walau bukan dipasang script ini")
    p.add_argument("--zip", type=Path, metavar="DIR", help="buat .zip per skill (untuk upload ke claude.ai)")
    p.add_argument("--dry-run", action="store_true", help="tampilkan rencana tanpa mengubah apa pun")
    p.add_argument("--allow-risky", action="store_true", help="tetap pasang walau pemeriksaan keamanan menemukan HIGH")
    p.add_argument("--list-targets", action="store_true", help="tampilkan daftar target dan lokasinya")
    args = p.parse_args()

    if args.list_targets:
        for name, (user, project, note) in TARGETS.items():
            print(f"{name:16} user: {user:36} project: {project:18} {note}")
        return 0
    if not args.target and not args.zip:
        p.error("pilih --target dan/atau --zip (lihat --list-targets)")

    skills = select_skills(args.skills, args.include_draft, args.include_vendor)
    print(f"{len(skills)} skill: {', '.join(s.name for s in skills)}" + ("  [dry-run]" if args.dry_run else ""))

    # Pemeriksaan keamanan & format sebelum memasang (scripts/skills_check.py)
    sys.path.insert(0, str(ROOT / "scripts"))
    import skills_check
    high = []
    for s in skills:
        _, found = skills_check.scan_skill(s)
        high += [f for f in found if f["severity"] == "HIGH"]
    for f in high:
        print(f"  HIGH   {f['skill']}: {f['rule']} {f['file']}:{f['line']} {f['message']}")
    if high and not args.allow_risky:
        print("Instalasi dibatalkan karena temuan HIGH. Perbaiki, atau pakai --allow-risky jika sudah ditinjau.")
        return 1

    seen: set[Path] = set()
    for name in args.target or []:
        user_dir, project_dir, _ = TARGETS[name]
        folder = Path(user_dir).expanduser() if args.scope == "user" else (args.project_dir / project_dir)
        folder = folder.resolve() if folder.exists() else folder
        if folder in seen:
            continue
        seen.add(folder)
        install(skills, folder, args.mode, args.force, args.prune, args.dry_run)
    if args.zip:
        make_zips(skills, args.zip, args.dry_run)
    print("\nSelesai. Mulai ulang (atau reload skill di) AI agent agar skill baru terbaca.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
