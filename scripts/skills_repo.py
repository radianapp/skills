"""Info repo skill yang dipakai bersama oleh semua script: identitas repo, upstream, renderer.

Repo bisa berdiri sendiri (inti) atau menjadi overlay yang memakai repo inti sebagai upstream.
Pengaturan dibaca dari skill.config.yaml:

  repo_id: runs-skills            # default: nama folder repo
  upstream_path: ../radian-skills # path lokal repo inti (relatif terhadap repo ini)
  upstream_url: https://...       # opsional; 'skill upstream sync' meng-clone ke .upstream/
"""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG_FILE = ROOT / "skill.config.yaml"


@lru_cache(maxsize=1)
def config() -> dict:
    if not CONFIG_FILE.is_file():
        return {}
    try:
        import yaml
        return yaml.safe_load(CONFIG_FILE.read_text(encoding="utf-8")) or {}
    except ImportError:  # parser datar sederhana
        cfg = {}
        for line in CONFIG_FILE.read_text(encoding="utf-8").splitlines():
            line = re.split(r"\s#", line, maxsplit=1)[0].strip()
            if ":" in line and not line.startswith("#"):
                k, v = line.split(":", 1)
                cfg[k.strip()] = v.strip().strip('"').strip("'")
        return cfg


def repo_id() -> str:
    return str(config().get("repo_id") or ROOT.name)


def upstream_root() -> Path | None:
    """Folder repo inti bila repo ini overlay; None bila berdiri sendiri."""
    cfg = config()
    candidates = []
    if cfg.get("upstream_path"):
        candidates.append((ROOT / str(cfg["upstream_path"])).resolve())
    if cfg.get("upstream_url"):
        name = re.sub(r"\.git$", "", str(cfg["upstream_url"]).rstrip("/").split("/")[-1])
        candidates.append(ROOT / ".upstream" / name)
    for c in candidates:
        if (c / "skills").is_dir() and c.resolve() != ROOT.resolve():
            return c
    return None


def upstream_skill_dirs() -> list[Path]:
    up = upstream_root()
    if not up:
        return []
    dirs = sorted(p.parent for p in (up / "skills").glob("*/SKILL.md"))
    if (up / "vendor").is_dir():
        dirs += sorted(p.parent for p in (up / "vendor").glob("*/SKILL.md"))
    return dirs


def renderer() -> Path | None:
    """render_html.py dari repo ini, atau dari upstream bila repo ini overlay."""
    for base in (ROOT, upstream_root()):
        if base:
            f = base / "skills" / "doc-html-render" / "scripts" / "render_html.py"
            if f.is_file():
                return f
    return None


def marker_text(src: Path, version: str, installed: str) -> str:
    return f"repo={repo_id()}\nsource={src}\nversion={version}\ninstalled={installed}\n"


def read_marker(folder: Path) -> dict:
    f = folder / ".installed-by-skills-repo"
    data = {}
    if f.is_file():
        for line in f.read_text(encoding="utf-8", errors="ignore").splitlines():
            if "=" in line:
                k, v = line.split("=", 1)
                data[k.strip()] = v.strip()
    return data


def marker_repo(folder: Path) -> str | None:
    """repo_id pemasang; untuk penanda lama (tanpa repo=) ditebak dari path source."""
    m = read_marker(folder)
    if not m:
        return None
    if m.get("repo"):
        return m["repo"]
    src = m.get("source", "").replace("\\", "/")
    return repo_id() if str(ROOT).replace("\\", "/") in src else "lain"
