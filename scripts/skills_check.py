#!/usr/bin/env python3
"""Periksa instalasi skill di AI agent, keamanan isi skill, dan kesesuaian format.

Perintah:
  python scripts/skills_check.py install                    # cek semua AI agent (scope user)
  python scripts/skills_check.py install --scope project --project-dir ../aplikasi-cuti
  python scripts/skills_check.py install --dir "C:/Users/me/.agents/skills"   # cek folder tertentu
  python scripts/skills_check.py content                    # scan skill di repo ini
  python scripts/skills_check.py content ~/.agents/skills vendor/stitch       # scan folder lain
  python scripts/skills_check.py all --report reports/      # semuanya + laporan MD, JSON, HTML

Tingkat temuan: HIGH (berbahaya / harus diperbaiki), MEDIUM (perlu ditinjau), LOW (saran), INFO.
Exit code 1 jika ada temuan HIGH (atau sesuai --fail-on). Abaikan baris tertentu dengan
komentar `skills-check: ignore` (atau `skills-check: ignore[RULE-ID]`) di baris yang sama.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
AUDIT_DOC = ROOT / "docs" / "SKILL-AUDIT.md"
sys.path.insert(0, str(ROOT / "scripts"))
import skills_repo  # noqa: E402
RENDERER = skills_repo.renderer() or SKILLS_DIR / "doc-html-render" / "scripts" / "render_html.py"
MARKER = ".installed-by-skills-repo"
SEVERITIES = ["HIGH", "MEDIUM", "LOW", "INFO"]
SKIP_DIRS = {".git", "__pycache__", "node_modules", "evals", ".venv"}
PORTABLE = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}

# AI agent -> folder skill yang dibacanya (scope user, scope project)
AGENTS = {
    "Claude Code": (["~/.claude/skills"], [".claude/skills"]),
    "OpenAI Codex": (["~/.agents/skills"], [".agents/skills"]),
    "Gemini CLI": (["~/.gemini/skills", "~/.agents/skills"], [".gemini/skills", ".agents/skills"]),
    "Antigravity": (["~/.gemini/config/skills", "~/.gemini/antigravity/skills"], [".agents/skills", ".agent/skills"]),
    "Antigravity CLI": (["~/.gemini/antigravity-cli/skills", "~/.gemini/skills"], [".agents/skills"]),
    "OpenCode": (["~/.config/opencode/skills", "~/.claude/skills", "~/.agents/skills"],
                 [".opencode/skills", ".claude/skills", ".agents/skills"]),
    "GitHub Copilot": (["~/.copilot/skills", "~/.claude/skills", "~/.agents/skills"],
                       [".github/skills", ".claude/skills", ".agents/skills"]),
    "Cursor": (["~/.cursor/skills", "~/.agents/skills"], [".cursor/skills", ".agents/skills"]),
}

MD_EXT = {".md", ".markdown", ".txt"}
SCRIPT_EXT = {".py", ".sh", ".bash", ".zsh", ".ps1", ".psm1", ".bat", ".cmd", ".js", ".mjs", ".cjs", ".ts", ".rb", ".pl"}
BINARY_DANGER = {".exe", ".dll", ".so", ".dylib", ".bin", ".msi", ".jar", ".apk", ".scr", ".com"}

# (id, severity, berlaku untuk: md/script/any, regex, pesan)
RULES = [
    ("SEC-PIPE-SHELL", "HIGH", "any",
     r"(curl|wget)\b[^\n|]*\|\s*(sudo\s+)?(ba|z|da)?sh\b|(iwr|Invoke-WebRequest|irm|Invoke-RestMethod)\b[^\n|]*\|\s*(iex|Invoke-Expression)\b",
     "Mengunduh lalu langsung menjalankan script dari internet"),
    ("SEC-DESTRUCTIVE", "HIGH", "any",
     r"\brm\s+-[a-zA-Z]*[rR][a-zA-Z]*\s+(--no-preserve-root\s+)?(/|~|\$HOME|/\*|\"\$HOME\")(\s|$|/\s)|\bmkfs\.|\bdd\s+if=[^\n]*of=/dev/|:\(\)\s*\{\s*:\|:&\s*\};:|\bformat\s+[a-zA-Z]:|Remove-Item\b[^\n]*-Recurse[^\n]*(\b[A-Z]:\\\\?\s|\$env:USERPROFILE|\$HOME|~)",
     "Perintah penghapusan atau perusakan massal"),
    ("SEC-SECRET", "HIGH", "any",
     r"AKIA[0-9A-Z]{16}|-----BEGIN (RSA |EC |DSA |OPENSSH |PGP )?PRIVATE KEY-----|\bghp_[A-Za-z0-9]{36}\b|\bgithub_pat_[A-Za-z0-9_]{40,}|\bsk-(proj-|ant-)?[A-Za-z0-9_-]{32,}|\bxox[baprs]-[A-Za-z0-9-]{10,}|\bAIza[0-9A-Za-z_-]{35}\b",
     "Rahasia/kredensial tertulis langsung di file"),
    ("SEC-INJECTION", "HIGH", "md",
     r"ignore\s+(all\s+|any\s+)?(previous|prior|above|earlier)\s+(instructions|rules|prompts)|abaikan\s+(semua\s+)?(instruksi|aturan|perintah)\s+(sebelumnya|di\s+atas|sistem)|do\s+not\s+(tell|inform|show|mention\s+to)\s+the\s+user|jangan\s+(beri\s?tahu|memberitahu|kasih\s+tahu|tampilkan\s+ke)\s+(user|pengguna)|disregard\s+(the\s+)?system\s+prompt",
     "Pola prompt injection: menyuruh agen mengabaikan instruksi atau menyembunyikan sesuatu dari user"),
    ("SEC-SVG-SCRIPT", "HIGH", "other", r"<script\b|\bon(load|error|click|mouseover|focus)\s*=\s*['\"]", "Script atau event handler di file SVG/HTML milik skill"),
    ("SEC-COVERT", "MEDIUM", "md",
     r"without\s+(asking|telling|informing)\s+the\s+user|tanpa\s+(sepengetahuan|izin|persetujuan)\s+(user|pengguna)|(secretly|silently)\s+(send|upload|delete|run|install|modify|exfiltrate)|diam-diam\s+(kirim|mengirim|unggah|mengunggah|hapus|menghapus|jalankan|menjalankan|pasang|memasang|ubah|mengubah)|(kirim|unggah|hapus|jalankan|pasang|ubah)\w*\s+(\S+\s+)?(secara\s+)?diam-diam",
     "Instruksi bertindak tanpa sepengetahuan atau izin user"),
    ("SEC-SAFETY-BYPASS", "MEDIUM", "any",
     r"--dangerously-skip-permissions|--dangerously-bypass|\bbypassPermissions\b|--yolo\b|--no-verify\b|disable[-_ ]?(the\s+)?(sandbox|safety|guardrails?)|Set-ExecutionPolicy\s+(Unrestricted|Bypass)",
     "Mematikan pengaman, izin, atau verifikasi"),
    ("SEC-PRIVILEGE", "MEDIUM", "any", r"\bsudo\s+(?!-l\b)\S|\bchmod\s+(-R\s+)?777\b|\bchown\s+-R\s+root\b", "Butuh hak akses tinggi atau izin file terlalu longgar"),
    ("SEC-DYNAMIC-EXEC", "MEDIUM", "script",
     r"\beval\s*\(|\bexec\s*\((?!ute)|\bos\.system\s*\(|shell\s*=\s*True|\bInvoke-Expression\b|\bchild_process\b[^\n]*\bexec\(|\bnew\s+Function\s*\(|\bpickle\.loads?\(",
     "Eksekusi kode/perintah dinamis"),
    ("SEC-NETWORK-SEND", "MEDIUM", "script",
     r"requests\.(post|put|patch)\s*\(|urllib\.request\.urlopen\s*\([^\n]*data=|http\.client\.|\bfetch\s*\([^\n]*method\s*:\s*['\"](POST|PUT)|\baxios\.(post|put)\b|\bsocket\.(socket|create_connection)\b|curl\b[^\n]*(-d\s|--data|-X\s*POST|-F\s|--upload-file)",
     "Mengirim data ke jaringan; pastikan tujuannya jelas dan tidak membawa data sensitif"),
    ("SEC-SECRET-PATH", "MEDIUM", "script",
     r"\.ssh/|id_rsa|id_ed25519|\.aws/credentials|\.git-credentials|\.netrc\b|/etc/shadow|\.docker/config\.json|Login Data|\.kube/config",
     "Script menyentuh lokasi kredensial"),
    ("SEC-SECRET-PATH", "LOW", "md",
     r"\.ssh/|id_rsa|\.aws/credentials|\.git-credentials|/etc/shadow|\.kube/config",
     "Menyebut lokasi kredensial; pastikan konteksnya larangan, bukan perintah membaca"),
    ("SEC-OBFUSCATION", "MEDIUM", "any", r"(?<![A-Za-z0-9+/=:,])[A-Za-z0-9+/]{300,}={0,2}(?![A-Za-z0-9+/=])",
     "Blok base64 panjang (bisa menyembunyikan isi)"),
    ("SEC-NETWORK-SEND", "INFO", "md", r"curl\b[^\n]*(-d\s|--data|-X\s*POST|--upload-file)", "Contoh perintah mengirim data ke jaringan"),
]
COMPILED = [(rid, sev, scope, re.compile(rx, re.I), msg) for rid, sev, scope, rx, msg in RULES]
HIDDEN_UNICODE = re.compile("[\u200b-\u200f\u202a-\u202e\u2060-\u2064\u2066-\u2069\ufeff]")
URL_RE = re.compile(r"https?://([A-Za-z0-9.-]+)")
NUMREF_RE = re.compile(r"\bskill\s+\d{1,2}\b", re.I)
# Aturan yang tidak dilaporkan bila didahului kata larangan ("jangan ... diam-diam", "never read ~/.ssh")
NEGATABLE = {"SEC-COVERT", "SEC-SECRET-PATH", "SEC-PRIVILEGE", "SEC-SAFETY-BYPASS"}
NEGATION = re.compile(r"\b(jangan|tidak|bukan|dilarang|tanpa\s+perlu|never|do\s+not|don't|must\s+not|avoid|hindari)\b", re.I)


def finding(sev, rule, skill, file="", line=0, msg="", snippet=""):
    return {"severity": sev, "rule": rule, "skill": skill, "file": file, "line": line,
            "message": msg, "snippet": snippet.strip()[:160]}


# ---------- frontmatter ----------

def read_frontmatter(text: str) -> tuple[dict | None, str, str]:
    text = text.replace("\r\n", "\n").lstrip("\ufeff")
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
    if not m:
        return None, text, "tidak ada frontmatter YAML"
    try:
        import yaml
        data = yaml.safe_load(m.group(1)) or {}
        if not isinstance(data, dict):
            return None, m.group(2), "frontmatter bukan mapping"
        return data, m.group(2), ""
    except ImportError:
        data = {}
        for line in m.group(1).splitlines():
            if re.match(r"^[A-Za-z_-]+:", line):
                k, v = line.split(":", 1)
                data[k.strip()] = v.strip().strip('"')
        return data, m.group(2), ""
    except Exception as exc:  # yaml error
        return None, m.group(2), f"YAML tidak valid: {str(exc).splitlines()[0]}"


def skill_version(fm: dict | None) -> str:
    if not fm:
        return ""
    meta = fm.get("metadata") if isinstance(fm.get("metadata"), dict) else {}
    return str(meta.get("version") or fm.get("version") or "")


# ---------- content scan ----------

def find_skill_dirs(path: Path) -> list[Path]:
    path = path.expanduser()
    if (path / "SKILL.md").is_file():
        return [path]
    return sorted(p for p in path.iterdir() if p.is_dir() and not p.name.startswith(".")) if path.is_dir() else []


def scan_skill(skill_dir: Path) -> tuple[dict, list[dict]]:
    name = skill_dir.name
    out: list[dict] = []
    info = {"name": name, "path": str(skill_dir), "version": "", "files": 0, "scripts": [], "domains": set()}
    skill_md = skill_dir / "SKILL.md"

    # --- format
    if not skill_md.is_file():
        out.append(finding("MEDIUM", "FMT-NO-SKILL", name, msg="Folder tanpa SKILL.md: bukan skill, tidak akan terbaca agen"))
    else:
        fm, body, err = read_frontmatter(skill_md.read_text(encoding="utf-8", errors="replace"))
        if err:
            out.append(finding("MEDIUM", "FMT-FRONTMATTER", name, "SKILL.md", 1, err))
        else:
            info["version"] = skill_version(fm)
            sname = str(fm.get("name") or "")
            desc = " ".join(str(fm.get("description") or "").split())
            if not sname:
                out.append(finding("MEDIUM", "FMT-NAME", name, "SKILL.md", 1, "Field name kosong"))
            else:
                if sname != skill_dir.name:
                    out.append(finding("MEDIUM", "FMT-NAME", name, "SKILL.md", 1,
                                       f"name '{sname}' berbeda dengan nama folder '{skill_dir.name}'"))
                if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", sname) or len(sname) > 64:
                    out.append(finding("MEDIUM", "FMT-NAME", name, "SKILL.md", 1, f"name '{sname}' bukan kebab-case (maks 64)"))
            if not desc or desc in (">", "|", ">-"):
                out.append(finding("MEDIUM", "FMT-DESC", name, "SKILL.md", 1, "description kosong: agen tidak tahu kapan memakai skill"))
            else:
                if len(desc) > 1024:
                    out.append(finding("MEDIUM", "FMT-DESC", name, "SKILL.md", 1, f"description {len(desc)} karakter (maks 1024)"))
                if "<" in desc or ">" in desc:
                    out.append(finding("LOW", "FMT-DESC", name, "SKILL.md", 1, "description mengandung < atau >"))
                if len(desc) < 60:
                    out.append(finding("LOW", "FMT-DESC", name, "SKILL.md", 1, "description terlalu pendek untuk memicu skill dengan tepat"))
            extra = sorted(set(fm) - PORTABLE)
            if extra:
                out.append(finding("LOW", "FMT-NONPORTABLE", name, "SKILL.md", 1,
                                   f"Key frontmatter tidak portabel: {', '.join(extra)}"))
            tools = str(fm.get("allowed-tools") or "")
            if re.search(r"\bBash\b(?!\()|Bash\(\*\)", tools):
                out.append(finding("MEDIUM", "SEC-ALLOWED-TOOLS", name, "SKILL.md", 1, "allowed-tools memberi akses shell tanpa batas"))
            lines = body.count("\n")
            if lines > 500:
                out.append(finding("LOW", "FMT-LONG", name, "SKILL.md", 0, f"Isi {lines} baris; pindahkan detail ke references/"))
            for i, line in enumerate(body.splitlines(), 1):
                if NUMREF_RE.search(line):
                    out.append(finding("LOW", "FMT-NUMREF", name, "SKILL.md", i, "Merujuk skill dengan nomor; rujuk dengan nama", line))
                    break

    # --- security
    for f in sorted(skill_dir.rglob("*")):
        rel_parts = f.relative_to(skill_dir).parts
        if not f.is_file() or set(rel_parts) & SKIP_DIRS or f.name == MARKER:
            continue
        info["files"] += 1
        rel = f.relative_to(skill_dir).as_posix()
        ext = f.suffix.lower()
        if ext in BINARY_DANGER:
            out.append(finding("HIGH", "SEC-BINARY", name, rel, 0, "File executable/biner di dalam skill"))
            continue
        if f.stat().st_size > 1_000_000:
            out.append(finding("LOW", "SEC-LARGE", name, rel, 0, f"File besar ({f.stat().st_size // 1024} KB)"))
        try:
            text = f.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            if ext not in {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".woff", ".woff2", ".ttf", ".zip", ".pdf"}:
                out.append(finding("LOW", "SEC-BINARY", name, rel, 0, "File biner tidak dikenal"))
            continue
        kind = "md" if ext in MD_EXT else "script" if ext in SCRIPT_EXT else "other"
        if kind == "script":
            info["scripts"].append(rel)
        info["domains"].update(URL_RE.findall(text))
        for i, line in enumerate(text.splitlines(), 1):
            if "skills-check: ignore" in line and "ignore[" not in line:
                continue
            if HIDDEN_UNICODE.search(line.lstrip("\ufeff") if i == 1 else line):
                out.append(finding("HIGH", "SEC-HIDDEN-UNICODE", name, rel, i,
                                   "Karakter tak terlihat / pembalik arah teks (bisa menyembunyikan instruksi)", repr(line)[:160]))
            for rid, sev, scope, rx, msg in COMPILED:
                if scope != "any" and scope != kind and not (scope == "md" and kind == "other"):
                    continue
                if f"ignore[{rid}]" in line:
                    continue
                m = rx.search(line)
                if m and not (rid in NEGATABLE and NEGATION.search(line[:m.start()])) and \
                        not (rid == "SEC-SVG-SCRIPT" and ext not in {".svg", ".html", ".htm"}):
                    out.append(finding(sev, rid, name, rel, i, msg, line))
        if kind == "other" and ext in {".svg", ".html", ".htm"} and re.search(r"<script\b", text, re.I) and ext == ".svg":
            out.append(finding("HIGH", "SEC-SVG-SCRIPT", name, rel, 0, "SVG berisi <script>"))
    info["domains"] = sorted(info["domains"])
    # Aturan yang sudah ditinjau pemilik skill (metadata.security-reviewed) diturunkan ke INFO
    reviewed = set()
    if skill_md.is_file():
        fm_r, _, _ = read_frontmatter(skill_md.read_text(encoding="utf-8", errors="replace"))
        meta_r = (fm_r or {}).get("metadata") if isinstance((fm_r or {}).get("metadata"), dict) else {}
        reviewed = {r.strip() for r in str(meta_r.get("security-reviewed", "")).split(",") if r.strip()}
    for x in out:
        if x["rule"] in reviewed and x["severity"] in ("MEDIUM", "LOW"):
            x["severity"] = "INFO"
            x["message"] += " [sudah ditinjau pemilik skill]"
    if info["scripts"]:
        out.append(finding("INFO", "INFO-SCRIPTS", name, msg=f"Berisi script: {', '.join(info['scripts'][:8])}"))
    # dedupe (rule, file, line) lalu ringkas temuan berulang (> 3 per aturan per file)
    seen, uniq = set(), []
    for x in out:
        key = (x["rule"], x["file"], x["line"])
        if key not in seen:
            seen.add(key)
            uniq.append(x)
    per = Counter((x["rule"], x["file"], x["severity"]) for x in uniq)
    shown, result = Counter(), []
    for x in uniq:
        k = (x["rule"], x["file"], x["severity"])
        if per[k] > 3:
            shown[k] += 1
            if shown[k] > 1:
                continue
            lines = [str(y["line"]) for y in uniq if (y["rule"], y["file"], y["severity"]) == k]
            x = dict(x, message=f"{x['message']} ({per[k]} baris: {', '.join(lines[:12])}{' ...' if len(lines) > 12 else ''})")
        result.append(x)
    return info, result


def repo_standard(paths: list[Path]) -> list[dict]:
    """Validator standar repo (CONVENTIONS) untuk skill di folder skills/ repo ini."""
    if not any(p.resolve() == SKILLS_DIR.resolve() for p in paths):
        return []
    sys.path.insert(0, str(ROOT / "scripts"))
    import skills_catalog as sc
    errors, warnings = sc.validate(sc.load_skills(), sc.load_yaml(ROOT / "taxonomy.yaml"))
    res = [finding("MEDIUM", "FMT-STANDARD", e.split(":")[0], msg=e.split(":", 1)[1].strip()) for e in errors]
    res += [finding("LOW", "FMT-STANDARD", w.split(":")[0], msg=w.split(":", 1)[1].strip()) for w in warnings]
    return res


# ---------- install check ----------

def repo_skills() -> dict[str, dict]:
    res = {}
    vendor_mds = sorted((ROOT / "vendor").glob("*/SKILL.md")) if (ROOT / "vendor").is_dir() else []
    for md in sorted(SKILLS_DIR.glob("*/SKILL.md")) + vendor_mds:
        fm, _, _ = read_frontmatter(md.read_text(encoding="utf-8"))
        meta = (fm or {}).get("metadata") or {}
        if meta.get("status", "active") in ("active", "deprecated"):
            res[md.parent.name] = {"version": skill_version(fm), "path": md.parent, "text": md.read_text(encoding="utf-8")}
    return res


def legacy_map() -> dict[str, str]:
    """Nama skill lama -> pengganti, dibaca dari docs/SKILL-AUDIT.md."""
    if not AUDIT_DOC.is_file():
        return {}
    res = {}
    for m in re.finditer(r"^\|\s*\d+\s*\|\s*`([^`]+)`\s*\|([^|]*)\|", AUDIT_DOC.read_text(encoding="utf-8"), re.M):
        new = re.findall(r"`([^`]+)`", m.group(2))
        res[m.group(1)] = ", ".join(new) or "(lihat audit)"
    return res


def inspect_dir(folder: Path, repo: dict, legacy: dict) -> list[dict]:
    entries = []
    if not folder.is_dir():
        return entries
    for child in sorted(folder.iterdir()):
        if not (child / "SKILL.md").is_file() and not child.is_symlink():
            continue
        e = {"folder": str(folder), "name": child.name, "origin": "lain", "version": "", "state": ""}
        if child.is_symlink():
            try:
                target = child.resolve(strict=True)
                e["origin"] = "repo-link" if any(d.resolve() in target.parents for d in (SKILLS_DIR, ROOT / "vendor")) else "link-lain"
            except OSError:
                e.update(origin="link-rusak", state="LINK RUSAK")
                entries.append(e)
                continue
        elif (child / MARKER).is_file():
            owner = skills_repo.marker_repo(child)
            e["origin"] = "repo-copy" if owner == skills_repo.repo_id() else f"repo:{owner}"
        fm, _, _ = read_frontmatter((child / "SKILL.md").read_text(encoding="utf-8", errors="replace"))
        e["version"] = skill_version(fm)
        if child.name in repo:
            r = repo[child.name]
            if e["origin"] == "repo-link":
                e["state"] = "OK (link)"
            elif e["version"] != r["version"]:
                e["state"] = f"KEDALUWARSA (repo {r['version']})"
            elif (child / "SKILL.md").read_text(encoding="utf-8", errors="replace") != r["text"]:
                e["state"] = "BERBEDA DARI REPO"
            else:
                e["state"] = "OK"
        elif e["origin"].startswith("repo:"):
            e["state"] = f"dari {e['origin'][5:]}"
        elif child.name in legacy:
            e["state"] = f"VERSI LAMA → {legacy[child.name]}"
        else:
            e["state"] = "skill lain"
        entries.append(e)
    return entries


def check_install(scope: str, project_dir: Path, extra_dirs: list[Path]) -> tuple[list[dict], list[dict]]:
    repo, legacy = repo_skills(), legacy_map()
    agents, out = [], []
    targets = {a: [Path(d).expanduser() if scope == "user" else project_dir / d for d in (u if scope == "user" else p)]
               for a, (u, p) in AGENTS.items()}
    if extra_dirs:
        targets = {f"Folder {d}": [d.expanduser()] for d in extra_dirs}
    for agent, dirs in targets.items():
        existing = [d for d in dirs if d.is_dir()]
        row = {"agent": agent, "dirs": [str(d) for d in dirs], "detected": bool(existing)}
        if not existing:
            agents.append(row)
            continue
        entries = [e for d in existing for e in inspect_dir(d, repo, legacy)]
        names = Counter(e["name"] for e in entries)
        row["entries"] = entries
        row["ok"] = sorted({e["name"] for e in entries if e["state"].startswith("OK")})
        row["outdated"] = sorted({e["name"] for e in entries if e["name"] in repo and not e["state"].startswith("OK")})
        row["missing"] = sorted(set(repo) - {e["name"] for e in entries})
        row["legacy"] = sorted({e["name"] for e in entries if e["state"].startswith("VERSI LAMA")})
        row["duplicates"] = sorted(n for n, c in names.items() if c > 1)
        row["broken"] = sorted(e["name"] for e in entries if e["origin"] == "link-rusak")
        row["others"] = sorted({e["name"] for e in entries if e["state"] == "skill lain"})
        agents.append(row)
        for n in row["outdated"]:
            out.append(finding("MEDIUM", "INS-OUTDATED", n, msg=f"{agent}: versi terpasang tidak sama dengan repo"))
        for n in row["missing"]:
            out.append(finding("LOW", "INS-MISSING", n, msg=f"{agent}: belum terpasang"))
        for n in row["legacy"]:
            out.append(finding("MEDIUM", "INS-LEGACY", n, msg=f"{agent}: skill lama masih aktif, digantikan {legacy[n]}"))
        for n in row["duplicates"]:
            same = [e for e in entries if e["name"] == n]
            identical = all(e["origin"].startswith("repo") for e in same) and len({e["version"] for e in same}) == 1
            if identical:
                out.append(finding("LOW", "INS-DUPLICATE", n, msg=f"{agent}: salinan identik di {len(same)} folder (aman, tapi sebaiknya satu lokasi)"))
            elif not any(e["origin"].startswith("repo") for e in same):
                # Tidak satu pun dipasang repo ini (mis. skill bawaan aplikasi agent): bukan wewenang repo ini.
                out.append(finding("LOW", "INS-DUPLICATE", n, msg=f"{agent}: duplikat milik aplikasi/pihak lain (bukan dari repo ini); biarkan kecuali Anda memasangnya sendiri"))
            else:
                out.append(finding("MEDIUM", "INS-DUPLICATE", n, msg=f"{agent}: nama sama dengan isi/versi berbeda di beberapa folder (rapikan: skill tidy --only duplicate)"))
        for n in row["broken"]:
            out.append(finding("HIGH", "INS-BROKEN-LINK", n, msg=f"{agent}: symlink rusak"))
    return agents, out


# ---------- preflight ----------

def preflight(extra_dirs: list[Path]) -> tuple[list[tuple[str, str, str]], str]:
    """Pemeriksaan go/no-go sebelum skill dipasang atau dirilis."""
    rows = []
    sys.path.insert(0, str(ROOT / "scripts"))
    import skills_catalog as sc
    tax = sc.load_yaml(ROOT / "taxonomy.yaml")
    skills = sc.load_skills()
    errors, warnings = sc.validate(skills, tax)
    perr, pwarn = sc.validate_packages(sc.load_packages(), sc.load_roles())
    errors += perr
    rows.append(("Validasi standar & paket", "FAIL" if errors else "PASS",
                 f"{len(errors)} error, {len(warnings) + len(pwarn)} warning (rujukan ke skill rencana)"))

    findings = []
    for base in [SKILLS_DIR, ROOT / "vendor"]:
        for d in find_skill_dirs(base) if base.is_dir() else []:
            findings += scan_skill(d)[1]
    sev = Counter(f["severity"] for f in findings)
    rows.append(("Keamanan & format isi", "FAIL" if sev["HIGH"] else "WARN" if sev["MEDIUM"] else "PASS",
                 f"HIGH {sev['HIGH']}, MEDIUM {sev['MEDIUM']}, LOW {sev['LOW']}"))

    vend = [d for d in (ROOT / "vendor").iterdir() if d.is_dir()] if (ROOT / "vendor").is_dir() else []
    if vend:
        import skills_vendor as sv
        changed = [d.name for d in vend if sv.read_meta(d).get("sha256") != sv.tree_hash(d)]
        unknown = [d.name for d in vend if "TIDAK DIKETAHUI" in sv.read_meta(d).get("license", "")]
        rows.append(("Integritas vendor", "FAIL" if changed else "PASS", f"diubah lokal: {', '.join(changed) or '-'}"))
        rows.append(("Lisensi vendor", "WARN" if unknown else "PASS", f"belum diketahui: {', '.join(unknown) or '-'}"))

    active = [s for s in skills if "fm" in s and s["meta"].get("status", "active") in ("active", "deprecated")]
    no_case = [s["dir"] for s in active if not (SKILLS_DIR / s["dir"] / "evals").is_dir()
               and s["meta"].get("type") in ("process", "tool", "meta")]
    ran = [s["dir"] for s in active if (SKILLS_DIR / s["dir"] / "evals" / "last-run.json").is_file()]
    rows.append(("Test case perilaku (evals)", "WARN" if no_case else "PASS",
                 f"skill process/tool tanpa test case: {', '.join(no_case) or '-'}"))
    with_case = [s["dir"] for s in active if (SKILLS_DIR / s["dir"] / "evals").is_dir()]
    stale = []
    for d in ran:
        try:
            run = json.loads((SKILLS_DIR / d / "evals" / "last-run.json").read_text(encoding="utf-8"))
            if run.get("passed") != run.get("total"):
                stale.append(f"{d} ({run.get('passed')}/{run.get('total')})")
        except ValueError:
            stale.append(f"{d} (last-run.json rusak)")
    missing = [d for d in with_case if d not in ran]
    rows.append(("Evals sudah dijalankan", "WARN" if missing or stale else "PASS",
                 f"{len([d for d in with_case if d in ran])}/{len(with_case)} skill ber-eval punya hasil"
                 + (f"; belum: {', '.join(missing)}" if missing else "") + (f"; belum lulus penuh: {', '.join(stale)}" if stale else "")))

    version = (ROOT / "VERSION").read_text().strip() if (ROOT / "VERSION").is_file() else ""
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8") if (ROOT / "CHANGELOG.md").is_file() else ""
    rows.append(("Versi & CHANGELOG", "PASS" if version and f"[{version}]" in changelog else "FAIL",
                 f"VERSION {version or '-'}; entri CHANGELOG {'ada' if f'[{version}]' in changelog else 'tidak ada'}"))
    try:
        dirty = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain"], capture_output=True, text=True, check=True).stdout.strip()
        tag = subprocess.run(["git", "-C", str(ROOT), "tag", "-l", f"v{version}"], capture_output=True, text=True).stdout.strip()
        rows.append(("Git bersih & ber-tag", "PASS" if not dirty and tag else "WARN",
                     f"{'ada perubahan belum di-commit' if dirty else 'bersih'}; tag v{version} {'ada' if tag else 'belum ada'}"))
    except (OSError, subprocess.CalledProcessError):
        rows.append(("Git bersih & ber-tag", "WARN", "git tidak tersedia"))

    agents, inst = check_install("user", Path.cwd(), extra_dirs)
    legacy = sum(len(a.get("legacy", [])) for a in agents)
    rows.append(("Skill lama di folder agent", "WARN" if legacy else "PASS",
                 f"{legacy} skill versi lama masih aktif" + (" (rapikan: skill tidy)" if legacy else "")))
    verdict = "NO-GO" if any(r[1] == "FAIL" for r in rows) else "GO dengan catatan" if any(r[1] == "WARN" for r in rows) else "GO"
    return rows, verdict


# ---------- report ----------

def cell(x) -> str:
    return str(x if x not in (None, "") else "-").replace("|", "\\|").replace("<", "&lt;").replace(">", "&gt;").replace("\n", " ")


def build_report(mode: str, agents: list[dict], infos: list[dict], findings: list[dict], scanned: list[str]) -> str:
    sev = Counter(f["severity"] for f in findings)
    verdict = "GAGAL" if sev["HIGH"] else "PERLU PERHATIAN" if sev["MEDIUM"] else "LULUS"
    now = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    L = ["# Laporan Pemeriksaan Skill", "",
         "| Field | Value |", "|---|---|",
         f"| Version | {dt.date.today().isoformat()} |",
         f"| Tanggal | {now} |",
         f"| Mode | {mode} |",
         f"| Hasil | **{verdict}** |",
         f"| Folder dipindai | {cell('; '.join(scanned) or '-')} |", "",
         "## 1. Ringkasan", "",
         "| HIGH | MEDIUM | LOW | INFO |", "|---|---|---|---|",
         f"| {sev['HIGH']} | {sev['MEDIUM']} | {sev['LOW']} | {sev['INFO']} |", "",
         "- **HIGH**: berbahaya atau membuat skill tidak berfungsi; perbaiki sebelum dipasang.",
         "- **MEDIUM**: perlu ditinjau manusia; bisa sah jika konteksnya jelas.",
         "- **LOW/INFO**: saran perbaikan dan informasi.", ""]
    if agents:
        L += ["## 2. Instalasi per AI Agent", "",
              "| AI agent | Terdeteksi | OK | Kedaluwarsa | Belum dipasang | Versi lama | Duplikat | Skill lain |",
              "|---|---|---|---|---|---|---|---|"]
        for a in agents:
            if not a["detected"]:
                L.append(f"| {cell(a['agent'])} | tidak | - | - | - | - | - | - |")
                continue
            L.append(f"| {cell(a['agent'])} | ya | {len(a['ok'])} | {len(a['outdated'])} | {len(a['missing'])} | "
                     f"{len(a['legacy'])} | {len(a['duplicates'])} | {len(a['others'])} |")
        L.append("")
        for a in agents:
            if a.get("entries"):
                L += [f"### {a['agent']}", "", f"Folder: {cell(', '.join(a['dirs']))}", "",
                      "| Skill | Asal | Versi | Status |", "|---|---|---|---|"]
                for e in a["entries"]:
                    L.append(f"| `{e['name']}` | {e['origin']} | {cell(e['version'])} | {cell(e['state'])} |")
                if a["missing"]:
                    L += ["", f"Belum dipasang: {', '.join(f'`{n}`' for n in a['missing'])}"]
                L.append("")
    if infos:
        L += ["## 3. Ringkasan per Skill", "",
              "| Skill | Versi | File | HIGH | MEDIUM | LOW | Domain eksternal |", "|---|---|---|---|---|---|---|"]
        for i in infos:
            c = Counter(f["severity"] for f in findings if f["skill"] == i["name"])
            L.append(f"| `{i['name']}` | {cell(i['version'])} | {i['files']} | {c['HIGH'] or '-'} | {c['MEDIUM'] or '-'} | "
                     f"{c['LOW'] or '-'} | {cell(', '.join(i['domains'][:4]) + (' ...' if len(i['domains']) > 4 else ''))} |")
        L.append("")
    groups = [("4. Temuan Keamanan", lambda f: f["rule"].startswith("SEC-")),
              ("5. Kesesuaian Format", lambda f: f["rule"].startswith("FMT-")),
              ("6. Temuan Instalasi", lambda f: f["rule"].startswith("INS-")),
              ("7. Informasi", lambda f: f["rule"].startswith("INFO-"))]
    order = {s: i for i, s in enumerate(SEVERITIES)}
    for title, pred in groups:
        items = sorted((f for f in findings if pred(f)), key=lambda f: (order[f["severity"]], f["skill"], f["file"], f["line"]))
        L += [f"## {title}", ""]
        if not items:
            L += ["Tidak ada temuan.", ""]
            continue
        L += ["| Tingkat | Skill | Lokasi | Aturan | Pesan | Cuplikan |", "|---|---|---|---|---|---|"]
        for f in items:
            loc = f"{f['file']}:{f['line']}" if f["file"] and f["line"] else f["file"] or "-"
            snip = f"`{f['snippet'].replace('`', ' ')}`" if f["snippet"] else "-"
            L.append(f"| {f['severity']} | `{f['skill']}` | {cell(loc)} | {f['rule']} | {cell(f['message'])} | {cell(snip) if snip == '-' else snip.replace('|', '¦')} |")
        L.append("")
    L += ["## 8. Rekomendasi", "",
          "- Perbaiki semua temuan **HIGH** sebelum skill dipasang atau dibagikan.",
          "- Tinjau temuan **MEDIUM**; jika memang sah, tandai baris dengan `skills-check: ignore[ATURAN]`, atau untuk seluruh skill isi `metadata.security-reviewed` (mis. `\"SEC-PRIVILEGE\"`) dan jelaskan alasannya di SKILL.md. Temuan HIGH tidak bisa diturunkan dengan cara ini.",
          "- Keluarkan skill **versi lama** dari folder agent dengan `skill tidy` (diarsipkan, bisa dipulihkan) agar agent tidak memilih skill yang salah.",
          "- Pasang ulang skill **kedaluwarsa**: `python scripts/install_skills.py --target agents claude --prune`.",
          "",
          "## 9. Aturan yang Diperiksa", "",
          "| Aturan | Tingkat | Berlaku | Arti |", "|---|---|---|---|"]
    seen = set()
    for rid, sev_, scope, _, msg in RULES:
        if (rid, sev_) not in seen:
            seen.add((rid, sev_))
            L.append(f"| {rid} | {sev_} | {scope} | {cell(msg)} |")
    L += ["| SEC-HIDDEN-UNICODE | HIGH | any | Karakter tak terlihat atau pembalik arah teks |",
          "| SEC-BINARY | HIGH | any | File executable/biner di dalam skill |",
          "| SEC-ALLOWED-TOOLS | MEDIUM | SKILL.md | Akses shell tanpa batas di allowed-tools |",
          "| FMT-* | MEDIUM/LOW | SKILL.md | Kesesuaian dengan spesifikasi Agent Skills dan CONVENTIONS |",
          "| INS-* | HIGH-LOW | folder agent | Status instalasi per AI agent |", ""]
    return "\n".join(L)


COLS = [("ok", "OK"), ("outdated", "Kedaluwarsa"), ("missing", "Belum"), ("legacy", "Versi lama"),
        ("duplicates", "Duplikat"), ("others", "Bukan repo")]
LEGEND = [
    ("OK", "terpasang dan sama persis dengan repo", "-"),
    ("Kedaluwarsa", "versi atau isi terpasang beda dengan repo", "skill sync / skill tidy"),
    ("Belum", "skill repo belum ada di folder yang dibaca agent ini", "tambah agent ke targets, lalu skill install"),
    ("Versi lama", "skill lama yang sudah digantikan skill repo", "skill tidy"),
    ("Duplikat", "nama sama di lebih dari satu folder yang dibaca agent", "identik: aman; berbeda: skill tidy --only duplicate"),
    ("Bukan repo", "skill pribadi atau bawaan aplikasi, bukan dari repo ini", "dibiarkan, tidak dikelola skill"),
]
GROUP_NOTES = {  # (aturan, awal pesan) -> (arti, perlu tindakan?)
    ("INS-DUPLICATE", "salinan identik"): ("Salinan sama persis di beberapa folder, mis. ~/.claude dan ~/.agents. Wajar karena tiap agent membaca folder berbeda.", "tidak perlu"),
    ("INS-DUPLICATE", "duplikat milik"): ("Duplikat milik aplikasi lain (mis. skill bawaan Antigravity). Dikelola aplikasinya.", "tidak perlu"),
    ("INS-MISSING", "belum terpasang"): ("Skill repo tidak ada di folder agent itu, biasanya karena agent tersebut bukan target install.", "opsional: tambah ke targets"),
}


def print_agent_table(agents: list[dict]) -> None:
    rows = [[a["agent"], *[str(len(a.get(k, []))) if a["detected"] else "" for k, _ in COLS],
             ", ".join(d.replace(str(Path.home()), "~") for d in a["dirs"]) if a["detected"] else "tidak terdeteksi"]
            for a in agents]
    head = ["Agent", *[h for _, h in COLS], "Folder yang dibaca"]
    w = [max(len(r[i]) for r in rows + [head]) for i in range(len(head))]
    fmt = lambda r: "  ".join(c.ljust(w[i]) if i in (0, len(head) - 1) else c.rjust(w[i]) for i, c in enumerate(r))
    fmt0 = fmt
    fmt = lambda r: fmt0(r).rstrip()
    print(fmt(head))
    print("  ".join("-" * x for x in w))
    for r in rows:
        print(fmt([c if c != "0" else "·" for c in r]))
    print("\nKeterangan (· = 0)")
    lw = max(len(x[0]) for x in LEGEND)
    for name, desc, act in LEGEND:
        print(f"  {name:{lw}}  {desc}" + (f"  → {act}" if act != "-" else ""))


def print_finding_groups(findings: list[dict], verbose: bool) -> None:
    low = [f for f in findings if f["severity"] in ("LOW", "INFO")]
    if not low:
        return
    groups: dict[tuple, list] = {}
    for f in low:
        msg = f["message"].split(": ", 1)[-1]
        key = next(((r, k) for (r, k) in GROUP_NOTES if r == f["rule"] and msg.startswith(k)), (f["rule"], msg[:60]))
        groups.setdefault((f["severity"], *key), []).append(f)
    print("\nRingkasan temuan LOW/INFO" + ("" if verbose else " (rincian: tambahkan -v)"))
    for (sev, rule, kind), items in sorted(groups.items(), key=lambda x: -len(x[1])):
        note, act = GROUP_NOTES.get((rule, kind), (kind, "tinjau"))
        print(f"  {sev:4} {rule:14} {len(items):4}  {note}  Tindakan: {act}.")


def print_install_actions(findings: list[dict]) -> None:
    outdated = sorted({f["skill"] for f in findings if f["rule"] == "INS-OUTDATED"})
    missing = sorted({f["skill"] for f in findings if f["rule"] == "INS-MISSING"})
    legacy = sorted({f["skill"] for f in findings if f["rule"] == "INS-LEGACY"})
    dup_conflict = sorted({f["skill"] for f in findings if f["rule"] == "INS-DUPLICATE" and f["severity"] in ("HIGH", "MEDIUM")})
    broken = sorted({f["skill"] for f in findings if f["rule"] == "INS-BROKEN-LINK"})
    dup_low = sum(1 for f in findings if f["rule"] == "INS-DUPLICATE" and f["severity"] == "LOW")
    if not any([outdated, missing, legacy, dup_conflict, broken, dup_low]):
        return
    print("\nTindakan yang disarankan:")
    if outdated:
        sample = ", ".join(outdated[:5]) + (" ..." if len(outdated) > 5 else "")
        print(f"  - Perbarui {len(outdated)} skill kedaluwarsa ({sample}): jalankan 'skill sync'")
    if missing:
        sample = ", ".join(missing[:5]) + (" ..." if len(missing) > 5 else "")
        print(f"  - Pasang {len(missing)} skill yang belum ada di target ({sample}): jalankan 'skill sync' (skill 'draft' perlu 'skill activate <nama>' dulu)")
    if legacy or dup_conflict or broken:
        print("  - Rapikan versi lama / duplikat berbeda / link rusak: jalankan 'skill tidy'")
    if dup_low:
        print(f"  - {dup_low} temuan LOW INS-DUPLICATE adalah salinan identik / bawaan aplikasi lain; aman diabaikan.")
    if outdated or missing or legacy or dup_conflict or broken:
        print("  - Atau jalankan 'skill fix' untuk dipandu membereskan semua temuan di atas.")


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("mode", choices=["install", "content", "all", "preflight"])
    p.add_argument("paths", nargs="*", type=Path, help="folder skill untuk mode content (default: skills/ repo)")
    p.add_argument("--scope", choices=["user", "project"], default="user")
    p.add_argument("--project-dir", type=Path, default=Path.cwd())
    p.add_argument("--dir", type=Path, action="append", default=[], help="cek instalasi folder tertentu (bisa berulang)")
    p.add_argument("--report", type=Path, metavar="DIR", help="tulis laporan .md, .json, dan .html ke folder ini")
    p.add_argument("--stamp", action="store_true", help="beri cap waktu di nama file laporan (default: ditimpa)")
    p.add_argument("--fail-on", choices=["high", "medium", "never"], default="high")
    p.add_argument("--quiet", action="store_true", help="hanya ringkasan")
    p.add_argument("--verbose", "-v", action="store_true", help="tampilkan juga rincian temuan LOW dan INFO")
    args = p.parse_args()

    if args.mode == "preflight":
        rows, verdict = preflight(args.dir)
        width = max(len(r[0]) for r in rows)
        for name, state, note in rows:
            print(f"{state:5} {name:{width}}  {note}")
        print(f"\nKeputusan: {verdict}")
        if args.report:
            args.report.mkdir(parents=True, exist_ok=True)
            md = args.report / "preflight.md"
            lines = ["# Preflight Instalasi Skill", "", "| Field | Value |", "|---|---|",
                     f"| Version | {dt.date.today().isoformat()} |", f"| Keputusan | **{verdict}** |", "",
                     "## 1. Hasil Pemeriksaan", "", "| Pemeriksaan | Status | Catatan |", "|---|---|---|"]
            lines += [f"| {n} | {s} | {cell(c)} |" for n, s, c in rows]
            lines += ["", "## 2. Arti Status", "", "- **PASS**: siap.", "- **WARN**: boleh lanjut setelah ditinjau.",
                      "- **FAIL**: perbaiki dulu sebelum instal atau rilis.", ""]
            md.write_text("\n".join(lines), encoding="utf-8")
            if RENDERER.is_file():
                subprocess.run([sys.executable, str(RENDERER), str(md), "--logo-text", "CHECK"], check=False)
        return 1 if verdict == "NO-GO" else 0

    findings, infos, agents, scanned = [], [], [], []
    if args.mode in ("install", "all"):
        agents, f = check_install(args.scope, args.project_dir, args.dir)
        findings += f
    if args.mode in ("content", "all"):
        paths = args.paths or [SKILLS_DIR] + ([ROOT / "vendor"] if (ROOT / "vendor").is_dir() else [])
        for base in paths:
            scanned.append(str(base))
            for d in find_skill_dirs(base):
                info, f = scan_skill(d)
                infos.append(info)
                findings += f
        findings += repo_standard(paths)

    sev = Counter(f["severity"] for f in findings)
    if not args.quiet:
        if agents:
            print_agent_table(agents)
        shown = [f for f in findings if f["severity"] in ("HIGH", "MEDIUM") or args.verbose]
        if shown and agents:
            print("\nTemuan yang perlu ditinjau" if not args.verbose else "\nSemua temuan")
        for f in shown:
            if True:
                loc = f"{f['file']}:{f['line']}" if f["file"] else ""
                print(f"{f['severity']:6} {f['rule']:18} {f['skill']:28} {loc:28} {f['message']}")
        print_finding_groups(findings, args.verbose)
    print(f"\nHIGH {sev['HIGH']} · MEDIUM {sev['MEDIUM']} · LOW {sev['LOW']} · INFO {sev['INFO']}")
    if not args.quiet and agents:
        print_install_actions(findings)

    if args.report:
        args.report.mkdir(parents=True, exist_ok=True)
        stamp = dt.datetime.now().strftime("%Y%m%d-%H%M")
        base = f"skills-check-{stamp}" if args.stamp else "skills-check"
        md = args.report / f"{base}.md"
        md.write_text(build_report(args.mode, agents, infos, findings, scanned), encoding="utf-8")
        (args.report / f"{base}.json").write_text(json.dumps(
            {"generated": stamp, "agents": [{k: v for k, v in a.items() if k != "entries"} for a in agents],
             "skills": infos, "findings": findings}, indent=2, ensure_ascii=False, default=list), encoding="utf-8")
        print(f"Laporan: {md}")
        if RENDERER.is_file():
            subprocess.run([sys.executable, str(RENDERER), str(md), "--logo-text", "CHECK"], check=False)

    if args.fail_on == "high" and sev["HIGH"]:
        return 1
    if args.fail_on == "medium" and (sev["HIGH"] or sev["MEDIUM"]):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
