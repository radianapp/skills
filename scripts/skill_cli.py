#!/usr/bin/env python3
"""skill — satu pintu untuk mengelola repo skill.

Jalankan tanpa argumen untuk menu interaktif, atau langsung:

  skill doctor                         cek lingkungan (Python, paket, git, Mermaid, AI CLI)
  skill list [--domain D] [--status S] daftar skill (contoh: --status draft)
  skill domains                        daftar domain valid dari taxonomy.yaml
  skill drafts [list|verify|activate]  daftar, verifikasi, dan aktifkan skill berstatus draft
  skill new <nama> [--ai "deskripsi"]  buat skill baru dari template (atau disusun AI)
  skill import <file.md> [--name X]    impor file SKILL.md yang sudah lengkap (+ validasi & koreksi AI)
  skill update <nama> <file.md>        perbarui skill yang sudah ada dari file (diff, backup, naik versi, validasi)
  skill version [status|bump|release] versi skill dan repo: status, naikkan versi (SemVer), rilis VERSION+CHANGELOG
  skill edit <nama>                    buka di editor, lalu validasi otomatis
  skill verify <nama> [--fix]          verifikasi kelengkapan & kualitas skill; bila ada masalah tawarkan perbaikan AI
  skill activate <nama>                naikkan status skill dari draft ke active (setelah eval lulus)
  skill ai <nama> "instruksi"          minta AI (claude/codex/gemini/agy) mengedit skill
  skill ai-cli [list|use <nama>]       lihat AI CLI tersedia & ganti AI aktif di skill.config.yaml
  skill summarize <nama>|--all         ringkasan bahasa sederhana (non-teknis) lewat AI, disimpan di summaries/
  skill build                          validasi + catalog.json + index.html
  skill check [content|install|all|preflight] [--report]
  skill fix                            panduan interaktif membereskan temuan install (sync + tidy)
  skill install [--target ...]         pasang ke AI agent (default dari skill.config.yaml)
  skill sync                           build → cek → preflight → install --prune (otomatis)
  skill tidy [list|restore <batch>]    rapikan folder agent: skill lama/kedaluwarsa diarsipkan (tanya per skill)
  skill retire <nama> --replaced-by X | --no-replacement [--archive]
  skill restore <nama>                 pulihkan dari archive/
  skill vendor add|list|verify|update  skill pihak ketiga
  skill find <kata> [--local]          cari di katalog lokal (atau + ekosistem npx skills find)
  skill eval <nama>                    jalankan test case skill (claude plugin eval); laporan di evals/last-run.md
  skill render <file.md>               Markdown → HTML
  skill ui [--port 8765]               Skill Manager lokal di browser (library, verifikasi, toggle per AI, edit, test, laporan)
  skill hooks install                  git hook: validasi sebelum commit, sync setelah pull
  skill home [--apply]                 set SKILLS_HOME agar AI di project lain menemukan CLI ini
  skill init <folder> [--name X]       buat repo skill baru (overlay) yang memakai repo ini sebagai upstream
  skill upstream sync                  ambil/perbarui repo upstream (untuk repo overlay)
  skill tooling update                 salin versi terbaru script/CLI dari upstream (untuk repo overlay)

Perintah yang mengubah file atau folder AI agent mendukung --dry-run dan meminta
konfirmasi (lewati dengan --yes).
"""
from __future__ import annotations

import argparse
import datetime as dt
import filecmp
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
PY = sys.executable
CONFIG_FILE = ROOT / "skill.config.yaml"
sys.path.insert(0, str(SCRIPTS))
import skills_repo  # noqa: E402
DEFAULTS = {"targets": ["agents", "claude"], "scope": "user", "mode": "copy", "include_vendor": True,
            "prune": True, "ai_agent": "auto", "ai_model": "", "ai_judge_model": "", "eval_publish": False, "eval_runs": 1, "eval_ablation": "none", "eval_report_lang": "id", "editor": "auto", "auto_sync_on_pull": False, "install_upstream": True}
AI_COMMANDS = {  # {prompt} diganti teks prompt; sesuaikan di skill.config.yaml (ai_command) bila CLI berubah
    "claude": ["claude", "-p", "{prompt}", "--permission-mode", "acceptEdits",
               "--allowedTools", "Read,Edit,Write,Glob,Grep,Bash(python scripts/*),Bash(python3 scripts/*)"],
    "codex": ["codex", "exec", "--full-auto", "{prompt}"],
    "gemini": ["gemini", "-p", "{prompt}", "--approval-mode", "auto_edit"],
    "agy": ["agy", "-p", "{prompt}", "--mode", "auto"],
}
AI_READONLY = {  # tugas yang hanya membaca (mis. saran skenario uji): hak minimum
    "claude": ["claude", "-p", "{prompt}", "--allowedTools", "Read,Glob,Grep"],
    "agy": ["agy", "-p", "{prompt}", "--mode", "auto"],
}
AI_MODEL_FLAG = {"claude": "--model", "codex": "-m", "gemini": "-m", "agy": "--model"}  # cek dengan `<cli> --help` bila versi CLI berubah


def _infer_model_agent(model: str) -> str | None:
    """Tebak pemilik vendor dari nama model agar model Claude tidak dikirim ke Gemini/Codex atau sebaliknya."""
    m = model.strip().lower()
    if not m:
        return None
    if any(k in m for k in ("claude", "sonnet", "opus", "haiku")):
        return "claude"
    if "gemini" in m:
        return "gemini"
    if any(k in m for k in ("gpt", "codex")) or re.match(r"^o[134](-|$)", m):
        return "codex"
    return None


def resolve_ai_model(agent: str, cfg: dict) -> str:
    """Ambil ai_model yang kompatibel dengan agent; kembalikan '' bila model milik vendor lain."""
    per_agent = cfg.get("ai_models")
    if isinstance(per_agent, dict) and agent in per_agent:
        return str(per_agent.get(agent) or "").strip()
    model = str(cfg.get("ai_model") or "").strip()
    if agent == "agy":
        return model
    owner = _infer_model_agent(model)
    if owner and owner != agent:
        return ""
    return model


def ai_command_for(agent: str, cfg: dict, prompt: str, readonly: bool = False) -> list[str]:
    """Susun perintah AI CLI. Model dipatok lewat ai_model (kosong = default CLI di mesin ini).

    ai_command di config menimpa semuanya; di sana tulis {model} bila ingin memakai ai_model.
    """
    model = resolve_ai_model(agent, cfg)
    if cfg.get("ai_command"):
        template = shlex.split(cfg["ai_command"])
    else:
        template = list((AI_READONLY.get(agent) if readonly else None) or AI_COMMANDS[agent])
        if model:
            template += [AI_MODEL_FLAG[agent], model]
    return [part.replace("{prompt}", prompt).replace("{model}", model) for part in template]


# ---------- util ----------

def load_config() -> dict:
    cfg = dict(DEFAULTS)
    if CONFIG_FILE.is_file():
        try:
            import yaml
            cfg.update(yaml.safe_load(CONFIG_FILE.read_text(encoding="utf-8")) or {})
        except ImportError:
            print("WARN  PyYAML tidak ada; skill.config.yaml diabaikan (pip install pyyaml)")
    return cfg


def run(cmd: list[str], cwd: Path = ROOT, check: bool = False) -> int:
    print("$ " + " ".join(shlex.quote(c) if " " in c else c for c in cmd), flush=True)
    # Windows: npx/claude/mmdc adalah berkas .cmd; CreateProcess hanya menemukannya lewat path lengkap
    exe = shutil.which(cmd[0])
    if exe:
        cmd = [exe, *cmd[1:]]
    try:
        return subprocess.run(cmd, cwd=cwd, check=check).returncode
    except FileNotFoundError:
        print(f"ERROR  perintah tidak ditemukan: {cmd[0]}")
        return 127


def script(name: str, *args: str) -> int:
    return run([PY, str(SCRIPTS / name), *args])


def confirm(message: str, yes: bool) -> bool:
    if yes:
        return True
    if not sys.stdin.isatty():
        print(f"{message} → dibatalkan (non-interaktif; tambahkan --yes)")
        return False
    return input(f"{message} [y/N] ").strip().lower() in ("y", "ya", "yes")


def skill_dir(name: str) -> Path:
    d = ROOT / "skills" / name
    if not (d / "SKILL.md").is_file():
        sys.exit(f"Skill '{name}' tidak ditemukan di skills/. Lihat: skill list")
    return d


def detect_ai(cfg: dict) -> str | None:
    want = cfg.get("ai_agent", "auto")
    if want != "auto":
        return want if shutil.which(want) or cfg.get("ai_command") else None
    for name in ("claude", "codex", "gemini", "agy"):
        if shutil.which(name):
            return name
    return None


# ---------- perintah ----------

def cmd_doctor(_args, cfg) -> int:
    rows = [("Python", sys.version.split()[0], sys.version_info >= (3, 9))]
    for mod, why in (("yaml", "katalog & konfigurasi"), ("markdown", "render HTML"), ("jsonschema", "validasi paket (opsional)")):
        try:
            __import__(mod)
            rows.append((f"paket {mod}", "ada", True))
        except ImportError:
            rows.append((f"paket {mod}", f"tidak ada → pip install {'pyyaml' if mod == 'yaml' else mod} ({why})", mod == "jsonschema"))
    hints = {"mmdc": "opsional, diagram Mermaid → npm install -g @mermaid-js/mermaid-cli",
             "npx": "opsional, skill find → pasang Node.js LTS", "claude": "AI edit & eval → Claude Code",
             "codex": "opsional, AI edit", "gemini": "opsional, AI edit", "agy": "opsional, Antigravity CLI"}
    for tool in ("git", "mmdc", "npx", "claude", "codex", "gemini", "agy"):
        path = shutil.which(tool)
        rows.append((tool, path or f"tidak ada ({hints.get(tool, 'wajib')})", bool(path) or (None if tool != "git" else False)))
    ai = detect_ai(cfg)
    rows.append(("AI untuk 'skill ai'", ai or "tidak ada (pasang Claude Code, Codex, Gemini CLI, atau Antigravity CLI)", True if ai else None))
    rows.append(("Model AI", cfg.get("ai_model") or "default CLI (patok lewat ai_model di skill.config.yaml agar hasil konsisten)", True if cfg.get("ai_model") else None))
    rows.append(("Konfigurasi", str(CONFIG_FILE.name) if CONFIG_FILE.is_file() else "default (buat skill.config.yaml)", True))
    rows.append(("Repo", skills_repo.repo_id(), True))
    up = skills_repo.upstream_root()
    if cfg.get("upstream_path") or cfg.get("upstream_url"):
        rows.append(("Upstream", str(up) if up else "belum ada → skill upstream sync", bool(up)))
    home = os.environ.get("SKILLS_HOME")
    rows.append(("SKILLS_HOME", home or "belum di-set → skill home --apply", True if home else None))
    width = max(len(r[0]) for r in rows)
    for name, value, ok in rows:
        print(f"{'OK ' if ok else ('-- ' if ok is None else 'XX ')} {name:{width}}  {value}")
    print("\nOK = siap, -- = opsional/belum di-set, XX = wajib diperbaiki")
    return 0 if all(r[2] is not False for r in rows) else 1


def cmd_list(args, _cfg) -> int:
    extra = []
    if getattr(args, "domain", None):
        extra += ["--domain", args.domain]
    if getattr(args, "status", None):
        extra += ["--status", args.status]
    return script("skills_catalog.py", "search", "", *extra)


def cmd_domains(_args, _cfg) -> int:
    """Tampilkan daftar domain valid dari taxonomy.yaml."""
    import yaml
    tax = yaml.safe_load((ROOT / "taxonomy.yaml").read_text(encoding="utf-8"))
    domains: dict = tax.get("domains") or {}
    counts: dict[str, int] = {d: 0 for d in domains}
    skills_root = ROOT / "skills"
    if skills_root.is_dir():
        for p in skills_root.iterdir():
            if (p / "SKILL.md").is_file():
                prefix = p.name.split("-")[0]
                if prefix in counts:
                    counts[prefix] += 1
    width = max((len(d) for d in domains), default=8)
    print(f"Domain valid di taxonomy.yaml ({len(domains)}):")
    for d, desc in domains.items():
        print(f"  {d:{width}}  ({counts[d]:2} skill)  {desc}")
    print("\nLihat skill per domain : skill list --domain <domain>")
    print("Buat skill baru        : skill new <domain>-<subjek>")
    return 0


def cmd_search(args, _cfg) -> int:
    extra = ["--exact"] if getattr(args, "exact", False) else []
    return script("skills_catalog.py", "search", " ".join(args.text), *extra)


def cmd_info(args, _cfg) -> int:
    d = skill_dir(args.name)
    text = (d / "SKILL.md").read_text(encoding="utf-8")
    fm = re.match(r"^---\n(.*?)\n---", text.replace("\r\n", "\n"), re.S)
    print(fm.group(1) if fm else text[:800])
    print(f"\nFile: {', '.join(p.relative_to(d).as_posix() for p in sorted(d.rglob('*')) if p.is_file() and 'evals' not in p.parts)}")
    cases = [c.name for c in (d / "evals").iterdir()] if (d / "evals").is_dir() else []
    print(f"Test case: {', '.join(cases) or '-'}")
    return 0


TEMPLATE = '''---
name: {name}
description: >-
  {description}
metadata:
  version: "0.1.0"
  status: draft
  domain: {domain}
  type: {type}
  phase: {phase}
  roles: "{roles}"
  tags: "{tags}"
  inputs: "TODO"
  outputs: "TODO"
  dependencies: "TODO"
  limitations: "TODO"
  example: "TODO contoh permintaan user"
  last-reviewed: "{today}"
---

# {title}

TODO: satu paragraf tujuan skill.

## Prinsip

- TODO (jelaskan alasannya, bukan hanya aturan)

## Alur Kerja

1. Baca konteks proyek (AGENTS.md, konvensi).
2. TODO
3. Periksa hasil dengan checklist.
4. Simpan dan, bila menghasilkan dokumen, render HTML dengan `doc-html-render`.

## Checklist

- [ ] TODO
'''


def _parse_json_object(text: str) -> dict | None:
    import json
    m = re.search(r"\{[\s\S]*\}", text)
    if not m:
        return None
    try:
        data = json.loads(m.group(0))
        return data if isinstance(data, dict) else None
    except json.JSONDecodeError:
        return None


