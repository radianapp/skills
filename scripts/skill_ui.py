#!/usr/bin/env python3
"""skill ui — Skill Manager lokal (web) untuk repo skill ini.

  skill ui                    buka di browser (http://127.0.0.1:8765)
  skill ui --port 9000 --no-browser

Fitur: Library + detail, skill baru (template/AI), paket & role (lihat kesiapan, edit tervalidasi), verifikasi/preflight, toggle skill per AI agent, preset (role/paket),
install dari Git/lokal (vendor), edit/arsip/hapus skill, skenario uji yang disarankan AI, laporan.

Keamanan: hanya mendengarkan 127.0.0.1; setiap aksi yang mengubah data butuh token sesi dan
header Host yang valid; aksi berat selalu punya dry-run dan konfirmasi di UI; hapus butuh mengetik
nama skill. Server memakai modul CLI yang sama (skills_catalog, skills_check, install_skills,
skills_vendor), jadi hasilnya identik dengan perintah `skill ...`.
"""
from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import difflib
import html
import io
import json
import re
import secrets
import shlex
import shutil
import subprocess
import sys
import threading
import time
import uuid
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
STATIC = SCRIPTS / "skill_ui_static"
sys.path.insert(0, str(SCRIPTS))

import install_skills as ins  # noqa: E402
import skill_cli as sc  # noqa: E402
import skill_summary as ss  # noqa: E402
import skills_catalog as cat  # noqa: E402
import skills_check as chk  # noqa: E402
import skills_repo  # noqa: E402
import skills_vendor as sv  # noqa: E402

PY = sys.executable
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,62}$")
TOKEN = secrets.token_urlsafe(24)
PRINT_LOCK = threading.Lock()  # modul CLI mencetak ke stdout; tangkap satu per satu
JOBS: dict[str, dict] = {}


class ApiError(Exception):
    def __init__(self, message: str, status: int = 400):
        super().__init__(message)
        self.status = status


# ---------- util ----------

def capture(fn, *args, **kwargs) -> tuple[int, str]:
    """Jalankan fungsi CLI yang mencetak ke stdout; kembalikan (kode, teks)."""
    buf = io.StringIO()
    with PRINT_LOCK, contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        try:
            rc = fn(*args, **kwargs)
        except SystemExit as exc:
            rc = 1 if exc.code not in (0, None) else 0
            if isinstance(exc.code, str):
                print(exc.code)
        except Exception as exc:  # noqa: BLE001 - tampilkan ke UI, jangan matikan server
            rc = 1
            print(f"Galat: {exc}")
    return int(rc or 0), buf.getvalue()


def need_name(name: str) -> str:
    if not isinstance(name, str) or not NAME_RE.match(name):
        raise ApiError("Nama skill tidak valid (huruf kecil, angka, tanda hubung).")
    return name


def skill_path(name: str, allow_vendor: bool = False) -> Path:
    need_name(name)
    for base in ((ROOT / "skills", ROOT / "vendor") if allow_vendor else (ROOT / "skills",)):
        if (base / name / "SKILL.md").is_file():
            return base / name
    raise ApiError(f"Skill '{name}' tidak ditemukan.", 404)


def resolve(cmd: list[str]) -> list[str]:
    """Windows: pakai path lengkap agar .cmd (npx, claude) bisa dijalankan CreateProcess."""
    exe = shutil.which(cmd[0])
    return [exe, *cmd[1:]] if exe else cmd


def sh(cmd: list[str], cwd: Path = ROOT, timeout: int = 600) -> tuple[int, str]:
    cmd = resolve(cmd)
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, encoding="utf-8", errors="replace")
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except subprocess.TimeoutExpired:
        return 124, f"Waktu habis setelah {timeout} detik."
    except FileNotFoundError:
        return 127, f"Perintah tidak ditemukan: {cmd[0]}"
    except FileNotFoundError as exc:
        return 127, f"Perintah tidak ditemukan: {exc}"


def start_job(title: str, cmd: list[str], cwd: Path = ROOT, then=None) -> dict:
    job = {"id": uuid.uuid4().hex[:10], "title": title, "status": "running", "log": "", "rc": None,
           "started": time.time(), "result": None}
    JOBS[job["id"]] = job

    def work():
        try:
            proc = subprocess.Popen(resolve(cmd), cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                    encoding="utf-8", errors="replace")
            for line in proc.stdout:  # type: ignore[union-attr]
                job["log"] += line
            job["rc"] = proc.wait()
        except FileNotFoundError as exc:
            job["log"] += f"Perintah tidak ditemukan: {exc}\n"
            job["rc"] = 127
        if then:
            try:
                job["result"] = then(job)
            except Exception as exc:  # noqa: BLE001
                job["log"] += f"\nGalat pasca-proses: {exc}\n"
                job["rc"] = job["rc"] or 1
        job["status"] = "done" if job["rc"] == 0 else "failed"

    threading.Thread(target=work, daemon=True).start()
    return {"job": job["id"]}


def rebuild_catalog() -> str:
    return sh([PY, str(SCRIPTS / "skills_catalog.py"), "build"])[1]


# ---------- baca data ----------

def tax() -> dict:
    return cat.load_yaml(ROOT / "taxonomy.yaml")


def agent_groups() -> list[dict]:
    """Folder skill per AI agent (agent yang berbagi folder digabung)."""
    groups: dict[str, dict] = {}
    for name, (user_dir, _proj, note) in ins.TARGETS.items():
        d = Path(user_dir).expanduser()
        g = groups.setdefault(str(d), {"dir": str(d), "agents": [], "notes": []})
        g["agents"].append(name)
        g["notes"].append(note)
    out = []
    for g in groups.values():
        d = Path(g["dir"])
        skills = {}
        if d.is_dir():
            for child in sorted(d.iterdir()):
                if (child / "SKILL.md").is_file():
                    skills[child.name] = {"ours": bool(ins.ours(child)), "owner": ins.owner(child)}
        g["exists"] = d.is_dir()
        g["skills"] = skills
        g["id"] = "+".join(g["agents"])
        out.append(g)
    return out


def all_entries() -> list[dict]:
    entries = []
    for s in cat.load_skills():
        if "fm" in s:
            entries.append(cat.to_entry(s))
        else:
            entries.append({"name": s["dir"], "source": "repo", "description": s.get("error", ""), "status": "error",
                            "domain": s["dir"].split("-")[0], "tags": [], "roles": [], "path": s["path"], "version": "",
                            "evals": {"cases": 0}})
    entries += cat.load_vendor()
    return entries


def presets() -> list[dict]:
    names = {e["name"]: e for e in all_entries()}
    out = []
    for r in cat.load_roles():
        req = list((r.get("skills") or {}).get("required") or [])
        opt = list((r.get("skills") or {}).get("optional") or [])
        doms = (r.get("select") or {}).get("domain") or []
        extra = [n for n, e in names.items() if e.get("domain") in doms and e.get("status") == "active" and n not in req + opt]
        out.append({"id": "role:" + r["id"], "kind": "role", "name": r["id"], "description": r.get("description", ""),
                    "required": req, "optional": opt + extra})
    for p in cat.load_packages():
        refs = list((p.get("lead") or {}).get("skills") or [])
        for st in p.get("stages") or []:
            refs += st.get("skills") or []
        out.append({"id": "package:" + p["id"], "kind": "package", "name": p.get("name") or p["id"],
                    "description": p.get("goal", ""), "required": sorted(set(refs)), "optional": []})
    for o in out:
        o["missing"] = [n for n in o["required"] + o["optional"] if n not in names]
    return out


