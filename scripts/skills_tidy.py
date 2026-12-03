#!/usr/bin/env python3
"""Rapikan folder skill AI agent: arsipkan skill lama, perbarui yang kedaluwarsa, tanya per skill.

Tidak ada yang dihapus. Skill yang dikeluarkan dari folder agent dipindah ke arsip
(default ~/.skills-archive/<batch>/) beserta manifest, sehingga bisa dipulihkan.

  python scripts/skills_tidy.py                 tanya per skill (Enter = pilihan default)
  python scripts/skills_tidy.py --dry-run       tampilkan rencana default beserta alasannya (-v: juga yang dibiarkan)
  python scripts/skills_tidy.py --yes           jalankan pilihan default tanpa bertanya
  python scripts/skills_tidy.py --only legacy   hanya kategori tertentu (legacy, outdated, broken, other)
  python scripts/skills_tidy.py list            daftar batch arsip
  python scripts/skills_tidy.py restore <batch> [--name X]   kembalikan isi batch ke lokasi asal

Kategori dan pilihan default:
  legacy    VERSI LAMA, sudah digantikan skill repo      -> arsipkan
  outdated  KEDALUWARSA / BERBEDA DARI REPO              -> perbarui (versi lama diarsipkan, versi repo dipasang)
  duplicate salinan manual dari skill yang versi repo-nya sudah terpasang di folder lain yang dibaca agent sama
            -> arsipkan bila setiap agent pembaca folder itu tetap punya versi repo; selain itu biarkan
  broken    symlink rusak                                -> arsipkan
  other     bukan dari repo ini (skill pribadi/pihak lain) -> biarkan
Salinan identik di beberapa folder (mis. ~/.claude dan ~/.agents) normal dan tidak disentuh.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import skills_check  # noqa: E402
import skills_repo  # noqa: E402
from install_skills import SKILLS_DIR, VENDOR_DIR, copy_skill  # noqa: E402

DEFAULTS = {"legacy": "arsipkan", "outdated": "perbarui", "duplicate": "arsipkan", "broken": "arsipkan", "other": "biarkan"}
CHOICES = {"legacy": ["arsipkan", "biarkan"], "outdated": ["perbarui", "arsipkan", "biarkan"],
           "duplicate": ["arsipkan", "biarkan"], "broken": ["arsipkan", "biarkan"], "other": ["biarkan", "arsipkan"]}
LABEL = {"legacy": "VERSI LAMA", "outdated": "KEDALUWARSA", "duplicate": "DUPLIKAT", "broken": "LINK RUSAK",
         "other": "SKILL LAIN"}
REPO_ORIGINS = ("repo-copy", "repo-link")


def archive_root() -> Path:
    cfg = skills_repo.config()
    return Path(str(cfg.get("archive_dir") or "~/.skills-archive")).expanduser()


def audit_notes() -> dict[str, dict]:
    """Baris docs/SKILL-AUDIT.md: | # | `lama` | usulan | tindakan | catatan | status |."""
    doc = ROOT / "docs" / "SKILL-AUDIT.md"
    res: dict[str, dict] = {}
    if not doc.is_file():
        return res
    for line in doc.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 5 and cells[0].isdigit() and cells[1].startswith("`"):
            res[cells[1].strip("`")] = {"no": cells[0], "to": ", ".join(re.findall(r"`([^`]+)`", cells[2])),
                                        "action": cells[3], "note": cells[4]}
    return res