def suggest_domain_with_ai(name: str, description: str, tax: dict, agent: str, cfg: dict) -> dict | None:
    domains_text = "\n".join(f"- {k}: {v}" for k, v in tax["domains"].items())
    desc_line = f"\nDeskripsi tambahan: {description}" if description else ""
    prompt = (
        f"User ingin membuat skill baru dengan nama '{name}'.{desc_line}\n"
        f"Namun '{name.split('-')[0]}' tidak ada di daftar domain taxonomy.yaml berikut:\n"
        f"{domains_text}\n\n"
        "Tugasmu:\n"
        "1. Tentukan apakah skill ini paling cocok masuk ke salah satu domain yang sudah ada.\n"
        "2. Hanya jika benar-benar tidak ada domain yang cocok, usulkan satu domain baru (huruf kecil, singkat, bahasa Inggris).\n"
        "3. Sarankan nama skill lengkap berformat <domain>-<subjek> kebab-case.\n\n"
        "Balas HANYA dengan satu objek JSON valid tanpa teks lain:\n"
        '{"match": "existing" | "new", "domain": "<domain>", "suggested_name": "<domain>-<subjek>", '
        '"new_domain_desc": "<deskripsi singkat domain baru jika match=new, kosong jika existing>", '
        '"reason": "<alasan singkat 1-2 kalimat dalam bahasa Indonesia>"}'
    )
    cmd = ai_command_for(agent, cfg, prompt, readonly=True)
    exe = shutil.which(cmd[0])
    if exe:
        cmd = [exe, *cmd[1:]]
    try:
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if r.returncode != 0:
        return None
    data = _parse_json_object(r.stdout)
    if not data:
        return None
    match = data.get("match")
    domain = str(data.get("domain") or "").strip().lower()
    suggested = str(data.get("suggested_name") or "").strip().lower()
    if match not in ("existing", "new") or not re.fullmatch(r"[a-z0-9]+", domain):
        return None
    if match == "existing" and domain not in tax["domains"]:
        return None
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", suggested) or not suggested.startswith(f"{domain}-"):
        suggested = f"{domain}-{name}"
    return {
        "match": match,
        "domain": domain,
        "suggested_name": suggested,
        "new_domain_desc": str(data.get("new_domain_desc") or "").strip(),
        "reason": str(data.get("reason") or "").strip(),
    }


def add_domain_to_taxonomy(domain: str, desc: str) -> None:
    tax_path = ROOT / "taxonomy.yaml"
    lines = tax_path.read_text(encoding="utf-8").splitlines(keepends=True)
    in_domains = False
    insert_idx = len(lines)
    for i, line in enumerate(lines):
        if line.startswith("domains:"):
            in_domains = True
            continue
        if in_domains and line.strip() and not line.startswith((" ", "\t", "#")):
            insert_idx = i
            while insert_idx > 0 and not lines[insert_idx - 1].strip():
                insert_idx -= 1
            break
    clean_desc = desc.replace("\n", " ").strip()
    lines.insert(insert_idx, f"  {domain}: {clean_desc}\n")
    tax_path.write_text("".join(lines), encoding="utf-8")


def resolve_unknown_domain(name: str, args, cfg: dict, tax: dict) -> tuple[str, str, dict]:
    import yaml
    domain = name.split("-")[0]
    agent = getattr(args, "agent", None) or detect_ai(cfg)
    if not agent:
        sys.exit(
            f"Nama harus <domain>-<subjek> kebab-case. Domain tersedia: {', '.join(tax['domains'])}\n"
            "(AI CLI tidak ditemukan untuk saran otomatis; lihat docs/DOMAINS.md)"
        )
    print(f"Domain '{domain}' tidak ada di taxonomy.yaml. Meminta saran {agent}...", flush=True)
    desc = getattr(args, "description", None) or getattr(args, "ai", None) or ""
    suggestion = suggest_domain_with_ai(name, desc, tax, agent, cfg)
    if not suggestion:
        sys.exit(
            f"Nama harus <domain>-<subjek> kebab-case. Domain tersedia: {', '.join(tax['domains'])}\n"
            f"(Gagal mendapat saran dari {agent}; lihat docs/DOMAINS.md)"
        )
    rec_domain = suggestion["domain"]
    rec_name = suggestion["suggested_name"]
    if suggestion["match"] == "existing":
        print(f"Saran AI ({agent}): masuk ke domain '{rec_domain}' -> '{rec_name}'")
        if suggestion["reason"]:
            print(f"Alasan: {suggestion['reason']}")
        if args.dry_run:
            print(f"[dry-run] akan memakai nama '{rec_name}' (domain '{rec_domain}')")
            return rec_name, rec_domain, tax
        if sys.stdin.isatty() and not args.yes:
            ans = input(f"Gunakan nama '{rec_name}'? [Y/n] ").strip().lower()
            if ans not in ("", "y", "ya", "yes"):
                sys.exit("Dibatalkan. Pilih salah satu domain di taxonomy.yaml (lihat docs/DOMAINS.md).")
            return rec_name, rec_domain, tax
        if args.yes:
            return rec_name, rec_domain, tax
        sys.exit(f"Jalankan ulang: skill new {rec_name}")

    rec_desc = suggestion["new_domain_desc"] or f"Skill untuk domain {rec_domain}"
    print(f"Saran AI ({agent}): belum ada domain yang cocok. Usulan domain baru:")
    print(f"  {rec_domain}: {rec_desc}")
    print(f"  Nama skill: {rec_name}")
    if suggestion["reason"]:
        print(f"Alasan: {suggestion['reason']}")
    if args.dry_run:
        print(f"[dry-run] akan meminta persetujuan menambah domain '{rec_domain}' ke taxonomy.yaml lalu membuat '{rec_name}'")
        return rec_name, rec_domain, tax
    if not confirm(f"Tambahkan domain baru '{rec_domain}' ke taxonomy.yaml?", args.yes):
        sys.exit("Dibatalkan. Pilih salah satu domain di taxonomy.yaml (lihat docs/DOMAINS.md).")
    add_domain_to_taxonomy(rec_domain, rec_desc)
    print(f"Ditambahkan ke taxonomy.yaml: {rec_domain}: {rec_desc}")
    tax = yaml.safe_load((ROOT / "taxonomy.yaml").read_text(encoding="utf-8"))
    return rec_name, rec_domain, tax


def add_role_to_taxonomy(role: str) -> None:
    tax_path = ROOT / "taxonomy.yaml"
    lines = tax_path.read_text(encoding="utf-8").splitlines(keepends=True)
    in_roles = False
    insert_idx = len(lines)
    for i, line in enumerate(lines):
        if line.startswith("roles:"):
            in_roles = True
            continue
        if in_roles and line.strip() and not line.startswith((" ", "\t", "#")):
            insert_idx = i
            while insert_idx > 0 and not lines[insert_idx - 1].strip():
                insert_idx -= 1
            break
    lines.insert(insert_idx, f"  - {role}\n")
    tax_path.write_text("".join(lines), encoding="utf-8")


def _closest_role(role: str, valid_roles: list[str]) -> str | None:
    import difflib
    for vr in valid_roles:
        if role in vr or vr in role:
            return vr
    matches = difflib.get_close_matches(role, valid_roles, n=1, cutoff=0.45)
    return matches[0] if matches else None


def resolve_unknown_roles(name: str, yes: bool = False) -> None:
    import yaml
    skill_md = ROOT / "skills" / name / "SKILL.md"
    if not skill_md.is_file():
        return
    text = skill_md.read_text(encoding="utf-8")
    m = re.match(r"^---\r?\n([\s\S]*?)\r?\n---", text)
    if not m:
        return
    fm = yaml.safe_load(m.group(1)) or {}
    raw_roles = str((fm.get("metadata") or {}).get("roles") or "")
    roles = [r.strip() for r in raw_roles.split(",") if r.strip()]
    if not roles:
        return
    tax = yaml.safe_load((ROOT / "taxonomy.yaml").read_text(encoding="utf-8"))
    valid_roles = list(tax.get("roles") or [])
    unknown = [r for r in roles if r not in valid_roles]
    if not unknown:
        return
    if not sys.stdin.isatty() or yes:
        for r in unknown:
            c = _closest_role(r, valid_roles)
            hint = f" (terdekat: '{c}')" if c else ""
            print(f"INFO  role '{r}' belum ada di taxonomy.yaml{hint}.")
        return
    updated_roles = list(roles)
    changed_skill = False
    for r in unknown:
        c = _closest_role(r, valid_roles)
        print(f"\nRole '{r}' pada {name} belum ada di taxonomy.yaml.")
        if c:
            print(f"  [1] Ganti '{r}' -> '{c}' (sudah ada di taxonomy.yaml)")
            print(f"  [2] Tambahkan '{r}' ke taxonomy.yaml")
            print(f"  [3] Biarkan sebagai warning")
            choice = input("Pilih [1/2/3, default 1]: ").strip() or "1"
        else:
            print(f"  [1] Tambahkan '{r}' ke taxonomy.yaml")
            print(f"  [2] Biarkan sebagai warning")
            raw_choice = input("Pilih [1/2, default 2]: ").strip() or "2"
            choice = "2" if raw_choice == "1" else "3"
        if choice == "1" and c:
            updated_roles = [c if x == r else x for x in updated_roles]
            # deduplicate preserving order
            updated_roles = list(dict.fromkeys(updated_roles))
            changed_skill = True
        elif choice == "2":
            if re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", r):
                add_role_to_taxonomy(r)
                valid_roles.append(r)
                print(f"Ditambahkan ke taxonomy.yaml: - {r}")
            else:
                print(f"WARN  '{r}' tidak valid (harus kebab-case); dilewati.")
    if changed_skill:
        new_roles_str = ", ".join(updated_roles)
        new_text = re.sub(
            r"(^\s*roles:\s*)([\"']?).*?\2(\s*$)",
            rf'\g<1>"{new_roles_str}"\g<3>',
            text,
            count=1,
            flags=re.MULTILINE,
        )
        skill_md.write_text(new_text, encoding="utf-8")
        print(f"Diperbarui roles di skills/{name}/SKILL.md -> \"{new_roles_str}\"")


def _parse_import_source(raw_text: str) -> tuple[dict, str, str | None]:
    """Parse frontmatter YAML dari file SKILL.md sumber. Kembalikan (fm, body, yaml_error)."""
    import yaml
    m = re.match(r"^---\r?\n([\s\S]*?)\r?\n---\r?\n?([\s\S]*)$", raw_text)
    if not m:
        return {}, raw_text, "Frontmatter YAML (--- ... ---) tidak ditemukan."
    fm_raw, body = m.group(1), m.group(2)
    try:
        fm = yaml.safe_load(fm_raw)
        if not isinstance(fm, dict):
            return {}, body, "Frontmatter YAML harus berupa mapping key-value."
        return fm, body, None
    except yaml.YAMLError as exc:
        # Fallback: coba ambil name & description secara regex bila YAML rusak agar AI bisa memperbaikinya
        fallback: dict = {}
        nm = re.search(r"(?m)^\s*name:\s*([\"']?)([^\n\"']+)\1\s*$", fm_raw)
        if nm:
            fallback["name"] = nm.group(2).strip()
        dm = re.search(r"(?m)^\s*description:\s*([\"']?)([^\n\"']+)\1\s*$", fm_raw)
        if dm:
            fallback["description"] = dm.group(2).strip()
        return fallback, body, f"Sintaks YAML frontmatter bermasalah: {exc}"


def _rewrite_name_and_domain(text: str, name: str, domain: str) -> str:
    """Perbarui field name dan metadata.domain di frontmatter tanpa merusak isi lain."""
    m = re.match(r"^(---\r?\n)([\s\S]*?)(\r?\n---\r?\n?[\s\S]*)$", text)
    if not m:
        return text
    prefix, fm_raw, suffix = m.group(1), m.group(2), m.group(3)
    fm_raw, n_name = re.subn(
        r"(?m)^([ \t]*name:[ \t]*)([\"']?).*?\2([ \t]*)$",
        rf"\g<1>{name}\g<3>",
        fm_raw,
        count=1,
    )
    if n_name == 0:
        fm_raw = f"name: {name}\n" + fm_raw
    fm_raw, _ = re.subn(
        r"(?m)^([ \t]+domain:[ \t]*)([\"']?).*?\2([ \t]*)$",
        rf"\g<1>{domain}\g<3>",
        fm_raw,
        count=1,
    )
    return prefix + fm_raw + suffix


def _import_ai_prompt(name: str, issues: list[str], tax: dict) -> str:
    domains_str = ", ".join(tax.get("domains") or [])
    types_str = ", ".join(tax.get("types") or [])
    phases_str = ", ".join(tax.get("phases") or [])
    statuses_str = ", ".join(tax.get("statuses") or [])
    roles_str = ", ".join(tax.get("roles") or [])
    issues_block = ""
    if issues:
        issues_block = "Temuan validasi awal yang wajib diperbaiki:\n" + "\n".join(f"- {x}" for x in issues) + "\n\n"
    return (
        f"File skill baru saja di-import ke skills/{name}/SKILL.md.\n"
        "Tugasmu: validasi menyeluruh dan koreksi langsung file tersebut bila ada kesalahan "
        "(domain, metadata, sintaks YAML/Markdown, konvensi repo) tanpa mengubah maksud utamanya.\n\n"
        f"{issues_block}"
        "Aturan yang wajib dipenuhi (baca AGENTS.md, CONVENTIONS.md, dan taxonomy.yaml):\n"
        f"- name harus sama dengan nama folder '{name}', kebab-case, max 64 karakter.\n"
        f"- metadata.domain harus cocok dengan prefix '{name.split('-')[0]}' dan ada di taxonomy.yaml ({domains_str}).\n"
        f"- metadata.type harus salah satu dari: {types_str}.\n"
        f"- metadata.phase harus salah satu dari: {phases_str}.\n"
        f"- metadata.status harus salah satu dari: {statuses_str}.\n"
        f"- metadata.roles harus dipilih HANYA dari daftar taxonomy.yaml: {roles_str} (ganti role tidak dikenal ke yang paling dekat).\n"
        "- Semua nilai di metadata bertipe string; metadata.version format SemVer (mis. \"1.0.0\"); metadata.last-reviewed format YYYY-MM-DD.\n"
        "- Field wajib di metadata: version, status, domain, type, phase, roles, tags, inputs, outputs, dependencies, limitations, example, last-reviewed.\n"
        "- description <= 1024 karakter, tanpa '<' atau '>', jelas memuat apa + kapan dipakai + kapan tidak.\n"
        "- Top-level frontmatter hanya key portabel (name, description, license, compatibility, metadata, allowed-tools).\n"
        "- Isi Bahasa Indonesia dengan istilah teknis tetap Inggris, bebas nama organisasi/orang/project atau path lokal.\n"
        "- Jika body >= 500 baris, pindahkan detail ke skills/" + name + "/references/.\n"
        "- Perbaiki sintaks YAML atau Markdown yang rusak jika ada.\n"
        "- Setelah mengedit, jalankan: python scripts/skills_catalog.py validate dan "
        f"python scripts/skills_check.py content skills/{name}; pastikan tidak ada error maupun temuan HIGH/MEDIUM.\n"
        "- Akhiri dengan ringkasan koreksi yang dilakukan."
    )


