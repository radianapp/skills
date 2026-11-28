#!/usr/bin/env python3
"""Render spesifikasi wireframe (Markdown dari design-wireframe-spec) menjadi HTML low-fi satu berkas.

Pemakaian: python scripts/wireframe_render.py docs/wireframe/login.md [-o login.wireframe.html]

Membaca: judul (# Wireframe: X), "## 1. Purpose", tabel "Key Elements" (#, Elemen, Komponen, Aksi)
dan tabel "States" (State, Tampilan). Satu frame digambar per state. Tanpa dependensi, tanpa jaringan.
Spesifikasi tetap sumber kebenaran; HTML ini turunan, jangan diedit tangan.
"""
from __future__ import annotations

import argparse
import html
import re
import sys
from pathlib import Path


def section(md: str, key: str) -> str:
    m = re.search(rf"^##\s+(?:\d+\.\s*)?{key}[^\n]*\n(.*?)(?=^##\s|\Z)", md, re.S | re.M | re.I)
    return m.group(1).strip() if m else ""


def table(block: str) -> list[dict]:
    rows = [l.strip() for l in block.splitlines() if l.strip().startswith("|")]
    if len(rows) < 3:
        return []
    cells = lambda l: [c.strip() for c in l.strip("|").split("|")]
    head = [h.lower() for h in cells(rows[0])]
    return [dict(zip(head, cells(r))) for r in rows[2:]]


def kind(comp: str) -> str:
    c = comp.lower()
    for k, words in (("password", ("password", "sandi")), ("button", ("button", "tombol")), ("select", ("select", "dropdown")),
                     ("check", ("checkbox", "radio", "toggle")), ("link", ("link", "tautan")), ("table", ("table", "tabel", "list")),
                     ("image", ("image", "gambar", "avatar", "logo")), ("input", ("input", "field", "textarea"))):
        if any(w in c for w in words):
            return k
    return "text"


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def element(row: dict, state: str, desc: str) -> str:
    name, comp = row.get("elemen", ""), row.get("komponen", "")
    k, n = kind(comp), row.get("#", "")
    low, primary = desc.lower(), "primary" in comp.lower()
    badge = f'<i class="n">{esc(n)}</i>'
    if k in ("input", "password"):
        val = "••••••••" if k == "password" and state not in ("empty",) else ""
        return f'<label>{badge}{esc(name)}<span class="box">{val}</span></label>'
    if k == "button":
        dis = state == "empty" and ("nonaktif" in low or "disabled" in low)
        txt = esc(name)
        if state == "loading" and primary:
            txt = '<span class="spin"></span> Memproses…'
        return f'<button class="btn{" primary" if primary else ""}"{" disabled" if dis or (state == "loading" and primary) else ""}>{badge}{txt}</button>'
    if k == "select":
        return f'<label>{badge}{esc(name)}<span class="box sel">Pilih ▾</span></label>'
    if k == "check":
        return f'<div class="chk">{badge}<span class="cb"></span> {esc(name)}</div>'
    if k == "link":
        return f'<div class="lnk">{badge}{esc(name)}</div>'
    if k == "image":
        return f'<div class="img">{badge}{esc(name)}</div>'
    if k == "table":
        return f'<div class="tbl">{badge}{esc(name)}<hr><hr><hr></div>'
    return f'<div class="txt">{badge}{esc(name)}</div>'


def frame(state: dict, rows: list[dict]) -> str:
    st = state.get("state", "")
    key = st.lower().split()[0] if st else ""
    desc = state.get("tampilan", "")
    msg = re.search(r'["“](.+?)["”]', desc)
    banner = ""
    if key == "error":
        banner = f'<div class="msg err">{esc(msg.group(1) if msg else desc)}</div>'
    elif key == "success":
        banner = f'<div class="msg ok">{esc(desc)}</div>'
    body = "".join(element(r, key, desc) for r in rows)
    return (f'<section class="frame"><h3>{esc(st)}</h3><div class="screen">{banner}{body}</div>'
            f'<p class="note">{esc(desc)}</p></section>')


CSS = """body{font:14px/1.4 system-ui,sans-serif;margin:24px;background:#f4f5f7;color:#222}h1{margin:0 0 4px}.sub{color:#666;margin:0 0 20px}
.grid{display:flex;flex-wrap:wrap;gap:20px}.frame{width:300px}.frame h3{margin:0 0 6px;font-size:13px;text-transform:uppercase;letter-spacing:.05em;color:#555}
.screen{background:#fff;border:2px solid #333;border-radius:10px;padding:16px;min-height:260px;display:flex;flex-direction:column;gap:12px}
label{display:flex;flex-direction:column;gap:4px;font-size:12px;color:#444}.box{border:1.5px solid #888;border-radius:6px;height:34px;display:flex;align-items:center;padding:0 8px;color:#333;font-size:14px}
.sel{justify-content:space-between;color:#777}.btn{border:1.5px solid #333;background:#fff;border-radius:6px;height:38px;font:inherit;display:flex;align-items:center;justify-content:center;gap:6px}
.btn.primary{background:#333;color:#fff}.btn[disabled]{opacity:.4}.n{font-style:normal;background:#e8590c;color:#fff;border-radius:50%;width:16px;height:16px;font-size:10px;display:inline-flex;align-items:center;justify-content:center;margin-right:6px}
.msg{padding:8px;border-radius:6px;font-size:13px}.err{background:#ffe3e3;border:1px solid #e03131;color:#c92a2a}.ok{background:#d3f9d8;border:1px solid #2f9e44;color:#2b8a3e}
.lnk{color:#1c7ed6;text-decoration:underline}.img{border:1.5px dashed #888;height:80px;display:flex;align-items:center;justify-content:center;color:#777}.tbl hr{border:0;border-top:1px solid #bbb;margin:10px 0}
.cb{display:inline-block;width:14px;height:14px;border:1.5px solid #666;border-radius:3px;vertical-align:middle}.note{font-size:12px;color:#666;margin:6px 2px}
.spin{width:12px;height:12px;border:2px solid #fff;border-top-color:transparent;border-radius:50%;display:inline-block;animation:r 1s linear infinite}@keyframes r{to{transform:rotate(360deg)}}
.legend{margin-top:20px;color:#666;font-size:12px}"""


def render(md: str, source: str) -> str:
    title = (re.search(r"^#\s+(?:Wireframe:\s*)?(.+)$", md, re.M) or [None, "Wireframe"])[1].strip()
    purpose = section(md, "Purpose")
    rows, states = table(section(md, "Key Elements")), table(section(md, "States"))
    if not rows:
        sys.exit("Tabel 'Key Elements' tidak ditemukan atau kosong.")
    states = states or [{"state": "Default", "tampilan": ""}]
    frames = "".join(frame(s, rows) for s in states)
    return (f'<!doctype html><html lang="id"><meta charset="utf-8"><title>Wireframe: {esc(title)}</title><style>{CSS}</style>'
            f'<h1>Wireframe: {esc(title)}</h1><p class="sub">{esc(purpose)}</p><div class="grid">{frames}</div>'
            f'<p class="legend">Dibuat otomatis dari {esc(source)}. Spesifikasi adalah sumber kebenaran; jangan edit berkas ini.</p></html>')


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("spec")
    ap.add_argument("-o", "--out")
    a = ap.parse_args(argv)
    src = Path(a.spec)
    out = Path(a.out) if a.out else src.with_suffix(".wireframe.html")
    out.write_text(render(src.read_text(encoding="utf-8"), src.name), encoding="utf-8")
    print(f"OK  {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