def reason(it: dict, audit: dict) -> str:
    """Alasan rencana untuk satu item, berdasarkan kategori dan tindakan terpilih."""
    folder = Path(it["path"]).parent
    if it["category"] == "legacy":
        a = audit.get(it["name"], {})
        repl = a.get("to") or it["state"].split("→", 1)[-1].strip()
        names = [n.strip() for n in repl.split(",") if n.strip() and "(" not in n]
        here = [n for n in names if (folder / n / "SKILL.md").is_file()]
        src = f"audit #{a['no']}: {a['action']}" + (f", {a['note']}" if a.get("note") else "") if a else "docs/SKILL-AUDIT.md"
        if not names:
            return f"tidak lagi berupa skill ({src})"
        inst = ("pengganti sudah terpasang di folder ini" if len(here) == len(names)
                else f"PERHATIAN: pengganti belum terpasang di folder ini ({', '.join(n for n in names if n not in here)})")
        return f"digantikan {', '.join(names)} ({src}); {inst}"
    if it["category"] == "outdated":
        m = re.search(r"repo ([^)]+)", it["state"])
        diff = f"terpasang v{it['version'] or '?'}, repo v{m.group(1)}" if m else "isi berbeda dari repo walau versinya sama"
        return diff + ("; salinan lama diarsipkan lalu versi repo dipasang" if it["action"] == "perbarui" else "")
    if it["category"] == "duplicate":
        base = (f"salinan manual v{it['version'] or '?'}; versi repo sudah terpasang di {it['repo_folder']}, "
                f"dan agent ({', '.join(it['agents'])}) membaca keduanya sehingga bisa memakai yang salah")
        return (base + f"; DIBIARKAN karena {', '.join(it['uncovered'])} hanya membaca folder ini"
                if it["uncovered"] else base)
    if it["category"] == "broken":
        try:
            target = os.readlink(it["path"])
        except OSError:
            target = "?"
        return f"symlink menunjuk {target} yang sudah tidak ada"
    return "bukan dari repo ini; diarsipkan atas pilihan manual" if it["action"] == "arsipkan" else "bukan dari repo ini; tidak disentuh"


def category(state: str) -> str | None:
    if state.startswith("VERSI LAMA"):
        return "legacy"
    if state.startswith(("KEDALUWARSA", "BERBEDA DARI REPO")):
        return "outdated"
    if state == "LINK RUSAK":
        return "broken"
    if state == "skill lain" or state.startswith("dari "):
        return "other"
    return None  # OK


def collect(only: set[str]) -> list[dict]:
    """Satu item per folder fisik; folder yang dibaca beberapa agent digabung."""
    agents, _ = skills_check.check_install("user", Path.cwd(), [])
    items: dict[str, dict] = {}
    for row in agents:
        for e in row.get("entries", []):
            cat = category(e["state"])
            if not cat or (only and cat not in only):
                continue
            path = Path(e["folder"]) / e["name"]
            key = os.path.normcase(str(path))
            it = items.setdefault(key, {"name": e["name"], "path": str(path), "category": cat,
                                        "state": e["state"], "version": e["version"], "agents": []})
            if row["agent"] not in it["agents"]:
                it["agents"].append(row["agent"])
    if not only or "duplicate" in only:
        for it in duplicates(agents):
            key = os.path.normcase(it["path"])
            items[key] = {**items.get(key, {}), **it}
    order = list(DEFAULTS)
    return sorted(items.values(), key=lambda i: (order.index(i["category"]), i["name"], i["path"]))


def duplicates(agents: list[dict]) -> list[dict]:
    """Salinan manual (tanpa penanda repo) dari skill yang versi repo-nya ada di folder lain yang dibaca agent sama."""
    readers: dict[str, set[str]] = {}       # folder -> agent yang membacanya
    repo_in: dict[tuple[str, str], str] = {}  # (agent, nama) -> folder berisi salinan repo
    for row in agents:
        for e in row.get("entries", []):
            readers.setdefault(os.path.normcase(e["folder"]), set()).add(row["agent"])
            if e["origin"] in REPO_ORIGINS:
                repo_in.setdefault((row["agent"], e["name"]), e["folder"])
    found: dict[str, dict] = {}
    for row in agents:
        names = {}
        for e in row.get("entries", []):
            names.setdefault(e["name"], []).append(e)
        for name, group in names.items():
            if len(group) < 2 or (row["agent"], name) not in repo_in:
                continue
            for e in group:
                if e["origin"] not in ("lain", "link-lain"):
                    continue
                path = str(Path(e["folder"]) / name)
                who = sorted(readers.get(os.path.normcase(e["folder"]), {row["agent"]}))
                uncovered = [a for a in who if (a, name) not in repo_in]
                found[os.path.normcase(path)] = {
                    "name": name, "path": path, "category": "duplicate", "state": e["state"], "version": e["version"],
                    "agents": who, "repo_folder": repo_in[(row["agent"], name)], "uncovered": uncovered,
                    "default": "biarkan" if uncovered else "arsipkan"}
    return list(found.values())


