#!/usr/bin/env python3
"""Alat bantu pecah file tanpa mengubah perilaku (Python). Hanya pustaka standar.

  snapshot <modul> [<modul> ...] -o before.json [--django config.settings]
      Catat nama publik tiap modul: jenis, signature, dan modul asal objeknya.
  compare before.json after.json
      Bandingkan dua snapshot. Keluar 1 bila ada nama hilang atau signature berubah.
  refs <modul> [--root .]
      Cari referensi yang tidak tertangkap import biasa: string path bertitik, target
      mock/monkeypatch, __file__ di modul itu, task Celery tanpa name=, migrasi yang
      merujuk fungsi modul itu.

Jalankan snapshot sebelum memindah kode (di commit baseline) dan sesudahnya, lalu compare.
"""
from __future__ import annotations

import argparse
import importlib
import inspect
import json
import os
import re
import sys
from pathlib import Path


def _public_names(mod) -> list[str]:
    names = getattr(mod, "__all__", None)
    if names is None:
        names = [n for n in vars(mod) if not n.startswith("_")]
    return sorted(set(names))


def _describe(obj) -> dict:
    if inspect.ismodule(obj):
        return {"kind": "module", "origin": obj.__name__}
    kind = "class" if inspect.isclass(obj) else "function" if callable(obj) else type(obj).__name__
    info = {"kind": kind, "origin": getattr(obj, "__module__", None)}
    if callable(obj):
        target = getattr(obj, "run", None) if hasattr(obj, "delay") and hasattr(obj, "run") else obj  # task Celery
        try:
            info["signature"] = str(inspect.signature(target))
        except (TypeError, ValueError):
            info["signature"] = None
    if hasattr(obj, "delay") and hasattr(obj, "name"):
        info["task_name"] = obj.name
    return info


def snapshot(modules: list[str], out: str, django_settings: str | None) -> int:
    sys.path.insert(0, os.getcwd())
    if django_settings:
        os.environ.setdefault("DJANGO_SETTINGS_MODULE", django_settings)
        import django
        django.setup()
    data = {}
    for name in modules:
        mod = importlib.import_module(name)
        data[name] = {n: _describe(getattr(mod, n)) for n in _public_names(mod) if hasattr(mod, n)}
        missing = [n for n in _public_names(mod) if not hasattr(mod, n)]
        if missing:
            print(f"PERINGATAN {name}: __all__ memuat nama yang tidak ada: {missing}")
    Path(out).write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"snapshot: {sum(len(v) for v in data.values())} nama dari {len(data)} modul -> {out}")
    return 0


def compare(before: str, after: str) -> int:
    a = json.loads(Path(before).read_text(encoding="utf-8"))
    b = json.loads(Path(after).read_text(encoding="utf-8"))
    problems = 0
    for mod, names in a.items():
        new = b.get(mod)
        if new is None:
            print(f"HILANG  modul {mod} tidak ada di snapshot sesudah")
            problems += 1
            continue
        top = mod.split(".")[0]
        for n, info in names.items():
            if n not in new:
                external = (info.get("origin") or "").split(".")[0] != top
                if external:  # stdlib/pihak ketiga yang ikut terekspos lewat import; biasanya bukan API
                    print(f"IMPOR   {mod}.{n} ({info['kind']} dari {info.get('origin')}) tidak lagi terekspos; abaikan kecuali ada pemanggil")
                else:
                    print(f"HILANG  {mod}.{n} ({info['kind']} dari {info.get('origin')})")
                    problems += 1
                continue
            for key in ("kind", "signature", "task_name"):
                if info.get(key) != new[n].get(key):
                    print(f"BERUBAH {mod}.{n} {key}: {info.get(key)!r} -> {new[n].get(key)!r}")
                    problems += 1
            if info.get("origin") != new[n].get("origin") and info["kind"] != "module":
                print(f"PINDAH  {mod}.{n}: {info.get('origin')} -> {new[n].get('origin')} (cek target mock/monkeypatch)")
        for n in sorted(set(new) - set(names)):
            print(f"BARU    {mod}.{n} (nama publik tambahan; pastikan disengaja)")
    print("OK: API publik sama" if not problems else f"{problems} masalah")
    return 1 if problems else 0