def _print_import_next_steps(name: str) -> None:
    """Tampilkan ringkasan proses lanjutan yang belum selesai setelah import."""
    import yaml
    d = ROOT / "skills" / name
    errors, warnings = _collect_skill_issues(name)
    evals_dir = d / "evals"
    has_evals = evals_dir.is_dir() and any((p / "prompt.md").is_file() for p in evals_dir.iterdir() if p.is_dir())

    status = ""
    skill_md = d / "SKILL.md"
    if skill_md.is_file():
        m = re.match(r"^---\r?\n([\s\S]*?)\r?\n---", skill_md.read_text(encoding="utf-8"))
        if m:
            try:
                fm = yaml.safe_load(m.group(1)) or {}
                status = str((fm.get("metadata") or {}).get("status") or "").strip()
            except yaml.YAMLError:
                pass

    summary_state = "belum"
    try:
        import skill_summary as ss
        summary_state = ss.state(name)
    except ImportError:
        pass

    print(f"\n=== Status & Proses Berikutnya untuk '{name}' ===")
    if errors:
        print(f"  [ ] Perbaiki {len(errors)} error validasi: skill verify {name} --fix  atau  skill edit {name}")
    else:
        print("  [x] Validasi format & keamanan konten lulus")

    if has_evals:
        print(f"  [x] Test case evals/ tersedia (jalankan uji: skill eval {name})")
    else:
        print(f"  [ ] Belum ada test case di skills/{name}/evals/<kasus>/ (tambah lalu jalankan: skill eval {name})")

    if status == "active":
        print("  [x] Status skill sudah 'active'")
    elif has_evals:
        print(f"  [ ] Aktifkan skill: skill eval {name} && skill activate {name}")
    else:
        print(f"  [ ] Aktifkan skill: skill activate {name} --force  (atau tambah evals/ dulu)")

    if summary_state == "ada":
        print(f"  [x] Ringkasan non-teknis summaries/{name}.md sudah ada")
    else:
        print(f"  [ ] Ringkasan non-teknis {summary_state}: skill summarize {name}")

    print("  [ ] Perbarui katalog & pasang ke AI agent: skill sync  (atau hanya katalog: skill build)")


def cmd_import(args, cfg) -> int:
    import yaml
    src = Path(args.file).expanduser()
    if src.is_dir():
        src = src / "SKILL.md"
    if not src.is_file():
        sys.exit(f"File tidak ditemukan: {args.file}")

    raw_text = src.read_text(encoding="utf-8")
    fm, _body, yaml_err = _parse_import_source(raw_text)
    agent = None if args.no_ai else (args.agent or detect_ai(cfg))

    if yaml_err and not agent and not args.name:
        sys.exit(f"{yaml_err}\n(AI CLI tidak tersedia untuk memperbaiki otomatis; perbaiki manual atau gunakan --name.)")

    raw_name = args.name or fm.get("name") or ""
    name = str(raw_name).strip().lower()
    if not name:
        sys.exit("Header 'name' tidak ditemukan di frontmatter. Gunakan --name <nama> untuk menentukannya.")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) or len(name) > 64:
        sys.exit(f"Nama skill '{name}' harus kebab-case huruf kecil/angka (max 64 karakter).")

    tax = yaml.safe_load((ROOT / "taxonomy.yaml").read_text(encoding="utf-8"))
    domain = name.split("-")[0]
    orig_name = name
    if domain not in tax["domains"]:
        # Beri konteks deskripsi dari frontmatter agar saran domain AI akurat
        if not getattr(args, "description", None) and fm.get("description"):
            args.description = str(fm["description"])
        name, domain, tax = resolve_unknown_domain(name, args, cfg, tax)

    dest_dir = ROOT / "skills" / name
    dest_file = dest_dir / "SKILL.md"
    if dest_dir.exists() and not args.force:
        if args.dry_run:
            print(f"WARN  skills/{name} sudah ada (akan butuh konfirmasi atau --force untuk menimpa).")
        elif not confirm(f"skills/{name} sudah ada. Timpa dengan file import?", args.yes):
            return 1

    content = raw_text
    if name != str(fm.get("name") or "").strip() or name != orig_name:
        content = _rewrite_name_and_domain(content, name, domain)

    if args.dry_run:
        print(f"[dry-run] sumber : {src}")
        print(f"[dry-run] tujuan : skills/{name}/SKILL.md")
        if yaml_err:
            print(f"[dry-run] catatan: {yaml_err}")
        if agent:
            print(f"[dry-run] AI ({agent}) akan memvalidasi & mengoreksi skills/{name}/SKILL.md terhadap taxonomy & konvensi.")
        else:
            print("[dry-run] AI CLI tidak tersedia / --no-ai; hanya validasi lokal setelah salin.")
        return 0

    dest_dir.mkdir(parents=True, exist_ok=True)
    dest_file.write_text(content, encoding="utf-8")
    src_refs = src.parent / "references"
    if Path(args.file).expanduser().is_dir() and src_refs.is_dir() and not (dest_dir / "references").exists():
        shutil.copytree(src_refs, dest_dir / "references")
    print(f"Diimpor ke skills/{name}/SKILL.md.")

    errors, warnings = ([yaml_err] if yaml_err else []), []
    if not yaml_err:
        errors, warnings = _collect_skill_issues(name)
    for e in errors:
        print(f"  ERROR  {e}")
    for w in warnings:
        print(f"  WARN   {w}")

    if agent:
        all_issues = errors + [w for w in warnings if "evals/" not in w and "summaries/" not in w]
        prompt = _import_ai_prompt(name, all_issues, tax)
        cmd = ai_command_for(agent, cfg, prompt)
        print(f"\nMemvalidasi & mengoreksi dengan AI ({agent})...", flush=True)
        rc = run(cmd)
        print("\nValidasi ulang setelah pemeriksaan AI:")
        val_rc = validate_skill(name)
        _print_import_next_steps(name)
        return rc or val_rc

    if not args.no_ai:
        print("\nINFO  AI CLI tidak ditemukan (claude/codex/gemini/agy); melanjutkan validasi lokal.")
    val_rc = validate_skill(name)
    _print_import_next_steps(name)
    return val_rc


def _semver_tuple(v: str) -> tuple[int, int, int]:
    m = re.match(r"^\s*(\d+)\.(\d+)\.(\d+)", str(v or ""))
    return (int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else (0, 0, 0)


def _set_meta_value(text: str, key: str, value: str, quote: bool = True) -> str:
    """Ganti nilai metadata.<key> di frontmatter (baris berindentasi) tanpa menyentuh bagian lain."""
    val = f'"{value}"' if quote else value
    new_text, n = re.subn(
        rf"(?m)^([ \t]+{re.escape(key)}:[ \t]*)([\"']?).*?\2([ \t]*)$", rf"\g<1>{val}\g<3>", text, count=1)
    return new_text if n else text


def cmd_update(args, cfg) -> int:
    """Perbarui skill yang sudah ada dari file SKILL.md (atau folder skill): diff, backup, naik versi, validasi."""
    import difflib
    name = args.name
    d = skill_dir(name)
    dest = d / "SKILL.md"
    src = Path(args.file).expanduser()
    is_dir_src = src.is_dir()
    if is_dir_src:
        src = src / "SKILL.md"
    if not src.is_file():
        sys.exit(f"File tidak ditemukan: {args.file}")

    old_text = dest.read_text(encoding="utf-8")
    new_text = src.read_text(encoding="utf-8")
    if new_text.replace("\r\n", "\n") == old_text.replace("\r\n", "\n"):
        print(f"Tidak ada perubahan: skills/{name}/SKILL.md sudah sama dengan file sumber.")
        return 0
    old_fm, _, _ = _parse_import_source(old_text)
    new_fm, _, yaml_err = _parse_import_source(new_text)
    old_meta, new_meta = old_fm.get("metadata") or {}, new_fm.get("metadata") or {}

    src_name = str(new_fm.get("name") or "").strip()
    if src_name and src_name != name:
        sys.exit(f"Nama di file sumber ('{src_name}') berbeda dengan skill target '{name}'. "
                 f"Untuk skill baru pakai: skill import {args.file}")
    if src_name != name:
        new_text = _rewrite_name_and_domain(new_text, name, name.split("-")[0])

    # status tidak diturunkan oleh file sumber; versi harus naik
    old_status = str(old_meta.get("status") or "draft").strip()
    new_text = _set_meta_value(new_text, "status", old_status, quote=False)
    old_ver, new_ver = str(old_meta.get("version") or "0.0.0"), str(new_meta.get("version") or "0.0.0")
    bumped = ""
    if _semver_tuple(new_ver) <= _semver_tuple(old_ver):
        a, b, c = _semver_tuple(old_ver)
        bumped = f"{a}.{b}.{c + 1}"
        new_text = _set_meta_value(new_text, "version", bumped)
    new_text = _set_meta_value(new_text, "last-reviewed", dt.date.today().isoformat())

    diff = list(difflib.unified_diff(old_text.splitlines(), new_text.splitlines(), "lama", "baru", lineterm="", n=1))
    added = sum(1 for x in diff if x.startswith("+") and not x.startswith("+++"))
    removed = sum(1 for x in diff if x.startswith("-") and not x.startswith("---"))
    if not diff:
        print(f"Tidak ada perubahan: skills/{name}/SKILL.md sudah sama dengan file sumber.")
        return 0
    print(f"=== Perubahan untuk '{name}': +{added} / -{removed} baris ===")
    print("\n".join(diff[:60]) + (f"\n... ({len(diff) - 60} baris diff lagi)" if len(diff) > 60 else ""))
    print(f"\nVersi : {old_ver} -> {bumped or new_ver}" + (" (dinaikkan otomatis karena versi sumber tidak lebih baru)" if bumped else ""))
    print(f"Status: {old_status} (dipertahankan)")
    if yaml_err:
        print(f"WARN  {yaml_err}")

    if args.dry_run:
        print("\n[dry-run] tidak ada file yang diubah.")
        return 0
    if not confirm(f"\nTimpa skills/{name}/SKILL.md dengan versi baru?", args.yes):
        return 1

    backup = ROOT / "backups" / "skill-update" / f"{name}-{dt.datetime.now():%Y%m%d-%H%M%S}"
    backup.mkdir(parents=True, exist_ok=True)
    shutil.copy2(dest, backup / "SKILL.md")
    dest.write_text(new_text, encoding="utf-8")
    src_refs = src.parent / "references"
    if is_dir_src and src_refs.is_dir():
        shutil.copytree(src_refs, d / "references", dirs_exist_ok=True)
    print(f"\nDiperbarui skills/{name}/SKILL.md (cadangan lama: {backup.relative_to(ROOT).as_posix()}/SKILL.md)")

    errors, warnings = _collect_skill_issues(name)
    for e in errors:
        print(f"  ERROR  {e}")
    for w in warnings:
        print(f"  WARN   {w}")
    agent = None if args.no_ai else (args.agent or detect_ai(cfg))
    if agent and errors:
        import yaml
        tax = yaml.safe_load((ROOT / "taxonomy.yaml").read_text(encoding="utf-8"))
        print(f"\nMengoreksi {len(errors)} error dengan AI ({agent})...", flush=True)
        run(ai_command_for(agent, cfg, _import_ai_prompt(name, errors, tax)))
    rc = validate_skill(name)
    _print_import_next_steps(name)
    print(f"  [ ] Batalkan bila salah: salin kembali {backup.relative_to(ROOT).as_posix()}/SKILL.md ke skills/{name}/SKILL.md")
    return rc


def cmd_version(args, _cfg) -> int:
    """Teruskan ke scripts/skills_version.py (status | bump | release)."""
    rest = list(args.rest) or ["status"]
    return script("skills_version.py", *rest)


def cmd_new(args, cfg) -> int:
    name = args.name
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name):
        sys.exit("Nama skill harus kebab-case huruf kecil/angka (contoh: media-editorial-writing).")
    import yaml
    tax = yaml.safe_load((ROOT / "taxonomy.yaml").read_text(encoding="utf-8"))
    domain = name.split("-")[0]
    if domain not in tax["domains"]:
        name, domain, tax = resolve_unknown_domain(name, args, cfg, tax)
    d = ROOT / "skills" / name
    if d.exists():
        sys.exit(f"skills/{name} sudah ada. Pakai: skill edit {name}")
    ask = lambda q, default: (input(f"{q} [{default}]: ").strip() or default) if sys.stdin.isatty() and not args.yes else default
    values = {
        "name": name, "domain": domain, "title": name.replace("-", " ").title(), "today": dt.date.today().isoformat(),
        "description": args.description or ask("Description (apa + kapan dipakai + kapan tidak)", "TODO: apa yang dilakukan, kapan dipakai, kapan tidak"),
        "type": ask(f"Type {list(tax['types'])}", "knowledge" if domain == "stack" else "process"),
        "phase": ask(f"Phase {list(tax['phases'])}", "any"),
        "roles": ask("Roles (pisah koma)", "developer"),
        "tags": ask("Tags (pisah koma)", domain),
    }
    if args.dry_run:
        print(f"[dry-run] akan membuat skills/{name}/SKILL.md (status draft) dan references/")
        return 0
    (d / "references").mkdir(parents=True)
    (d / "SKILL.md").write_text(TEMPLATE.format(**values), encoding="utf-8")
    print(f"Dibuat skills/{name}/SKILL.md (status draft).")
    if args.ai:
        args.instruction = [f"Tulis isi lengkap skill ini dari deskripsi berikut: {args.ai}"]
        return cmd_ai(args, cfg)
    resolve_unknown_roles(name, yes=args.yes)
    print(f"Lanjut: skill edit {name}  atau  skill ai {name} \"isi skill ini untuk ...\"")
    return 0


def find_editor(cfg) -> list[str]:
    ed = cfg.get("editor", "auto")
    if ed != "auto":
        return shlex.split(ed)
    if os.environ.get("EDITOR"):
        return shlex.split(os.environ["EDITOR"])
    if shutil.which("code"):
        return ["code", "--wait"]
    return ["notepad"] if os.name == "nt" else ["nano" if shutil.which("nano") else "vi"]


def validate_skill(name: str) -> int:
    resolve_unknown_roles(name)
    rc = script("skills_catalog.py", "validate")
    rc |= script("skills_check.py", "content", str(ROOT / "skills" / name))
    try:
        import skill_summary as ss
        if ss.state(name) != "ada":
            print(f"\nINFO  ringkasan bahasa sederhana {ss.state(name)}: jalankan  skill summarize {name}")
    except ImportError:
        pass
    if shutil.which("git"):
        run(["git", "status", "--short", "--", f"skills/{name}"])
    return rc