def ask(items: list[dict], assume_default: bool, audit: dict) -> None:
    auto: set[str] = set()
    for n, it in enumerate(items, 1):
        cat, opts = it["category"], CHOICES[it["category"]]
        it["action"] = it.get("default", DEFAULTS[cat])
        if assume_default or cat in auto:
            continue
        print(f"\n[{n}/{len(items)}] {it['name']}  v{it['version'] or '?'}  ({LABEL[cat]})")
        print(f"  lokasi : {it['path']}")
        print(f"  status : {it['state']}")
        print(f"  dibaca : {', '.join(it['agents'])}")
        print(f"  alasan : {reason(it, audit)}")
        keys = "/".join(f"[{o[0]}]{o[1:]}" + (" (default)" if o == it["action"] else "") for o in opts)
        while True:
            try:
                raw = input(f"  {keys} / [s]isa {LABEL[cat].lower()} pakai default / [q] batal > ").strip().lower()
            except (EOFError, KeyboardInterrupt):
                raw = "q"
            if raw == "":
                break
            if raw == "q":
                sys.exit("Dibatalkan. Tidak ada yang diubah.")
            if raw == "s":
                auto.add(cat)
                break
            pick = [o for o in opts if o.startswith(raw)]
            if pick:
                it["action"] = pick[0]
                break
            print("  pilihan tidak dikenal")


def repo_source(name: str) -> Path | None:
    for base in (SKILLS_DIR, VENDOR_DIR):
        if (base / name / "SKILL.md").is_file():
            return base / name
    return None


def slug(path: Path) -> str:
    parts = [p for p in path.parts if p not in (path.anchor, "")]
    return "_".join(parts).replace(":", "").replace(" ", "-")[-80:]


def move_to_archive(src: Path, batch: Path) -> Path:
    dest = batch / slug(src.parent) / src.name
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(src), str(dest))
    return dest


