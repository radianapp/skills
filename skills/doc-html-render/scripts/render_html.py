#!/usr/bin/env python3
"""Render Markdown menjadi satu file HTML mandiri.

Halaman berisi sidebar daftar isi (## bab, ### sub bab), hamburger di dekat logo,
tema terang/gelap, perbesar/perkecil huruf, layar penuh, dan cetak.

Fitur render:
  - Tema visual (--theme atau `theme:` di .doc-html-render.yaml), mis. dasa-ui-v3
  - Gambar lokal disematkan: SVG di-inline (animasi & warna tema ikut), lainnya data URI
  - Blok ```mermaid dirender ke SVG jika `mmdc` (Mermaid CLI) tersedia
  - Konten aktif dari Markdown dibuang (<script>, atribut on*, URL javascript:, iframe, meta, base)
    dan halaman membawa CSP sendiri: hanya script viewer (hash sha256) yang boleh berjalan
  - SOURCE_DATE_EPOCH (detik) dipakai sebagai waktu render agar hasil bisa direproduksi

Pemakaian:
  python render_html.py docs/prd/cuti.md                       # -> docs/prd/cuti.html
  python render_html.py docs/prd/cuti.md --logo-text PRD --theme dasa-ui-v3
  python render_html.py a.md b.md
  python render_html.py --list-themes

Prioritas pengaturan: opsi command line > .doc-html-render.yaml (dicari dari folder
dokumen ke atas sampai root git) > default.

Butuh paket `markdown` (pip install markdown).
"""
from __future__ import annotations

import argparse
import base64
import hashlib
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

VERSION = "1.5.0"
SKILL_DIR = Path(__file__).resolve().parent.parent
DEFAULT_TEMPLATE = SKILL_DIR / "assets" / "template.html"
THEMES_DIR = SKILL_DIR / "assets" / "themes"
CONFIG_NAMES = (".doc-html-render.yaml", ".doc-html-render.yml")
REQUIRED = ("LANG", "TITLE", "LOGO", "SOURCE", "GENERATED", "VERSION")
OPTIONAL = ("HEAD_EXTRA", "THEME_CSS", "PROJECT_INFO", "PROJECT_LINE", "CSP", "FAVICON", "HOME_LINK")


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
        if re.match(r"^[a-z]+://", src, re.I):
            # tidak dimuat (tanpa tracker, CSP img-src data:); diganti tautan yang bisa dibuka pembaca
            notes.append(f"gambar eksternal diganti tautan (tidak dimuat): {src}")
            label = attr(attrs, "alt") or src
            return f'<a class="external-image" href="{html.escape(src)}" rel="noopener noreferrer">[gambar: {html.escape(label)}]</a>'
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


ACTIVE_TAGS = re.compile(r"<(script|iframe|object|embed|base|meta|link|form)\b.*?(</\1\s*>|/?>)", re.S | re.I)
EVENT_ATTR = re.compile(r"\s+on[a-z]+\s*=\s*(\"[^\"]*\"|'[^']*'|[^\s>]+)", re.I)
BAD_URL = re.compile(r"""(\s(?:href|src|xlink:href|action|formaction)\s*=\s*)(["']?)\s*(?:javascript|vbscript|data:text/html)[^"'>\s]*\2""", re.I)


def sanitize_html(body: str, notes: list[str]) -> str:
    """Buang konten aktif dari HTML hasil Markdown. CSP halaman adalah lapis kedua."""
    removed = 0

    def count(pattern, repl, text):
        nonlocal removed
        new, n = pattern.subn(repl, text)
        removed += n
        return new

    body = count(ACTIVE_TAGS, "", body)
    body = count(EVENT_ATTR, "", body)
    body = count(BAD_URL, lambda m: f'{m.group(1)}"#"', body)
    if removed:
        notes.append(f"{removed} konten aktif (script, on*, javascript:, iframe/meta/base/form) dibuang dari dokumen")
    return body