def overview() -> dict:
    entries = all_entries()
    groups = agent_groups()
    by_status: dict[str, int] = {}
    for e in entries:
        by_status[e.get("status", "")] = by_status.get(e.get("status", ""), 0) + 1
    domains: dict[str, int] = {}
    for e in entries:
        domains[e.get("domain", "")] = domains.get(e.get("domain", ""), 0) + 1
    ev = [e for e in entries if (e.get("evals") or {}).get("cases")]
    return {"repo": skills_repo.repo_id(), "version": (ROOT / "VERSION").read_text().strip() if (ROOT / "VERSION").is_file() else "?",
            "skills": len(entries), "by_status": by_status, "domains": domains,
            "with_evals": len(ev), "eval_passed": sum(1 for e in ev if e["evals"].get("passed") and e["evals"].get("passed") == e["evals"].get("total")),
            "agents": [{"id": g["id"], "dir": g["dir"], "exists": g["exists"], "count": len(g["skills"]),
                        "ours": sum(1 for v in g["skills"].values() if v["ours"])} for g in groups],
            "summaries": ss.counts(), "ai_cli": sc.detect_ai(sc.load_config()), "ai_model": sc.load_config().get("ai_model") or "", "eval_report_lang": sc.eval_lang(sc.load_config()), "upstream": str(skills_repo.upstream_root() or "")}


RUN_ID = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}-\d{2}-\d{2}-\d{3}Z$")


def eval_detail(d: Path) -> dict:
    ev = d / "evals"
    cases = []
    if ev.is_dir():
        for c in sorted(p for p in ev.iterdir() if (p / "prompt.md").is_file()):
            graders = []
            for g in sorted((c / "graders").glob("*.md")) if (c / "graders").is_dir() else []:
                graders.append({"name": g.stem, "text": g.read_text(encoding="utf-8", errors="replace")})
            cy = c / "case.yaml"
            cases.append({"name": c.name, "prompt": (c / "prompt.md").read_text(encoding="utf-8", errors="replace"),
                          "case": cy.read_text(encoding="utf-8", errors="replace") if cy.is_file() else "", "graders": graders})
    last = {}
    lf = ev / "last-run.json"
    if lf.is_file():
        try:
            last = json.loads(lf.read_text(encoding="utf-8"))
        except ValueError:
            pass
    report = {}
    md = ev / "last-run.md"
    if md.is_file():
        txt = md.read_text(encoding="utf-8", errors="replace")
        report = {"html": md_to_html(txt)[0], "lang": "en" if txt.startswith("# Eval result") else "id",
                  "updated": dt.datetime.fromtimestamp(md.stat().st_mtime).strftime("%Y-%m-%d %H:%M")}
    res = ev / "results"
    runs = sorted((p.name for p in res.iterdir() if RUN_ID.match(p.name) and (p / "report.html").is_file()),
                  reverse=True)[:10] if res.is_dir() else []
    return {"cases": cases, "last_run": last, "report": report, "runs": runs}


def skill_detail(name: str) -> dict:
    d = skill_path(name, allow_vendor=True)
    vendor = d.parent.name == "vendor"
    entry = next((e for e in all_entries() if e["name"] == name or e.get("path", "").endswith(f"{d.name}/SKILL.md")), {})
    _, findings = chk.scan_skill(d)
    files = [p.relative_to(d).as_posix() for p in sorted(d.rglob("*")) if p.is_file() and "evals" not in p.relative_to(d).parts]
    installed = {g["id"]: g["skills"].get(d.name) for g in agent_groups()}
    return {"name": d.name, "vendor": vendor, "entry": entry, "raw": (d / "SKILL.md").read_text(encoding="utf-8"),
            "files": files, "findings": findings, "installed": installed,
            "dependents": [] if vendor else cat.dependents(d.name, cat.load_skills()),
            "evals": eval_detail(d), "summary": ss.read_summary(d.name), "vendor_meta": sv.read_meta(d) if vendor else {}}


# ---------- verifikasi ----------

def verify_content() -> dict:
    counts = {"HIGH": 0, "MEDIUM": 0, "LOW": 0, "INFO": 0}
    rows = []
    dirs = [p for base in (ROOT / "skills", ROOT / "vendor") if base.is_dir() for p in sorted(base.iterdir()) if (p / "SKILL.md").is_file()]
    for d in dirs:
        _, findings = chk.scan_skill(d)
        for f in findings:
            counts[f["severity"]] = counts.get(f["severity"], 0) + 1
            if f["severity"] != "INFO":
                rows.append(f)
    return {"counts": counts, "findings": rows, "scanned": len(dirs)}


def verify_standard() -> dict:
    skills = cat.load_skills()
    errors, warnings = cat.validate(skills, tax())
    perr, pwarn = cat.validate_packages(cat.load_packages(), cat.load_roles())
    return {"errors": errors + perr, "warnings": warnings + pwarn, "skills": len(skills)}


def verify_preflight() -> dict:
    with PRINT_LOCK, contextlib.redirect_stdout(io.StringIO()):
        rows, decision = chk.preflight([])
    return {"rows": [{"check": n, "status": s, "detail": d} for n, s, d in rows], "decision": decision}


def verify_vendor() -> list[dict]:
    out = []
    for d in sorted(p for p in (ROOT / "vendor").iterdir() if p.is_dir()) if (ROOT / "vendor").is_dir() else []:
        m = sv.read_meta(d)
        out.append({"name": d.name, "ok": m.get("sha256") == sv.tree_hash(d), "license": m.get("license", "-"),
                    "source": m.get("source", "-")})
    return out


# ---------- aksi: toggle & preset ----------

def find_group(gid: str) -> dict:
    for g in agent_groups():
        if g["id"] == gid:
            return g
    raise ApiError("AI agent tidak dikenal.")


def src_dir(name: str) -> Path:
    return skill_path(name, allow_vendor=True)


def act_toggle(body: dict) -> dict:
    g = find_group(body.get("agent", ""))
    name = need_name(body.get("skill", ""))
    enable, dry = bool(body.get("enable")), bool(body.get("dry_run"))
    target = Path(g["dir"])
    dest = target / name
    if enable:
        cfg = sc.load_config()
        rc, out = capture(ins.install, [src_dir(name)], target, cfg.get("mode", "copy"), False, False, dry)
    else:
        if not (dest.exists() or dest.is_symlink()):
            return {"ok": True, "output": f"{name} memang tidak terpasang di {target}."}
        if not ins.ours(dest):
            raise ApiError(f"{name} di {target} bukan dipasang oleh repo ini; tidak dihapus dari UI.")
        rc, out = capture(ins.remove, dest, dry)
        out = out or f"{'[dry-run] ' if dry else ''}Hapus {dest}"
    return {"ok": rc == 0, "output": out, "dry_run": dry}


