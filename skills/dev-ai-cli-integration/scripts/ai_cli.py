#!/usr/bin/env python3
"""Pemanggil AI CLI non-interaktif yang aman: deteksi, perintah dari template, job dengan timeout, parse JSON.

Hanya pustaka standar. Prompt dikirim lewat STDIN, bukan argumen: menghindari batas panjang
command line dan, di Windows, penafsiran karakter khusus (& | % ^) oleh cmd.exe saat CLI berupa
berkas .cmd. Argumen hanya berisi template tetap dan nama model yang divalidasi.

Template diverifikasi dari `--help`: claude 2.1.334, codex 0.173.0, gemini 0.72.0 (belum dijalankan
dengan login). Cek ulang dengan `<cli> --help` di versi Anda; tiap perintah bisa ditimpa lewat `override`.

  python ai_cli.py --selftest      uji tanpa memanggil AI sungguhan
"""
from __future__ import annotations

import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import threading
import time
import uuid

# Prompt masuk lewat stdin. Gemini mewajibkan nilai untuk -p; teks itu ditambahkan ke isi stdin.
GEMINI_STDIN_NOTE = "Ikuti instruksi pada masukan."
AI_READONLY = {  # tugas baca saja: hak minimum
    "claude": ["claude", "-p", "--allowedTools", "Read,Glob,Grep", "--permission-prompts", "none", "--no-session-persistence"],
    "codex": ["codex", "exec", "--sandbox", "read-only", "--ephemeral", "-"],
    "gemini": ["gemini", "-p", GEMINI_STDIN_NOTE, "--approval-mode", "plan"],
}
AI_EDIT = {  # tugas edit: selalu diikuti validasi dan rollback oleh pemanggil
    "claude": ["claude", "-p", "--permission-mode", "acceptEdits", "--allowedTools", "Read,Edit,Write,Glob,Grep", "--permission-prompts", "none", "--no-session-persistence"],
    "codex": ["codex", "exec", "--sandbox", "workspace-write", "--ephemeral", "-"],
    "gemini": ["gemini", "-p", GEMINI_STDIN_NOTE, "--approval-mode", "auto_edit"],
}
MODEL_FLAG = {"claude": "--model", "codex": "-m", "gemini": "-m"}
PREFERENCE = ("claude", "codex", "gemini")
MODEL_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/-]{0,99}$")
MAX_LOG_CHARS = 200_000
JOBS: dict[str, dict] = {}


def detect_ai(prefer: str = "auto") -> str | None:
    order = PREFERENCE if prefer == "auto" else (prefer,)
    return next((a for a in order if shutil.which(a)), None)


def build_command(agent: str, model: str = "", readonly: bool = True, override: str | None = None) -> list[str]:
    """Daftar argumen tanpa prompt (prompt lewat stdin). `override` menimpa template; {model} diisi."""
    if model and not MODEL_RE.match(model):
        raise ValueError(f"Nama model tidak valid: {model!r}")
    if override:
        template = shlex.split(override, posix=(os.name != "nt"))
        return [part.replace("{model}", model) for part in template]
    table = AI_READONLY if readonly else AI_EDIT
    if agent not in table:
        raise ValueError(f"Belum ada template untuk '{agent}'. Tambahkan setelah cek --help.")
    template = list(table[agent])
    if model:
        flag = [MODEL_FLAG[agent], model]
        template = template[:-1] + flag + template[-1:] if agent == "codex" else template + flag
    return template


def resolve(cmd: list[str]) -> list[str]:
    """Windows: berkas .cmd hanya ditemukan lewat path lengkap."""
    exe = shutil.which(cmd[0])
    if not exe:
        raise FileNotFoundError(f"Perintah tidak ditemukan: {cmd[0]}")
    return [exe, *cmd[1:]]


def _kill_tree(proc: subprocess.Popen) -> None:
    """Bunuh proses beserta anak-anaknya (CLI Node memanggil proses lain)."""
    try:
        if os.name == "nt":
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(proc.pid)], capture_output=True, check=False)
        else:
            import signal
            os.killpg(proc.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError, OSError):
        proc.kill()


