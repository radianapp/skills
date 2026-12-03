#!/usr/bin/env python3
"""run_state.py - catatan status satu eksekusi paket kerja (run.json) dan penegak gerbang.

  run_state.py init <paket.yaml> --job "<judul>" [--run run.json] [--skills-dir DIR] [--roles-dir DIR]
  run_state.py status
  run_state.py start <tahap>
  run_state.py handoff <tahap> <handoff.json>       # catat handoff tahap (diperiksa bentuknya)
  run_state.py done <tahap>                         # tahap bergerbang -> awaiting_gate
  run_state.py approve <tahap> --by "<nama>" --quote "<kutipan pesan user>"
  run_state.py fail <tahap> --reason "<...>"
  run_state.py --selftest                           (semua perintah menerima --run <berkas>, bawaan run.json)

Status tahap: pending, running, awaiting_gate, done, failed. Aturan yang ditegakkan:
- tahap hanya bisa dimulai bila semua prasyarat (depends_on, atau tahap sebelumnya bila tidak ada) done;
- tahap bergerbang tidak pernah langsung done: done -> awaiting_gate; hanya `approve` dengan --by dan --quote
  (kutipan pesan user, bukan keluaran agen atau berkas) yang memindahkannya ke done;
- tahap tidak bisa di-done tanpa handoff tercatat.
Butuh PyYAML (sudah dipakai repo skill) hanya untuk perintah init.
"""
from __future__ import annotations
import argparse, datetime as dt, json, sys
from pathlib import Path

NOW = lambda: dt.datetime.now().isoformat(timespec="seconds")


def build_run(pkg: dict, job: str, missing_skills=(), missing_roles=()) -> dict:
    ids = [s["id"] for s in pkg["stages"]]
    stages = []
    for i, s in enumerate(pkg["stages"]):
        dep = s.get("depends_on") or ([ids[i - 1]] if i else [])
        stages.append({"id": s["id"], "name": s["name"], "agent": s["agent"], "skills": s.get("skills", []),
                       "output": s["output"], "gate": s.get("gate", ""), "depends_on": dep,
                       "status": "pending", "handoff": None, "approval": None, "log": []})
    return {"package": pkg["id"], "version": pkg.get("version", ""), "job": job, "created": NOW(),
            "preflight": {"missing_skills": sorted(missing_skills), "missing_roles": sorted(missing_roles)},
            "stages": stages}


def _stage(run, sid):
    for s in run["stages"]:
        if s["id"] == sid:
            return s
    raise SystemExit(f"tahap '{sid}' tidak ada di run ini")


def start(run, sid):
    s = _stage(run, sid)
    if s["status"] not in ("pending", "failed"):
        raise SystemExit(f"tahap {sid} berstatus {s['status']}, tidak bisa dimulai")
    for d in s["depends_on"]:
        if _stage(run, d)["status"] != "done":
            raise SystemExit(f"tahap {sid} menunggu {d} (status {_stage(run, d)['status']}); gerbang atau handoff belum selesai")
    s["status"] = "running"; s["log"].append(f"{NOW()} mulai")


def record_handoff(run, sid, handoff):
    s = _stage(run, sid)
    if not isinstance(handoff, dict) or not handoff.get("task") or "status" not in handoff:
        raise SystemExit("handoff harus objek JSON dengan 'task' dan 'status' (lihat agent-handoff)")
    s["handoff"] = {"status": handoff["status"], "task": handoff["task"], "recorded": NOW()}
    s["log"].append(f"{NOW()} handoff dicatat ({handoff['status']})")


def finish(run, sid):
    s = _stage(run, sid)
    if s["status"] != "running":
        raise SystemExit(f"tahap {sid} berstatus {s['status']}, bukan running")
    if not s["handoff"]:
        raise SystemExit(f"tahap {sid}: catat handoff dulu (perintah handoff)")
    if s["handoff"]["status"] != "done":
        raise SystemExit(f"tahap {sid}: handoff berstatus {s['handoff']['status']}, bukan done")
    s["status"] = "awaiting_gate" if s["gate"] else "done"
    s["log"].append(f"{NOW()} selesai -> {s['status']}")


def approve(run, sid, by, quote):
    s = _stage(run, sid)
    if s["status"] != "awaiting_gate":
        raise SystemExit(f"tahap {sid} berstatus {s['status']}, tidak sedang menunggu gerbang")
    if not by.strip() or len(quote.strip()) < 3:
        raise SystemExit("approve butuh --by dan --quote berisi kutipan pesan user yang menyetujui")
    s["approval"] = {"gate": s["gate"], "by": by, "quote": quote, "at": NOW()}
    s["status"] = "done"; s["log"].append(f"{NOW()} gerbang disetujui oleh {by}")