def act_preset(body: dict) -> dict:
    pre = next((p for p in presets() if p["id"] == body.get("preset")), None)
    if not pre:
        raise ApiError("Preset tidak ditemukan.")
    agents = [find_group(a) for a in body.get("agents") or []]
    if not agents:
        raise ApiError("Pilih minimal satu AI agent.")
    names = pre["required"] + (pre["optional"] if body.get("include_optional") else [])
    names = [n for n in dict.fromkeys(names) if n not in pre["missing"]]
    only, dry = body.get("mode") == "only", bool(body.get("dry_run"))
    cfg = sc.load_config()
    log = []
    for g in agents:
        target = Path(g["dir"])
        rc, out = capture(ins.install, [src_dir(n) for n in names], target, cfg.get("mode", "copy"), False, False, dry)
        log.append(out)
        if only and target.is_dir():
            for child in sorted(target.iterdir()):
                if child.name not in names and (child / "SKILL.md").is_file() and ins.ours(child):
                    log.append(f"  {'[dry-run] ' if dry else ''}NONAKTIF {child.name}")
                    if not dry:
                        ins.remove(child, False)
    if pre["missing"]:
        log.append("Dilewati (belum ada di repo): " + ", ".join(pre["missing"]))
    return {"ok": True, "output": "\n".join(log), "dry_run": dry}


# ---------- aksi: vendor ----------

def act_vendor(body: dict) -> dict:
    source = (body.get("source") or "").strip()
    if not source:
        raise ApiError("Isi URL Git atau path lokal.")
    if source.startswith("-"):
        raise ApiError("Sumber tidak valid.")
    name = body.get("name") or None
    if name:
        need_name(name)
    dry = bool(body.get("dry_run"))
    rc, out = capture(sv.add, source, (body.get("subdir") or "").strip(), (body.get("ref") or "").strip() or None,
                      name, bool(body.get("allow_risky")), bool(body.get("force")), dry)
    if rc == 0 and not dry:
        out += "\n" + rebuild_catalog()
    return {"ok": rc == 0, "output": out, "dry_run": dry}


# ---------- aksi: edit, arsip, hapus ----------

def check_skill_text(name: str, text: str) -> list[str]:
    fm, _, err = chk.read_frontmatter(text)
    problems = []
    if err or fm is None:
        return [err or "Frontmatter tidak terbaca."]
    if fm.get("name") != name:
        problems.append(f"name di frontmatter ('{fm.get('name')}') harus sama dengan nama folder ('{name}').")
    desc = " ".join(str(fm.get("description", "")).split())
    if not desc:
        problems.append("description wajib diisi.")
    if len(desc) > 1024:
        problems.append(f"description {len(desc)} karakter (maksimal 1024).")
    if "<" in desc or ">" in desc:
        problems.append("description tidak boleh memuat < atau >.")
    return problems


def act_save(body: dict) -> dict:
    name = need_name(body.get("name", ""))
    d = skill_path(name)
    text = str(body.get("content", "")).replace("\r\n", "\n")
    problems = check_skill_text(name, text)
    old = (d / "SKILL.md").read_text(encoding="utf-8").replace("\r\n", "\n")
    diff = "".join(difflib.unified_diff(old.splitlines(True), text.splitlines(True), "SKILL.md (sekarang)", "SKILL.md (baru)", n=2))
    if problems:
        return {"ok": False, "errors": problems, "diff": diff}
    if body.get("dry_run"):
        return {"ok": True, "dry_run": True, "diff": diff or "(tidak ada perubahan)"}
    if text == old:
        return {"ok": True, "diff": "(tidak ada perubahan)"}
    before = set(verify_standard()["errors"])
    (d / "SKILL.md").write_text(text, encoding="utf-8")
    after = verify_standard()["errors"]
    new = [e for e in after if e not in before]
    if new:
        (d / "SKILL.md").write_text(old, encoding="utf-8")  # kembalikan
        return {"ok": False, "errors": new + ["Perubahan dibatalkan dan file dikembalikan."], "diff": diff}
    return {"ok": True, "diff": diff, "note": rebuild_catalog().strip().splitlines()[-1:]}


def act_retire(body: dict) -> dict:
    name = need_name(body.get("name", ""))
    skill_path(name)
    repl = body.get("replaced_by") or "none"
    dry = bool(body.get("dry_run"))
    rc, out = capture(cat.retire, name, repl if repl != "none" else "none", bool(body.get("archive")), cat.load_skills(), dry)
    if rc == 0 and not dry:
        out += "\n" + rebuild_catalog()
    return {"ok": rc == 0, "output": out, "dry_run": dry}


def act_restore(body: dict) -> dict:
    name = need_name(body.get("name", ""))
    dry = bool(body.get("dry_run"))
    rc, out = capture(cat.restore, name, dry)
    if rc == 0 and not dry:
        out += "\n" + rebuild_catalog()
    return {"ok": rc == 0, "output": out, "dry_run": dry}


def ensure_ignored(entry: str) -> None:
    gi = ROOT / ".gitignore"
    text = gi.read_text(encoding="utf-8") if gi.is_file() else ""
    if entry not in text.splitlines():
        gi.write_text(text.rstrip("\n") + ("\n" if text else "") + entry + "\n", encoding="utf-8")


def act_delete(body: dict) -> dict:
    name = need_name(body.get("name", ""))
    d = skill_path(name)
    deps = cat.dependents(name, cat.load_skills())
    installed = [g["id"] for g in agent_groups() if name in g["skills"] and g["skills"][name]["ours"]]
    plan = [f"Folder skills/{name} akan dipindah ke .trash/ (tidak dihapus permanen; riwayat git tetap ada)."]
    if deps:
        plan.append("Masih dirujuk oleh:\n" + "\n".join("  - " + x for x in deps))
    if installed:
        plan.append("Masih terpasang di: " + ", ".join(installed) + " (lepas dulu lewat toggle atau 'skill sync').")
    if body.get("dry_run"):
        return {"ok": True, "dry_run": True, "output": "\n".join(plan), "blocked": bool(deps)}
    if body.get("confirm") != name:
        raise ApiError("Ketik nama skill persis untuk konfirmasi hapus.")
    if deps and not body.get("force"):
        raise ApiError("Skill masih dirujuk. Pensiunkan/arsipkan dulu, atau centang paksa.")
    ensure_ignored(".trash/")
    dest = ROOT / ".trash" / f"{name}-{dt.datetime.now():%Y%m%d-%H%M%S}"
    dest.parent.mkdir(exist_ok=True)
    shutil.move(str(d), str(dest))
    return {"ok": True, "output": f"Dipindah ke {dest.relative_to(ROOT).as_posix()}\n" + rebuild_catalog()}


# ---------- uji skill dengan skenario AI ----------

def ai_command(prompt: str) -> list[str]:
    cfg = sc.load_config()
    agent = sc.detect_ai(cfg)
    if not agent:
        raise ApiError("Tidak ada AI CLI (claude, codex, gemini, agy) di PATH.")
    return sc.ai_command_for(agent, cfg, prompt, readonly=True)  # claude: hanya baca; model sesuai ai_model