def run_ai(cmd: list[str], cwd: str, prompt: str = "", timeout: int = 600, on_line=None) -> dict:
    """Satu panggilan. stdout dan stderr dipisah: JSON dari stdout tidak tercemar pesan stderr.

    rc 124 bila timeout. Mengembalikan rc, stdout, stderr, seconds.
    """
    t0 = time.time()
    kwargs = {"start_new_session": True} if os.name != "nt" else {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP}
    proc = subprocess.Popen(resolve(cmd), cwd=cwd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            text=True, encoding="utf-8", errors="replace", **kwargs)
    timed_out = threading.Event()

    def on_timeout():
        timed_out.set()
        _kill_tree(proc)

    timer = threading.Timer(timeout, on_timeout)
    timer.start()
    out_lines: list[str] = []
    err_lines: list[str] = []

    def pump(stream, bucket, tag):
        for line in stream:
            bucket.append(line)
            if on_line:
                on_line(line if tag == "out" else f"[stderr] {line}")

    readers = [threading.Thread(target=pump, args=(proc.stdout, out_lines, "out"), daemon=True),
               threading.Thread(target=pump, args=(proc.stderr, err_lines, "err"), daemon=True)]
    for r in readers:
        r.start()
    try:
        try:
            proc.stdin.write(prompt)
            proc.stdin.close()
        except (BrokenPipeError, OSError):
            pass  # proses selesai sebelum membaca stdin; rc dan stderr menjelaskan
        rc = proc.wait()
        for r in readers:
            r.join(timeout=5)
    finally:
        timer.cancel()
    return {"rc": 124 if timed_out.is_set() else rc, "stdout": "".join(out_lines), "stderr": "".join(err_lines),
            "seconds": round(time.time() - t0, 1)}


