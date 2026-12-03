#!/usr/bin/env python3
"""ask_lint.py - periksa catatan pertanyaan agen ke manusia (JSON). Hanya stdlib.

  ask_lint.py <pertanyaan.json>     validasi; kode keluar 0 bersih, 1 ada ERROR, 2 salah pakai
  ask_lint.py --selftest

Bentuk berkas (lihat assets/question-template.json):
  {"blocking": true, "context": "...", "default_if_no_answer": "...", "expires": "YYYY-MM-DD",
   "questions": [{"question": "...?", "why": "...", "options": [{"label": "...", "effect": "..."}], "recommended": "label"}]}
Aturan: 1-4 pertanyaan; tiap pertanyaan diakhiri '?', ada 'why', 2-4 opsi berlabel unik dengan 'effect',
'recommended' salah satu label dan sebaiknya opsi pertama; 'blocking' wajib ada; 'default_if_no_answer'
wajib (boleh "berhenti"); tanpa rahasia atau data pribadi (nilainya tidak dicetak).
"""
from __future__ import annotations
import datetime as dt, json, re, sys

SECRET = re.compile(r"(?i)\b[\w-]*(password|passwd|secret|token|api[_-]?key|private[_-]?key)[\w-]*\s*[:=]\s*[\"']?[^\s\"'#]{6,}")
SHAPES = [re.compile(p) for p in (r"AKIA[0-9A-Z]{16}", r"-----BEGIN [A-Z ]*PRIVATE KEY-----", r"\bsk[-_](?:live|test)?[-_]?[A-Za-z0-9]{16,}",
                                  r"\bghp_[A-Za-z0-9]{30,}", r"://[^/\s:@]+:[^/\s@]{3,}@", r"[\w.+-]+@[\w-]+\.[\w.-]+", r"\b\+?\d[\d -]{9,}\d\b")]


def lint(doc) -> tuple[list, list]:
    errs, warns = [], []
    if not isinstance(doc, dict):
        return ["berkas harus berupa objek JSON"], []
    if "blocking" not in doc or not isinstance(doc["blocking"], bool):
        errs.append("'blocking' (true/false) wajib ada")
    if not str(doc.get("default_if_no_answer", "")).strip():
        errs.append("'default_if_no_answer' wajib (apa yang dilakukan bila tidak dijawab; boleh 'berhenti')")
    if not str(doc.get("context", "")).strip():
        warns.append("'context' kosong; tulis satu kalimat konteks (tugas, langkah yang terhambat)")
    exp = doc.get("expires")
    if exp:
        try:
            dt.date.fromisoformat(exp)
        except ValueError:
            errs.append("'expires' harus YYYY-MM-DD")
    qs = doc.get("questions")
    if not isinstance(qs, list) or not (1 <= len(qs) <= 4):
        errs.append("'questions' harus berisi 1-4 pertanyaan (lebih dari itu: gabungkan atau putuskan sendiri yang kecil)")
        qs = qs if isinstance(qs, list) else []
    for i, q in enumerate(qs, 1):
        p = f"pertanyaan {i}"
        if not isinstance(q, dict):
            errs.append(f"{p}: harus objek"); continue
        text = str(q.get("question", "")).strip()
        if not text.endswith("?"):
            errs.append(f"{p}: kalimat pertanyaan harus diakhiri '?'")
        if len(text) > 300:
            warns.append(f"{p}: {len(text)} karakter; pendekkan (<= 300)")
        if not str(q.get("why", "")).strip():
            errs.append(f"{p}: 'why' (kenapa perlu ditanyakan sekarang) wajib")
        opts = q.get("options")
        if not isinstance(opts, list) or not (2 <= len(opts) <= 4):
            errs.append(f"{p}: 2-4 opsi diperlukan (pengguna selalu bisa memilih 'Lainnya')"); continue
        labels = [str(o.get("label", "")).strip() if isinstance(o, dict) else "" for o in opts]
        if any(not l for l in labels) or len(set(labels)) != len(labels):
            errs.append(f"{p}: label opsi harus ada dan unik")
        if any(not (isinstance(o, dict) and str(o.get("effect", "")).strip()) for o in opts):
            errs.append(f"{p}: tiap opsi perlu 'effect' (konsekuensi singkat)")
        rec = q.get("recommended")
        if rec not in labels:
            errs.append(f"{p}: 'recommended' harus salah satu label opsi")
        elif labels[0] != rec:
            warns.append(f"{p}: letakkan opsi rekomendasi di urutan pertama")
    blob = json.dumps(doc, ensure_ascii=False)
    if SECRET.search(blob) or any(r.search(blob) for r in SHAPES):
        errs.append("berisi sesuatu yang berbentuk rahasia atau data pribadi (kata sandi, token, email, nomor telepon); hapus")
    return errs, warns


def selftest() -> int:
    good = {"blocking": True, "context": "Membersihkan data lama", "default_if_no_answer": "berhenti; tidak ada yang dihapus",
            "questions": [{"question": "Hapus permanen atau arsipkan?", "why": "Penghapusan tidak bisa dibatalkan",
                           "options": [{"label": "Arsipkan", "effect": "dipindah ke data/_arsip"}, {"label": "Hapus", "effect": "hilang permanen"}],
                           "recommended": "Arsipkan"}]}
    n = 0
    def ok(c, m):
        nonlocal n
        if not c:
            print("GAGAL:", m); sys.exit(1)
        n += 1
    e, w = lint(good); ok(not e and not w, f"baik: {e} {w}")
    import copy
    b = copy.deepcopy(good); b["questions"][0]["recommended"] = "Tidak ada"; ok(any("recommended" in x for x in lint(b)[0]), "recommended salah")
    b = copy.deepcopy(good); b["questions"][0]["options"] = b["questions"][0]["options"][:1]; ok(any("opsi" in x for x in lint(b)[0]), "kurang opsi")
    b = copy.deepcopy(good); del b["default_if_no_answer"]; ok(any("default" in x for x in lint(b)[0]), "default hilang")
    b = copy.deepcopy(good); b["questions"][0]["question"] = "Hapus atau arsipkan"; ok(any("'?'" in x for x in lint(b)[0]), "tanda tanya")
    b = copy.deepcopy(good); b["questions"] = good["questions"] * 5; ok(any("1-4" in x for x in lint(b)[0]), "terlalu banyak")
    b = copy.deepcopy(good); b["context"] = "pakai API_KEY=abcdef123456 dulu"; e = lint(b)[0]; ok(any("rahasia" in x for x in e) and not any("abcdef" in x for x in e), "rahasia tanpa dicetak")
    b = copy.deepcopy(good); b["questions"][0]["options"].reverse(); ok(any("pertama" in x for x in lint(b)[1]), "rekomendasi bukan pertama = peringatan")
    b = copy.deepcopy(good); b["questions"][0]["why"] = "hubungi andi@example.com"; ok(any("pribadi" in x for x in lint(b)[0]), "email terdeteksi")
    print(f"selftest OK ({n} pemeriksaan)"); return 0


def main(argv=None) -> int:
    a = sys.argv[1:] if argv is None else argv
    if a == ["--selftest"]:
        return selftest()
    if len(a) != 1:
        print(__doc__); return 2
    try:
        doc = json.load(open(a[0], encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"tidak bisa membaca JSON: {e}", file=sys.stderr); return 2
    errs, warns = lint(doc)
    for w in warns: print("PERINGATAN:", w)
    for e in errs: print("ERROR:", e)
    print(f"{len(errs)} error, {len(warns)} peringatan"); return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