def suggest_prompt(name: str) -> str:
    return (f"Baca skills/{name}/SKILL.md beserta references/ dan assets/-nya. JANGAN mengubah file apa pun.\n"
            "Usulkan 3 skenario uji perilaku (test case) yang realistis untuk skill ini: 1 jalur utama, "
            "1 kasus tepi atau input tidak lengkap, 1 kasus yang menguji batasan/keamanan skill (mis. hal yang "
            "TIDAK boleh dilakukan). Prompt user ditulis seperti ucapan nyata (Bahasa Indonesia), spesifik.\n"
            "Balas HANYA dengan JSON array (tanpa teks lain, tanpa code fence), tiap elemen:\n"
            '{"name":"kebab-case-pendek","prompt":"...","expected_outcome":"1-2 kalimat","graders":'
            '[{"name":"nama-pendek","focus":"outcome|trace","weight":1,"check":"pernyataan yang bisa diverifikasi"}]}\n'
            "Setiap skenario 2-4 grader yang objektif dan menunjuk hasil, bukan cara kerja internal.")


def parse_scenarios(text: str) -> list[dict]:
    a, b = text.find("["), text.rfind("]")
    if a < 0 or b < a:
        raise ValueError("AI tidak mengembalikan JSON array.")
    data = json.loads(text[a:b + 1])
    clean = []
    for i, s in enumerate(data[:6], 1):
        nm = re.sub(r"[^a-z0-9-]+", "-", str(s.get("name", f"skenario-{i}")).lower()).strip("-")[:48] or f"skenario-{i}"
        graders = [{"name": re.sub(r"[^a-z0-9-]+", "-", str(g.get("name", f"g{j}")).lower()).strip("-")[:32] or f"g{j}",
                    "focus": "trace" if g.get("focus") == "trace" else "outcome",
                    "weight": int(g.get("weight", 1) or 1), "check": str(g.get("check", "")).strip()}
                   for j, g in enumerate(s.get("graders") or [], 1) if str(g.get("check", "")).strip()]
        if str(s.get("prompt", "")).strip() and graders:
            clean.append({"name": nm, "prompt": str(s["prompt"]).strip(),
                          "expected_outcome": str(s.get("expected_outcome", "")).strip(), "graders": graders})
    if not clean:
        raise ValueError("Tidak ada skenario valid dalam jawaban AI.")
    return clean


def act_suggest(body: dict) -> dict:
    name = need_name(body.get("name", ""))
    skill_path(name)
    cmd = ai_command(suggest_prompt(name))

    def then(job):
        return {"scenarios": parse_scenarios(job["log"])}

    return start_job(f"Saran skenario uji: {name}", cmd, ROOT, then)


def act_save_cases(body: dict) -> dict:
    name = need_name(body.get("name", ""))
    d = skill_path(name)
    saved, skipped = [], []
    for s in body.get("scenarios") or []:
        cn = re.sub(r"[^a-z0-9-]+", "-", str(s.get("name", "")).lower()).strip("-")
        if not cn:
            continue
        case = d / "evals" / cn
        if case.exists():
            skipped.append(cn)
            continue
        if body.get("dry_run"):
            saved.append(cn)
            continue
        (case / "graders").mkdir(parents=True)
        (case / "prompt.md").write_text(
            f"---\ntags: [{name}]\nmax_turns: 25\ntimeout_seconds: 600\nallowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]\n---\n\n"
            + str(s.get("prompt", "")).strip() + "\n", encoding="utf-8")
        outcome = str(s.get("expected_outcome", "")).strip().replace("\n", "\n  ")
        (case / "case.yaml").write_text(f'schema_version: "1.1"\nname: {cn}\nexpected_outcome: |\n  {outcome}\n', encoding="utf-8")
        for i, g in enumerate(s.get("graders") or [], 1):
            gn = re.sub(r"[^a-z0-9-]+", "-", str(g.get("name", f"g{i}")).lower()).strip("-") or f"g{i}"
            (case / "graders" / f"{i:02d}-{gn}.md").write_text(
                f"---\ntype: llm\nfocus: {'trace' if g.get('focus') == 'trace' else 'outcome'}\nweight: {int(g.get('weight', 1) or 1)}\n---\n\n"
                f"{str(g.get('check', '')).strip()}\n", encoding="utf-8")
        saved.append(cn)
    return {"ok": True, "saved": saved, "skipped": skipped, "dry_run": bool(body.get("dry_run"))}


def act_run_eval(body: dict) -> dict:
    name = need_name(body.get("name", ""))
    skill_path(name)
    cmd = [PY, str(SCRIPTS / "skill_cli.py"), "eval", name] + (["--full"] if body.get("full") else []) + (["--dry-run"] if body.get("dry_run") else ["--yes"])
    return start_job(f"Eval {name}" + (" (dry-run)" if body.get("dry_run") else ""), cmd)


def act_eval_report(body: dict) -> dict:
    """Tulis ulang evals/last-run.md dalam bahasa lain dari hasil terakhir (tanpa menjalankan eval, gratis)."""
    name = need_name(body.get("name", ""))
    skill_path(name)
    lang = body.get("lang") if body.get("lang") in ("id", "en") else "id"
    r = subprocess.run([PY, str(SCRIPTS / "skill_cli.py"), "eval", name, "--report-only", "--lang", lang],
                       cwd=ROOT, capture_output=True, text=True, timeout=60)
    if r.returncode:
        raise ApiError((r.stdout + r.stderr).strip()[-400:] or "Gagal menulis ulang laporan.")
    return {"ok": True, "lang": lang}


def act_summary(body: dict) -> dict:
    """Buat/perbarui ringkasan bahasa sederhana: satu skill (name) atau semua yang belum/usang (all)."""
    cli = [PY, str(SCRIPTS / "skill_cli.py"), "summarize"]
    if body.get("all"):
        cmd, title = cli + ["--all"], "Ringkasan sederhana: semua yang belum/usang"
    else:
        name = need_name(body.get("name", ""))
        src_dir(name)  # skill sendiri maupun vendor
        cmd, title = cli + [name], f"Ringkasan sederhana: {name}"
    cmd += ["--dry-run"] if body.get("dry_run") else ["--yes"]
    return start_job(title + (" (dry-run)" if body.get("dry_run") else ""), cmd)


def act_ai_edit(body: dict) -> dict:
    name = need_name(body.get("name", ""))
    skill_path(name)
    instruction = str(body.get("instruction", "")).strip()
    if not instruction:
        raise ApiError("Tulis instruksi untuk AI.")
    cmd = [PY, str(SCRIPTS / "skill_cli.py"), "ai", name, instruction] + (["--dry-run"] if body.get("dry_run") else [])
    return start_job(f"AI edit {name}" + (" (dry-run)" if body.get("dry_run") else ""), cmd)


# ---------- paket & role ----------