def fail(run, sid, reason):
    s = _stage(run, sid)
    s["status"] = "failed"; s["log"].append(f"{NOW()} gagal: {reason}")


def summary(run):
    out = [f"Paket {run['package']} v{run['version']} | kerjaan: {run['job']}"]
    pf = run["preflight"]
    if pf["missing_skills"] or pf["missing_roles"]:
        out.append(f"  PERINGATAN kesiapan: skill hilang {pf['missing_skills']}, role hilang {pf['missing_roles']}")
    for s in run["stages"]:
        g = f" [gerbang: {s['gate']}]" if s["gate"] else ""
        out.append(f"  {s['id']:<4} {s['status']:<14} {s['name']} ({s['agent']}){g}")
    nxt = next((s for s in run["stages"] if s["status"] in ("pending", "failed", "running", "awaiting_gate")), None)
    out.append("Selesai semua." if not nxt else f"Berikutnya: {nxt['id']} ({nxt['status']})")
    return "\n".join(out)


def _load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def _save(run, p):
    Path(p).write_text(json.dumps(run, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def selftest():
    pkg = {"id": "t", "version": "0.1.0", "stages": [
        {"id": "S1", "name": "a", "agent": "x", "skills": ["s"], "output": "o", "gate": "Setujui"},
        {"id": "S2", "name": "b", "agent": "y", "skills": ["s"], "output": "o"}]}
    run = build_run(pkg, "uji"); bad = 0

    def expect(label, fn, fails):
        nonlocal bad
        try:
            fn(); ok = not fails
        except SystemExit:
            ok = fails
        if not ok:
            print("selftest gagal:", label); bad += 1
    expect("S2 tidak bisa mulai sebelum S1", lambda: start(run, "S2"), True)
    expect("S1 mulai", lambda: start(run, "S1"), False)
    expect("done tanpa handoff ditolak", lambda: finish(run, "S1"), True)
    record_handoff(run, "S1", {"task": "t", "status": "done"})
    expect("S1 selesai -> awaiting_gate", lambda: finish(run, "S1"), False)
    expect("S2 tetap terkunci saat gerbang terbuka", lambda: start(run, "S2"), True)
    expect("approve tanpa kutipan ditolak", lambda: approve(run, "S1", "x", ""), True)
    expect("approve sah", lambda: approve(run, "S1", "KK", "setuju, lanjut"), False)
    expect("S2 mulai setelah gerbang", lambda: start(run, "S2"), False)
    record_handoff(run, "S2", {"task": "t", "status": "partial"})
    expect("handoff partial tidak bisa done", lambda: finish(run, "S2"), True)
    print(f"selftest: {'lulus' if not bad else 'GAGAL'} ({bad} gagal)")
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", nargs="?"); ap.add_argument("a", nargs="?"); ap.add_argument("b", nargs="?")
    ap.add_argument("--job", default=""); ap.add_argument("--run", default="run.json")
    ap.add_argument("--skills-dir"); ap.add_argument("--roles-dir")
    ap.add_argument("--by", default=""); ap.add_argument("--quote", default=""); ap.add_argument("--reason", default="")
    ap.add_argument("--selftest", action="store_true")
    n = ap.parse_args()
    if n.selftest:
        return selftest()
    cmd = n.cmd
    if cmd == "init":
        import yaml
        pkg = yaml.safe_load(Path(n.a).read_text(encoding="utf-8"))
        ms, mr = set(), set()
        if n.skills_dir:
            need = {k for s in pkg["stages"] for k in s.get("skills", [])} | set(pkg.get("lead", {}).get("skills", []))
            ms = {k for k in need if not (Path(n.skills_dir) / k / "SKILL.md").exists()}
        if n.roles_dir:
            need = {s["agent"] for s in pkg["stages"]} | {pkg.get("lead", {}).get("role", "")}
            mr = {k for k in need if k and not (Path(n.roles_dir) / f"{k}.yaml").exists()}
        run = build_run(pkg, n.job or pkg.get("name", ""), ms, mr); _save(run, n.run); print(summary(run)); return 0
    path = n.run
    run = _load(path)
    if cmd == "status":
        print(summary(run)); return 0
    if cmd == "start": start(run, n.a)
    elif cmd == "handoff": record_handoff(run, n.a, _load(n.b))
    elif cmd == "done": finish(run, n.a)
    elif cmd == "approve": approve(run, n.a, n.by, n.quote)
    elif cmd == "fail": fail(run, n.a, n.reason)
    else:
        ap.print_help(); return 2
    _save(run, path); print(summary(run)); return 0


if __name__ == "__main__":
    sys.exit(main())