def _collect_skill_issues(name: str) -> tuple[list[str], list[str]]:
    import yaml
    errors: list[str] = []
    warnings: list[str] = []

    # 1. Validasi katalog (termasuk frontmatter & taxonomy)
    r_val = subprocess.run(
        [PY, str(SCRIPTS / "skills_catalog.py"), "validate"],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    for line in (r_val.stdout + "\n" + r_val.stderr).splitlines():
        s = line.strip()
        if not s:
            continue
        if s.startswith("ERROR") and (name in s or r_val.returncode != 0):
            errors.append(s)
        elif s.startswith("WARN") and f"{name}:" in s:
            warnings.append(s)
    if r_val.returncode != 0 and not errors:
        errors.append(f"skills_catalog.py validate gagal (exit {r_val.returncode})")

    # 2. Pemeriksaan konten & keamanan
    r_chk = subprocess.run(
        [PY, str(SCRIPTS / "skills_check.py"), "content", str(ROOT / "skills" / name)],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    for line in (r_chk.stdout + "\n" + r_chk.stderr).splitlines():
        s = line.strip()
        if re.match(r"^(HIGH|MEDIUM)\s+(?!0\b)", s):
            errors.append(f"skills_check: {s}")
    if r_chk.returncode != 0 and not any(e.startswith("skills_check:") for e in errors):
        errors.append(f"skills_check.py menemukan temuan (exit {r_chk.returncode})")

    # 3. Kelengkapan SKILL.md, evals/, dan ringkasan
    d = ROOT / "skills" / name
    text = (d / "SKILL.md").read_text(encoding="utf-8")
    lines = text.splitlines()
    if len(lines) >= 500:
        errors.append(f"SKILL.md terlalu panjang ({len(lines)} baris; batas < 500 baris, pindahkan detail ke references/)")

    m = re.match(r"^---\r?\n([\s\S]*?)\r?\n---\r?\n?([\s\S]*)$", text)
    if not m:
        errors.append("Frontmatter YAML tidak ditemukan atau tidak valid")
    else:
        fm = yaml.safe_load(m.group(1)) or {}
        meta = fm.get("metadata") or {}
        desc = str(fm.get("description") or "")
        if "TODO" in desc:
            errors.append("Frontmatter 'description' masih berisi TODO")
        for key in ("inputs", "outputs", "dependencies", "limitations", "example"):
            val = str(meta.get(key) or "").strip()
            if not val or "TODO" in val:
                errors.append(f"metadata.{key} masih kosong atau berisi TODO")
        body = m.group(2)
        if re.search(r"(?m)^-\s*\[\s*\]\s*TODO\b|^TODO[:\s]*$", body):
            errors.append("Isi SKILL.md masih mengandung TODO")
    evals_dir = d / "evals"
    has_evals = evals_dir.is_dir() and any(p.is_dir() for p in evals_dir.iterdir())
    eval_passed = False
    if has_evals:
        last_run = evals_dir / "last-run.json"
        if last_run.is_file():
            try:
                lr = json.loads(last_run.read_text(encoding="utf-8"))
                eval_passed = lr.get("total") and lr.get("passed") == lr.get("total")
            except ValueError:
                pass
    else:
        warnings.append("Belum ada test case di evals/<kasus>/")

    if m and str((yaml.safe_load(m.group(1)) or {}).get("metadata", {}).get("status") or "").strip() == "draft":
        if eval_passed:
            warnings.append(f"Status masih 'draft' (eval sudah lulus). Jalankan: skill activate {name}")
        elif has_evals:
            warnings.append(f"Status masih 'draft'. Jalankan: skill eval {name} && skill activate {name}  (atau paksa: skill activate {name} --force)")
        else:
            warnings.append(f"Status masih 'draft' (belum terpasang ke AI agent). Jalankan: skill activate {name} --force  (atau tambah evals/ lalu: skill eval {name})")

    try:
        import skill_summary as ss
        st = ss.state(name)
        if st != "ada":
            warnings.append(f"Ringkasan summaries/{name}.md {st} (jalankan: skill summarize {name})")
    except ImportError:
        pass

    return errors, warnings


def cmd_verify(args, cfg) -> int:
    name = args.name
    skill_dir(name)
    errors, warnings = _collect_skill_issues(name)
    print(f"=== Verifikasi: {name} ===")
    for e in errors:
        print(f"  ERROR  {e}")
    for w in warnings:
        print(f"  WARN   {w}")
    if not errors and not warnings:
        print(f"OK  Skill '{name}' sudah valid dan lengkap.")
        return 0

    fixable = errors + [w for w in warnings if "evals/" in w or "role '" in w or "TODO" in w]
    if not fixable:
        print(f"\nValidasi format selesai (0 error). Ikuti perintah pada WARN di atas.")
        return 0

    agent = getattr(args, "agent", None) or detect_ai(cfg)
    issues_text = "\n".join(f"- {x}" for x in fixable)
    if args.dry_run:
        print(f"\n[dry-run] agen: {agent or 'tidak ada AI CLI'}")
        print(f"[dry-run] masalah yang akan diminta diperbaiki:\n{issues_text}")
        return 1 if errors else 0

    if not agent:
        print("\nAI CLI tidak ditemukan (claude/codex/gemini). Perbaiki manual dengan: skill edit " + name)
        return 1 if errors else 0

    if not args.fix and not confirm(f"\nDitemukan {len(fixable)} hal yang perlu diperbaiki pada '{name}'. Minta {agent} memperbaikinya?", args.yes):
        return 1 if errors else 0

    args.instruction = [
        f"Perbaiki semua masalah verifikasi pada skill '{name}' berikut ini tanpa mengubah maksud utamanya:\n{issues_text}\n"
        "Pastikan description lengkap (apa + kapan dipakai + kapan tidak), metadata (inputs, outputs, dependencies, "
        "limitations, example, roles dari taxonomy.yaml) terisi tanpa TODO, tidak ada TODO di body, dan tambahkan minimal "
        "1 test case eval di evals/<kasus>/ jika belum ada."
    ]
    rc = cmd_ai(args, cfg)
    if rc != 0:
        return rc
    print("\nVerifikasi ulang setelah perbaikan AI:")
    errors2, warnings2 = _collect_skill_issues(name)
    for e in errors2:
        print(f"  ERROR  {e}")
    for w in warnings2:
        print(f"  WARN   {w}")
    if not errors2 and not warnings2:
        print(f"OK  Skill '{name}' sekarang sudah valid dan lengkap.")
    return 1 if errors2 else 0


def cmd_activate(args, _cfg) -> int:
    import yaml
    name = args.name
    d = skill_dir(name)
    skill_md = d / "SKILL.md"
    text = skill_md.read_text(encoding="utf-8")
    m = re.match(r"^---\r?\n([\s\S]*?)\r?\n---", text)
    if not m:
        sys.exit(f"Frontmatter YAML pada skills/{name}/SKILL.md tidak valid.")
    fm = yaml.safe_load(m.group(1)) or {}
    status = str((fm.get("metadata") or {}).get("status") or "").strip()
    if status == "active":
        print(f"Skill '{name}' sudah berstatus 'active'.")
        return 0
    errors, warnings = _collect_skill_issues(name)
    if errors:
        print(f"Skill '{name}' belum bisa diaktifkan karena masih ada error:")
        for e in errors:
            print(f"  ERROR  {e}")
        print(f"Perbaiki dulu dengan: skill verify {name}")
        return 1
    no_eval = any("evals/" in w for w in warnings)
    if no_eval and not args.force:
        if not confirm(f"Skill '{name}' belum punya test case di evals/. Tetap aktifkan?", args.yes):
            print(f"Tambahkan eval dulu atau jalankan: skill activate {name} --force")
            return 1
    if args.dry_run:
        print(f"[dry-run] akan mengubah status '{status or 'kosong'}' -> 'active' pada skills/{name}/SKILL.md")
        return 0
    new_text, n = re.subn(
        r"(^\s*status:\s*)(\S+)(\s*$)",
        r"\g<1>active\g<3>",
        text,
        count=1,
        flags=re.MULTILINE,
    )
    if n == 0:
        sys.exit(f"Field 'metadata.status' tidak ditemukan di skills/{name}/SKILL.md.")
    today = dt.date.today().isoformat()
    new_text = re.sub(
        r"(^\s*last-reviewed:\s*)([\"']?).*?\2(\s*$)",
        rf'\g<1>"{today}"\g<3>',
        new_text,
        count=1,
        flags=re.MULTILINE,
    )
    skill_md.write_text(new_text, encoding="utf-8")
    print(f"Status skills/{name}/SKILL.md dinaikkan: {status or 'draft'} -> active.")
    return validate_skill(name)


def _list_draft_skills() -> list[dict]:
    import yaml
    drafts = []
    skills_root = ROOT / "skills"
    if not skills_root.is_dir():
        return drafts
    for d in sorted(skills_root.iterdir()):
        sm = d / "SKILL.md"
        if not sm.is_file():
            continue
        text = sm.read_text(encoding="utf-8")
        m = re.match(r"^---\r?\n([\s\S]*?)\r?\n---", text)
        if not m:
            continue
        try:
            fm = yaml.safe_load(m.group(1)) or {}
        except yaml.YAMLError:
            continue
        meta = fm.get("metadata") or {}
        if str(meta.get("status") or "").strip() != "draft":
            continue
        ev = d / "evals"
        has_evals = ev.is_dir() and any((p / "prompt.md").is_file() for p in ev.iterdir() if p.is_dir())
        eval_ok = False
        if has_evals and (ev / "last-run.json").is_file():
            try:
                lr = json.loads((ev / "last-run.json").read_text(encoding="utf-8"))
                eval_ok = bool(lr.get("total")) and lr.get("passed") == lr.get("total")
            except ValueError:
                pass
        drafts.append({"name": d.name, "domain": str(meta.get("domain") or ""), "has_evals": has_evals, "eval_ok": eval_ok})
    return drafts


def cmd_drafts(args, cfg) -> int:
    """List, verifikasi, dan aktifkan skill berstatus draft."""
    action = getattr(args, "action", "list") or "list"
    drafts = _list_draft_skills()
    if not drafts:
        print("Tidak ada skill berstatus 'draft'.")
        return 0

    if action == "list":
        print(f"Ditemukan {len(drafts)} skill berstatus 'draft':")
        for item in drafts:
            name = item["name"]
            errors, _ = _collect_skill_issues(name)
            if errors:
                state = f"{len(errors)} error -> skill verify {name} --fix"
            elif item["eval_ok"]:
                state = f"eval lulus -> skill activate {name}"
            elif item["has_evals"]:
                state = f"ada evals -> skill eval {name} && skill activate {name}"
            else:
                state = f"belum ada evals -> skill activate {name} --force"
            print(f"  {name:32} {state}")
        print("\nVerifikasi semua draft : skill drafts verify [--fix]")
        print("Verifikasi & aktifkan  : skill drafts activate [--fix] [--force]")
        return 0

    rc_all = 0
    activated = 0
    for item in drafts:
        name = item["name"]
        print(f"\n--- [{name}] ---")
        v_args = argparse.Namespace(
            name=name,
            fix=getattr(args, "fix", False),
            agent=getattr(args, "agent", None),
            yes=args.yes,
            dry_run=args.dry_run,
        )
        rc = cmd_verify(v_args, cfg)
        rc_all |= rc
        if action == "activate" and rc == 0:
            a_args = argparse.Namespace(
                name=name,
                force=getattr(args, "force", False),
                yes=args.yes,
                dry_run=args.dry_run,
            )
            if cmd_activate(a_args, cfg) == 0:
                activated += 1

    if action == "activate" and activated > 0 and not args.dry_run:
        print(f"\n{activated} skill diaktifkan. Jalankan 'skill sync' untuk memperbarui katalog & memasang ke AI agent.")
    return rc_all


def cmd_edit(args, cfg) -> int:
    d = skill_dir(args.name)
    run(find_editor(cfg) + [str(d / "SKILL.md")])
    print("\nValidasi setelah edit:")
    return validate_skill(args.name)


def ai_prompt(name: str, instruction: str) -> str:
    import yaml
    tax = yaml.safe_load((ROOT / "taxonomy.yaml").read_text(encoding="utf-8"))
    roles_str = ", ".join(tax.get("roles") or [])
    return (f"Kamu mengedit skill `{name}` di repo skill ini (folder skills/{name}/).\n"
            f"Instruksi: {instruction}\n\n"
            "Aturan:\n"
            "- Baca AGENTS.md dan CONVENTIONS.md dulu, lalu ikuti (bahasa Indonesia, frontmatter standar, "
            "nama <domain>-<subjek>, metadata dependencies/limitations/example).\n"
            f"- Untuk metadata.roles, pilih HANYA dari daftar taxonomy.yaml: {roles_str}.\n"
            "- Jika skill-creator tersedia, ikuti praktiknya (description yang memicu, progressive disclosure, evals).\n"
            "- Ubah hanya file di skills/" + name + "/ kecuali instruksi meminta lain.\n"
            "- Naikkan metadata.version sesuai SemVer dan perbarui last-reviewed.\n"
            "- Setelah selesai jalankan: python scripts/skills_catalog.py validate dan "
            f"python scripts/skills_check.py content skills/{name}; perbaiki semua error.\n"
            "- Akhiri dengan ringkasan perubahan.")


def cmd_ai(args, cfg) -> int:
    skill_dir(args.name)
    instruction = " ".join(args.instruction)
    agent = args.agent or detect_ai(cfg)
    if not agent:
        sys.exit("Tidak ada AI CLI (claude, codex, gemini). Pasang salah satu atau set ai_command di skill.config.yaml.")
    prompt = ai_prompt(args.name, instruction)
    cmd = ai_command_for(agent, cfg, prompt)
    if args.dry_run:
        print(f"[dry-run] agen: {agent}  model: {cfg.get('ai_model') or 'default CLI'}\n[dry-run] prompt:\n{prompt}")
        return 0
    rc = run(cmd)
    print("\nValidasi hasil AI:")
    return rc or validate_skill(args.name)


def _update_config_value(text: str, key: str, value: str, quote: bool = False) -> str:
    formatted = f'"{value}"' if quote else value
    pattern = rf'(?m)^({re.escape(key)}:[ \t]*)("[^"]*"|\'[^\']*\'|\S*)(.*)$'
    new_text, n = re.subn(pattern, rf"\g<1>{formatted}\g<3>", text, count=1)
    if n > 0:
        return new_text
    sep = "" if not text or text.endswith("\n") else "\n"
    return f"{text}{sep}{key}: {formatted}\n"


def cmd_ai_cli(args, cfg) -> int:
    """Tampilkan daftar AI CLI yang didukung/tersedia atau ganti ai_agent di skill.config.yaml."""
    action = getattr(args, "action", "list") or "list"
    if action == "list":
        configured = str(cfg.get("ai_agent") or "auto")
        active = detect_ai(cfg)
        model = str(cfg.get("ai_model") or "").strip()
        custom_cmd = str(cfg.get("ai_command") or "").strip()
        print("AI CLI yang didukung:")
        for name in AI_COMMANDS:
            path = shutil.which(name)
            status = path if path else "tidak terpasang di PATH"
            mark = "  <-- aktif" if name == active else ""
            state = "OK" if path else "--"
            print(f"  {state}  {name:7}  {status}{mark}")
        print(f"\nKonfigurasi (skill.config.yaml):")
        print(f"  ai_agent   : {configured}" + (f" (terdeteksi: {active})" if configured == "auto" and active else ""))
        eff_model = resolve_ai_model(active, cfg) if active else model
        model_note = ""
        if model and active and not eff_model:
            model_note = f" (milik {_infer_model_agent(model)}; diabaikan untuk {active} -> pakai default CLI)"
        print(f"  ai_model   : {model or '(kosong = default masing-masing CLI)'}{model_note}")
        if custom_cmd:
            print(f"  ai_command : {custom_cmd}")
        print("\nGanti AI aktif: skill ai-cli use <claude|codex|gemini|agy|auto> [--model <id>]")
        print("Atau per perintah: --agent <claude|codex|gemini|agy>")
        return 0

    target = getattr(args, "target", None)
    allowed = ["auto", *AI_COMMANDS.keys()]
    if not target or target not in allowed:
        sys.exit(f"Sebutkan target AI: {', '.join(allowed)} (contoh: skill ai-cli use gemini)")

    if target != "auto" and not shutil.which(target) and not cfg.get("ai_command"):
        print(f"WARN  '{target}' belum ditemukan di PATH mesin ini.")
        if not args.dry_run and not confirm(f"Tetap set ai_agent: {target} di skill.config.yaml?", args.yes):
            return 1

    model_arg = getattr(args, "model", None)
    auto_clear_model = False
    cur_model = str(cfg.get("ai_model") or "").strip()
    if model_arg is None and cur_model:
        owner = _infer_model_agent(cur_model)
        eff_target = detect_ai({**cfg, "ai_agent": target}) if target == "auto" else target
        if owner and eff_target and owner != eff_target:
            auto_clear_model = True

    if args.dry_run:
        print(f"[dry-run] akan mengubah ai_agent -> {target} di {CONFIG_FILE.name}")
        if model_arg is not None:
            print(f"[dry-run] akan mengubah ai_model -> {model_arg or '(kosong/default CLI)'}")
        elif auto_clear_model:
            print(f"[dry-run] ai_model '{cur_model}' milik {_infer_model_agent(cur_model)} akan dikosongkan ke default {target}")
        return 0

    text = CONFIG_FILE.read_text(encoding="utf-8") if CONFIG_FILE.is_file() else ""
    text = _update_config_value(text, "ai_agent", target, quote=False)
    if model_arg is not None:
        text = _update_config_value(text, "ai_model", model_arg.strip(), quote=True)
    elif auto_clear_model:
        text = _update_config_value(text, "ai_model", "", quote=True)
    CONFIG_FILE.write_text(text, encoding="utf-8")

    print(f"OK  ai_agent di {CONFIG_FILE.name} diubah ke '{target}'.")
    if model_arg is not None:
        print(f"OK  ai_model di {CONFIG_FILE.name} diubah ke '{model_arg.strip() or '(default CLI)'}'.")
    elif auto_clear_model:
        print(f"INFO  ai_model '{cur_model}' dikosongkan agar {target} memakai model default-nya.")
    new_cfg = load_config()
    active = detect_ai(new_cfg)
    print(f"AI aktif sekarang: {active or 'tidak ada di PATH'}")
    return 0


def cmd_summarize(args, cfg) -> int:
    """Buat ringkasan bahasa sederhana (summaries/<nama>.md) lewat AI CLI (hanya baca)."""
    import skill_summary as ss
    names = list(args.names)
    if args.all:
        names = [n for n in ss.all_names() if args.force or ss.state(n) != "ada"]
    if not names:
        print("Tidak ada yang perlu dibuat." if args.all else "Sebutkan nama skill atau pakai --all.")
        return 0 if args.all else 2
    for n in names:
        if not ss.skill_path(n):
            sys.exit(f"Skill '{n}' tidak ditemukan di skills/ maupun vendor/.")
    agent = args.agent or detect_ai(cfg)
    if not agent:
        sys.exit("Tidak ada AI CLI (claude, codex, gemini). Pasang salah satu atau set ai_command di skill.config.yaml.")
    model = str(cfg.get("ai_model") or "").strip()
    if args.dry_run:
        print(f"[dry-run] agen: {agent}  model: {model or 'default CLI'}  (hanya baca; menulis summaries/<nama>.md)")
        for n in names:
            print(f"[dry-run] {ss.state(n):6} {n}")
        print(f"[dry-run] {len(names)} skill = {len(names)} panggilan AI berbayar. Contoh prompt:\n{ss.build_prompt(names[0])}")
        return 0
    if not confirm(f"Buat ringkasan sederhana untuk {len(names)} skill ({len(names)} panggilan AI berbayar)?", args.yes):
        return 1
    failed = []
    for i, n in enumerate(names, 1):
        print(f"[{i}/{len(names)}] {n} ...", flush=True)
        cmd = ai_command_for(agent, cfg, ss.build_prompt(n), readonly=True)
        exe = shutil.which(cmd[0])
        if exe:
            cmd = [exe, *cmd[1:]]
        try:
            r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
            if r.returncode != 0:
                raise ValueError((r.stderr or r.stdout).strip()[:300] or f"exit {r.returncode}")
            f = ss.write_summary(n, ss.parse_output(r.stdout), model)
            print(f"  ok  {f.relative_to(ROOT).as_posix()}")
        except (ValueError, OSError, subprocess.TimeoutExpired) as exc:
            print(f"  GAGAL  {exc}")
            failed.append(n)
    print(f"\nSelesai: {len(names) - len(failed)} berhasil, {len(failed)} gagal." + (f" Ulangi: {' '.join(failed)}" if failed else ""))
    return 1 if failed else 0


def cmd_build(_args, _cfg) -> int:
    return script("skills_catalog.py", "build")


def cmd_check(args, _cfg) -> int:
    extra = (["--report", "reports"] if args.report else []) + (["--verbose"] if args.verbose else [])
    return script("skills_check.py", args.mode, *extra)


def cmd_fix(args, cfg) -> int:
    import skills_check as sc
    import yaml
    _, findings = sc.check_install(cfg.get("scope", "user"), ROOT, [])
    outdated = sorted({f["skill"] for f in findings if f["rule"] == "INS-OUTDATED"})
    missing = sorted({f["skill"] for f in findings if f["rule"] == "INS-MISSING"})
    need_tidy = sorted({
        f["skill"] for f in findings
        if f["rule"] in ("INS-LEGACY", "INS-BROKEN-LINK")
        or (f["rule"] == "INS-DUPLICATE" and f["severity"] in ("HIGH", "MEDIUM"))
    })
    low_dup = sum(1 for f in findings if f["rule"] == "INS-DUPLICATE" and f["severity"] == "LOW")

    drafts = []
    for n in missing:
        p = ROOT / "skills" / n / "SKILL.md"
        if p.is_file():
            m = re.match(r"^---\r?\n([\s\S]*?)\r?\n---", p.read_text(encoding="utf-8"))
            if m:
                fm = yaml.safe_load(m.group(1)) or {}
                if str((fm.get("metadata") or {}).get("status") or "").strip() == "draft":
                    drafts.append(n)
    active_missing = [n for n in missing if n not in drafts]

    print("=== Ringkasan Temuan Install ===")
    if outdated:
        print(f"  - {len(outdated)} skill kedaluwarsa ({', '.join(outdated[:5])}) -> perlu 'skill sync'")
    if active_missing:
        print(f"  - {len(active_missing)} skill active belum terpasang ({', '.join(active_missing[:5])}) -> perlu 'skill sync'")
    if drafts:
        print(f"  - {len(drafts)} skill masih 'draft' ({', '.join(drafts[:5])}) -> perlu 'skill activate <nama>' lalu 'skill sync'")
    if need_tidy:
        print(f"  - {len(need_tidy)} skill versi lama/duplikat konflik/link rusak ({', '.join(need_tidy[:5])}) -> perlu 'skill tidy'")
    if low_dup:
        print(f"  - {low_dup} temuan LOW INS-DUPLICATE adalah salinan identik / bawaan aplikasi lain (aman diabaikan).")

    need_sync = bool(outdated or active_missing)
    if not need_sync and not need_tidy:
        if not drafts:
            print("Semua instalasi skill sudah rapi. Tidak ada yang perlu diperbaiki.")
        return 0

    if args.dry_run:
        if need_sync:
            print("\n[dry-run] akan menjalankan: skill sync")
        if need_tidy:
            print("[dry-run] akan menjalankan: skill tidy")
        return 0

    rc = 0
    if need_sync and confirm("\nJalankan 'skill sync' untuk memperbarui/memasang skill?", args.yes):
        rc |= cmd_sync(args, cfg)
    if need_tidy and confirm("\nJalankan 'skill tidy' untuk merapikan versi lama/duplikat?", args.yes):
        tidy_args = argparse.Namespace(
            action="run", batch=None, only=None, name=None, verbose=False, yes=args.yes, dry_run=args.dry_run
        )
        rc |= cmd_tidy(tidy_args, cfg)
    return rc


def install_args(args, cfg) -> list[str]:
    targets = args.target or cfg["targets"]
    out = ["--target", *targets, "--scope", args.scope or cfg["scope"], "--mode", cfg["mode"]]
    if cfg.get("include_vendor"):
        out.append("--include-vendor")
    if cfg.get("prune"):
        out.append("--prune")
    return out


def cmd_install(args, cfg) -> int:
    base = install_args(args, cfg)
    up = skills_repo.upstream_root() if cfg.get("install_upstream") else None
    up_installer = up / "scripts" / "install_skills.py" if up else None
    script("install_skills.py", *base, "--dry-run")
    if up_installer and up_installer.is_file():
        print(f"\n== Upstream: {up.name}")
        run([PY, str(up_installer), *base, "--dry-run"], cwd=up)
    if args.dry_run:
        return 0
    if not confirm("Lanjutkan instalasi sesuai rencana di atas?", args.yes):
        return 1
    rc = script("install_skills.py", *base)
    if up_installer and up_installer.is_file():
        rc |= run([PY, str(up_installer), *base], cwd=up)
    return rc


def cmd_sync(args, cfg) -> int:
    steps = [("Build katalog", ["skills_catalog.py", "build"]),
             ("Cek keamanan & format", ["skills_check.py", "content", "--quiet"]),
             ("Preflight", ["skills_check.py", "preflight"])]
    for title, cmd in steps:
        print(f"\n== {title}")
        if script(*cmd):
            print(f"Berhenti: '{title}' gagal. Perbaiki lalu ulangi.")
            return 1
    print("\n== Instalasi")
    args.target, args.scope = None, None
    return cmd_install(args, cfg)


def cmd_retire(args, _cfg) -> int:
    opts = ["--replaced-by", args.replaced_by] if args.replaced_by else ["--no-replacement"]
    opts += ["--archive"] if args.archive else []
    script("skills_catalog.py", "retire", args.name, *opts, "--dry-run")
    if args.dry_run or not confirm(f"Pensiunkan '{args.name}'?", args.yes):
        return 0
    rc = script("skills_catalog.py", "retire", args.name, *opts)
    return rc or script("skills_catalog.py", "build")


def cmd_restore(args, _cfg) -> int:
    script("skills_catalog.py", "restore", args.name, "--dry-run")
    if args.dry_run or not confirm(f"Pulihkan '{args.name}'?", args.yes):
        return 0
    rc = script("skills_catalog.py", "restore", args.name)
    return rc or script("skills_catalog.py", "build")


def cmd_vendor(args, _cfg) -> int:
    rest = list(args.rest)
    if args.action in ("add", "update") and not args.dry_run:
        script("skills_vendor.py", args.action, *rest, "--dry-run")
        if not confirm("Impor/perbarui skill vendor ini?", args.yes):
            return 1
    return script("skills_vendor.py", args.action, *rest, *(["--dry-run"] if args.dry_run else []))


def cmd_find(args, _cfg) -> int:
    query = " ".join(args.text)
    extra = ["--exact"] if getattr(args, "exact", False) else []
    print("== Katalog lokal")
    rc = script("skills_catalog.py", "search", query, *extra)
    if args.local:
        return rc
    print("\n== Ekosistem (skills.sh)")
    if shutil.which("npx"):
        run(["npx", "--yes", "skills", "find", query])
    else:
        print("npx tidak ada. Cari manual di skills.sh, github.com/anthropics/skills, github.com/openai/skills,")
        print("github.com/vercel-labs/agent-skills, atau registri tessl.io. Lalu: skill vendor add <url-git> --dry-run")
    return 0


def summarize_eval(path: Path):
    """Ringkas keluaran `claude plugin eval --json` (schemaVersion 1). None bila tidak terbaca."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        agg = data["aggregates"]
        cases = []
        runs = errors = 0
        samples: list[str] = []
        for c in data["cases"]:
            wr = c.get("arms", {}).get("with", [])
            errs = [r["error"] for r in wr if r.get("error")]
            runs += len(wr)
            errors += len(errs)
            for e in errs:
                short = " ".join(str(e).split())[:160]
                if short not in samples:
                    samples.append(short)
            ca = c.get("aggregates", {})
            failed = sorted({g["name"] for r in wr for g in r.get("graders", []) if not g.get("passed")})
            cases.append({"case": c["name"], "score": ca.get("score"), "pass_rate": ca.get("passRate"),
                          "delta": ca.get("delta"), "runs": len(wr), "run_errors": len(errs), "failed_graders": failed,
                          "not_run": bool(wr) and len(errs) == len(wr)})
        not_run = sum(1 for c in cases if c["not_run"])
        return {"cases_total": agg.get("casesTotal", len(cases)) - not_run, "not_run": not_run,
                "cases_passed": agg.get("casesPassed", 0),
                "pass_rate": agg.get("overallPassRate"), "mean_delta": agg.get("meanDelta"),
                "threshold": data.get("suite", {}).get("threshold"), "cases": cases,
                "runs": runs, "infra_errors": errors, "error_samples": samples[:3]}
    except (OSError, ValueError, KeyError, TypeError):
        return None


EVAL_LANGS = ("id", "en")
EVAL_TEXT = {
    "id": {
        "title": "Hasil eval", "field": "Field", "value": "Nilai", "started": "Waktu mulai (UTC)", "mode": "Mode",
        "model": "Model / juri", "dur": "Durasi / biaya", "status": "Status", "prev": "Run sebelumnya",
        "prev_val": "{date}: {passed}/{total} case lulus", "status_none": "tidak dicatat (semua run error lingkungan)",
        "what": "Apa yang dijalankan",
        "steps": ["Membaca {n} test case di `skills/{name}/evals/`.",
                  "Tiap case: sesi Claude baru di folder sementara dengan skill `{name}` terpasang, diberi prompt dari `prompt.md`.",
                  "Case yang punya `place-files.sh` menjalankan skrip itu dulu (`--scaffold`) untuk menyiapkan file awal.",
                  "Model juri menilai hasil kerja dengan tiap file di `graders/` (3 suara per grader).",
                  "Hasil mentah: `evals/results/last-run-result.json`; laporan visual (bahasa Inggris, dari Claude Code): `evals/results/<waktu>/report.html`."],
        "summary": "Ringkasan per case", "cols": ["Case", "Hasil", "Run", "Turn", "Durasi", "Biaya"],
        "details": "Rincian", "prompt": "Prompt", "gcols": ["Grader", "Hasil", "Juri", "Kriteria"],
        "pass": "lulus", "fail": "GAGAL", "v_pass": "LULUS", "v_fail": "GAGAL", "v_notrun": "TIDAK TERUJI",
        "error": "Error", "cause": "Penyebab", "warn": "Peringatan sebelum eval",
        "next": "Langkah berikutnya", "fix_env": "Perbaiki lingkungan ({case}): {cause}",
        "fix_skill": "Perbaiki skill: baca grader yang GAGAL di atas dan trace di report.html, ubah SKILL.md, lalu ulangi.",
        "rerun": "Ulangi: `skill eval {name}`", "all_ok": "Semua case lulus. Selesaikan:",
        "statuses": {"lulus": "lulus", "belum lengkap": "belum lengkap", "di bawah ambang": "di bawah ambang",
                     "tidak teruji karena error lingkungan": "tidak teruji karena error lingkungan"},
        "diag": {
            "wsl": ("bash yang dipakai bukan Git Bash (umumnya bash WSL di C:\\Windows\\System32): path Windows kehilangan "
                    "tanda '\\' sehingga place-files.sh tidak ditemukan.",
                    ['$env:Path = "C:\\Program Files\\Git\\bin;" + $env:Path   # sesi PowerShell ini saja',
                     'bash -c "uname -o"   # harus: Msys',
                     "Permanen: pindahkan C:\\Program Files\\Git\\bin di atas C:\\Windows\\System32 pada PATH user"]),
            "scaffold": ("place-files.sh gagal dijalankan sebelum skill dinilai.",
                         ["Jalankan manual: bash evals/<case>/place-files.sh di folder kosong untuk melihat pesannya"]),
            "sandbox": ("Eval diberi tool Bash, padahal sandbox tidak tersedia di mesin ini.",
                        ["Hapus Bash dari eval_allow_tools di skill.config.yaml"]),
            "login": ("Claude Code belum login atau sesi login kedaluwarsa.", ["Jalankan 'claude' sekali, login, lalu ulangi eval"]),
            "other": ("Error lingkungan yang belum dikenali; baca pesan aslinya.",
                      ["Lihat references/troubleshooting.md di skill dev-ai-cli-integration"]),
        },
    },
    "en": {
        "title": "Eval result", "field": "Field", "value": "Value", "started": "Started (UTC)", "mode": "Mode",
        "model": "Model / judge", "dur": "Duration / cost", "status": "Status", "prev": "Previous run",
        "prev_val": "{date}: {passed}/{total} cases passed", "status_none": "not recorded (every run hit an environment error)",
        "what": "What ran",
        "steps": ["Read {n} test cases in `skills/{name}/evals/`.",
                  "Each case: a fresh Claude session in a temporary folder with skill `{name}` installed, given the prompt from `prompt.md`.",
                  "Cases with `place-files.sh` run it first (`--scaffold`) to set up starting files.",
                  "A judge model scores the work against every file in `graders/` (3 votes per grader).",
                  "Raw results: `evals/results/last-run-result.json`; visual report (from Claude Code): `evals/results/<time>/report.html`."],
        "summary": "Per-case summary", "cols": ["Case", "Result", "Runs", "Turns", "Duration", "Cost"],
        "details": "Details", "prompt": "Prompt", "gcols": ["Grader", "Result", "Judges", "Criteria"],
        "pass": "pass", "fail": "FAIL", "v_pass": "PASS", "v_fail": "FAIL", "v_notrun": "NOT RUN",
        "error": "Error", "cause": "Cause", "warn": "Warning before the eval",
        "next": "Next steps", "fix_env": "Fix the environment ({case}): {cause}",
        "fix_skill": "Fix the skill: read the FAIL graders above and the trace in report.html, change SKILL.md, then rerun.",
        "rerun": "Rerun: `skill eval {name}`", "all_ok": "Every case passed. Finish with:",
        "statuses": {"lulus": "passed", "belum lengkap": "incomplete", "di bawah ambang": "below threshold",
                     "tidak teruji karena error lingkungan": "not run because of an environment error"},
        "diag": {
            "wsl": ("The bash in use is not Git Bash (usually WSL bash in C:\\Windows\\System32): Windows paths lose their "
                    "'\\' so place-files.sh is not found.",
                    ['$env:Path = "C:\\Program Files\\Git\\bin;" + $env:Path   # this PowerShell session only',
                     'bash -c "uname -o"   # must print: Msys',
                     "Permanent: move C:\\Program Files\\Git\\bin above C:\\Windows\\System32 in the user PATH"]),
            "scaffold": ("place-files.sh failed before the skill was scored.",
                         ["Run it manually: bash evals/<case>/place-files.sh in an empty folder to see the message"]),
            "sandbox": ("The eval was given the Bash tool but no sandbox is available on this machine.",
                        ["Remove Bash from eval_allow_tools in skill.config.yaml"]),
            "login": ("Claude Code is not logged in or the login expired.", ["Run 'claude' once, log in, then rerun the eval"]),
            "other": ("Unrecognised environment error; read the original message.",
                      ["See references/troubleshooting.md in the dev-ai-cli-integration skill"]),
        },
    },
}
EVAL_DIAGNOSES = [  # (pola di pesan galat, kunci diagnosis)
    (re.compile(r"scaffold failed.*(C:Users|No such file)", re.S), "wsl"),
    (re.compile(r"scaffold failed", re.S), "scaffold"),
    (re.compile(r"sandbox required|sandbox.*unavailable", re.S | re.I), "sandbox"),
    (re.compile(r"log ?in|auth|credential|401", re.S | re.I), "login"),
]
EVAL_MODE = {"id": {"cepat": "cepat (1 run, tanpa pembanding)", "lengkap": "lengkap (3 run + tanpa skill)"},
             "en": {"cepat": "quick (1 run, no without-skill baseline)", "lengkap": "full (3 runs + without-skill baseline)"}}
PLAIN_FIX = ("Permanen", "Permanent", "Jalankan", "Run ", "Hapus", "Remove", "Lihat", "See ")


def eval_lang(cfg: dict | None = None, override: str | None = None) -> str:
    lang = (override or (cfg or {}).get("eval_report_lang") or "id").strip().lower()
    return lang if lang in EVAL_LANGS else "id"


def diagnose_eval_error(msg: str, lang: str = "id") -> tuple[str, list[str]]:
    key = next((k for pat, k in EVAL_DIAGNOSES if pat.search(msg)), "other")
    return EVAL_TEXT[lang]["diag"][key]


def _first_line(text: str, limit: int = 140) -> str:
    body = re.sub(r"^---.*?---\s*", "", text or "", flags=re.S).strip()
    line = " ".join(body.split())
    return line if len(line) <= limit else line[: limit - 1] + "…"


def _tr_status(status: str, T: dict) -> str:
    for src, dst in sorted(T["statuses"].items(), key=lambda x: -len(x[0])):
        status = status.replace(src, dst)
    return status


def write_eval_report(d: Path, name: str, results_json: Path, record: dict | None, mode: str, warn: list[str],
                      lang: str = "id") -> Path | None:
    """Tulis evals/last-run.md (bahasa: eval_report_lang, default id): apa yang dijalankan, hasil per case dan
    grader, diagnosis error, dan langkah berikutnya."""
    try:
        data = json.loads(results_json.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    T = EVAL_TEXT[lang if lang in EVAL_LANGS else "id"]
    out = d / "evals" / "last-run.md"
    cases = data.get("cases", [])
    started = str(data.get("startedAt", ""))[:19].replace("T", " ")
    rows, details, problems, failed_any = [], [], [], False
    for c in cases:
        runs = c.get("arms", {}).get("with", [])
        errs = [r.get("error") for r in runs if r.get("error")]
        graders = [g for r in runs for g in r.get("graders", [])]
        if runs and len(errs) == len(runs):
            verdict = T["v_notrun"]
        elif all(r.get("passed") for r in runs if not r.get("error")):
            verdict = T["v_pass"]
        else:
            verdict, failed_any = T["v_fail"], True
        turns = sum(r.get("turns") or 0 for r in runs)
        secs = sum(r.get("durationSeconds") or 0 for r in runs)
        cost = sum(r.get("costUsd") or 0 for r in runs)
        rows.append(f"| {c['name']} | {verdict} | {len(runs)} | {turns} | {secs:.0f} s | ${cost:.2f} |")
        lines = [f"### {c['name']} — {verdict}", "", f"{T['prompt']}: _{_first_line(c.get('promptMarkdown', ''), 200)}_", ""]
        crit = {g["name"]: _first_line(g.get("graderMarkdown", "")) for g in c.get("graders", [])}
        if graders:
            lines += ["| " + " | ".join(T["gcols"]) + " |", "|---|---|---|---|"]
            for g in graders:
                votes = str(g.get("explanation", "")).replace("judge votes:", "").strip()
                lines.append(f"| {g['name']} | {T['pass'] if g.get('passed') else T['fail']} | {votes} | {crit.get(g['name'], '')} |")
        for e in dict.fromkeys(errs):
            cause, fix = diagnose_eval_error(str(e), lang)
            problems.append((c["name"], cause, fix))
            lines += ["", f"{T['error']}: `{' '.join(str(e).split())[:220]}`", f"{T['cause']}: {cause}"]
        details.append("\n".join(lines))
    previous = (record or {}).get("previous") or {}
    status = _tr_status((record or {}).get("status", ""), T) or T["status_none"]
    md = [f"# {T['title']}: {name}", "",
          f"| {T['field']} | {T['value']} |", "|---|---|",
          f"| {T['started']} | {started} |", f"| {T['mode']} | {mode} |",
          f"| {T['model']} | {(record or {}).get('model', '-')} / {(record or {}).get('judge_model', '-')} |",
          f"| Claude Code | {data.get('claudeVersion', '-')} |",
          f"| {T['dur']} | {data.get('durationSeconds', 0)} s / ${data.get('costUsd') or 0:.2f} |",
          f"| {T['status']} | {status} |"]
    if previous:
        md.append(f"| {T['prev']} | " + T["prev_val"].format(date=previous.get("date"), passed=previous.get("passed"),
                                                              total=previous.get("total")) + " |")
    md += ["", f"## {T['what']}", "", *[f"{i}. " + st.format(n=len(cases), name=name) for i, st in enumerate(T["steps"], 1)],
           "", f"## {T['summary']}", "", "| " + " | ".join(T["cols"]) + " |", "|---|---|---|---|---|---|", *rows,
           "", f"## {T['details']}", "", *[x + "\n" for x in details]]
    for w in warn:
        md.append(f"> {T['warn']}: {w}\n")
    md += [f"## {T['next']}", ""]
    step, seen = 1, set()
    for case, cause, fix in problems:
        if cause in seen:
            continue
        seen.add(cause)
        md.append(f"{step}. " + T["fix_env"].format(case=case, cause=cause))
        md += [f"    - {f}" if f.startswith(PLAIN_FIX) else f"    - `{f}`" for f in fix]
        step += 1
    if failed_any:
        md.append(f"{step}. {T['fix_skill']}")
        step += 1
    if problems or failed_any:
        md.append(f"{step}. " + T["rerun"].format(name=name))
    else:
        md += [f"{step}. {T['all_ok']}", "", "    ```", f"    skill summarize {name}", "    skill sync",
               "    skill check install", "    skill build", "    ```"]
    out.write_text("\n".join(md) + "\n", encoding="utf-8")
    return out


def cmd_eval(args, cfg) -> int:
    d = skill_dir(args.name)
    cases = [c for c in (d / "evals").iterdir() if (c / "prompt.md").is_file()] if (d / "evals").is_dir() else []
    if not cases or getattr(args, "init", False):
        agent = getattr(args, "agent", None) or detect_ai(cfg)
        want_init = getattr(args, "init", False)
        if not want_init and not cases and agent and sys.stdin.isatty():
            want_init = confirm(f"'{args.name}' belum punya test case di evals/. Buat 2-3 test case otomatis dengan {agent} sekarang?", args.yes)
        if want_init:
            if not agent:
                sys.exit("Tidak ada AI CLI (claude/codex/gemini/agy). Buat test case manual di skills/" + args.name + "/evals/<kasus>/prompt.md")
            ai_args = argparse.Namespace(
                name=args.name,
                agent=getattr(args, "agent", None),
                yes=args.yes,
                dry_run=args.dry_run,
                instruction=[
                    f"Buat 2-3 test case eval di skills/{args.name}/evals/<kasus-kebab-case>/ "
                    "(masing-masing berisi prompt.md, case.yaml, dan graders/01-*.md) sesuai format skill lain di repo ini. "
                    "Jangan ubah SKILL.md kecuali ada kesalahan nyata."
                ],
            )
            rc = cmd_ai(ai_args, cfg)
            if args.dry_run or rc != 0:
                return rc
            cases = [c for c in (d / "evals").iterdir() if (c / "prompt.md").is_file()] if (d / "evals").is_dir() else []
            if not cases:
                return 1
            print(f"\nTest case dibuat ({len(cases)} kasus). Jalankan uji: skill eval {args.name}")
            if not confirm(f"Jalankan 'skill eval {args.name}' sekarang?", args.yes):
                return 0
        elif not cases:
            sys.exit(
                f"'{args.name}' belum punya test case di evals/.\n"
                f"Buat otomatis dengan AI : skill eval {args.name} --init\n"
                "Atau lewat UI           : skill ui (tab Test -> Saran skenario dari AI)"
            )
    if args.report_only:
        results_json = d / "evals" / "results" / "last-run-result.json"
        if not results_json.is_file():
            sys.exit(f"Belum ada hasil eval untuk '{args.name}'. Jalankan dulu: skill eval {args.name}")
        last = d / "evals" / "last-run.json"
        try:
            record = json.loads(last.read_text(encoding="utf-8")) if last.is_file() else None
        except ValueError:
            record = None
        lang = eval_lang(cfg, args.lang)
        rep = write_eval_report(d, args.name, results_json, record, EVAL_MODE[lang].get((record or {}).get("mode", ""), "-"), [], lang)
        print(f"Ditulis ulang: {rep.relative_to(ROOT).as_posix()} (bahasa: {lang})" if rep else "Hasil eval tidak terbaca.")
        return 0 if rep else 1
    if not shutil.which("claude"):
        sys.exit("Butuh Claude Code (perintah 'claude') untuk 'claude plugin eval'. Atau minta Claude menjalankan evals lewat skill-creator.")
    scaffold = any((c / "place-files.sh").is_file() for c in cases)
    if scaffold and os.name == "nt" and not shutil.which("bash"):
        sys.exit("Test case memakai place-files.sh (--scaffold) yang butuh bash. Pasang Git for Windows (Git Bash) atau WSL, lalu ulangi.")
    model, judge = str(cfg.get("ai_model") or "").strip(), str(cfg.get("ai_judge_model") or "").strip()
    results_json = d / "evals" / "results" / "last-run-result.json"
    # --trust-plugin: eval menjalankan kode dan test case skill ini di mesin Anda sebagai Anda. Tanpa flag ini,
    # claude plugin eval bertanya di terminal; job latar belakang (Skill Manager) tidak punya terminal, jadi selalu gagal.
    # Flag hanya dipasang setelah Anda menyetujui rencana di bawah (konfirmasi atau --yes).
    # Bash hanya diberikan bila mesin punya sandbox. Di Windows sandbox belum aktif, dan claude menolak menjalankan
    # eval yang diberi Bash tanpa sandbox ("sandbox required but unavailable"). Override: eval_allow_tools di config.
    tools = str(cfg.get("eval_allow_tools") or "").strip() or ("Write,Edit" if os.name == "nt" else "Write,Edit,Bash")
    cmd = ["claude", "plugin", "eval", ".", "--allow-tools", tools, "--trust-plugin", "--json", str(results_json)]
    if not cfg.get("eval_publish"):
        cmd.append("--no-publish")  # laporan memuat prompt dan keluaran; jangan dipublikasikan ke claude.ai kecuali diminta
    if model:
        cmd += ["--model", model]
    if judge:
        cmd += ["--judge-model", judge]
    if scaffold:
        cmd.append("--scaffold")
    if not args.full:
        # Mode cepat (default): 1 run per case, tanpa pembanding tanpa-skill. Sekitar 1/6 waktu dan biaya eval lengkap.
        cmd += ["--runs", str(cfg.get("eval_runs") or 1), "--ablation", str(cfg.get("eval_ablation") or "none")]
    mode = "lengkap (3 run + tanpa skill)" if args.full else "cepat (1 run, tanpa pembanding)"
    warn = []
    if scaffold and os.name == "nt":
        who = subprocess.run([shutil.which("bash"), "-c", "uname -o"], capture_output=True, text=True, timeout=20).stdout.strip() if shutil.which("bash") else ""
        if "Msys" not in who:
            warn.append(f"bash di PATH ({who or 'tidak terbaca'}) bukan Git Bash; case dengan place-files.sh bisa gagal 'scaffold failed'. Pasang Git for Windows.")
    notes = [f"mode {mode}", f"{len(cases)} test case; ini menjalankan model berbayar", *warn,
             f"model: {model or 'default CLI (tidak dipatok; set ai_model agar hasil bisa dibandingkan)'}",
             f"--trust-plugin: Anda mempercayai kode dan test case di skills/{args.name}",
             f"tool untuk eval: {tools}" + (" (Bash dilepas: sandbox Windows belum aktif)" if os.name == "nt" and "Bash" not in tools else ""),
             "laporan tidak dipublikasikan (--no-publish); set eval_publish: true di skill.config.yaml untuk mengubahnya"]
    if args.dry_run:
        print(f"[dry-run] di {d}: {' '.join(cmd)}")
        for n in notes:
            print(f"[dry-run] {n}")
        return 0
    if not confirm("Jalankan eval? " + "; ".join(notes[:3]), args.yes):
        return 1
    results_json.parent.mkdir(parents=True, exist_ok=True)
    results_json.unlink(missing_ok=True)
    rc = run(cmd, cwd=d)
    if not results_json.is_file():
        # Eval tidak sampai selesai (mis. ditolak, flag salah, belum login). last-run.json sebelumnya tidak diubah.
        print("\nEval tidak berjalan sampai selesai, jadi evals/last-run.json TIDAK diubah. Baca pesan galat di atas "
              "(umumnya: belum login -> jalankan 'claude' sekali; atau direktori belum dipercaya).")
        return rc or 1
    last = d / "evals" / "last-run.json"
    previous = None
    if last.is_file():
        try:
            previous = json.loads(last.read_text(encoding="utf-8"))
        except ValueError:
            previous = None
    summary = summarize_eval(results_json)
    if summary is None:
        print("File hasil tidak terbaca; last-run.json tidak diubah. Lihat evals/results/last-run-result.json.")
        return rc or 1
    if summary["infra_errors"] and summary["infra_errors"] >= summary["runs"]:
        # Semua run gagal karena lingkungan (sandbox, scaffold, login), bukan karena skill. Itu bukan hasil uji.
        rep = write_eval_report(d, args.name, results_json, None, EVAL_MODE[eval_lang(cfg, args.lang)]["lengkap" if args.full else "cepat"], warn, eval_lang(cfg, args.lang))
        print(f"\nSemua {summary['runs']} run error sebelum menilai skill, jadi last-run.json TIDAK diubah."
              + (f" Diagnosis: {rep.relative_to(ROOT).as_posix()}" if rep else ""))
        for e in summary["error_samples"]:
            print(f"  - {e}")
        print("Perbaiki lingkungan lalu ulangi (lihat references/troubleshooting.md di skill dev-ai-cli-integration).")
        return rc or 1
    status = "lulus" if summary["cases_passed"] == summary["cases_total"] else "di bawah ambang"
    if summary["not_run"] and status == "lulus":
        status = "belum lengkap"  # case yang tidak teruji bukan bukti lulus
    if summary["not_run"]:
        names = ", ".join(c["case"] for c in summary["cases"] if c["not_run"])
        status += f" ({summary['not_run']} case tidak teruji karena error lingkungan: {names})"
    record = {"date": dt.date.today().isoformat(), "passed": summary["cases_passed"], "total": summary["cases_total"],
              "unit": "case", "status": status, "exit_code": rc, "pass_rate": summary["pass_rate"],
              "mode": "lengkap" if args.full else "cepat", "mean_delta": summary["mean_delta"] if args.full else None, "threshold": summary["threshold"], "cases": summary["cases"],
              "runner": "claude plugin eval", "model": model or "default CLI",
              "judge_model": judge or "default (haiku)", "details": "evals/results/last-run-result.json"}
    if previous:
        record["previous"] = previous  # hasil sebelumnya (termasuk rincian per kasus) tidak hilang
    last.write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
    rep = write_eval_report(d, args.name, results_json, record, EVAL_MODE[eval_lang(cfg, args.lang)]["lengkap" if args.full else "cepat"], warn, eval_lang(cfg, args.lang))
    if rep:
        print(f"Laporan: {rep.relative_to(ROOT).as_posix()} (apa yang dijalankan, hasil per grader, langkah berikutnya)")
    print(f"Status: {status} ({summary['cases_passed']}/{summary['cases_total']} case lulus, ambang {summary['threshold']}), "
          f"model: {record['model']}. Jalankan 'skill build' untuk memperbarui index.")
    return rc


def cmd_tidy(args, _cfg) -> int:
    extra = [*(["--only", *args.only] if args.only else []), *(["--name", *args.name] if args.name else []),
             *(["--yes"] if args.yes else []), *(["--dry-run"] if args.dry_run else []),
             *(["--verbose"] if args.verbose else [])]
    return script("skills_tidy.py", args.action, *([args.batch] if args.batch else []), *extra)


def cmd_ui(args, _cfg) -> int:
    import skill_ui
    return skill_ui.serve(args.port, not args.no_browser)


def cmd_wireframe(args, _cfg) -> int:
    import wireframe_render
    return wireframe_render.main([args.spec, *(["-o", args.out] if args.out else [])])


def cmd_render(args, _cfg) -> int:
    renderer = skills_repo.renderer()
    if not renderer:
        sys.exit("doc-html-render tidak ditemukan di repo ini maupun upstream.")
    return run([PY, str(renderer), *args.files])


def cmd_home(args, _cfg) -> int:
    current = os.environ.get("SKILLS_HOME")
    print(f"Repo ini      : {ROOT}")
    print(f"SKILLS_HOME   : {current or '(belum di-set)'}")
    if current and Path(current).resolve() == ROOT.resolve():
        print("Sudah benar. AI di project lain menemukan CLI lewat skill meta-skill-library.")
        return 0
    if os.name == "nt":
        cmd = ["setx", "SKILLS_HOME", str(ROOT)]
        how = "setx SKILLS_HOME (berlaku di terminal baru)"
    else:
        shell_rc = Path.home() / (".zshrc" if "zsh" in os.environ.get("SHELL", "") else ".bashrc")
        cmd = None
        how = f"tambahkan export SKILLS_HOME=... ke {shell_rc}"
    print(f"Rencana       : {how}")
    if not args.apply or args.dry_run:
        print("Jalankan 'skill home --apply' untuk menerapkan.")
        return 0
    if not confirm("Set SKILLS_HOME ke repo ini?", args.yes):
        return 1
    if cmd:
        return run(cmd)
    with open(shell_rc, "a", encoding="utf-8") as fh:
        fh.write(f'\n# Repo skill (dipakai skill meta-skill-library)\nexport SKILLS_HOME="{ROOT}"\n')
    print(f"Ditambahkan ke {shell_rc}. Buka terminal baru.")
    return 0


TOOLING = ["scripts/skill_cli.py", "scripts/skills_repo.py", "scripts/skills_catalog.py", "scripts/skills_check.py",
           "scripts/skills_vendor.py", "scripts/skill_summary.py", "scripts/install_skills.py", "scripts/skill_ui.py", "scripts/wireframe_render.py", "scripts/skill_ui_static/index.html", "skill.ps1", "skill.cmd", "skill.sh",
           "schemas/package.schema.json", "schemas/role.schema.json", "schemas/catalog.schema.json",
           "taxonomy.yaml", ".github/workflows/skills-ci.yml"]

OVERLAY_AGENTS = """# AGENTS.md: {name}

Repo skill **{name}** adalah overlay dari repo inti **{upstream}** (lihat `skill.config.yaml`).
Isinya hanya skill, role, dan paket yang khas {name}; skill generik ada di repo inti.

- Ikuti `CONVENTIONS.md` repo inti ({upstream_path}/CONVENTIONS.md) dan aturan AGENTS.md-nya.
- Nama skill di sini tidak boleh sama dengan skill inti; untuk konvensi khas organisasi
  pakai awalan domain yang sesuai (mis. `org-` atau `stack-<produk>`).
- Skill generik yang berguna untuk semua project diusulkan ke repo inti, bukan ditaruh di sini.
- Setelah mengubah skill: `python scripts/skills_catalog.py validate`,
  `python scripts/skills_check.py content skills/<nama>`, `python scripts/skills_catalog.py build`.
- CLI: `python scripts/skill_cli.py --help`.
"""


def cmd_init(args, cfg) -> int:
    dest = Path(args.folder).expanduser().resolve()
    name = args.name or dest.name
    if dest.exists() and any(dest.iterdir()):
        sys.exit(f"{dest} sudah ada dan tidak kosong.")
    upstream_path = os.path.relpath(ROOT, dest)
    upstream_url = ""
    if shutil.which("git"):
        res = subprocess.run(["git", "-C", str(ROOT), "remote", "get-url", "origin"], capture_output=True, text=True)
        upstream_url = res.stdout.strip() if res.returncode == 0 else ""
    print(f"Repo baru     : {dest} (repo_id: {name})")
    print(f"Upstream      : {ROOT.name} → upstream_path: {upstream_path}" + (f", upstream_url: {upstream_url}" if upstream_url else ""))
    print("Disalin       : " + ", ".join(TOOLING))
    print("Dibuat        : skill.config.yaml, .doc-html-render.yaml, AGENTS.md, CLAUDE.md, GEMINI.md, README.md,")
    print("                CONVENTIONS.md (rujukan ke inti), VERSION, CHANGELOG.md, .gitignore, skills/, roles/, packages/, docs/")
    if args.dry_run or not confirm("Buat repo skill baru?", args.yes):
        return 0
    for rel in TOOLING:
        src = ROOT / rel
        if src.is_file():
            (dest / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest / rel)
    for d in ("skills", "roles", "packages", "docs"):
        (dest / d).mkdir(parents=True, exist_ok=True)
        (dest / d / ".gitkeep").write_text("", encoding="utf-8")
    cfg_text = (CONFIG_FILE.read_text(encoding="utf-8") if CONFIG_FILE.is_file() else "")
    (dest / "skill.config.yaml").write_text(
        f"# Konfigurasi CLI skill untuk {name}\nrepo_id: {name}\nupstream_path: \"{upstream_path.replace(os.sep, '/')}\"\n"
        + (f"upstream_url: \"{upstream_url}\"\n" if upstream_url else "# upstream_url: https://github.com/<org>/<repo-inti>.git\n")
        + "install_upstream: true      # 'skill install' ikut memasang skill inti dari upstream\n"
        + "\n".join(l for l in cfg_text.splitlines() if not l.startswith(("#", "repo_id", "upstream", "install_upstream"))) + "\n",
        encoding="utf-8")
    (dest / ".doc-html-render.yaml").write_text(
        f"project: {name}\ntheme: default\nlogo_text: {re.sub(r'[^A-Za-z]', '', name)[:5].upper() or 'SKILL'}\nweb_fonts: false\nlang: id\n",
        encoding="utf-8")
    (dest / "AGENTS.md").write_text(OVERLAY_AGENTS.format(name=name, upstream=ROOT.name, upstream_path=upstream_path.replace(os.sep, "/")), encoding="utf-8")
    (dest / "CLAUDE.md").write_text("# CLAUDE.md\n\n@AGENTS.md\n", encoding="utf-8")
    (dest / "GEMINI.md").write_text("# GEMINI.md\n\n@./AGENTS.md\n", encoding="utf-8")
    (dest / "CONVENTIONS.md").write_text(
        f"# Konvensi\n\nRepo ini mengikuti konvensi repo inti `{ROOT.name}`: `{upstream_path.replace(os.sep, '/')}/CONVENTIONS.md`.\n"
        "Tambahan khusus repo ini ditulis di bawah.\n", encoding="utf-8")
    (dest / "README.md").write_text(
        f"# {name}\n\nSkill khusus {name}, overlay dari repo inti `{ROOT.name}`.\n\n"
        "```bash\nskill doctor\nskill new org-<nama>\nskill build\nskill sync      # pasang skill repo ini + skill inti\n```\n", encoding="utf-8")
    (dest / "VERSION").write_text("0.1.0\n", encoding="utf-8")
    (dest / "CHANGELOG.md").write_text(f"# Changelog\n\n## [0.1.0] - {dt.date.today().isoformat()}\n\n### Added\n- Repo overlay dibuat dari `{ROOT.name}`.\n", encoding="utf-8")
    (dest / ".gitignore").write_text("local/\n.upstream/\n__pycache__/\n", encoding="utf-8")
    if args.git and shutil.which("git"):
        run(["git", "init"], cwd=dest)
    print(f"\nSelesai. Lanjut: cd {dest} → skill doctor → skill new org-<nama> → skill build")
    return run([PY, str(dest / "scripts" / "skills_catalog.py"), "build"], cwd=dest)


def cmd_upstream(args, cfg) -> int:
    up = skills_repo.upstream_root()
    url = cfg.get("upstream_url")
    if up and not str(up).startswith(str(ROOT / ".upstream")):
        print(f"Upstream lokal: {up}. Perbarui dengan 'git -C \"{up}\" pull' (tidak diubah otomatis).")
        return 0
    if not url:
        sys.exit("Repo ini tidak punya upstream (set upstream_path atau upstream_url di skill.config.yaml).")
    target = ROOT / ".upstream" / re.sub(r"\.git$", "", url.rstrip("/").split("/")[-1])
    cmd = ["git", "-C", str(target), "pull", "--ff-only"] if target.is_dir() else ["git", "clone", "--depth", "1", url, str(target)]
    if args.dry_run:
        print("[dry-run] " + " ".join(cmd))
        return 0
    return run(cmd)


def cmd_tooling(args, cfg) -> int:
    up = skills_repo.upstream_root()
    if not up:
        sys.exit("Repo ini bukan overlay (tidak ada upstream); tooling sudah yang terbaru di sini.")
    changed = [rel for rel in TOOLING if (up / rel).is_file() and
               (not (ROOT / rel).is_file() or not filecmp.cmp(up / rel, ROOT / rel, shallow=False))]
    if not changed:
        print("Tooling sudah sama dengan upstream.")
        return 0
    print("Akan diperbarui dari upstream:\n  " + "\n  ".join(changed))
    if args.dry_run or not confirm("Salin file di atas?", args.yes):
        return 0
    for rel in changed:
        (ROOT / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(up / rel, ROOT / rel)
    print("Tooling diperbarui. Jalankan 'skill build' lalu commit.")
    return 0


HOOK_PRE = """#!/bin/sh
# Dipasang oleh 'skill hooks install': validasi skill sebelum commit.
PY=$(command -v python3 || command -v python)
"$PY" scripts/skills_catalog.py validate && "$PY" scripts/skills_check.py content --quiet --fail-on high
"""
HOOK_POST = """#!/bin/sh
# Dipasang oleh 'skill hooks install': sinkron skill ke AI agent setelah git pull.
PY=$(command -v python3 || command -v python)
"$PY" scripts/skill_cli.py sync --yes
"""


def cmd_hooks(args, cfg) -> int:
    hooks = ROOT / ".git" / "hooks"
    if not hooks.is_dir():
        sys.exit("Folder .git/hooks tidak ditemukan (repo belum git init?).")
    plan = {"pre-commit": HOOK_PRE}
    if cfg.get("auto_sync_on_pull"):
        plan["post-merge"] = HOOK_POST
    for name in plan:
        print(f"{'[dry-run] ' if args.dry_run else ''}pasang .git/hooks/{name}")
    if not cfg.get("auto_sync_on_pull"):
        print("(post-merge tidak dipasang; set auto_sync_on_pull: true di skill.config.yaml untuk sinkron otomatis setelah pull)")
    if args.dry_run:
        return 0
    for name, body in plan.items():
        f = hooks / name
        f.write_text(body, encoding="utf-8", newline="\n")
        f.chmod(0o755)
    return 0


# ---------- menu ----------

MENU = [
    ("Lihat daftar skill", ["list"]), ("Daftar domain valid", ["domains"]), ("Daftar skill draft", ["drafts", "list"]), ("Cari skill", ["search", "?kata"]), ("Detail skill", ["info", "?nama"]),
    ("Buat skill baru", ["new", "?nama"]), ("Impor file SKILL.md (+ validasi AI)", ["import", "?path-file-skill.md"]), ("Perbarui skill dari file", ["update", "?nama", "?path-file-skill.md"]), ("Versi: status & naikkan", ["version", "status"]), ("Edit skill di editor", ["edit", "?nama"]),
    ("Verifikasi skill (+ perbaikan AI)", ["verify", "?nama"]), ("Aktifkan skill (draft -> active)", ["activate", "?nama"]),
    ("Edit skill lewat AI", ["ai", "?nama", "?instruksi"]), ("Daftar & ganti AI CLI", ["ai-cli", "list"]), ("Ringkasan bahasa sederhana", ["summarize", "?nama"]), ("Build katalog + index.html", ["build"]),
    ("Cek keamanan & format", ["check", "content"]), ("Preflight sebelum instal", ["check", "preflight"]),
    ("Perbaiki temuan install (sync + tidy)", ["fix"]),
    ("Pasang ke AI agent", ["install"]), ("Rapikan folder agent (arsipkan skill lama)", ["tidy"]), ("Sinkron otomatis (build → cek → install)", ["sync"]),
    ("Pensiunkan skill", ["retire", "?nama", "--no-replacement"]), ("Pulihkan skill dari arsip", ["restore", "?nama"]),
    ("Daftar skill vendor", ["vendor", "list"]), ("Impor skill pihak ketiga", ["vendor", "add", "?path-atau-url-git"]),
    ("Cari skill di ekosistem", ["find", "?kata"]), ("Jalankan test case skill", ["eval", "?nama"]),
    ("Cek lingkungan", ["doctor"]), ("Set SKILLS_HOME (AI di project lain)", ["home", "--apply"]),
    ("Buat repo skill baru (overlay)", ["init", "?folder"]),
]


def menu(parser) -> int:
    while True:
        print("\n=== skill: menu ===")
        for i, (label, _) in enumerate(MENU, 1):
            print(f"{i:2}. {label}")
        print(" 0. Keluar")
        choice = input("Pilih: ").strip()
        if choice in ("0", "q", ""):
            return 0
        if not choice.isdigit() or not 1 <= int(choice) <= len(MENU):
            continue
        argv = []
        for part in MENU[int(choice) - 1][1]:
            argv.append(input(f"  {part[1:]}: ").strip() if part.startswith("?") else part)
        try:
            args = parser.parse_args(argv)
            args.func(args, load_config())
        except SystemExit as exc:
            if exc.code not in (0, None):
                print(exc)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="skill", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd")

    def add(name, func, help_):
        sp = sub.add_parser(name, help=help_)
        sp.set_defaults(func=func)
        sp.add_argument("--yes", "-y", action="store_true", help="lewati konfirmasi")
        sp.add_argument("--dry-run", action="store_true", help="tampilkan rencana tanpa mengubah apa pun")
        return sp

    add("doctor", cmd_doctor, "cek lingkungan")
    sp = add("list", cmd_list, "daftar skill")
    sp.add_argument("--domain")
    sp.add_argument("--status", choices=["draft", "active", "deprecated", "archived"])
    add("domains", cmd_domains, "daftar domain valid dari taxonomy.yaml")
    sp = add("drafts", cmd_drafts, "daftar, verifikasi, dan aktifkan skill berstatus draft")
    sp.add_argument("action", nargs="?", default="list", choices=["list", "verify", "activate"])
    sp.add_argument("--fix", action="store_true", help="perbaiki masalah dengan AI bila ditemukan")
    sp.add_argument("--force", action="store_true", help="untuk activate: aktifkan walau belum ada eval")
    sp.add_argument("--agent", choices=list(AI_COMMANDS))
    sp = add("search", cmd_search, "cari skill")
    sp.add_argument("text", nargs="+")
    sp.add_argument("--exact", "-e", action="store_true", help="cari frasa persis (tidak dipecah per kata)")
    add("info", cmd_info, "detail skill").add_argument("name")
    sp = add("new", cmd_new, "buat skill baru")
    sp.add_argument("name")
    sp.add_argument("--description")
    sp.add_argument("--ai", metavar="DESKRIPSI", help="minta AI menulis isi skill")
    sp.add_argument("--agent", choices=list(AI_COMMANDS))
    sp = add("version", cmd_version, "versi skill dan repo: status, bump, release")
    sp.add_argument("rest", nargs=argparse.REMAINDER, help="status | bump <nama|--changed> [patch|minor|major] | release [level]")
    sp = add("update", cmd_update, "perbarui skill yang sudah ada dari file SKILL.md")
    sp.add_argument("name", help="nama skill yang sudah ada di skills/")
    sp.add_argument("file", help="path ke file SKILL.md baru atau folder skill")
    sp.add_argument("--agent", choices=list(AI_COMMANDS))
    sp.add_argument("--no-ai", action="store_true", help="lewati koreksi AI")
    sp = add("import", cmd_import, "impor file SKILL.md (+ validasi & koreksi AI)")
    sp.add_argument("file", help="path ke file skill.md / SKILL.md atau folder skill")
    sp.add_argument("--name", help="nama skill baru (default: dari frontmatter name)")
    sp.add_argument("--agent", choices=list(AI_COMMANDS))
    sp.add_argument("--no-ai", action="store_true", help="lewati validasi & koreksi AI")
    sp.add_argument("--force", action="store_true", help="timpa jika skills/<nama> sudah ada")
    add("edit", cmd_edit, "edit skill di editor").add_argument("name")
    sp = add("verify", cmd_verify, "verifikasi kelengkapan & kualitas skill (+ perbaikan AI)")
    sp.add_argument("name")
    sp.add_argument("--fix", action="store_true", help="langsung perbaiki dengan AI bila ditemukan masalah")
    sp.add_argument("--agent", choices=list(AI_COMMANDS))
    sp = add("activate", cmd_activate, "naikkan status skill dari draft ke active")
    sp.add_argument("name")
    sp.add_argument("--force", action="store_true", help="aktifkan walau belum ada eval")
    sp = add("ai", cmd_ai, "edit skill lewat AI")
    sp.add_argument("name")
    sp.add_argument("instruction", nargs="+")
    sp.add_argument("--agent", choices=list(AI_COMMANDS))
    sp = add("ai-cli", cmd_ai_cli, "daftar AI CLI tersedia & ganti AI aktif")
    sp.add_argument("action", nargs="?", default="list", choices=["list", "use", "switch"])
    sp.add_argument("target", nargs="?", help="untuk use/switch: auto, claude, codex, gemini, atau agy")
    sp.add_argument("--model", help="opsional: sekalian set ai_model di skill.config.yaml (kosongkan \"\" untuk default CLI)")
    sp = add("summarize", cmd_summarize, "buat ringkasan bahasa sederhana lewat AI (summaries/)")
    sp.add_argument("names", nargs="*", help="nama skill (kosong + --all = semua yang belum/usang)")
    sp.add_argument("--all", action="store_true", help="semua skill yang ringkasannya belum ada atau usang")
    sp.add_argument("--force", action="store_true", help="dengan --all: buat ulang termasuk yang masih baru")
    sp.add_argument("--agent", choices=list(AI_COMMANDS))
    add("build", cmd_build, "build katalog")
    sp = add("check", cmd_check, "pemeriksaan")
    sp.add_argument("mode", nargs="?", default="content", choices=["content", "install", "all", "preflight"])
    sp.add_argument("--report", action="store_true", help="tulis laporan ke reports/")
    sp.add_argument("--verbose", "-v", action="store_true", help="tampilkan juga rincian temuan LOW/INFO")
    add("fix", cmd_fix, "panduan interaktif membereskan temuan install (sync + tidy)")
    sp = add("install", cmd_install, "pasang ke AI agent")
    sp.add_argument("--target", nargs="+")
    sp.add_argument("--scope", choices=["user", "project"])
    add("sync", cmd_sync, "build → cek → preflight → install")
    sp = add("tidy", cmd_tidy, "rapikan folder agent: arsipkan skill lama, perbarui yang kedaluwarsa (tanya per skill)")
    sp.add_argument("action", nargs="?", default="run", choices=["run", "list", "restore"])
    sp.add_argument("batch", nargs="?", help="nama batch arsip untuk restore")
    sp.add_argument("--only", nargs="+", choices=["legacy", "outdated", "duplicate", "broken", "other"])
    sp.add_argument("--name", nargs="+", help="restore: hanya skill ini")
    sp.add_argument("--verbose", "-v", action="store_true", help="alasan juga untuk skill yang dibiarkan")
    sp = add("retire", cmd_retire, "pensiunkan skill")
    sp.add_argument("name")
    g = sp.add_mutually_exclusive_group(required=True)
    g.add_argument("--replaced-by")
    g.add_argument("--no-replacement", action="store_true")
    sp.add_argument("--archive", action="store_true")
    add("restore", cmd_restore, "pulihkan dari archive/").add_argument("name")
    sp = add("vendor", cmd_vendor, "skill pihak ketiga")
    sp.add_argument("action", choices=["add", "list", "verify", "update"])
    sp.add_argument("rest", nargs=argparse.REMAINDER)
    sp = add("find", cmd_find, "cari skill lokal + ekosistem")
    sp.add_argument("text", nargs="+")
    sp.add_argument("--local", "-l", action="store_true", help="cari di katalog lokal saja (tanpa npx skills find)")
    sp.add_argument("--exact", "-e", action="store_true", help="cari frasa persis pada katalog lokal")
    sp = add("eval", cmd_eval, "jalankan test case (cepat: 1 run; --full: 3 run + tanpa skill)")
    sp.add_argument("name")
    sp.add_argument("--init", action="store_true", help="buat 2-3 test case evals dengan AI bila belum ada")
    sp.add_argument("--agent", choices=list(AI_COMMANDS), help="AI CLI untuk --init")
    sp.add_argument("--full", action="store_true", help="eval lengkap: run default tiap case (3) + pembanding tanpa skill; lebih lama dan mahal")
    sp.add_argument("--lang", choices=list(EVAL_LANGS), help="bahasa evals/last-run.md (default: eval_report_lang di config, lalu id)")
    sp.add_argument("--report-only", action="store_true", help="tulis ulang evals/last-run.md dari hasil terakhir tanpa menjalankan eval (gratis)")
    sp = add("ui", cmd_ui, "Skill Manager lokal (web)")
    sp.add_argument("--port", type=int, default=8765)
    sp.add_argument("--no-browser", action="store_true")
    sp = add("wireframe", cmd_wireframe, "spesifikasi wireframe → HTML low-fi")
    sp.add_argument("spec")
    sp.add_argument("-o", "--out")
    add("render", cmd_render, "Markdown → HTML").add_argument("files", nargs="+")
    sp = add("hooks", cmd_hooks, "pasang git hook")
    sp.add_argument("action", choices=["install"])
    add("home", cmd_home, "set SKILLS_HOME").add_argument("--apply", action="store_true")
    sp = add("init", cmd_init, "buat repo skill overlay baru")
    sp.add_argument("folder")
    sp.add_argument("--name")
    sp.add_argument("--git", action="store_true", help="jalankan git init")
    sp = add("upstream", cmd_upstream, "ambil/perbarui upstream")
    sp.add_argument("action", choices=["sync"])
    sp = add("tooling", cmd_tooling, "perbarui script dari upstream")
    sp.add_argument("action", choices=["update"])
    return p


def main() -> int:
    parser = build_parser()
    if len(sys.argv) == 1:
        return menu(parser)
    args = parser.parse_args()
    if not getattr(args, "func", None):
        parser.print_help()
        return 0
    return args.func(args, load_config()) or 0


if __name__ == "__main__":
    sys.exit(main())