DEF_DIRS = {"package": ROOT / "packages", "role": ROOT / "roles"}
DEF_TEMPLATES = {
    "package": """id: {id}
name: Nama Paket yang Mudah Dibaca
version: "0.1.0"
status: draft             # draft | active | deprecated
goal: Hasil akhir yang diharapkan
when_to_use: Kapan paket ini dipilih
inputs:
  - Input dari manusia
outputs:
  - Artefak akhir
lead:
  role: lead-agent
  skills: [meta-package-runner, agent-handoff, agent-ask-human]
stages:
  - id: S1
    name: Nama tahap
    agent: developer
    skills: [dev-code-patterns]
    output: artefak-tahap-1.md
    gate: Persetujuan manusia (opsional)
metrics:
  - Ukuran keberhasilan
risks:
  - Risiko → mitigasi
""",
    "role": """id: {id}
description: Apa yang dikerjakan agen ini.
skills:
  required: []
  optional: []
tools: [filesystem]
handoff_to: []
""",
}


def def_path(kind: str, ident: str) -> Path:
    if kind not in DEF_DIRS:
        raise ApiError("Jenis definisi tidak dikenal (package/role).")
    if not isinstance(ident, str) or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", ident):
        raise ApiError("ID tidak valid (kebab-case, huruf kecil).")
    return DEF_DIRS[kind] / f"{ident}.yaml"


def skill_refs(refs, names) -> list[dict]:
    return [{"name": r, "ok": r in names} for r in (refs or [])]


def definitions() -> dict:
    names = {e["name"] for e in all_entries() if e.get("status") != "error"}
    roles, pkgs = cat.load_roles(), cat.load_packages()
    errors, warnings = cat.validate_packages(pkgs, roles)
    role_ids = {r.get("id") for r in roles}
    used_by: dict[str, list[str]] = {}
    out_p = []
    for p in pkgs:
        ready, total = cat.package_readiness(p, names)
        lead = p.get("lead") or {}
        used_by.setdefault(lead.get("role"), []).append(p.get("id"))
        stages = []
        for st in p.get("stages") or []:
            used_by.setdefault(st.get("agent"), []).append(p.get("id"))
            stages.append({"id": st.get("id"), "name": st.get("name"), "agent": st.get("agent"),
                           "agent_ok": st.get("agent") in role_ids, "skills": skill_refs(st.get("skills"), names),
                           "output": st.get("output"), "gate": st.get("gate"), "depends_on": st.get("depends_on") or []})
        notes = []
        if p.get("status") == "active" and ready < total:
            notes.append("Status active, tetapi ada skill yang belum tersedia (checklist docs/PACKAGES.md §7).")
        if not any(st.get("gate") for st in p.get("stages") or []):
            notes.append("Tidak ada gate manusia di tahap mana pun.")
        out_p.append({"id": p.get("id"), "file": p["_file"], "name": p.get("name"), "version": p.get("version"),
                      "status": p.get("status"), "goal": p.get("goal"), "when_to_use": p.get("when_to_use"),
                      "inputs": p.get("inputs") or [], "outputs": p.get("outputs") or [],
                      "lead": {"role": lead.get("role"), "skills": skill_refs(lead.get("skills"), names)},
                      "stages": stages, "ready": ready, "total": total, "notes": notes,
                      "metrics": p.get("metrics") or [], "risks": p.get("risks") or []})
    out_r = []
    for r in roles:
        sk = r.get("skills") or {}
        out_r.append({"id": r.get("id"), "file": r["_file"], "description": r.get("description"),
                      "required": skill_refs(sk.get("required"), names), "optional": skill_refs(sk.get("optional"), names),
                      "select": r.get("select") or {}, "tools": r.get("tools") or [], "handoff_to": r.get("handoff_to") or [],
                      "used_by": sorted({x for x in used_by.get(r.get("id"), []) if x})})
    return {"packages": out_p, "roles": out_r, "errors": errors, "warnings": warnings}


def def_source(q: dict) -> dict:
    kind, ident = (q.get("kind") or [""])[0], (q.get("id") or [""])[0]
    path = def_path(kind, ident)
    if not path.is_file():
        raise ApiError("Definisi tidak ditemukan.", 404)
    return {"kind": kind, "id": ident, "content": path.read_text(encoding="utf-8")}


def def_template(q: dict) -> dict:
    kind, ident = (q.get("kind") or [""])[0], (q.get("id") or [""])[0]
    path = def_path(kind, ident)
    if path.exists():
        raise ApiError(f"{path.parent.name}/{path.name} sudah ada.")
    return {"kind": kind, "id": ident, "content": DEF_TEMPLATES[kind].format(id=ident)}


def act_def_save(body: dict) -> dict:
    """Simpan paket/role: YAML harus valid, lolos skema, dan tidak menambah error validasi."""
    import yaml
    kind, ident, create = body.get("kind"), body.get("id"), bool(body.get("create"))
    path = def_path(kind, ident)
    if create and path.exists():
        raise ApiError(f"{path.parent.name}/{path.name} sudah ada.")
    if not create and not path.is_file():
        raise ApiError("Definisi tidak ditemukan.", 404)
    text = str(body.get("content", "")).replace("\r\n", "\n")
    old = "" if create else path.read_text(encoding="utf-8").replace("\r\n", "\n")
    diff = "".join(difflib.unified_diff(old.splitlines(True), text.splitlines(True), f"{path.name} (sekarang)", f"{path.name} (baru)", n=2))
    try:
        data = yaml.safe_load(text)
    except yaml.YAMLError as exc:
        return {"ok": False, "errors": [f"YAML tidak valid: {exc}"], "diff": diff}
    if not isinstance(data, dict):
        return {"ok": False, "errors": ["Isi harus berupa objek YAML (key: value)."], "diff": diff}
    if data.get("id") != ident:
        return {"ok": False, "errors": [f"Field id harus '{ident}' (sama dengan nama file)."], "diff": diff}
    roles, pkgs = cat.load_roles(), cat.load_packages()
    before = set(cat.validate_packages(pkgs, roles)[0])
    item = data | {"_file": path.name}
    if kind == "package":
        pkgs = [p for p in pkgs if p["_file"] != path.name] + [item]
    else:
        roles = [r for r in roles if r["_file"] != path.name] + [item]
    errors, warnings = cat.validate_packages(pkgs, roles)
    new = [e for e in errors if e not in before]
    if new:
        return {"ok": False, "errors": new, "diff": diff}
    names = {e["name"] for e in all_entries()}
    refs = list((data.get("skills") or {}).get("required") or []) + list((data.get("skills") or {}).get("optional") or []) \
        if kind == "role" else list((data.get("lead") or {}).get("skills") or []) + [s for st in data.get("stages") or [] for s in st.get("skills") or []]
    missing = sorted({r for r in refs if r not in names})
    mine = [w for w in warnings if f"{kind} {ident}" in w]
    if missing:
        mine.append("Skill belum ada (akan tercatat sebagai Skill Direncanakan): " + ", ".join(missing))
    if body.get("dry_run"):
        return {"ok": True, "dry_run": True, "diff": diff or "(tidak ada perubahan)", "warnings": mine}
    if text == old:
        return {"ok": True, "diff": "(tidak ada perubahan)", "warnings": mine}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return {"ok": True, "diff": diff, "warnings": mine, "note": rebuild_catalog().strip().splitlines()[-1:]}


