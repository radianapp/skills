#!/usr/bin/env python3
"""Render Markdown menjadi satu file HTML mandiri.

Halaman berisi sidebar daftar isi (## bab, ### sub bab), hamburger di dekat logo,
tema terang/gelap, perbesar/perkecil huruf, layar penuh, dan cetak.

Fitur render:
  - Tema visual (--theme atau `theme:` di .doc-html-render.yaml), mis. dasa-ui-v2
  - Gambar lokal disematkan: SVG di-inline (animasi & warna tema ikut), lainnya data URI
  - Blok ```mermaid dirender ke SVG jika `mmdc` (Mermaid CLI) tersedia

Pemakaian:
  python render_html.py docs/prd/cuti.md                       # -> docs/prd/cuti.html
  python render_html.py docs/prd/cuti.md --logo-text PRD --theme dasa-ui-v2
  python render_html.py a.md b.md
  python render_html.py --list-themes

Prioritas pengaturan: opsi command line > .doc-html-render.yaml (dicari dari folder
dokumen ke atas sampai root git) > default.

Butuh paket `markdown` (pip install markdown).
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import html
import mimetypes
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

VERSION = "1.2.0"
SKILL_DIR = Path(__file__).resolve().parent.parent
DEFAULT_TEMPLATE = SKILL_DIR / "assets" / "template.html"
THEMES_DIR = SKILL_DIR / "assets" / "themes"
CONFIG_NAMES = (".doc-html-render.yaml", ".doc-html-render.yml")
REQUIRED = ("LANG", "TITLE", "LOGO", "SOURCE", "GENERATED", "VERSION")
OPTIONAL = ("HEAD_EXTRA", "THEME_CSS", "PROJECT_INFO", "PROJECT_LINE")


# ---------- konfigurasi ----------

def parse_flat_yaml(text: str) -> dict:
    """YAML datar `key: value` (tanpa dependensi PyYAML)."""
    cfg = {}
    for raw in text.splitlines():
        line = re.split(r"\s#", raw, maxsplit=1)[0].strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, value = line.split(":", 1)
        value = value.strip().strip('"').strip("'")
        cfg[key.strip()] = {"true": True, "false": False}.get(value.lower(), value)
    return cfg


def find_config(start: Path) -> tuple[dict, Path | None]:
    for folder in [start, *start.parents]:
        for name in CONFIG_NAMES:
            f = folder / name
            if f.is_file():
                return parse_flat_yaml(f.read_text(encoding="utf-8")), f.parent
        if (folder / ".git").exists():
            break
    return {}, None


def available_themes() -> list[str]:
    return ["default"] + sorted(p.stem for p in THEMES_DIR.glob("*.css"))


def load_theme(name: str | None, base: Path | None) -> tuple[str, str | None]:
    if not name or name in ("default", "neutral"):
        return "", None
    candidates = [THEMES_DIR / f"{name}.css", Path(name)]
    if base:
        candidates.insert(1, base / name)
    for c in candidates:
        if c.is_file():
            css = c.read_text(encoding="utf-8")
            fonts = re.search(r"@fonts\s+(\S+)", css)
            return css, fonts.group(1) if fonts else None
    sys.exit(f"Tema '{name}' tidak ditemukan. Tersedia: {', '.join(available_themes())}")


# ---------- konversi ----------

def md_to_html(text: str) -> str:
    try:
        import markdown
    except ImportError:
        sys.exit("Paket 'markdown' belum terpasang. Jalankan: pip install markdown")
    body = markdown.markdown(text, extensions=["tables", "fenced_code", "toc", "sane_lists", "attr_list"],
                             output_format="html5")
    body = re.sub(r"<li>(\s*<p>)?\[ \]\s*", r'<li class="task">\1<input type="checkbox" disabled> ', body)
    body = re.sub(r"<li>(\s*<p>)?\[[xX]\]\s*", r'<li class="task">\1<input type="checkbox" checked disabled> ', body)
    return body


def clean_svg(svg: str, label: str = "") -> str:
    svg = re.sub(r"<\?xml[^>]*\?>|<!DOCTYPE[^>]*>|<!--.*?-->", "", svg, flags=re.S).strip()
    svg = re.sub(r"<script\b.*?</script>", "", svg, flags=re.S | re.I)      # SVG tanpa script
    svg = re.sub(r"\son[a-z]+\s*=\s*(\"[^\"]*\"|'[^']*')", "", svg, flags=re.I)  # tanpa event handler
    head = svg.split(">", 1)[0]
    if label and "aria-label" not in head and "aria-labelledby" not in head:
        svg = re.sub(r"<svg\b", f'<svg role="img" aria-label="{html.escape(label)}"', svg, count=1)
    return svg


def attr(attrs: str, name: str) -> str | None:
    m = re.search(rf'\b{name}="([^"]*)"', attrs)
    return html.unescape(m.group(1)) if m else None


def embed_images(body: str, base: Path, notes: list[str]) -> str:
    def repl(m: re.Match) -> str:
        attrs = m.group(1)
        src = attr(attrs, "src")
        if not src or src.startswith("data:"):
            return m.group(0)
        if re.match(r"^[a-z]+://", src):
            notes.append(f"gambar eksternal tidak disematkan (butuh internet): {src}")
            return m.group(0)
        path = (base / src).resolve()
        if not path.is_file():
            notes.append(f"gambar tidak ditemukan: {src}")
            return m.group(0)
        if path.suffix.lower() == ".svg":
            return f'<span class="figure-svg">{clean_svg(path.read_text(encoding="utf-8"), attr(attrs, "alt") or "")}</span>'
        mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        data = base64.b64encode(path.read_bytes()).decode("ascii")
        return "<img " + re.sub(r'\bsrc="[^"]*"', lambda _: f'src="data:{mime};base64,{data}"', attrs) + ">"
    return re.sub(r"<img\s+([^>]*?)\s*/?>", repl, body)


MERMAID_RE = re.compile(r'<pre><code class="language-mermaid">(.*?)</code></pre>', re.S)


def render_mermaid(body: str, cfg: dict, notes: list[str]) -> str:
    if not MERMAID_RE.search(body):
        return body
    mmdc = shutil.which("mmdc")
    if not mmdc:
        notes.append("mmdc tidak ditemukan: diagram Mermaid tampil sebagai kode "
                     "(pasang: npm install -g @mermaid-js/mermaid-cli)")
        return body
    count = {"n": 0}

    def repl(m: re.Match) -> str:
        count["n"] += 1
        n = count["n"]
        with tempfile.TemporaryDirectory() as tmp:
            src, out = Path(tmp) / "d.mmd", Path(tmp) / "d.svg"
            src.write_text(html.unescape(m.group(1)), encoding="utf-8")
            cmd = [mmdc, "-i", str(src), "-o", str(out), "-b", "transparent", "-t", "neutral", "--svgId", f"mermaid-{n}"]
            if cfg.get("mmdc_puppeteer_config"):
                cmd += ["-p", str(cfg["mmdc_puppeteer_config"])]
            try:
                res = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
            except (OSError, subprocess.TimeoutExpired) as exc:
                notes.append(f"Mermaid #{n} gagal: {exc}")
                return m.group(0)
            if res.returncode or not out.is_file():
                notes.append(f"Mermaid #{n} gagal dirender: {(res.stderr or res.stdout).strip()[:200]}")
                return m.group(0)
            return f'<figure class="diagram">{clean_svg(out.read_text(encoding="utf-8"))}</figure>'
    return MERMAID_RE.sub(repl, body)


def git_root(start: Path) -> Path | None:
    for folder in [start, *start.parents]:
        if (folder / ".git").exists():
            return folder
    return None


def detect_project_version(root: Path | None) -> str:
    """Versi proyek dari file manifest umum di root repo."""
    if not root:
        return ""
    probes = [
        ("VERSION", r"^\s*v?([0-9][^\s]*)"),
        ("pyproject.toml", r'^version\s*=\s*"([^"]+)"'),
        ("package.json", r'"version"\s*:\s*"([^"]+)"'),
        ("pubspec.yaml", r"^version:\s*([^\s+]+)"),
    ]
    for name, pattern in probes:
        f = root / name
        if f.is_file():
            m = re.search(pattern, f.read_text(encoding="utf-8", errors="ignore"), re.M)
            if m:
                return m.group(1)
    return ""


def doc_meta(text: str) -> dict:
    """Versi & status dokumen dari tabel metadata (| Version | 1.0 |)."""
    meta = {}
    for key, labels in (("version", ("version", "versi")), ("status", ("status",))):
        m = re.search(rf"^\|\s*(?:{'|'.join(labels)})\s*\|\s*([^|]+?)\s*\|", text, re.M | re.I)
        if m and "/" not in m.group(1):          # abaikan placeholder "Draft / Review / ..."
            meta[key] = m.group(1).strip()
    return meta


def project_info(src: Path, cfg: dict, cfg_dir: Path | None, text: str, generated: str) -> tuple[str, str]:
    root = git_root(src.resolve().parent)
    name = str(cfg.get("project") or (root.name if root else ""))
    pver = str(cfg.get("project_version") or detect_project_version(cfg_dir or root))
    meta = doc_meta(text)
    rows = []
    if pver:
        rows.append(("Versi proyek", pver))
    if meta.get("version"):
        rows.append(("Versi dokumen", meta["version"] + (f" · {meta['status']}" if meta.get("status") else "")))
    rows.append(("Dirender", generated))
    block = (f'<div class="sf-project">{html.escape(name)}</div>' if name else "") + "".join(
        f'<div class="sf-row"><span>{html.escape(k)}</span><b>{html.escape(v)}</b></div>' for k, v in rows)
    line = ""
    if name:
        line = f"Proyek: {html.escape(name)}" + (f" v{html.escape(pver)}" if pver else "")
        line += (f" · Dokumen v{html.escape(meta['version'])}" if meta.get("version") else "") + " · "
    return block, line


def find_title(text: str, fallback: str) -> str:
    match = re.search(r"^#\s+(.+?)\s*#*\s*$", text, re.M)
    return match.group(1).strip() if match else fallback


def logo_html(logo: Path | None, logo_text: str) -> str:
    if logo and logo.is_file():
        if logo.suffix.lower() == ".svg":
            return f'<span class="logo has-img">{clean_svg(logo.read_text(encoding="utf-8"), "Logo")}</span>'
        mime = mimetypes.guess_type(logo.name)[0] or "image/png"
        data = base64.b64encode(logo.read_bytes()).decode("ascii")
        return f'<span class="logo has-img"><img src="data:{mime};base64,{data}" alt="Logo"></span>'
    return f'<span class="logo">{html.escape(str(logo_text)[:6])}</span>'


# ---------- render ----------

def render(src: Path, out: Path, template: str, args: argparse.Namespace) -> None:
    cfg, cfg_dir = find_config(src.resolve().parent)
    pick = lambda opt, key, default=None: opt if opt is not None else cfg.get(key, default)

    theme_css, fonts_url = load_theme(pick(args.theme, "theme"), cfg_dir)
    logo_path = args.logo or (cfg_dir / cfg["logo"] if cfg.get("logo") and cfg_dir else None)
    head = ""
    if pick(args.web_fonts, "web_fonts", False) and fonts_url:
        head = (f'<link rel="preconnect" href="https://fonts.googleapis.com">\n'
                f'<link rel="stylesheet" href="{html.escape(fonts_url)}">')

    notes: list[str] = []
    text = src.read_text(encoding="utf-8")
    body = md_to_html(text)
    body = embed_images(body, src.resolve().parent, notes)
    body = render_mermaid(body, cfg, notes)

    generated = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    info_block, info_line = project_info(src, cfg, cfg_dir, text, generated)
    values = {
        "LANG": str(pick(args.lang, "lang", "id")),
        "TITLE": html.escape(find_title(text, src.stem)),
        "LOGO": logo_html(logo_path, pick(args.logo_text, "logo_text", "DOC")),
        "SOURCE": html.escape(src.name),
        "GENERATED": generated,
        "VERSION": VERSION,
        "HEAD_EXTRA": head,
        "THEME_CSS": theme_css,
        "PROJECT_INFO": info_block,
        "PROJECT_LINE": info_line,
    }
    page = template
    for key, value in values.items():
        page = page.replace("{{" + key + "}}", value)
    page = page.replace("{{CONTENT}}", body)   # terakhir: isi dokumen tidak ikut tersubstitusi
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    theme_name = pick(args.theme, "theme") or "default"
    print(f"OK  {src} -> {out}  [tema: {theme_name}]")
    for note in notes:
        print(f"    catatan: {note}")


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("inputs", nargs="*", type=Path, help="file Markdown")
    p.add_argument("-o", "--output", type=Path, help="file HTML tujuan (hanya untuk satu input)")
    p.add_argument("--theme", help="nama tema (lihat --list-themes) atau path file .css")
    p.add_argument("--logo", type=Path, help="file logo (svg/png)")
    p.add_argument("--logo-text", help="teks logo jika tanpa gambar, mis. PRD, US, ADR (default DOC)")
    p.add_argument("--lang", help="atribut bahasa HTML (default id)")
    p.add_argument("--web-fonts", action="store_true", default=None, help="muat font web milik tema")
    p.add_argument("--template", type=Path, default=DEFAULT_TEMPLATE, help="template HTML alternatif")
    p.add_argument("--list-themes", action="store_true", help="tampilkan tema yang tersedia")
    args = p.parse_args()

    if args.list_themes:
        print("\n".join(available_themes()))
        return 0
    if not args.inputs:
        p.error("butuh minimal satu file Markdown")
    if args.output and len(args.inputs) > 1:
        p.error("--output hanya bisa dipakai dengan satu file input")
    template = args.template.read_text(encoding="utf-8")
    missing = [k for k in REQUIRED + ("CONTENT",) if "{{" + k + "}}" not in template]
    if missing:
        p.error(f"template tidak memiliki placeholder wajib: {', '.join(missing)}")

    for src in args.inputs:
        if not src.is_file():
            print(f"SKIP {src} (file tidak ditemukan)")
            continue
        render(src, args.output or src.with_suffix(".html"), template, args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
