#!/usr/bin/env python3
"""Pemanggil AI CLI non-interaktif yang aman: deteksi, perintah dari template, job dengan timeout, parse JSON.

Hanya pustaka standar. Salin ke project dan sesuaikan AI_COMMANDS dengan `<cli> --help` versi Anda.
  python ai_cli.py --selftest      uji tanpa memanggil AI sungguhan
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import threading
import time
import uuid

AI_COMMANDS = {  # tugas edit; {prompt} dan {model} diisi saat dijalankan
    "claude": ["claude", "-p", "{prompt}", "--permission-mode", "acceptEdits", "--allowedTools", "Read,Edit,Write,Glob,Grep"],
}
AI_READONLY = {  # tugas baca saja: hak minimum
    "claude": ["claude", "-p", "{prompt}", "--allowedTools", "Read,Glob,Grep"],
}
MODEL_FLAG = {"claude": "--model", "codex": "-m", "gemini": "-m"}
PREFERENCE = ("claude", "codex", "gemini")
JOBS: dict[str, dict] = {}


def detect_ai(prefer: str = "auto") -> str | None:
    order = PREFERENCE if prefer == "auto" else (prefer,)
    return next((a for a in order if shutil.which(a)), None)


def build_command(agent: str, prompt: str, model: str = "", readonly: bool = True, override: str | None = None) -> list[str]:
    """Daftar argumen (bukan string shell). `override` = template dari config yang menimpa semuanya."""
    if override:
        import shlex
        template = shlex.split(override)
    else:
        table = AI_READONLY if readonly and agent in AI_READONLY else AI_COMMANDS
        if agent not in table:
            raise ValueError(f"Belum ada template perintah untuk '{agent}'. Tambahkan ke AI_COMMANDS setelah cek --help.")
        template = list(table[agent])
        if model:
            template += [MODEL_FLAG[agent], model]
    return [part.replace("{prompt}", prompt).replace("{model}", model) for part in template]


def resolve(cmd: list[str]) -> list[str]:
    """Windows: berkas .cmd hanya ditemukan lewat path lengkap."""
    exe = shutil.which(cmd[0])
    if not exe:
        raise FileNotFoundError(f"Perintah tidak ditemukan: {cmd[0]}")
    return [exe, *cmd[1:]]


def run_ai(cmd: list[str], cwd: str, timeout: int = 600, on_line=None) -> dict:
    """Jalankan satu panggilan. Mengembalikan rc, output, durasi; rc 124 bila timeout."""
    t0 = time.time()
    proc = subprocess.Popen(resolve(cmd), cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, encoding="utf-8", errors="replace")
    timer = threading.Timer(timeout, proc.kill)
    timer.start()
    lines: list[str] = []
    try:
        for line in proc.stdout:  # type: ignore[union-attr]
            lines.append(line)
            if on_line:
                on_line(line)
        rc = proc.wait()
    finally:
        timer.cancel()
    timed_out = (time.time() - t0) >= timeout and rc != 0
    return {"rc": 124 if timed_out else rc, "output": "".join(lines), "seconds": round(time.time() - t0, 1)}


def start_job(title: str, cmd: list[str], cwd: str, timeout: int = 600, meta: dict | None = None, then=None) -> str:
    """Job latar belakang; UI memantau JOBS[id] ('running' | 'done' | 'failed')."""
    job = {"id": uuid.uuid4().hex[:10], "title": title, "status": "running", "log": "", "rc": None, "meta": meta or {}, "result": None}
    JOBS[job["id"]] = job

    def work():
        try:
            res = run_ai(cmd, cwd, timeout, on_line=lambda l: job.__setitem__("log", job["log"] + l))
            job["rc"] = res["rc"]
            if then and res["rc"] == 0:
                job["result"] = then(res["output"])
        except Exception as exc:  # noqa: BLE001  (job harus selalu berakhir dengan status)
            job["log"] += f"\nGalat: {exc}\n"
            job["rc"] = job["rc"] if job["rc"] is not None else 1
        job["status"] = "done" if job["rc"] == 0 else "failed"

    threading.Thread(target=work, daemon=True).start()
    return job["id"]


def extract_json(text: str):
    """Ambil JSON dari keluaran yang mungkin dibungkus kalimat atau code fence."""
    starts = [i for i in (text.find("["), text.find("{")) if i >= 0]
    ends = [i for i in (text.rfind("]"), text.rfind("}")) if i >= 0]
    if not starts or not ends or min(starts) >= max(ends):
        raise ValueError("Keluaran tidak berisi JSON.")
    return json.loads(text[min(starts):max(ends) + 1])


def selftest() -> int:
    ok = True

    def check(name, cond):
        nonlocal ok
        ok &= bool(cond)
        print(("OK  " if cond else "XX  ") + name)

    check("perintah baca: hanya Read,Glob,Grep", build_command("claude", "P", readonly=True)[-1] == "Read,Glob,Grep")
    check("perintah edit punya acceptEdits", "acceptEdits" in build_command("claude", "P", readonly=False))
    check("model ditambahkan bila diisi", build_command("claude", "P", model="m1")[-2:] == ["--model", "m1"])
    check("tanpa model tidak ada flag model", "--model" not in build_command("claude", "P"))
    check("override memakai {model}", build_command("claude", "P", model="m1", override='x "{prompt}" --m {model}') == ["x", "P", "--m", "m1"])
    check("extract_json dari teks berpagar", extract_json('Ini hasilnya:\n```json\n[{"a": 1}]\n```\nSemoga membantu') == [{"a": 1}])
    try:
        extract_json("tidak ada json")
        check("extract_json menolak teks tanpa JSON", False)
    except ValueError:
        check("extract_json menolak teks tanpa JSON", True)
    py = [sys.executable, "-c", "print('halo')"]
    res = run_ai(py, ".", timeout=20)
    check("run_ai menangkap output", res["rc"] == 0 and "halo" in res["output"])
    slow = [sys.executable, "-c", "import time; time.sleep(30)"]
    res = run_ai(slow, ".", timeout=1)
    check("run_ai menghentikan proses saat timeout (rc 124)", res["rc"] == 124 and res["seconds"] < 10)
    try:
        run_ai(["perintah-tidak-ada-xyz"], ".")
        check("CLI tidak ada memberi FileNotFoundError", False)
    except FileNotFoundError:
        check("CLI tidak ada memberi FileNotFoundError", True)
    jid = start_job("uji", py, ".", then=lambda out: out.strip())
    for _ in range(100):
        if JOBS[jid]["status"] != "running":
            break
        time.sleep(0.1)
    check("job latar belakang selesai dengan hasil", JOBS[jid]["status"] == "done" and JOBS[jid]["result"] == "halo")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(selftest() if "--selftest" in sys.argv else print(__doc__) or 0)