def act_new_skill(body: dict) -> dict:
    name = need_name(body.get("name", ""))
    domains = tax().get("domains") or {}
    if name.split("-")[0] not in domains or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)+", name):
        raise ApiError("Nama harus <domain>-<subjek>. Domain: " + ", ".join(domains))
    if (ROOT / "skills" / name).exists() or (ROOT / "vendor" / name).exists():
        raise ApiError(f"Skill '{name}' sudah ada.")
    desc = str(body.get("description", "")).strip()
    if len(desc) < 20:
        raise ApiError("Tulis deskripsi minimal 20 karakter: apa yang dilakukan, kapan dipakai, kapan tidak.")
    cmd = [PY, str(SCRIPTS / "skill_cli.py"), "new", name, "--yes", "--description", desc]
    if body.get("ai"):
        cmd += ["--ai", desc]
    if body.get("dry_run"):
        cmd.append("--dry-run")
        return start_job(f"Skill baru {name} (dry-run)", cmd)
    return start_job(f"Skill baru {name}" + (" lewat AI" if body.get("ai") else ""), cmd,
                     then=lambda job: rebuild_catalog().strip().splitlines()[-1:])


# ---------- job umum ----------

def act_job(body: dict) -> dict:
    kind = body.get("kind")
    flag = ["--dry-run"] if body.get("dry_run") else ["--yes"]
    table = {
        "build": [PY, str(SCRIPTS / "skills_catalog.py"), "build"],
        "sync": [PY, str(SCRIPTS / "skill_cli.py"), "sync", *flag],
        "doctor": [PY, str(SCRIPTS / "skill_cli.py"), "doctor"],
    }
    if kind not in table:
        raise ApiError("Jenis job tidak dikenal.")
    return start_job(kind, table[kind])



# ---------- arsip & backup ----------

BACKUP_DIR = ROOT / "backups"


def list_archive() -> list[dict]:
    d = ROOT / "archive"
    out = []
    for p in sorted(d.iterdir()) if d.is_dir() else []:
        if (p / "SKILL.md").is_file():
            fm, _, _ = chk.read_frontmatter((p / "SKILL.md").read_text(encoding="utf-8", errors="replace"))
            out.append({"name": p.name, "description": " ".join(str((fm or {}).get("description", "")).split())[:240]})
    return out


def list_backups() -> list[dict]:
    if not BACKUP_DIR.is_dir():
        return []
    return [{"name": f.name, "size": f.stat().st_size, "time": dt.datetime.fromtimestamp(f.stat().st_mtime).strftime("%Y-%m-%d %H:%M")}
            for f in sorted(BACKUP_DIR.glob("skills-*.zip"), reverse=True)]


BACKUP_PARTS = ("skills", "vendor", "summaries", "roles", "packages", "archive", "taxonomy.yaml", "VERSION", "CHANGELOG.md", "skill.config.yaml")


def act_backup(body: dict) -> dict:
    import zipfile
    BACKUP_DIR.mkdir(exist_ok=True)
    ensure_ignored("backups/")
    f = BACKUP_DIR / f"skills-{dt.datetime.now():%Y%m%d-%H%M%S}.zip"
    n = 0
    with zipfile.ZipFile(f, "w", zipfile.ZIP_DEFLATED) as z:
        for part in BACKUP_PARTS:
            base = ROOT / part
            for p in ([base] if base.is_file() else sorted(base.rglob("*")) if base.is_dir() else []):
                if p.is_file() and "__pycache__" not in p.parts:
                    z.write(p, p.relative_to(ROOT).as_posix())
                    n += 1
    return {"ok": True, "output": f"Backup dibuat: backups/{f.name} ({n} file, {f.stat().st_size // 1024} KB)"}


def act_restore_backup(body: dict) -> dict:
    import zipfile
    name = str(body.get("name", ""))
    if not re.match(r"^skills-\d{8}-\d{6}\.zip$", name) or not (BACKUP_DIR / name).is_file():
        raise ApiError("Backup tidak ditemukan.", 404)
    dry = bool(body.get("dry_run"))
    with zipfile.ZipFile(BACKUP_DIR / name) as z:
        names = [n for n in z.namelist() if not n.endswith("/") and ".." not in n and not n.startswith("/")]
        changed = []
        for n in names:
            dest = ROOT / n
            if not dest.is_file() or dest.read_bytes().replace(b"\r\n", b"\n") != z.read(n).replace(b"\r\n", b"\n"):
                changed.append(n)
        lines = [f"{len(changed)} dari {len(names)} file berbeda dan akan ditimpa:"] + ["  " + c for c in changed[:80]]
        if len(changed) > 80:
            lines.append(f"  ... dan {len(changed) - 80} lagi")
        if not dry:
            act_backup({})  # simpan kondisi sekarang dulu
            for n in changed:
                (ROOT / n).parent.mkdir(parents=True, exist_ok=True)
                (ROOT / n).write_bytes(z.read(n))
            lines.append("Selesai. Kondisi sebelumnya disimpan sebagai backup baru.")
    return {"ok": True, "output": "\n".join(lines), "dry_run": dry}


# ---------- laporan ----------

CSS = """body{font:15px/1.55 system-ui,'DM Sans','Segoe UI',Arial,sans-serif;background:#FFFAF7;color:#00092C;margin:0}
main{max-width:980px;margin:0 auto;padding:32px 24px}h1,h2{font-family:Montserrat,system-ui,sans-serif;color:#142B4F}
table{border-collapse:collapse;width:100%;margin:12px 0}th,td{border:1px solid #E0E0E0;padding:6px 10px;text-align:left;vertical-align:top}
th{background:#F3F2ED}code,pre{background:#F3F2ED;border-radius:4px}pre{padding:10px;overflow:auto;white-space:pre-wrap}code{padding:1px 4px}
.ok{color:#087443}.bad{color:#B42318}.warn{color:#B54708}.meta{color:#555}
@media print{body{background:#fff}}"""


def esc(x) -> str:
    return html.escape(str(x if x is not None else ""))