def csp_meta(page_without_content: str, web_fonts: bool) -> str:
    """CSP untuk berkas mandiri: hanya script inline milik template (di-hash) yang boleh jalan."""
    hashes = []
    for code in re.findall(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", page_without_content, re.S | re.I):
        digest = base64.b64encode(hashlib.sha256(code.encode("utf-8")).digest()).decode("ascii")
        hashes.append(f"'sha256-{digest}'")
    style = "'unsafe-inline'" + (" https://fonts.googleapis.com" if web_fonts else "")
    font = " https://fonts.gstatic.com" if web_fonts else ""
    policy = (f"default-src 'none'; script-src {' '.join(hashes) or chr(39) + 'none' + chr(39)}; style-src {style}; "
              f"img-src data:; font-src 'self'{font}; base-uri 'none'; form-action 'none'")
    return f'<meta http-equiv="Content-Security-Policy" content="{policy}">'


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


def favicon_html(favicon: Path | None, logo_text: str) -> str:
    if favicon and favicon.is_file():
        if favicon.suffix.lower() == ".svg":
            svg = clean_svg(favicon.read_text(encoding="utf-8")).encode("utf-8")
            data = base64.b64encode(svg).decode("ascii")
            return f'<link rel="icon" type="image/svg+xml" href="data:image/svg+xml;base64,{data}">'
        mime = mimetypes.guess_type(favicon.name)[0] or "image/png"
        data = base64.b64encode(favicon.read_bytes()).decode("ascii")
        return f'<link rel="icon" type="{mime}" href="data:{mime};base64,{data}">'
    initials = html.escape(str(logo_text or "DOC")[:3])
    fallback = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
        '<rect width="64" height="64" rx="16" fill="#086AD8"/>'
        f'<text x="32" y="42" text-anchor="middle" font-family="system-ui,sans-serif" '
        f'font-size="26" font-weight="800" fill="#F8FAFE">{initials}</text></svg>'
    ).encode("utf-8")
    data = base64.b64encode(fallback).decode("ascii")
    return f'<link rel="icon" type="image/svg+xml" href="data:image/svg+xml;base64,{data}">'


def home_link_html(home: str | bool | None, src: Path, out: Path) -> str:
    if home is False or (isinstance(home, str) and home.lower() == "none"):
        return ""
    if isinstance(home, str) and home.strip():
        href = html.escape(home.strip())
        return f'<a class="home-link" href="{href}" title="Kembali ke beranda">&larr; README</a>'
    if src.stem.lower() != "readme" and (out.parent / "README.html").is_file():
        return '<a class="home-link" href="README.html" title="Kembali ke README">&larr; README</a>'
    return ""


def resolve_output(src: Path, args: argparse.Namespace, cfg: dict, cfg_dir: Path | None) -> tuple[Path, bool]:
    if args.output:
        return args.output, args.output.resolve().parent != src.resolve().parent
    if args.output_dir:
        return args.output_dir / src.with_suffix(".html").name, True
    if cfg.get("output_dir") and cfg_dir:
        return (cfg_dir / str(cfg["output_dir"])) / src.with_suffix(".html").name, True
    return src.with_suffix(".html"), False


def rewrite_links(body: str, src: Path, out: Path, flat_output: bool) -> str:
    """Tulis ulang tautan relatif .md (dan file lokal saat output_dir dipakai) agar valid di HTML."""
    src_dir = src.resolve().parent
    out_dir = out.resolve().parent

    def repl(m: re.Match) -> str:
        prefix, href, suffix = m.group(1), html.unescape(m.group(2)), m.group(3)
        if not href or re.match(r"^(?:[a-z][a-z0-9+.-]*:|#|//)", href, re.I):
            return m.group(0)
        path_part, _, frag = href.partition("#")
        frag_str = f"#{frag}" if frag else ""
        if not path_part:
            return m.group(0)
        if path_part.lower().endswith(".md"):
            new_path = Path(path_part).with_suffix(".html").name if flat_output else str(Path(path_part).with_suffix(".html").as_posix())
            return f"{prefix}{html.escape(new_path + frag_str)}{suffix}"
        if flat_output:
            target = (src_dir / path_part).resolve()
            if target.exists():
                rel = Path(os.path.relpath(target, out_dir)).as_posix()
                return f"{prefix}{html.escape(rel + frag_str)}{suffix}"
        return m.group(0)

    return re.sub(r'(<a\b[^>]*\bhref=")([^"]*)(")', repl, body, flags=re.I)


# ---------- render ----------

