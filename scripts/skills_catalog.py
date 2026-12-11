#!/usr/bin/env python3
"""Kelola katalog skill: validasi, build index, cari, cek role/paket, dan pensiunkan skill.

Pemakaian:
  python scripts/skills_catalog.py validate
  python scripts/skills_catalog.py build          # validate + catalog.json + index.md + catalog.html
  python scripts/skills_catalog.py search <teks> [--domain D] [--type T] [--phase P] [--role R]
  python scripts/skills_catalog.py roles          # skill yang dibutuhkan role tapi belum ada
  python scripts/skills_catalog.py packages       # kesiapan setiap paket kerja
  python scripts/skills_catalog.py retire <skill> --replaced-by <skill-baru>|--no-replacement [--archive]

Exit code 1 jika validasi menemukan error (bisa dipakai di CI / pre-commit).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import skills_repo  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
ROLES_DIR = ROOT / "roles"
PACKAGES_DIR = ROOT / "packages"
VENDOR_DIR = ROOT / "vendor"
ARCHIVE_DIR = ROOT / "archive"

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+$")
NUMBERED_REF_RE = re.compile(r"\bskill[ \t]+\d{1,2}\b", re.I)
REQUIRED_META = ["version", "status", "domain", "type", "phase", "tags", "last-reviewed"]
CATALOG_FIELDS = ["domain", "type", "phase", "version", "status", "inputs", "outputs"]


# ---------- loading ----------

def split_list(value) -> list[str]:
    if isinstance(value, list):
        return [str(v).strip() for v in value if str(v).strip()]
    return [v.strip() for v in str(value or "").split(",") if v.strip()]


def load_yaml(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def read_skill(md: Path) -> dict:
    text = md.read_text(encoding="utf-8").replace("\r\n", "\n")
    match = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    try:
        rel = md.relative_to(ROOT).as_posix()
    except ValueError:  # skill dari upstream
        up = skills_repo.upstream_root()
        rel = f"upstream:{up.name}/{md.relative_to(up).as_posix()}" if up else md.as_posix()
    skill = {"dir": md.parent.name, "path": rel, "abs": md.parent, "raw": text}
    if not match:
        skill["error"] = "missing YAML frontmatter"
        return skill
    try:
        skill["fm"] = yaml.safe_load(match.group(1)) or {}
    except yaml.YAMLError as exc:
        skill["error"] = f"invalid YAML frontmatter: {exc}"
        return skill
    skill["body"] = match.group(2)
    skill["meta"] = skill["fm"].get("metadata") or {}
    return skill


def load_skills() -> list[dict]:
    return [read_skill(md) for md in sorted(SKILLS_DIR.glob("*/SKILL.md"))]


# ---------- validation ----------

def validate(skills: list[dict], tax: dict) -> tuple[list[str], list[str]]:
    errors, warnings = [], []
    names = {s["fm"].get("name") for s in skills if "fm" in s}
    upstream_names = {d.name for d in skills_repo.upstream_skill_dirs()}
    for s in skills:
        if s["dir"] in upstream_names:
            errors.append(f"{s['dir']}: nama sudah dipakai skill upstream; pakai nama lain (mis. awalan org-)")
    names |= upstream_names
    today = dt.date.today()

    for s in skills:
        where = s["dir"]
        if "error" in s:
            errors.append(f"{where}: {s['error']}")
            continue
        fm, meta = s["fm"], s["meta"]
        err = lambda m: errors.append(f"{where}: {m}")
        warn = lambda m: warnings.append(f"{where}: {m}")

        # name
        name = str(fm.get("name", ""))
        if not name:
            err("name is missing")
        else:
            if name != s["dir"]:
                err(f"name '{name}' must equal folder name")
            if not NAME_RE.match(name) or len(name) > 64:
                err("name must be kebab-case, max 64 chars")
            if "claude" in name or "anthropic" in name:
                err("name must not contain 'claude' or 'anthropic'")
            prefix = name.split("-")[0]
            if prefix not in tax["domains"]:
                err(f"name prefix '{prefix}' is not a domain in taxonomy.yaml")
            elif meta.get("domain") and meta.get("domain") != prefix:
                err(f"metadata.domain '{meta.get('domain')}' must match name prefix '{prefix}'")

        # description
        desc = str(fm.get("description", "")).strip()
        if not desc:
            err("description is missing")
        elif len(desc) > 1024:
            err(f"description is {len(desc)} chars (max 1024)")
        if "<" in desc or ">" in desc:
            err("description must not contain < or >")

        # frontmatter portability
        extra = set(fm) - set(tax.get("portable_frontmatter", []))
        if extra:
            warn(f"non-portable top-level keys {sorted(extra)}; move them under metadata if possible")

        # metadata
        for key in REQUIRED_META:
            if not meta.get(key):
                err(f"metadata.{key} is missing")
        for key, val in meta.items():
            if not isinstance(val, str):
                warn(f"metadata.{key} should be a string (spec: string-to-string map)")
        if meta.get("version") and not SEMVER_RE.match(str(meta["version"])):
            err("metadata.version must be semver, e.g. \"1.2.0\"")
        checks = [("status", tax["statuses"]), ("type", tax["types"]), ("phase", tax["phases"])]
        for key, allowed in checks:
            if meta.get(key) and meta[key] not in allowed:
                err(f"metadata.{key} '{meta[key]}' not in taxonomy {list(allowed)}")
        for role in split_list(meta.get("roles")):
            if role not in tax["roles"]:
                warn(f"role '{role}' not in taxonomy.yaml")
        for tag in split_list(meta.get("tags")):
            if tag != tag.lower() or " " in tag:
                warn(f"tag '{tag}' should be lowercase kebab-case")
        if meta.get("status") == "deprecated" and not meta.get("replaced-by"):
            err("deprecated skill needs metadata.replaced-by (nama skill pengganti atau 'none')")

        # references to other skills
        for key in ("next", "requires", "replaced-by"):
            for ref in split_list(meta.get(key)):
                if ref != "none" and ref not in names:
                    warn(f"metadata.{key} references '{ref}' which does not exist yet")
        if NUMBERED_REF_RE.search(s["body"]):
            warn("body refers to skills by number (e.g. 'skill 05'); refer by name instead")

        # freshness
        reviewed = meta.get("last-reviewed")
        if reviewed:
            try:
                age = (today - dt.date.fromisoformat(str(reviewed))).days
                if age > tax.get("review_days", 180):
                    warn(f"last reviewed {age} days ago; review it")
            except ValueError:
                err("metadata.last-reviewed must be YYYY-MM-DD")

        # genericity
        for term in tax.get("forbidden_terms") or []:
            if re.search(rf"\b{re.escape(term)}\b", s["raw"], re.I):
                err(f"contains forbidden term '{term}' (org/person/project specific)")

        # size
        lines = s["body"].count("\n")
        if lines > 500:
            warn(f"SKILL.md body has {lines} lines; move detail to references/")

    return errors, warnings


# ---------- katalog, paket, index ----------

RENDERER = skills_repo.renderer() or SKILLS_DIR / "doc-html-render" / "scripts" / "render_html.py"
FAVICON = Path(__file__).resolve().parent / "skill_ui_static" / "favicon.svg"


def add_favicon(page: Path) -> None:
    """Sisipkan favicon (data URI) ke halaman hasil render agar tetap satu berkas. Aman dijalankan berulang."""
    if not (page.is_file() and FAVICON.is_file()):
        return
    html = page.read_text(encoding="utf-8")
    if 'rel="icon"' in html or "</head>" not in html:
        return
    import base64
    uri = "data:image/svg+xml;base64," + base64.b64encode(FAVICON.read_bytes()).decode("ascii")
    page.write_text(html.replace("</head>", f'<link rel="icon" type="image/svg+xml" href="{uri}">\n</head>', 1), encoding="utf-8")
EXTRA_FIELDS = ["dependencies", "limitations", "example", "replaced-by"]
PHASE_ORDER = None  # diisi dari taxonomy


def eval_info(skill_dir: Path) -> dict:
    ev = skill_dir / "evals"
    cases = sorted(d.name for d in ev.iterdir() if (d / "prompt.md").is_file()) if ev.is_dir() else []
    info = {"cases": len(cases), "last_run": "", "passed": None, "total": None, "status": "", "model": ""}
    last = ev / "last-run.json"
    if last.is_file():
        try:
            data = json.loads(last.read_text(encoding="utf-8"))
            info.update(last_run=data.get("date", ""), passed=data.get("passed"), total=data.get("total"), status=data.get("status", ""), model=data.get("model", ""))
        except ValueError:
            pass
    return info


def to_entry(s: dict, source: str = "repo", extra: dict | None = None) -> dict:
    fm, meta = s["fm"], s["meta"]
    entry = {"name": str(fm.get("name", s["dir"])), "source": source,
             "description": " ".join(str(fm.get("description", "")).split())}
    entry.update({k: str(meta.get(k, "") or "") for k in CATALOG_FIELDS + EXTRA_FIELDS})
    for key in ("roles", "tags", "next", "requires"):
        entry[key] = split_list(meta.get(key))
    entry["path"] = s["path"]
    entry["evals"] = eval_info(s.get("abs") or (ROOT / s["path"]).parent)
    if extra:
        entry.update(extra)
    return entry


def load_vendor() -> list[dict]:
    out = []
    for md in sorted(VENDOR_DIR.glob("*/SKILL.md")) if VENDOR_DIR.is_dir() else []:
        s = read_skill(md)
        if "fm" not in s:
            continue
        info = load_yaml(md.parent / "VENDOR.yaml") if (md.parent / "VENDOR.yaml").is_file() else {}
        out.append(to_entry(s, "vendor", {"vendor": info, "status": "vendor", "domain": "vendor",
                                         "version": str(info.get("ref") or info.get("version") or "")}))
    return out


def load_upstream() -> list[dict]:
    out = []
    for d in skills_repo.upstream_skill_dirs():
        s = read_skill(d / "SKILL.md")
        if "fm" in s and s["meta"].get("status", "active") != "archived":
            out.append(to_entry(s, "upstream"))
    return out


def load_roles() -> list[dict]:
    return [load_yaml(p) | {"_file": p.name} for p in sorted(ROLES_DIR.glob("*.yaml"))]


def load_packages() -> list[dict]:
    return [load_yaml(p) | {"_file": p.name} for p in sorted(PACKAGES_DIR.glob("*.yaml"))] if PACKAGES_DIR.is_dir() else []


def validate_packages(packages: list[dict], roles: list[dict]) -> tuple[list[str], list[str]]:
    errors, warnings = [], []
    role_ids = {r.get("id") for r in roles}
    try:  # validasi skema (opsional, butuh paket jsonschema)
        import jsonschema
        for kind, items in (("package", packages), ("role", roles)):
            schema = json.loads((ROOT / "schemas" / f"{kind}.schema.json").read_text(encoding="utf-8"))
            validator = jsonschema.Draft7Validator(schema)
            for item in items:
                data = {k: v for k, v in item.items() if k != "_file"}
                for e in validator.iter_errors(data):
                    loc = "/".join(str(x) for x in e.path) or "(root)"
                    errors.append(f"{kind} {item.get('id', item['_file'])}: skema {loc}: {e.message}")
    except ImportError:
        warnings.append("paket jsonschema tidak terpasang; validasi skema paket/role dilewati")
    for pk in packages:
        where = f"package {pk.get('id', pk['_file'])}"
        for key in ("id", "name", "goal", "lead", "stages"):
            if not pk.get(key):
                errors.append(f"{where}: field '{key}' wajib")
        if pk.get("id") and pk["id"] + ".yaml" != pk["_file"]:
            errors.append(f"{where}: id harus sama dengan nama file")
        for st in pk.get("stages") or []:
            if st.get("agent") not in role_ids:
                warnings.append(f"{where}: tahap {st.get('id')} memakai agen '{st.get('agent')}' yang belum ada di roles/")
    return errors, warnings


def planned_skills(entries: list[dict], roles: list[dict], packages: list[dict]) -> dict[str, set[str]]:
    names = {e["name"] for e in entries}
    planned: dict[str, set[str]] = {}
    add = lambda ref, who: planned.setdefault(ref, set()).add(who) if ref not in names and ref != "none" else None
    for e in entries:
        for ref in e["next"] + e["requires"]:
            add(ref, e["name"])
    for r in roles:
        for kind in ("required", "optional"):
            for ref in (r.get("skills") or {}).get(kind) or []:
                add(ref, f"role:{r.get('id')}")
    for pk in packages:
        for ref in (pk.get("lead") or {}).get("skills") or []:
            add(ref, f"paket:{pk.get('id')}")
        for st in pk.get("stages") or []:
            for ref in st.get("skills") or []:
                add(ref, f"paket:{pk.get('id')}")
    return planned


def cell(text) -> str:
    text = str(text if text not in (None, "") else "-").replace("<", "&lt;").replace(">", "&gt;")
    return text.replace("|", "\\|").replace("\n", " ")


def skill_ref(name: str, names: set[str]) -> str:
    return f"`{name}`" if name in names else f"`{name}` _(rencana)_"


def verification_label(e: dict, static_ok: bool) -> str:
    ev = e["evals"]
    parts = ["statis lulus" if static_ok else "statis BELUM lulus"]
    if not ev["cases"]:
        parts.append("tanpa test case")
    elif ev["last_run"]:
        result = f"{ev['passed']}/{ev['total']}" if ev["passed"] is not None else f"{ev.get('status') or 'dijalankan'}, lihat evals/results"
        parts.append(f"evals {result} ({ev['last_run']})")
    else:
        parts.append(f"{ev['cases']} test case, belum dijalankan")
    return " · ".join(parts)


def package_readiness(pk: dict, names: set[str]) -> tuple[int, int]:
    refs = list((pk.get("lead") or {}).get("skills") or [])
    for st in pk.get("stages") or []:
        refs += st.get("skills") or []
    refs = list(dict.fromkeys(refs))
    return sum(r in names for r in refs), len(refs)


def index_md(entries, vendor, tax, roles, packages, planned, static_ok, version, upstream=None) -> str:
    upstream = upstream or []
    names = {e["name"] for e in entries} | {v["name"] for v in vendor} | {u["name"] for u in upstream}
    today = dt.date.today().isoformat()
    by_status = {"lulus": sum(static_ok.get(e["name"], False) for e in entries)}
    evals_run = sum(1 for e in entries if e["evals"]["last_run"])
    with_cases = sum(1 for e in entries if e["evals"]["cases"])
    o = ["# Katalog Skill", "",
         "| Field | Value |", "|---|---|",
         f"| Version | {version} |", f"| Diperbarui | {today} |",
         "| Sumber | Dibuat otomatis oleh `scripts/skills_catalog.py build`. Jangan diedit manual. |", "",
         "## 1. Ringkasan", "",
         "Katalog ini menjelaskan semua skill: apa yang bisa dikerjakan, cara memakainya, apa yang dibutuhkan, "
         "keterbatasannya, dan cocok dipakai untuk apa. Skill dikelompokkan menjadi paket kerja yang dijalankan Lead Agent.", "",
         "| Item | Jumlah |", "|---|---|",
         f"| Skill aktif (repo) | {len(entries)} |",
         f"| Skill eksternal (vendor) | {len(vendor)} |",
         f"| Skill dari upstream | {len(upstream)} |",
         f"| Paket kerja | {len(packages)} |",
         f"| Role agen | {len(roles)} |",
         f"| Skill direncanakan | {len(planned)} |",
         f"| Lulus verifikasi statis (validator + pemindaian keamanan) | {by_status['lulus']}/{len(entries)} |",
         f"| Punya test case perilaku (evals) | {with_cases}/{len(entries)} |",
         f"| Evals sudah dijalankan | {evals_run}/{len(entries)} |", "",
         "## 2. Cara Memakai Skill", "",
         "1. **Pasang** skill ke AI agent: `python scripts/install_skills.py --target agents claude` (lihat `docs/INSTALL.html`).",
         "2. **Minta seperti biasa.** Agent memilih skill dari `description`; contoh permintaan ada di setiap skill di bawah.",
         "3. **Panggil eksplisit** bila perlu: sebut nama skill di prompt, atau `/nama-skill` di agent yang mendukung slash command.",
         "4. **Urutan prioritas**: permintaan user > konvensi proyek (`AGENTS.md`, ADR) > profil developer > default skill.",
         "5. **Dokumen** yang dihasilkan selalu Markdown + HTML (lewat `doc-html-render`).", ""]

    o += ["## 3. Paket Kerja", "",
          "Paket = resep kerja: tahapan, agen yang mengerjakan, skill yang dipakai, dan gate persetujuan manusia. "
          "Lead Agent menjalankan paket; agen pekerja memegang skill domain. Konsep lengkap: `docs/PACKAGES.html`.", "",
          "| Paket | Status | Tujuan | Kesiapan skill |", "|---|---|---|---|"]
    for pk in packages:
        have, total = package_readiness(pk, names)
        o.append(f"| **{cell(pk.get('name'))}** (`{pk.get('id')}`) | {pk.get('status', '-')} | {cell(pk.get('goal'))} | {have}/{total} |")
    for pk in packages:
        lead = pk.get("lead") or {}
        o += ["", f"### Paket: {pk.get('name')}", "", f"{cell(pk.get('when_to_use'))}", "",
              f"**Lead Agent** (`{lead.get('role', 'lead-agent')}`): {', '.join(skill_ref(s, names) for s in lead.get('skills') or [])}", "",
              "| Tahap | Agen | Skill | Output | Gate manusia |", "|---|---|---|---|---|"]
        for st in pk.get("stages") or []:
            o.append(f"| {st.get('id')} {cell(st.get('name'))} | `{st.get('agent')}` | "
                     f"{', '.join(skill_ref(s, names) for s in st.get('skills') or [])} | {cell(st.get('output'))} | {cell(st.get('gate', '-'))} |")
        o += ["", f"Input: {cell('; '.join(pk.get('inputs') or []))}", "", f"Output: {cell('; '.join(pk.get('outputs') or []))}"]
    o.append("")

    o += ["## 4. Alur per Fase", "", "| Fase | Keterangan | Skill |", "|---|---|---|"]
    for phase, desc in tax["phases"].items():
        here = ", ".join(f"`{e['name']}`" for e in entries if e["phase"] == phase) or "-"
        o.append(f"| {phase} | {cell(desc)} | {here} |")
    o.append("")

    n = 5
    for dom, desc in tax["domains"].items():
        group = [e for e in entries if e["domain"] == dom]
        if not group:
            continue
        o += [f"## {n}. Domain: {dom}", "", f"{desc}.", ""]
        n += 1
        for e in group:
            o += [f"### {e['name']}", "", f"> {cell(e['description'])}", "",
                  "| Aspek | Keterangan |", "|---|---|",
                  f"| Cocok untuk | {cell(', '.join(e['roles']))} · fase {e['phase']} · tipe {e['type']} |",
                  f"| Contoh permintaan | {cell(e['example'])} |",
                  f"| Dependensi | {cell(e['dependencies'])} |",
                  f"| Keterbatasan | {cell(e['limitations'])} |",
                  f"| Input | {cell(e['inputs'])} |",
                  f"| Output | {cell(e['outputs'])} |",
                  f"| Sebelumnya / berikutnya | {', '.join(skill_ref(x, names) for x in e['requires']) or '-'} / "
                  f"{', '.join(skill_ref(x, names) for x in e['next']) or '-'} |",
                  f"| Tag | {' '.join(f'`{t}`' for t in e['tags']) or '-'} |",
                  f"| Versi · status | {e['version']} · {e['status']} |",
                  f"| Verifikasi | {verification_label(e, static_ok.get(e['name'], False))} |",
                  f"| Lokasi | [{e['path']}]({e['path']}) |", ""]

    o += [f"## {n}. Role Agen", "", "| Role | Wajib | Opsional | Tools | Serah terima ke |", "|---|---|---|---|---|"]
    n += 1
    for r in roles:
        sk = r.get("skills") or {}
        fmt = lambda xs: ", ".join(skill_ref(x, names) for x in xs or []) or "-"
        o.append(f"| **{r.get('id')}** | {fmt(sk.get('required'))} | {fmt(sk.get('optional'))} | "
                 f"{', '.join(r.get('tools') or []) or '-'} | {', '.join(r.get('handoff_to') or []) or '-'} |")
    o += ["", f"## {n}. Skill Eksternal (vendor)", ""]
    n += 1
    if vendor:
        o += ["| Skill | Sumber | Versi/ref | Lisensi | Fungsi |", "|---|---|---|---|---|"]
        for v in vendor:
            info = v.get("vendor") or {}
            o.append(f"| `{v['name']}` | {cell(info.get('source'))} | {cell(v['version'])} | {cell(info.get('license'))} | {cell(v['description'][:160])} |")
    else:
        o.append("Belum ada. Tambahkan dengan `python scripts/skills_vendor.py add <path-atau-url-git>`.")
    if upstream:
        o += ["", f"## {n}. Skill dari Upstream", "",
              f"Skill inti dari repo upstream (`{skills_repo.upstream_root().name}`), dipasang dari repo tersebut.", "",
              "| Skill | Domain | Fungsi |", "|---|---|---|"]
        n += 1
        for u in upstream:
            o.append(f"| `{u['name']}` | {u['domain']} | {cell(u['description'].split('. ')[0][:180])} |")
    o += ["", f"## {n}. Skill Direncanakan", "", "| Skill | Domain | Dibutuhkan oleh |", "|---|---|---|"]
    n += 1
    for p in sorted(planned):
        o.append(f"| `{p}` | {p.split('-')[0]} | {', '.join(sorted(planned[p]))} |")
    o += ["", f"## {n}. Indeks Tag", "", "| Tag | Skill |", "|---|---|"]
    n += 1
    tags: dict[str, list[str]] = {}
    for e in entries:
        for t in e["tags"]:
            tags.setdefault(t, []).append(e["name"])
    for t in sorted(tags):
        o.append(f"| `{t}` | {', '.join(f'`{x}`' for x in tags[t])} |")
    o += ["", f"## {n}. Siklus Hidup Skill", "",
          "| Aksi | Perintah |", "|---|---|",
          "| Cari skill (lokal + ekosistem) | `skill find <kata>` |",
          "| Buat baru | `skill new <nama>` atau `skill new <nama> --ai \"deskripsi\"` |",
          "| Ubah | `skill edit <nama>` atau `skill ai <nama> \"instruksi\"` (validasi otomatis) |",
          "| Pensiunkan / arsipkan | `skill retire <nama> --replaced-by <baru> [--archive]` |",
          "| Pulihkan dari arsip | `skill restore <nama>` |",
          "| Impor skill pihak ketiga | `skill vendor add <path-atau-url-git>` |",
          "| Cek sebelum instal | `skill check preflight` |",
          "| Pasang / sinkron ke AI agent | `skill sync` |", ""]
    return "\n".join(o)


def build(skills: list[dict], tax: dict, errors: list[str]) -> list[dict]:
    entries = [to_entry(s) for s in skills if "fm" in s and s["meta"].get("status") != "archived"]
    vendor, roles, packages, upstream = load_vendor(), load_roles(), load_packages(), load_upstream()
    planned = planned_skills(entries + vendor + upstream, roles, packages)
    bad = {e.split(":")[0] for e in errors}
    static_ok = {}
    try:
        sys.path.insert(0, str(ROOT / "scripts"))
        import skills_check
        for e in entries:
            _, found = skills_check.scan_skill((ROOT / e["path"]).parent)
            static_ok[e["name"]] = e["name"] not in bad and not any(f["severity"] in ("HIGH", "MEDIUM") for f in found)
    except Exception as exc:  # pemindai tidak tersedia
        print(f"WARN  pemindaian keamanan dilewati: {exc}")
    version = (ROOT / "VERSION").read_text().strip() if (ROOT / "VERSION").is_file() else ""
    catalog = {"generated": dt.date.today().isoformat(), "version": version, "repo": skills_repo.repo_id(),
               "upstream": skills_repo.upstream_root().name if skills_repo.upstream_root() else None,
               "skills": entries, "vendor": vendor, "upstream_skills": [u["name"] for u in upstream],
               "roles": [{k: v for k, v in r.items() if k != "_file"} for r in roles],
               "packages": [{k: v for k, v in p.items() if k != "_file"} for p in packages],
               "planned": sorted(planned)}
    (ROOT / "catalog.json").write_text(json.dumps(catalog, indent=2, ensure_ascii=False, default=str) + "\n", encoding="utf-8")
    (ROOT / "index.md").write_text(index_md(entries, vendor, tax, roles, packages, planned, static_ok, version, upstream), encoding="utf-8")
    if RENDERER.is_file():
        out_html = ROOT / "catalog.html"
        res = subprocess.run([sys.executable, str(RENDERER), str(ROOT / "index.md"), "-o", str(out_html), "--logo-text", "SKILL"],
                             capture_output=True, text=True)
        print(res.stdout.strip() or res.stderr.strip())
        add_favicon(out_html)
    return entries


# ---------- cari, role, paket ----------

def _skill_fulltext(entry: dict) -> str:
    """Gabungkan isi SKILL.md dan references/*.md untuk pencarian teks penuh."""
    parts = []
    skill_path = entry.get("path")
    if skill_path:
        base = (ROOT / skill_path).parent
        for md in [base / "SKILL.md", *(sorted((base / "references").rglob("*.md")) if (base / "references").is_dir() else [])]:
            if md.is_file():
                try:
                    parts.append(md.read_text(encoding="utf-8", errors="ignore").lower())
                except OSError:
                    pass
    return "\n".join(parts)


def search(entries: list[dict], text: str, filters: dict, exact: bool = False) -> list[tuple[int, dict]]:
    phrase = text.strip().lower()
    words = phrase.split()
    exact_re = re.compile(rf"(?<!\w){re.escape(phrase)}(?!\w)", re.I) if (exact and phrase) else None
    results = []
    for e in entries:
        if any(v and (v not in e[k] if isinstance(e[k], list) else e[k] != v) for k, v in filters.items()):
            continue
        if exact_re:
            body = _skill_fulltext(e)
            score = (
                3 * bool(exact_re.search(e["name"]))
                + 2 * any(bool(exact_re.search(t)) for t in e["tags"])
                + bool(exact_re.search(e["description"]))
                + bool(exact_re.search(body))
            )
            if score:
                results.append((score, e))
            continue
        score = 0
        for w in words:
            score += 3 * (w in e["name"]) + 2 * any(w in t for t in e["tags"]) + (w in e["description"].lower())
        if words and not score:
            body = _skill_fulltext(e)
            if phrase in body:
                score = 2
            elif all(w in body for w in words):
                score = 1
        elif words and score:
            body = _skill_fulltext(e)
            if phrase in body:
                score += 2
        if score or not words:
            results.append((score, e))
    return sorted(results, key=lambda r: (-r[0], r[1]["name"]))


def role_report(entries: list[dict]) -> None:
    existing = {e["name"] for e in entries}
    for role in load_roles():
        print(f"\n[{role.get('id', role['_file'])}] {role.get('description', '')}")
        for kind in ("required", "optional"):
            wanted = (role.get("skills") or {}).get(kind) or []
            have = [x for x in wanted if x in existing]
            missing = [x for x in wanted if x not in existing]
            print(f"  {kind:9} ok: {', '.join(have) or '-'}")
            if missing:
                print(f"  {'':9} MISSING: {', '.join(missing)}")


def package_report(entries: list[dict]) -> None:
    names = {e["name"] for e in entries}
    for pk in load_packages():
        have, total = package_readiness(pk, names)
        print(f"\n[{pk.get('id')}] {pk.get('name')}  ({pk.get('status')}) — skill tersedia {have}/{total}")
        for st in pk.get("stages") or []:
            miss = [s for s in st.get("skills") or [] if s not in names]
            mark = "OK " if not miss else "-- "
            print(f"  {mark}{st.get('id')} {st.get('name'):32} agen {st.get('agent'):20} {'belum: ' + ', '.join(miss) if miss else ''}")


# ---------- pensiunkan skill ----------

def dependents(name: str, skills: list[dict]) -> list[str]:
    found = []
    word = re.compile(rf"(?<![a-z0-9-]){re.escape(name)}(?![a-z0-9-])")
    for s in skills:
        if s["dir"] == name or "fm" not in s:
            continue
        for key in ("requires", "next", "replaced-by"):
            if name in split_list(s["meta"].get(key)):
                found.append(f"skill {s['dir']}: metadata.{key}")
        for f in (ROOT / s["path"]).parent.rglob("*.md"):
            if "evals" in f.parts:
                continue
            if word.search(f.read_text(encoding="utf-8", errors="ignore")):
                found.append(f"skill {s['dir']}: disebut di {f.relative_to(ROOT).as_posix()}")
    for r in load_roles():
        for kind in ("required", "optional"):
            if name in ((r.get("skills") or {}).get(kind) or []):
                found.append(f"role {r.get('id')}: skills.{kind}")
    for pk in load_packages():
        refs = ((pk.get("lead") or {}).get("skills") or []) + [x for st in pk.get("stages") or [] for x in st.get("skills") or []]
        if name in refs:
            found.append(f"paket {pk.get('id')}")
    return sorted(set(found))


def retire(name: str, replaced_by: str | None, archive: bool, skills: list[dict], dry_run: bool = False) -> int:
    skill_dir = SKILLS_DIR / name
    md = skill_dir / "SKILL.md"
    if not md.is_file():
        print(f"Skill '{name}' tidak ditemukan di skills/.")
        return 1
    names = {s["dir"] for s in skills}
    if replaced_by and replaced_by != "none" and replaced_by not in names:
        print(f"Skill pengganti '{replaced_by}' tidak ditemukan.")
        return 1
    deps = dependents(name, skills)
    print(f"Dampak pensiun '{name}':" if deps else f"Tidak ada skill, role, atau paket yang bergantung pada '{name}'.")
    for d in deps:
        print(f"  - {d}")
    status = "archived" if archive else "deprecated"
    if dry_run:
        print(f"\n[dry-run] Status '{name}' akan menjadi {status}; replaced-by: {replaced_by}")
        print(f"[dry-run] Description akan diberi label [DEPRECATED]" + (f"; folder dipindah ke archive/{name}" if archive else ""))
        print("[dry-run] Tidak ada file yang diubah.")
        return 0
    text = md.read_text(encoding="utf-8")
    text = re.sub(r"^(\s*status:\s*).*$", rf"\g<1>{status}", text, count=1, flags=re.M)
    if re.search(r"^\s*replaced-by:", text, re.M):
        text = re.sub(r"^(\s*replaced-by:\s*).*$", rf'\g<1>"{replaced_by}"', text, count=1, flags=re.M)
    else:
        text = re.sub(r"^(\s*status:.*)$", rf'\1\n  replaced-by: "{replaced_by}"', text, count=1, flags=re.M)
    note = f"[DEPRECATED: pakai {replaced_by}] " if replaced_by != "none" else "[DEPRECATED] "
    if "[DEPRECATED" not in text:
        text = re.sub(r"^(description:\s*>-?\s*\n\s+)", lambda m: m.group(1) + note, text, count=1, flags=re.M)
    text = re.sub(r'^(\s*last-reviewed:\s*).*$', rf'\g<1>"{dt.date.today().isoformat()}"', text, count=1, flags=re.M)
    md.write_text(text, encoding="utf-8")
    print(f"\nStatus '{name}' → {status}; replaced-by: {replaced_by}")
    if archive:
        ARCHIVE_DIR.mkdir(exist_ok=True)
        target = ARCHIVE_DIR / name
        if target.exists():
            print(f"archive/{name} sudah ada; pindahkan manual.")
            return 1
        shutil.move(str(skill_dir), str(target))
        print(f"Dipindah ke archive/{name} (tidak lagi masuk katalog maupun instalasi).")
    print("\nLangkah berikutnya:")
    if deps:
        print("  1. Perbarui rujukan di atas ke skill pengganti (atau hapus rujukannya).")
    print("  2. python scripts/skills_catalog.py build")
    print("  3. python scripts/install_skills.py --target agents claude --prune   # bersihkan dari AI agent")
    print(f"  4. git commit -m \"chore({name}): {status}\"")
    return 0


def restore(name: str, dry_run: bool = False) -> int:
    """Kembalikan skill dari archive/ (atau status deprecated) menjadi active."""
    src = ARCHIVE_DIR / name
    dest = SKILLS_DIR / name
    if not (src / "SKILL.md").is_file() and not (dest / "SKILL.md").is_file():
        print(f"Skill '{name}' tidak ditemukan di archive/ maupun skills/.")
        return 1
    if (src / "SKILL.md").is_file() and dest.exists():
        print(f"skills/{name} sudah ada; tidak bisa memulihkan dari archive/.")
        return 1
    where = src if (src / "SKILL.md").is_file() else dest
    if dry_run:
        print(f"[dry-run] '{name}' akan dipulihkan ke skills/{name} dengan status active (tanpa label DEPRECATED).")
        return 0
    if where == src:
        shutil.move(str(src), str(dest))
    md = dest / "SKILL.md"
    text = md.read_text(encoding="utf-8")
    text = re.sub(r"^(\s*status:\s*).*$", r"\g<1>active", text, count=1, flags=re.M)
    text = re.sub(r"^\s*replaced-by:.*\n", "", text, count=1, flags=re.M)
    text = re.sub(r"\[DEPRECATED[^\]]*\]\s*", "", text, count=1)
    md.write_text(text, encoding="utf-8")
    print(f"'{name}' dipulihkan ke skills/{name} (status active). Jalankan build lalu install.")
    return 0


# ---------- cli ----------

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    for c in ("validate", "build", "roles", "packages"):
        sub.add_parser(c)
    sp = sub.add_parser("search")
    sp.add_argument("text", nargs="?", default="")
    sp.add_argument("--exact", "-e", action="store_true", help="cari frasa persis")
    for f in ("domain", "type", "phase", "role", "status"):
        sp.add_argument(f"--{f}")
    rp = sub.add_parser("retire")
    rp.add_argument("name")
    g = rp.add_mutually_exclusive_group(required=True)
    g.add_argument("--replaced-by")
    g.add_argument("--no-replacement", action="store_true")
    rp.add_argument("--archive", action="store_true", help="pindahkan ke archive/ (keluar dari katalog dan instalasi)")
    rp.add_argument("--dry-run", action="store_true", help="tampilkan dampak tanpa mengubah file")
    sp_restore = sub.add_parser("restore")
    sp_restore.add_argument("name")
    sp_restore.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    tax = load_yaml(ROOT / "taxonomy.yaml")
    skills = load_skills()
    errors, warnings = validate(skills, tax)
    perr, pwarn = validate_packages(load_packages(), load_roles())
    errors += perr
    warnings += pwarn

    if args.cmd in ("validate", "build"):
        for w in warnings:
            print(f"WARN  {w}")
        for e in errors:
            print(f"ERROR {e}")
        print(f"\n{len(skills)} skill, {len(load_packages())} paket, {len(errors)} error, {len(warnings)} warning")
        if errors:
            return 1
        if args.cmd == "build":
            entries = build(skills, tax, errors)
            print(f"Ditulis: catalog.json, index.md, catalog.html ({len(entries)} skill)")
        return 0
    if args.cmd == "retire":
        return retire(args.name, "none" if args.no_replacement else args.replaced_by, args.archive, skills, args.dry_run)
    if args.cmd == "restore":
        return restore(args.name, args.dry_run)

    entries = [to_entry(s) for s in skills if "fm" in s and "name" in s["fm"]] + load_vendor() + load_upstream()
    if args.cmd == "roles":
        role_report(entries)
        return 0
    if args.cmd == "packages":
        package_report(entries)
        return 0
    filters = {"domain": args.domain, "type": args.type, "phase": args.phase, "roles": args.role, "status": args.status}
    term_w = shutil.get_terminal_size((120, 24)).columns
    for score, e in search(entries, args.text, filters, exact=args.exact):
        prefix = f"{e['name']:32} v{e['version']:8} {e['status']:10} [{e['domain']}/{e['phase']}]"
        tags = ", ".join(e["tags"])
        if tags:
            avail = max(12, term_w - len(prefix) - 9)
            if len(tags) > avail:
                tags = tags[: avail - 3].rstrip(", ") + "..."
            print(f"{prefix}  tags: {tags}")
        else:
            print(prefix)
    return 0


if __name__ == "__main__":
    sys.exit(main())