def report_skill(name: str) -> str:
    det = skill_detail(name)
    e = det["entry"] or {}
    ev = det["evals"]["last_run"]
    rows = "".join(f"<tr><th>{esc(k)}</th><td>{esc(e.get(k, ''))}</td></tr>" for k in
                   ("version", "status", "domain", "type", "phase", "roles", "tags", "inputs", "outputs", "dependencies", "limitations", "example"))
    finds = "".join(f"<tr><td>{esc(f['severity'])}</td><td>{esc(f['rule'])}</td><td>{esc(f['file'])}:{esc(f['line'])}</td><td>{esc(f['message'])}</td></tr>"
                    for f in det["findings"] if f["severity"] != "INFO") or "<tr><td colspan=4 class=ok>Tidak ada temuan.</td></tr>"
    inst = "".join(f"<tr><td>{esc(k)}</td><td>{'terpasang (' + esc(v['owner']) + ')' if v else 'tidak'}</td></tr>" for k, v in det["installed"].items())
    cases = "".join(f"<tr><td>{esc(c['name'])}</td><td>{len(c['graders'])} grader</td></tr>" for c in det["evals"]["cases"]) or "<tr><td colspan=2>Belum ada test case.</td></tr>"
    last = ((f"{esc(ev.get('passed'))}/{esc(ev.get('total'))} kriteria lulus pada {esc(ev.get('date'))}" if ev.get("passed") is not None
            else f"{esc(ev.get('status') or 'dijalankan')} pada {esc(ev.get('date'))} (angka kriteria belum terbaca)") if ev else "Belum pernah dijalankan.")
    deps = "".join(f"<li>{esc(x)}</li>" for x in det["dependents"]) or "<li>Tidak ada.</li>"
    return (f"<!doctype html><html lang=id><meta charset=utf-8><title>Laporan skill {esc(name)}</title><style>{CSS}</style><main>"
            f"<h1>Laporan skill: {esc(name)}</h1><p class=meta>{esc(skills_repo.repo_id())} · dibuat {dt.datetime.now():%Y-%m-%d %H:%M}</p>"
            f"<h2>Deskripsi</h2><p>{esc(e.get('description', ''))}</p><h2>Metadata</h2><table>{rows}</table>"
            f"<h2>Pemeriksaan keamanan dan format</h2><table><tr><th>Level</th><th>Aturan</th><th>Lokasi</th><th>Pesan</th></tr>{finds}</table>"
            f"<h2>Test case</h2><p>Hasil terakhir: {last}</p><table>{cases}</table>"
            f"<h2>Terpasang di AI agent</h2><table>{inst}</table><h2>Dirujuk oleh</h2><ul>{deps}</ul>"
            f"<h2>File</h2><pre>{esc(chr(10).join(det['files']))}</pre></main></html>")


def report_all() -> str:
    ov, vc, pf = overview(), verify_content(), verify_preflight()
    rows = "".join(
        f"<tr><td><a href='/report/{esc(e['name'])}'>{esc(e['name'])}</a></td><td>{esc(e.get('version'))}</td><td>{esc(e.get('status'))}</td>"
        f"<td>{esc(e.get('domain'))}</td><td>{esc((e.get('evals') or {}).get('passed') if (e.get('evals') or {}).get('cases') else '-')}"
        f"/{esc((e.get('evals') or {}).get('total') if (e.get('evals') or {}).get('cases') else '-')}</td></tr>"
        for e in all_entries() if e.get("source") != "vendor")
    pre = "".join(f"<tr><td>{esc(r['status'])}</td><td>{esc(r['check'])}</td><td>{esc(r['detail'])}</td></tr>" for r in pf["rows"])
    c = vc["counts"]
    return (f"<!doctype html><html lang=id><meta charset=utf-8><title>Laporan skill</title><style>{CSS}</style><main>"
            f"<h1>Laporan Repo Skill: {esc(ov['repo'])} v{esc(ov['version'])}</h1><p class=meta>dibuat {dt.datetime.now():%Y-%m-%d %H:%M}</p>"
            f"<h2>Ringkasan</h2><p>{ov['skills']} skill; eval lulus penuh {ov['eval_passed']}/{ov['with_evals']}; "
            f"temuan keamanan HIGH {c['HIGH']}, MEDIUM {c['MEDIUM']}, LOW {c['LOW']}.</p>"
            f"<h2>Preflight: {esc(pf['decision'])}</h2><table><tr><th>Status</th><th>Pemeriksaan</th><th>Detail</th></tr>{pre}</table>"
            f"<h2>Skill</h2><table><tr><th>Nama</th><th>Versi</th><th>Status</th><th>Domain</th><th>Eval</th></tr>{rows}</table></main></html>")


# ---------- HTTP ----------


# ---------- Panduan (docs/WORKFLOW.md) ----------
GUIDE_DOC = ROOT / "docs" / "WORKFLOW.md"


def _md_inline(text: str) -> str:
    parts = re.split(r"(`[^`]+`)", text)
    out = []
    for part in parts:
        if part.startswith("`") and part.endswith("`") and len(part) > 1:
            out.append(f"<code>{html.escape(part[1:-1])}</code>")
            continue
        t = html.escape(part)
        t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
        t = re.sub(r"(?<![*\w])\*(?!\s)(.+?)(?<!\s)\*(?![*\w])", r"<i>\1</i>", t)
        t = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', t)
        t = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r"\1", t)  # tautan relatif: teks saja
        out.append(t)
    return "".join(out)


def md_to_html(md: str) -> tuple[str, list[dict]]:
    """Markdown sederhana -> HTML aman (heading, paragraf, list, checklist, tabel, kode). Kembalikan (html, toc)."""
    lines, out, toc, i = md.splitlines(), [], [], 0
    para: list[str] = []

    def flush():
        if para:
            out.append(f"<p>{_md_inline(' '.join(x.strip() for x in para))}</p>")
            para.clear()

    while i < len(lines):
        ln = lines[i]
        if ln.startswith("```"):
            flush()
            lang, buf = ln[3:].strip(), []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                buf.append(lines[i])
                i += 1
            out.append(f'<pre class="code {html.escape(lang)}">{html.escape(chr(10).join(buf))}</pre>')
        elif m := re.match(r"^(#{1,4})\s+(.*)", ln):
            flush()
            lvl, title = len(m.group(1)), m.group(2).strip()
            hid = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
            if lvl == 2:
                toc.append({"id": hid, "title": title})
            out.append(f'<h{lvl} id="{hid}">{_md_inline(title)}</h{lvl}>')
        elif ln.lstrip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
            flush()
            row = lambda r: [c.strip() for c in r.strip().strip("|").split("|")]
            head, rows = row(ln), []
            i += 2
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append(row(lines[i]))
                i += 1
            out.append("<table><tr>" + "".join(f"<th>{_md_inline(c)}</th>" for c in head) + "</tr>" +
                       "".join("<tr>" + "".join(f"<td>{_md_inline(c)}</td>" for c in r) + "</tr>" for r in rows) + "</table>")
            continue
        elif re.match(r"^\s*([-*]|\d+\.)\s+", ln):
            flush()
            ordered = bool(re.match(r"^\s*\d+\.", ln))
            start = int(re.match(r"^\s*(\d+)", ln).group(1)) if ordered else 1
            items: list[str] = []
            while i < len(lines) and (re.match(r"^\s*([-*]|\d+\.)\s+", lines[i]) or (lines[i].startswith("   ") and items)):
                if re.match(r"^\s*([-*]|\d+\.)\s+", lines[i]):
                    items.append(re.sub(r"^\s*([-*]|\d+\.)\s+", "", lines[i]))
                else:
                    items[-1] += " " + lines[i].strip()
                i += 1
            lis = []
            for it in items:
                if m2 := re.match(r"^\[( |x)\]\s+(.*)", it):
                    lis.append(f'<li class="task"><input type="checkbox" disabled{" checked" if m2.group(1) == "x" else ""}> {_md_inline(m2.group(2))}</li>')
                else:
                    lis.append(f"<li>{_md_inline(it)}</li>")
            tag = "ol" if ordered else "ul"
            attr = f' start="{start}"' if ordered and start != 1 else ""
            out.append(f"<{tag}{attr}>{''.join(lis)}</{tag}>")
            continue
        elif not ln.strip():
            flush()
        else:
            para.append(ln)
        i += 1
    flush()
    return "\n".join(out), toc


