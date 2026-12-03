#!/usr/bin/env python3
"""handoff_lint.py - periksa berkas handoff JSON. Hanya stdlib.

  handoff_lint.py <handoff.json>   kode keluar 0 bersih, 1 ada ERROR, 2 salah pakai
  handoff_lint.py --selftest

Aturan: kunci wajib ada; status done|partial|blocked; tiap 'done' punya 'evidence';
tiap 'next_steps' punya 'acceptance'; 'verified' punya how+result; status done tidak boleh
punya 'not_done' atau pertanyaan blocking; tanpa rahasia atau data pribadi (nilainya tidak dicetak).
"""
from __future__ import annotations
import json, re, sys

REQUIRED = ["from", "to", "task", "status", "done", "not_done", "decisions", "changed",
            "verified", "unverified", "next_steps", "open_questions", "do_not"]
SECRET = re.compile(r"(?i)\b[\w-]*(password|passwd|secret|token|api[_-]?key|private[_-]?key)[\w-]*\s*[:=]\s*[\"']?[^\s\"'#]{6,}")
SHAPES = [re.compile(p) for p in (r"AKIA[0-9A-Z]{16}", r"-----BEGIN [A-Z ]*PRIVATE KEY-----", r"\bsk[-_](?:live|test)?[-_]?[A-Za-z0-9]{16,}",
                                  r"\bghp_[A-Za-z0-9]{30,}", r"://[^/\s:@]+:[^/\s@]{3,}@")]


def _strings(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for v in x.values():
            yield from _strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from _strings(v)


def lint(doc):
    errs, warns = [], []
    if not isinstance(doc, dict):
        return ["berkas harus objek JSON"], []
    for k in REQUIRED:
        if k not in doc:
            errs.append(f"kunci '{k}' wajib ada (kosong ditulis [] atau \"\")")
    st = doc.get("status")
    if st not in ("done", "partial", "blocked"):
        errs.append("'status' harus done, partial, atau blocked")
    for i, d in enumerate(doc.get("done") or [], 1):
        if not isinstance(d, dict) or not str(d.get("what", "")).strip():
            errs.append(f"done[{i}]: butuh 'what'")
        elif not str(d.get("evidence", "")).strip():
            errs.append(f"done[{i}]: butuh 'evidence' (path, komit, atau perintah + hasil); tanpa bukti taruh di 'unverified'")
    for i, s in enumerate(doc.get("next_steps") or [], 1):
        if not isinstance(s, dict) or not str(s.get("step", "")).strip():
            errs.append(f"next_steps[{i}]: butuh 'step'")
        elif not str(s.get("acceptance", "")).strip():
            errs.append(f"next_steps[{i}]: butuh 'acceptance' (kriteria selesai yang bisa diperiksa)")
    for i, v in enumerate(doc.get("verified") or [], 1):
        if not isinstance(v, dict) or not all(str(v.get(k, "")).strip() for k in ("claim", "how", "result")):
            errs.append(f"verified[{i}]: butuh 'claim', 'how', dan 'result'")
    if st == "done":
        if doc.get("not_done"):
            errs.append("status 'done' tetapi 'not_done' tidak kosong")
        if any(isinstance(q, dict) and q.get("blocking") for q in doc.get("open_questions") or []):
            errs.append("status 'done' tetapi ada pertanyaan terbuka yang memblokir")
        if doc.get("unverified"):
            warns.append("status 'done' tetapi masih ada 'unverified': pastikan itu bukan klaim penting")
    if st in ("partial", "blocked") and not doc.get("next_steps"):
        errs.append("status belum selesai tetapi 'next_steps' kosong")
    if st == "blocked" and not any(isinstance(q, dict) and q.get("blocking") for q in doc.get("open_questions") or []):
        warns.append("status 'blocked' tanpa pertanyaan terbuka yang memblokir: apa yang ditunggu?")
    txt = list(_strings(doc))
    if any(SECRET.search(t) or any(s.search(t) for s in SHAPES) for t in txt):
        errs.append("ada pola rahasia atau kredensial (nilai tidak dicetak): ganti dengan nama variabel atau lokasinya")
    if sum(len(t) for t in txt) > 12000:
        warns.append("handoff panjang (>12.000 karakter): ringkas dan tunjuk berkas sumbernya")
    return errs, warns


def selftest():
    good = {"from": "a", "to": "b", "task": "t", "status": "partial",
            "done": [{"what": "x", "evidence": "tes: 12 lulus"}], "not_done": [{"what": "y", "reason": "z"}],
            "decisions": [], "changed": [], "verified": [{"claim": "c", "how": "pytest", "result": "lulus"}],
            "unverified": [], "next_steps": [{"step": "s", "acceptance": "a"}], "open_questions": [], "do_not": []}
    cases = [
        (good, 0),
        ({**good, "done": [{"what": "x"}]}, 1),
        ({**good, "next_steps": [{"step": "s"}]}, 1),
        ({**good, "status": "done"}, 1),
        ({**good, "status": "ok"}, 1),
        ({k: v for k, v in good.items() if k != "do_not"}, 1),
        ({**good, "decisions": [{"decision": "d", "why": "api_key=abcd1234efgh"}]}, 1),
        ({**good, "status": "done", "not_done": [], "unverified": []}, 0),
        ({**good, "status": "blocked", "next_steps": []}, 1),
        ({**good, "verified": [{"claim": "c"}]}, 1),
    ]
    bad = 0
    for i, (d, want) in enumerate(cases):
        got = 1 if lint(d)[0] else 0
        if got != want:
            print(f"selftest {i}: harusnya {want}, dapat {got}"); bad += 1
    print(f"selftest: {len(cases) - bad}/{len(cases)} lulus")
    return 1 if bad else 0


def main(argv):
    if argv[1:] == ["--selftest"]:
        return selftest()
    if len(argv) != 2:
        print(__doc__); return 2
    try:
        doc = json.load(open(argv[1], encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"ERROR: tidak bisa membaca JSON: {e}"); return 2
    errs, warns = lint(doc)
    for e in errs: print("ERROR:", e)
    for w in warns: print("WARN: ", w)
    print("bersih" if not errs and not warns else f"{len(errs)} error, {len(warns)} warning")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
