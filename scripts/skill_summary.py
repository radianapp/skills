#!/usr/bin/env python3
"""Ringkasan bahasa sederhana untuk tiap skill (summaries/<nama>.md).

Isi SKILL.md ditulis untuk AI dan engineer. Berkas ini menerjemahkannya jadi penjelasan non-teknis
untuk siapa saja. Disimpan di luar folder skill supaya skill tetap portabel dan skill vendor (yang
hash-nya dijaga) tetap bisa punya ringkasan. Ringkasan dianggap usang bila SKILL.md atau
references/*.md berubah sejak dibuat.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SUMMARY_DIR = ROOT / "summaries"
SECTIONS = ["Singkatnya", "Untuk apa", "Dipakai di mana", "Siapa yang memakai", "Contoh kasus", "Mengapa perlu",
            "Bekerja bersama skill lain", "Bahan masuk dan hasil", "Tips dan batasan"]
MIN_WORDS, MAX_WORDS = 120, 700


def skill_path(name: str) -> Path | None:
    for base in ("skills", "vendor"):
        p = ROOT / base / name
        if (p / "SKILL.md").is_file():
            return p
    return None


def all_names() -> list[str]:
    out = []
    for base in ("skills", "vendor"):
        d = ROOT / base
        if d.is_dir():
            out += [p.name for p in sorted(d.iterdir()) if (p / "SKILL.md").is_file()]
    return out


def source_hash(d: Path) -> str:
    h = hashlib.sha256()
    files = [d / "SKILL.md"] + sorted((d / "references").rglob("*.md")) if (d / "references").is_dir() else [d / "SKILL.md"]
    for f in files:
        h.update(f.relative_to(d).as_posix().encode())
        h.update(f.read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()[:12]


def _split(text: str) -> tuple[dict, str]:
    m = re.match(r"---\n(.*?)\n---\n?(.*)", text.replace("\r\n", "\n"), re.S)
    if not m:
        return {}, text
    meta = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        meta[k.strip()] = v.strip().strip('"')
    return meta, m.group(2).strip()


def read_summary(name: str) -> dict:
    d = skill_path(name)
    f = SUMMARY_DIR / f"{name}.md"
    if not f.is_file():
        return {"exists": False, "stale": False, "body": "", "date": "", "model": ""}
    meta, body = _split(f.read_text(encoding="utf-8"))
    stale = bool(d) and meta.get("source_hash") != source_hash(d)
    return {"exists": True, "stale": stale, "body": body, "date": meta.get("generated", ""), "model": meta.get("model", "")}


def state(name: str) -> str:
    s = read_summary(name)
    return "usang" if s["stale"] else "ada" if s["exists"] else "belum"


def counts() -> dict:
    c = {"ada": 0, "usang": 0, "belum": 0}
    for n in all_names():
        c[state(n)] += 1
    return c


def build_prompt(name: str) -> str:
    d = skill_path(name)
    rel = d.relative_to(ROOT).as_posix()
    heads = "\n".join(f"## {s}" for s in SECTIONS)
    return (
        f"Baca {rel}/SKILL.md beserta berkas di {rel}/references/ bila perlu. JANGAN mengubah file apa pun.\n"
        "Tulis penjelasan skill itu untuk orang awam yang tidak paham teknis (staf, manajer, calon pemakai), "
        "dalam Bahasa Indonesia.\n\n"
        "Aturan gaya:\n"
        "- Sederhana dan langsung ke tujuan. Kalimat pendek. Satu ide per kalimat.\n"
        "- Hindari istilah teknis. Jika tidak bisa dihindari, jelaskan dalam kurung dengan kata sehari-hari.\n"
        "- Hanya berdasarkan isi skill. Jangan mengarang kemampuan, angka, atau nama skill yang tidak ada di sana.\n"
        "- 'Contoh kasus': satu cerita pendek yang konkret (siapa, masalahnya, apa yang terjadi, hasilnya).\n"
        "- 'Bekerja bersama skill lain': sebut skill terkait (dari dependencies, next, atau isi skill) dan "
        "peran masing-masing dalam satu kalimat. Tulis 'Berdiri sendiri' bila tidak ada.\n"
        "- 'Bahan masuk dan hasil': dua daftar pendek, 'Yang perlu disiapkan' dan 'Yang didapat'.\n"
        "- 'Tips dan batasan': 2-4 butir, termasuk kapan skill ini TIDAK cocok dipakai.\n"
        f"- Total {MIN_WORDS}-{MAX_WORDS} kata.\n\n"
        "Keluaran: hanya Markdown dengan heading persis seperti ini, berurutan, tanpa kata pembuka atau penutup:\n"
        f"{heads}\n"
        "'Singkatnya' berisi satu atau dua kalimat yang menjawab: skill ini untuk apa.")


def parse_output(raw: str) -> str:
    """Ambil dari heading pertama; tolak bila heading tidak lengkap atau panjang tidak wajar."""
    text = raw.replace("\r\n", "\n")
    i = text.find("## " + SECTIONS[0])
    if i < 0:
        raise ValueError(f"Keluaran AI tidak memuat heading '## {SECTIONS[0]}'.")
    body = text[i:].strip()
    found = re.findall(r"^## (.+?)\s*$", body, re.M)
    missing = [s for s in SECTIONS if s not in found]
    if missing:
        raise ValueError("Heading hilang: " + ", ".join(missing))
    words = len(body.split())
    if not MIN_WORDS <= words <= MAX_WORDS + 150:
        raise ValueError(f"Panjang {words} kata di luar batas {MIN_WORDS}-{MAX_WORDS}.")
    return body


def write_summary(name: str, body: str, model: str) -> Path:
    d = skill_path(name)
    SUMMARY_DIR.mkdir(exist_ok=True)
    f = SUMMARY_DIR / f"{name}.md"
    head = (f"---\nname: {name}\nsource_hash: {source_hash(d)}\ngenerated: {dt.date.today().isoformat()}\n"
            f"model: \"{model or 'default CLI'}\"\n---\n\n")
    f.write_text(head + body.strip() + "\n", encoding="utf-8")
    return f


if __name__ == "__main__":
    import sys
    c = counts()
    print(f"Ringkasan sederhana: {c['ada']} ada, {c['usang']} usang, {c['belum']} belum ({sum(c.values())} skill)")
    if len(sys.argv) > 1:
        for n in all_names():
            if state(n) != "ada":
                print(f"  {state(n):6} {n}")