def render(src: Path, template: str, args: argparse.Namespace) -> bool:
    cfg, cfg_dir = find_config(src.resolve().parent)
    pick = lambda opt, key, default=None: opt if opt is not None else cfg.get(key, default)
    out, flat_output = resolve_output(src, args, cfg, cfg_dir)

    theme_css, fonts_url = load_theme(pick(args.theme, "theme"), cfg_dir)
    logo_path = args.logo or (cfg_dir / cfg["logo"] if cfg.get("logo") and cfg_dir else None)
    favicon_path = args.favicon or (cfg_dir / cfg["favicon"] if cfg.get("favicon") and cfg_dir else None)
    logo_text = pick(args.logo_text, "logo_text", "DOC")
    head = ""
    if pick(args.web_fonts, "web_fonts", False) and fonts_url:
        head = (f'<link rel="preconnect" href="https://fonts.googleapis.com">\n'
                f'<link rel="stylesheet" href="{html.escape(fonts_url)}">')

    notes: list[str] = []
    text = src.read_text(encoding="utf-8")
    body = md_to_html(text)
    body = sanitize_html(body, notes)
    body = embed_images(body, src.resolve().parent, notes)
    body = render_mermaid(body, cfg, notes)
    body = rewrite_links(body, src, out, flat_output)

    epoch = os.environ.get("SOURCE_DATE_EPOCH")
    now = dt.datetime.fromtimestamp(int(epoch), dt.timezone.utc) if epoch and epoch.isdigit() else dt.datetime.now()
    generated = now.strftime("%Y-%m-%d %H:%M")
    info_block, info_line = project_info(src, cfg, cfg_dir, text, generated)
    values = {
        "LANG": str(pick(args.lang, "lang", "id")),
        "TITLE": html.escape(find_title(text, src.stem)),
        "LOGO": logo_html(logo_path, logo_text),
        "FAVICON": favicon_html(favicon_path, logo_text),
        "HOME_LINK": home_link_html(pick(args.home, "home"), src, out),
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
    meta = csp_meta(page.replace("{{CONTENT}}", ""), bool(head))   # hash dihitung sebelum isi dokumen masuk
    if "{{CSP}}" in page:
        page = page.replace("{{CSP}}", meta)
    else:
        page = re.sub(r"(<head[^>]*>)", lambda m: m.group(1) + "\n" + meta, page, count=1)
    page = page.replace("{{CONTENT}}", body)   # terakhir: isi dokumen tidak ikut tersubstitusi
    theme_name = pick(args.theme, "theme") or "default"
    if args.check:
        stamp = re.compile(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}")
        old = out.read_text(encoding="utf-8") if out.is_file() else ""
        fresh = bool(old) and stamp.sub("T", old) == stamp.sub("T", page)
        print(f"{'OK  ' if fresh else 'BASI'} {out}" + ("" if fresh else f"  (render ulang dari {src})"))
        return fresh
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    print(f"OK  {src} -> {out}  [tema: {theme_name}]")
    for note in notes:
        print(f"    catatan: {note}")
    return True


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("inputs", nargs="*", type=Path, help="file Markdown atau folder (semua .md di dalamnya)")
    p.add_argument("-o", "--output", type=Path, help="file HTML tujuan (hanya untuk satu input)")
    p.add_argument("--output-dir", type=Path, help="folder tujuan semua file HTML (mis. docs/_html)")
    p.add_argument("--theme", help="nama tema (lihat --list-themes) atau path file .css")
    p.add_argument("--logo", type=Path, help="file logo (svg/png)")
    p.add_argument("--logo-text", help="teks logo jika tanpa gambar, mis. PRD, US, ADR (default DOC)")
    p.add_argument("--favicon", type=Path, help="file favicon (svg/png) yang disematkan sebagai data URI")
    p.add_argument("--home", help="tautan balik di header (mis. README.html atau 'none' untuk mematikan)")
    p.add_argument("--lang", help="atribut bahasa HTML (default id)")
    p.add_argument("--web-fonts", action="store_true", default=None, help="muat font web milik tema")
    p.add_argument("--template", type=Path, default=DEFAULT_TEMPLATE, help="template HTML alternatif")
    p.add_argument("--list-themes", action="store_true", help="tampilkan tema yang tersedia")
    p.add_argument("--check", action="store_true", help="jangan menulis; keluar 1 bila HTML basi atau belum ada (untuk CI)")
    args = p.parse_args()

    if args.list_themes:
        print("\n".join(available_themes()))
        return 0
    if not args.inputs:
        p.error("butuh minimal satu file Markdown")
    if args.output and args.output_dir:
        p.error("--output dan --output-dir tidak bisa dipakai bersamaan")
    files: list[Path] = []
    for item in args.inputs:
        if item.is_dir():
            files += sorted(f for f in item.rglob("*.md")
                            if not set(f.parts) & {".git", "node_modules", ".venv", "venv", "vendor"})
        else:
            files.append(item)
    if args.output and len(files) > 1:
        p.error("--output hanya bisa dipakai dengan satu file input")
    template = args.template.read_text(encoding="utf-8")
    missing = [k for k in REQUIRED + ("CONTENT",) if "{{" + k + "}}" not in template]
    if missing:
        p.error(f"template tidak memiliki placeholder wajib: {', '.join(missing)}")

    failed = 0
    for src in files:
        if not src.is_file():
            print(f"GAGAL {src} (file tidak ditemukan)")
            failed += 1
            continue
        if not render(src, template, args):
            failed += 1
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
