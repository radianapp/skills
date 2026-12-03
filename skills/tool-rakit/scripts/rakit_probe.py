#!/usr/bin/env python3
"""rakit_probe.py - baca status workspace RAKIT tanpa server dan tanpa membuka token. Hanya stdlib.

  rakit_probe.py [PATH]       cetak JSON: CLI/MCP terpasang, ikatan workspace, progres TASKS.md,
                              perintah verifikasi terkonfigurasi
  rakit_probe.py --selftest

Pengganti `rakit status` (perintah itu tidak ada di CLI). Hanya membaca; tidak menghubungi server.
`.rakit/workspace.json` memuat api_token: skrip ini hanya mengambil kunci aman dan melaporkan
token sebagai ada/tidak (true/false), tidak pernah nilainya.
Kode keluar: 0 selesai, 2 salah pakai.
"""
from __future__ import annotations
import json, os, re, shutil, sys, tempfile
from urllib.parse import urlparse

CHECKBOX = re.compile(r"^\s*-\s*\[(?P<mark>[ xX])\]\s+(?P<label>.+?)\s*$")
VERIFY_KEYS = ("lint_command", "test_command", "e2e_command", "evidence_dir")


def tasks_progress(path: str) -> dict:
    if not os.path.isfile(path):
        return {"exists": False}
    done = total = 0
    nxt = ""
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            m = CHECKBOX.match(line)
            if not m:
                continue
            total += 1
            if m.group("mark").lower() == "x":
                done += 1
            elif not nxt:
                nxt = m.group("label")
    return {"exists": True, "completed": done, "total": total,
            "pct": min(int(done / total * 100), 100) if total else 0, "next_open_task": nxt,
            "scope_note": "dihitung dari seluruh TASKS.md, bukan per tiket"}


def verification_config(path: str) -> dict:
    out = {k: False for k in VERIFY_KEYS}
    if not os.path.isfile(path):
        return {"rakit_yaml": False, **out}
    inblock = False
    with open(path, encoding="utf-8", errors="replace") as f:
        for raw in f:
            if not inblock:
                inblock = raw.strip() == "verification:"
                continue
            if raw.strip().startswith("#"):
                continue
            if raw.strip() and not raw.startswith(" "):
                break
            key, sep, val = raw.strip().partition(":")
            if sep and key.strip() in out:
                out[key.strip()] = bool(val.strip().strip("\"'"))
    return {"rakit_yaml": True, **out}


def workspace_binding(root: str) -> dict:
    p = os.path.join(root, ".rakit", "workspace.json")
    if not os.path.isfile(p):
        return {"bound": False}
    try:
        with open(p, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return {"bound": False, "error": "workspace.json tidak terbaca"}
    host = urlparse(str(data.get("api_base_url") or "")).netloc
    return {"bound": True, "project_slug": str(data.get("project_slug") or ""),
            "active_ticket_key": str(data.get("active_ticket_key") or ""),
            "api_host": host, "token_configured": bool(data.get("api_token")) or bool(os.environ.get("RAKIT_API_TOKEN")),
            "prompt_md": os.path.isfile(os.path.join(root, ".rakit", "PROMPT.md"))}


def probe(root: str) -> dict:
    root = os.path.abspath(root)
    ws = workspace_binding(root)
    return {
        "workspace": root,
        "cli": {"rakit": bool(shutil.which("rakit")), "rakit_mcp": bool(shutil.which("rakit-mcp"))},
        "binding": ws,
        "tasks": tasks_progress(os.path.join(root, "TASKS.md")),
        "verification": verification_config(os.path.join(root, "rakit.yaml")),
        "hints": hints(ws, root),
    }


def hints(ws: dict, root: str) -> list[str]:
    out = []
    if not ws.get("bound"):
        out.append("workspace belum terikat: rakit init --project <slug> (butuh persetujuan user)")
    else:
        if not ws.get("token_configured"):
            out.append("token belum ada: rakit token <TOKEN> atau env RAKIT_API_TOKEN")
        if not ws.get("active_ticket_key"):
            out.append("belum ada tiket aktif: rakit next, lalu klaim dengan persetujuan user")
        elif not ws.get("prompt_md"):
            out.append("PROMPT.md belum ada: rakit prompt <KEY>")
    return out


def selftest() -> int:
    ok = bad = 0
    def check(name, cond):
        nonlocal ok, bad
        if cond: ok += 1
        else: bad += 1; print("GAGAL:", name)
    with tempfile.TemporaryDirectory() as d:
        r = probe(d)
        check("tanpa workspace: bound false", r["binding"]["bound"] is False)
        check("tanpa workspace: ada petunjuk init", any("rakit init" in h for h in r["hints"]))
        check("tanpa TASKS.md", r["tasks"]["exists"] is False)
        os.makedirs(os.path.join(d, ".rakit"))
        secret = "tok_" + "Z9y8X7w6V5u4T3s2"
        with open(os.path.join(d, ".rakit", "workspace.json"), "w") as f:
            json.dump({"project_slug": "demo", "api_base_url": "https://rakit.example.test/api/v1",
                       "active_ticket_key": "W-001", "api_token": secret}, f)
        with open(os.path.join(d, "TASKS.md"), "w") as f:
            f.write("# T\n- [x] a\n- [ ] b\n  - [X] c\n- [ ] d\n")
        with open(os.path.join(d, "rakit.yaml"), "w") as f:
            f.write("version: 2\nverification:\n  lint_command: \"ruff check .\"\n  test_command: \"\"\n  # x\nother: 1\n")
        r = probe(d)
        check("terikat", r["binding"]["bound"] is True)
        check("token tidak bocor", secret not in json.dumps(r))
        check("token terdeteksi ada", r["binding"]["token_configured"] is True)
        check("host saja, bukan URL penuh", r["binding"]["api_host"] == "rakit.example.test")
        check("progres 2/4", (r["tasks"]["completed"], r["tasks"]["total"], r["tasks"]["pct"]) == (2, 4, 50))
        check("butir terbuka berikut", r["tasks"]["next_open_task"] == "b")
        check("lint terkonfigurasi", r["verification"]["lint_command"] is True)
        check("test kosong = tidak terkonfigurasi", r["verification"]["test_command"] is False)
        check("petunjuk PROMPT.md", any("PROMPT.md" in h for h in r["hints"]))
        with open(os.path.join(d, ".rakit", "workspace.json"), "w") as f:
            f.write("{rusak")
        check("workspace.json rusak ditangani", probe(d)["binding"].get("bound") is False)
    print(f"selftest: {ok} lulus, {bad} gagal")
    return 1 if bad else 0


def main(argv: list[str]) -> int:
    if "--selftest" in argv:
        return selftest()
    if any(a.startswith("-") for a in argv) or len(argv) > 1:
        print(__doc__)
        return 2
    root = argv[0] if argv else "."
    if not os.path.isdir(root):
        print(f"folder tidak ada: {root}", file=sys.stderr)
        return 2
    print(json.dumps(probe(root), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