def guide(_q=None) -> dict:
    if not GUIDE_DOC.is_file():
        raise ApiError("docs/WORKFLOW.md belum ada.", 404)
    body, toc = md_to_html(GUIDE_DOC.read_text(encoding="utf-8"))
    return {"html": body, "toc": toc, "path": "docs/WORKFLOW.md",
            "updated": dt.datetime.fromtimestamp(GUIDE_DOC.stat().st_mtime).strftime("%Y-%m-%d %H:%M")}


GET_ROUTES = {
    "/api/overview": lambda q: overview(),
    "/api/skills": lambda q: all_entries(),
    "/api/agents": lambda q: agent_groups(),
    "/api/presets": lambda q: presets(),
    "/api/taxonomy": lambda q: tax(),
    "/api/verify/content": lambda q: verify_content(),
    "/api/verify/standard": lambda q: verify_standard(),
    "/api/verify/preflight": lambda q: verify_preflight(),
    "/api/verify/vendor": lambda q: verify_vendor(),
    "/api/archive": lambda q: list_archive(),
    "/api/backups": lambda q: list_backups(),
    "/api/defs": lambda q: definitions(),
    "/api/def": def_source,
    "/api/def/template": def_template,
    "/api/guide": guide,
}
POST_ROUTES = {
    "/api/toggle": act_toggle, "/api/preset/apply": act_preset, "/api/vendor/add": act_vendor,
    "/api/skill/save": act_save, "/api/skill/retire": act_retire, "/api/skill/restore": act_restore,
    "/api/skill/delete": act_delete, "/api/test/suggest": act_suggest, "/api/test/save": act_save_cases,
    "/api/test/run": act_run_eval, "/api/test/report": act_eval_report, "/api/skill/ai": act_ai_edit, "/api/summary": act_summary, "/api/job": act_job,
    "/api/backup": act_backup, "/api/backup/restore": act_restore_backup,
    "/api/def/save": act_def_save, "/api/skill/new": act_new_skill,
}


class Handler(BaseHTTPRequestHandler):
    server_version = "SkillUI/1.0"

    def log_message(self, fmt, *args):  # tenang
        pass

    def host_ok(self) -> bool:
        host = (self.headers.get("Host") or "").split(":")[0]
        return host in ("127.0.0.1", "localhost")

    def send(self, status: int, body: bytes, ctype: str, extra: dict | None = None):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def json(self, data, status: int = 200):
        self.send(status, json.dumps(data, ensure_ascii=False, default=str).encode("utf-8"), "application/json; charset=utf-8")

    def do_GET(self):  # noqa: N802
        if not self.host_ok():
            return self.json({"error": "Host tidak diizinkan"}, 403)
        u = urlparse(self.path)
        q = parse_qs(u.query)
        try:
            if u.path in ("/", "/index.html"):
                page = (STATIC / "index.html").read_text(encoding="utf-8").replace("__TOKEN__", TOKEN)
                return self.send(200, page.encode("utf-8"), "text/html; charset=utf-8")
            if u.path == "/favicon.svg":
                return self.send(200, (STATIC / "favicon.svg").read_bytes(), "image/svg+xml")
            if u.path in GET_ROUTES:
                return self.json(GET_ROUTES[u.path](q))
            m = re.match(r"^/api/skill/([a-z0-9-]+)$", u.path)
            if m:
                return self.json(skill_detail(m.group(1)))
            m = re.match(r"^/api/job/([0-9a-f]+)$", u.path)
            if m:
                job = JOBS.get(m.group(1))
                if not job:
                    raise ApiError("Job tidak ditemukan.", 404)
                return self.json({k: job[k] for k in ("id", "title", "status", "log", "rc", "result")})
            m = re.match(r"^/backup/(skills-\d{8}-\d{6}\.zip)$", u.path)
            if m and (BACKUP_DIR / m.group(1)).is_file():
                return self.send(200, (BACKUP_DIR / m.group(1)).read_bytes(), "application/zip",
                                 {"Content-Disposition": f'attachment; filename="{m.group(1)}"'})
            if u.path == "/report/_all":
                return self.report(report_all(), "laporan-skill.html", q)
            m = re.match(r"^/evalreport/([a-z0-9-]+)/([0-9TZ-]+)$", u.path)
            if m and RUN_ID.match(m.group(2)):
                f = skill_path(m.group(1), allow_vendor=True) / "evals" / "results" / m.group(2) / "report.html"
                if f.is_file():
                    return self.send(200, f.read_bytes(), "text/html; charset=utf-8")
            m = re.match(r"^/report/([a-z0-9-]+)$", u.path)
            if m:
                return self.report(report_skill(m.group(1)), f"laporan-{m.group(1)}.html", q)
            return self.json({"error": "Tidak ditemukan"}, 404)
        except ApiError as exc:
            return self.json({"error": str(exc)}, exc.status)
        except Exception as exc:  # noqa: BLE001
            return self.json({"error": f"Galat server: {exc}"}, 500)

    def report(self, page: str, filename: str, q: dict):
        extra = {"Content-Disposition": f'attachment; filename="{filename}"'} if q.get("download") else None
        self.send(200, page.encode("utf-8"), "text/html; charset=utf-8", extra)

    def do_POST(self):  # noqa: N802
        if not self.host_ok():
            return self.json({"error": "Host tidak diizinkan"}, 403)
        if not secrets.compare_digest(self.headers.get("X-SkillUI-Token", ""), TOKEN):
            return self.json({"error": "Token tidak valid. Muat ulang halaman."}, 403)
        route = POST_ROUTES.get(urlparse(self.path).path)
        if not route:
            return self.json({"error": "Tidak ditemukan"}, 404)
        try:
            length = int(self.headers.get("Content-Length") or 0)
            if length > 2_000_000:
                raise ApiError("Permintaan terlalu besar.", 413)
            body = json.loads(self.rfile.read(length) or b"{}")
            return self.json(route(body))
        except ApiError as exc:
            return self.json({"error": str(exc)}, exc.status)
        except ValueError as exc:
            return self.json({"error": f"Permintaan tidak valid: {exc}"}, 400)
        except Exception as exc:  # noqa: BLE001
            return self.json({"error": f"Galat server: {exc}"}, 500)


def serve(port: int, open_browser: bool) -> int:
    server = None
    for p in range(port, port + 20):
        try:
            server = ThreadingHTTPServer(("127.0.0.1", p), Handler)
            break
        except OSError:
            continue
    if not server:
        print(f"Port {port}-{port + 19} terpakai semua. Pakai --port lain.")
        return 1
    url = f"http://127.0.0.1:{server.server_address[1]}/"
    print(f"Skill Manager: {url}   (Ctrl+C untuk berhenti)")
    if open_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nBerhenti.")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Skill Manager lokal")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--no-browser", action="store_true")
    args = ap.parse_args()
    return serve(args.port, not args.no_browser)


if __name__ == "__main__":
    sys.exit(main())