def run(args) -> int:
    items = collect(set(args.only or []))
    if not items:
        print("Folder agent sudah rapi: tidak ada skill lama, kedaluwarsa, link rusak, atau skill lain.")
        return 0
    counts = {c: sum(1 for i in items if i["category"] == c) for c in DEFAULTS}
    print("Ditemukan: " + " · ".join(f"{LABEL[c].lower()} {n}" for c, n in counts.items() if n))
    audit = audit_notes()
    ask(items, args.yes or args.dry_run, audit)
    for i in items:
        i["reason"] = reason(i, audit)
    todo = [i for i in items if i["action"] != "biarkan"]
    print("\nRencana:")
    for i in items:
        print(f"  {i['action'].upper():9} {i['name']:32} {i['path']}")
        if i["action"] != "biarkan" or i["category"] == "duplicate" or args.verbose:
            print(f"  {'':9} alasan: {i['reason']}")
    print(f"\n{len(todo)} diubah, {len(items) - len(todo)} dibiarkan. Arsip: {archive_root()}")
    if args.dry_run or not todo:
        return 0
    try:
        go = args.yes or input("Jalankan rencana ini? [y/N] ").strip().lower() in ("y", "ya", "yes")
    except (EOFError, KeyboardInterrupt):
        go = False
    if not go:
        print("Dibatalkan. Tidak ada yang diubah.")
        return 1
    batch = archive_root() / dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    manifest = []
    for i in todo:
        src = Path(i["path"])
        record = {k: i[k] for k in ("name", "path", "category", "state", "version", "agents", "action", "reason")}
        try:
            if src.is_symlink() or src.exists():
                record["archived_to"] = str(move_to_archive(src, batch))
            if i["action"] == "perbarui":
                repo = repo_source(i["name"])
                if repo is None:
                    record["error"] = "sumber repo tidak ditemukan; hanya diarsipkan"
                else:
                    copy_skill(repo, src)
                    record["installed"] = skills_check.skill_version(skills_check.read_frontmatter(
                        (repo / "SKILL.md").read_text(encoding="utf-8"))[0])
            print(f"  {i['action'].upper():9} {i['name']}")
        except OSError as exc:
            record["error"] = str(exc)
            print(f"  GAGAL     {i['name']}: {exc}")
        manifest.append(record)
    batch.mkdir(parents=True, exist_ok=True)
    (batch / "manifest.json").write_text(json.dumps({"created": dt.datetime.now().isoformat(timespec="seconds"),
                                                     "repo": skills_repo.repo_id(), "items": manifest},
                                                    indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSelesai. Batch arsip: {batch.name}  (pulihkan: skill tidy restore {batch.name})")
    print("Mulai ulang AI agent agar daftar skill terbaca ulang. Cek lagi: skill check install")
    return 0


def list_batches(_args) -> int:
    root = archive_root()
    batches = sorted((p for p in root.glob("*/manifest.json")), reverse=True) if root.is_dir() else []
    if not batches:
        print(f"Belum ada arsip di {root}")
        return 0
    for m in batches:
        data = json.loads(m.read_text(encoding="utf-8"))
        acts = {}
        for it in data["items"]:
            acts[it["action"]] = acts.get(it["action"], 0) + 1
        print(f"{m.parent.name}  {len(data['items'])} item  " + ", ".join(f"{k} {v}" for k, v in acts.items()))
    return 0


def restore(args) -> int:
    if not args.batch:
        sys.exit("Sebutkan batch: skill tidy list")
    mf = archive_root() / args.batch / "manifest.json"
    if not mf.is_file():
        sys.exit(f"Batch tidak ditemukan: {mf.parent}")
    data = json.loads(mf.read_text(encoding="utf-8"))
    items = [i for i in data["items"] if i.get("archived_to") and (not args.name or i["name"] in args.name)]
    for i in items:
        src, dest = Path(i["archived_to"]), Path(i["path"])
        if not (src.exists() or src.is_symlink()):
            print(f"  SKIP   {i['name']}: arsip sudah tidak ada")
            continue
        if dest.exists() or dest.is_symlink():
            if i["action"] != "perbarui":
                print(f"  SKIP   {i['name']}: {dest} sudah ada")
                continue
            if args.dry_run:
                print(f"  GANTI  {i['name']}: versi repo dilepas, versi lama dikembalikan")
                continue
            shutil.rmtree(dest)  # salinan repo yang dipasang tidy; bisa dipasang ulang dengan skill install
        print(f"  {'[dry-run] ' if args.dry_run else ''}PULIH  {i['name']} -> {dest}")
        if not args.dry_run:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dest))
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("action", nargs="?", default="run", choices=["run", "list", "restore"])
    p.add_argument("batch", nargs="?", help="nama batch untuk restore")
    p.add_argument("--only", nargs="+", choices=list(DEFAULTS), help="hanya kategori ini")
    p.add_argument("--name", nargs="+", help="restore: hanya skill ini")
    p.add_argument("--yes", "-y", action="store_true", help="pakai pilihan default tanpa bertanya")
    p.add_argument("--dry-run", action="store_true", help="tampilkan rencana tanpa mengubah apa pun")
    p.add_argument("--verbose", "-v", action="store_true", help="tampilkan alasan juga untuk skill yang dibiarkan")
    args = p.parse_args()
    if not args.yes and not args.dry_run and args.action == "run" and not sys.stdin.isatty():
        sys.exit("Non-interaktif: tambahkan --dry-run untuk melihat rencana atau --yes untuk memakai default.")
    return {"run": run, "list": list_batches, "restore": restore}[args.action](args)


if __name__ == "__main__":
    sys.exit(main())