SKIP_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__", ".mypy_cache", ".pytest_cache", "staticfiles", ".file-backups"}
TEXT_EXT = {".py", ".toml", ".cfg", ".ini", ".yaml", ".yml", ".json", ".html", ".txt", ".md", ".env.example"}


def _files(root: Path):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for f in filenames:
            p = Path(dirpath) / f
            if p.suffix in TEXT_EXT or f.endswith(".env.example"):
                yield p


def refs(module: str, root: str) -> int:
    rootp = Path(root).resolve()
    short = module.rsplit(".", 1)[-1]
    dotted = re.compile(r"['\"]" + re.escape(module) + r"(\.[A-Za-z_][\w.]*)?['\"]")
    patch_call = re.compile(r"(mock\.patch|patch(\.object)?|monkeypatch\.setattr)\(\s*(['\"]" + re.escape(module) + r"[\w.]*['\"]|" + re.escape(short) + r"\b)")
    hits = []
    for p in _files(rootp):
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        rel = p.relative_to(rootp)
        in_migration = "migrations" in rel.parts
        for i, line in enumerate(text.splitlines(), 1):
            if in_migration and (module + ".") in line:
                hits.append(("MIGRASI", rel, i, line))
            elif patch_call.search(line):
                hits.append(("MOCK", rel, i, line))
            elif dotted.search(line):
                hits.append(("STRING", rel, i, line))
    mod_file = rootp / (module.replace(".", os.sep) + ".py")
    if mod_file.is_file():
        lines = mod_file.read_text(encoding="utf-8", errors="replace").splitlines()
        for i, line in enumerate(lines, 1):
            if "__file__" in line:
                hits.append(("__FILE__", mod_file.relative_to(rootp), i, line))
            if re.search(r"@(shared_task|app\.task|celery_app\.task)\s*(\(\s*\))?\s*$", line) or (
                re.search(r"@(shared_task|app\.task|celery_app\.task)\(", line) and "name=" not in line):
                hits.append(("TASK", mod_file.relative_to(rootp), i, line))
    advice = {
        "MIGRASI": "migrasi lama mengimpor nama ini lewat path modul; re-export di __init__ atau migrasi rusak",
        "MOCK": "target patch menunjuk namespace tempat nama dipakai; arahkan ke submodul baru",
        "STRING": "path bertitik di konfigurasi/teks; pastikan masih bisa diimpor (re-export) atau perbarui",
        "__FILE__": "path relatif dari lokasi file; berubah bila file pindah satu level lebih dalam",
        "TASK": "nama task Celery otomatis = path modul; beri name= lama sebelum memindah",
    }
    for kind, rel, i, line in hits:
        print(f"{kind:8} {rel}:{i}: {line.strip()[:140]}")
    for kind in sorted({h[0] for h in hits}):
        print(f"  -> {kind}: {advice[kind]}")
    print(f"{len(hits)} temuan untuk {module}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("snapshot")
    s.add_argument("modules", nargs="+")
    s.add_argument("-o", "--out", required=True)
    s.add_argument("--django", metavar="SETTINGS")
    c = sub.add_parser("compare")
    c.add_argument("before")
    c.add_argument("after")
    r = sub.add_parser("refs")
    r.add_argument("module")
    r.add_argument("--root", default=".")
    a = ap.parse_args(argv)
    if a.cmd == "snapshot":
        return snapshot(a.modules, a.out, a.django)
    if a.cmd == "compare":
        return compare(a.before, a.after)
    return refs(a.module, a.root)


if __name__ == "__main__":
    sys.exit(main())