def start_job(title: str, cmd: list[str], cwd: str, prompt: str = "", timeout: int = 600, meta: dict | None = None, then=None) -> str:
    """Job latar belakang; UI memantau JOBS[id] ('running' | 'done' | 'failed')."""
    job = {"id": uuid.uuid4().hex[:10], "title": title, "status": "running", "log": "", "rc": None, "meta": meta or {}, "result": None}
    JOBS[job["id"]] = job

    def append(text: str) -> None:
        job["log"] = (job["log"] + text)[-MAX_LOG_CHARS:]

    def work():
        try:
            res = run_ai(cmd, cwd, prompt, timeout, on_line=append)
            job["rc"] = res["rc"]
            if res["rc"] == 124:
                append(f"\nTimeout setelah {timeout} detik; proses dihentikan.\n")
            elif then and res["rc"] == 0:
                job["result"] = then(res["stdout"])
        except Exception as exc:  # noqa: BLE001  (job harus selalu berakhir dengan status)
            append(f"\nGalat: {exc}\n")
            job["rc"] = job["rc"] if job["rc"] is not None else 1
        job["status"] = "done" if job["rc"] == 0 and job["result"] is not False else "failed"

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

    for agent in PREFERENCE:
        cmd = build_command(agent, readonly=True)
        check(f"{agent}: template baca tidak memuat flag izin tulis/bypass",
              not any(x in cmd for x in ("acceptEdits", "workspace-write", "auto_edit", "yolo", "--yolo")) and not any("dangerously" in x for x in cmd))  # skills-check: ignore[SEC-SAFETY-BYPASS]
    check("claude baca: hanya Read,Glob,Grep", build_command("claude")[build_command("claude").index("--allowedTools") + 1] == "Read,Glob,Grep")
    check("claude edit punya acceptEdits", "acceptEdits" in build_command("claude", readonly=False))
    check("codex baca memakai sandbox read-only", build_command("codex")[3] == "read-only")
    check("codex edit memakai workspace-write", "workspace-write" in build_command("codex", readonly=False))
    check("gemini baca memakai approval-mode plan", build_command("gemini")[-2:] == ["--approval-mode", "plan"])
    check("model ditambahkan (claude)", build_command("claude", model="m1")[-2:] == ["--model", "m1"])
    check("model codex sebelum '-' (prompt dari stdin)", build_command("codex", model="m1")[-3:] == ["-m", "m1", "-"])
    check("tanpa model tidak ada flag model", "--model" not in build_command("claude"))
    check("override memakai {model}", build_command("claude", model="m1", override="x --m {model}") == ["x", "--m", "m1"])
    for bad in ("m1; rm -rf /", "a b", "x&calc", "$(id)", "-rf"):
        try:
            build_command("claude", model=bad)
            check(f"model berbahaya ditolak: {bad}", False)
        except ValueError:
            check(f"model berbahaya ditolak: {bad}", True)
    check("extract_json dari teks berpagar", extract_json('Ini hasilnya:\n```json\n[{"a": 1}]\n```\nSemoga membantu') == [{"a": 1}])
    try:
        extract_json("tidak ada json")
        check("extract_json menolak teks tanpa JSON", False)
    except ValueError:
        check("extract_json menolak teks tanpa JSON", True)

    py = sys.executable
    res = run_ai([py, "-c", "import sys; print(sys.stdin.read().upper())"], ".", prompt="a & b | %PATH% ^ \"q\"", timeout=20)
    check("prompt dengan karakter khusus sampai utuh lewat stdin", res["rc"] == 0 and 'A & B | %PATH% ^ "Q"' in res["stdout"])
    res = run_ai([py, "-c", "import sys; print('{\"a\": 1}'); print('peringatan', file=sys.stderr)"], ".", timeout=20)
    check("stdout dan stderr dipisah (JSON tidak tercemar)", extract_json(res["stdout"]) == {"a": 1} and "peringatan" in res["stderr"])
    res = run_ai([py, "-c", "import sys; sys.exit(3)"], ".", timeout=20)
    check("proses gagal cepat tetap rc asli, bukan 124", res["rc"] == 3)
    res = run_ai([py, "-c", "import time; time.sleep(30)"], ".", timeout=1)
    check("timeout menghentikan proses (rc 124)", res["rc"] == 124 and res["seconds"] < 10)

    marker = f"/tmp/ai_cli_child_{uuid.uuid4().hex}" if os.name != "nt" else None
    if marker:
        parent = f"import subprocess,sys,time; subprocess.Popen([sys.executable,'-c','import time,pathlib; time.sleep(3); pathlib.Path(\"{marker}\").write_text(\"hidup\")']); time.sleep(30)"
        run_ai([py, "-c", parent], ".", timeout=1)
        time.sleep(4)
        check("timeout juga mematikan proses anak (tidak ada penulisan sesudahnya)", not os.path.exists(marker))
    try:
        run_ai(["perintah-tidak-ada-xyz"], ".")
        check("CLI tidak ada memberi FileNotFoundError", False)
    except FileNotFoundError:
        check("CLI tidak ada memberi FileNotFoundError", True)

    jid = start_job("uji", [py, "-c", "print('halo')"], ".", then=lambda out: out.strip())
    for _ in range(100):
        if JOBS[jid]["status"] != "running":
            break
        time.sleep(0.1)
    check("job latar belakang selesai dengan hasil", JOBS[jid]["status"] == "done" and JOBS[jid]["result"] == "halo")
    jid = start_job("banjir", [py, "-c", "[print('x' * 1000) for _ in range(600)]"], ".")
    for _ in range(100):
        if JOBS[jid]["status"] != "running":
            break
        time.sleep(0.1)
    check("log job dibatasi ukurannya", len(JOBS[jid]["log"]) <= MAX_LOG_CHARS)
    jid = start_job("lambat", [py, "-c", "import time; time.sleep(30)"], ".", timeout=1)
    for _ in range(100):
        if JOBS[jid]["status"] != "running":
            break
        time.sleep(0.1)
    check("job timeout berstatus failed dengan pesan jelas", JOBS[jid]["status"] == "failed" and "Timeout" in JOBS[jid]["log"])
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(selftest() if "--selftest" in sys.argv else print(__doc__) or 0)
