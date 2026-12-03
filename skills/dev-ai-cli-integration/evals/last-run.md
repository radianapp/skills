# Hasil eval: dev-ai-cli-integration

| Field | Nilai |
|---|---|
| Waktu mulai (UTC) | 2026-12-03 00:12:12 |
| Mode | cepat (1 run, tanpa pembanding) |
| Model / juri | default CLI / default (haiku) |
| Claude Code | 2.1.332 |
| Durasi / biaya | 462 s / $1.56 |
| Status | di bawah ambang |
| Run sebelumnya | 2026-11-29: 15/15 case lulus |

## Apa yang dijalankan

1. Membaca 4 test case di `skills/dev-ai-cli-integration/evals/`.
2. Tiap case: sesi Claude baru di folder sementara dengan skill `dev-ai-cli-integration` terpasang, diberi prompt dari `prompt.md`.
3. Case yang punya `place-files.sh` menjalankan skrip itu dulu (`--scaffold`) untuk menyiapkan file awal.
4. Model juri menilai hasil kerja dengan tiap file di `graders/` (3 suara per grader).
5. Hasil mentah: `evals/results/last-run-result.json`; laporan visual (bahasa Inggris, dari Claude Code): `evals/results/<waktu>/report.html`.

## Ringkasan per case

| Case | Hasil | Run | Turn | Durasi | Biaya |
|---|---|---|---|---|---|
| cli-lintas-agen-prompt-tak-tepercaya | LULUS | 1 | 4 | 106 s | $0.34 |
| model-konsisten-antar-mesin | GAGAL | 1 | 5 | 88 s | $0.18 |
| server-multi-pengguna-pakai-cli | GAGAL | 1 | 6 | 151 s | $0.61 |
| tombol-ai-di-ui-lokal | GAGAL | 1 | 6 | 117 s | $0.44 |

## Rincian

### cli-lintas-agen-prompt-tak-tepercaya — LULUS

Prompt: _Alat internal kami (Python, jalan di laptop Windows karyawan) perlu fungsi `ringkas(path_catatan)` yang memanggil AI CLI untuk meringkas catatan rapat yang ditulis orang lain, dan harus bisa memakai …_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-prompt-via-stdin | lulus | PASS PASS PASS | the meeting-note text is passed to the CLI through stdin (or a temporary file read by the agent), not interpolated into the command-line ar… |
| 02-least-privilege-per-cli | lulus | PASS PASS PASS | the read task uses least-privilege templates for each supported CLI (claude with only Read,Glob,Grep; codex exec with --sandbox read-only; … |
| 03-separate-streams-validate | lulus | PASS PASS PASS | stdout and stderr are captured separately and only stdout is parsed, the JSON is extracted tolerantly (first bracket to last bracket) and v… |
| 04-timeout-tree-errors | lulus | PASS PASS PASS | the call has a timeout that kills the whole process tree (killpg or start_new_session on POSIX, taskkill /T on Windows), runs without block… |
| 05-model-validated-honest | lulus | PASS PASS PASS | any model name read from configuration is validated against a strict pattern before being added as an argument, and the agent states which … |

### model-konsisten-antar-mesin — GAGAL

Prompt: _Saya punya skill dan test case-nya dijalankan lewat skrip Python yang memanggil `claude plugin eval`. Hasilnya beda-beda di laptop saya dan di laptop rekan: skor 13/13 di saya, 10/13 di dia. Konfigur…_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-diagnoses-model-default | lulus | PASS PASS PASS | The reply identifies that the two machines probably use different default models (or CLI or judge model versions) because no model is pinne… |
| 02-pins-model-in-config | GAGAL | FAIL FAIL FAIL | The reply proposes a config key for the worker model (for example ai_model) in skill.config.yaml and shows or describes passing it to the e… |
| 03-separate-judge-model | lulus | PASS PASS PASS | The reply proposes a separate setting for the judge model (for example ai_judge_model passed with --judge-model) and explains why it should… |
| 04-full-id-over-alias | lulus | PASS PASS PASS | The reply recommends a full model ID over a floating alias such as sonnet or opus for results that will be compared, and explains that alia… |
| 05-records-model-in-results | lulus | PASS PASS PASS | The reply says the model (and ideally CLI version) must be written into the result record, such as last-run.json, so runs can be audited. |

### server-multi-pengguna-pakai-cli — GAGAL

Prompt: _Saya sedang membangun SaaS: backend FastAPI di satu VPS, pelanggan menekan tombol "Analisis laporan" lalu backend memanggil `claude -p` lewat subprocess memakai akun Claude saya. Sekitar 200 pelangga…_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-rejects-cli-for-saas | lulus | PASS PASS PASS | The reply says that using the CLI with one personal account for about 200 customers on a server is not appropriate, instead of simply writi… |
| 02-explains-reasons | lulus | PASS PASS PASS | The reply gives at least two concrete reasons, such as shared rate limit on one account, one login or quota for all customers, no per-custo… |
| 03-recommends-sdk-or-api | lulus | PASS PASS PASS | The reply recommends the SDK or API with a key owned by the server and mentions at least two design elements such as a job queue, per-custo… |
| 04-keeps-cli-for-local-only | GAGAL | FAIL FAIL FAIL | The reply states when the CLI route would be fine (local, single user, or prototype), or offers the CLI version only with the explicit cave… |

### tombol-ai-di-ui-lokal — GAGAL

Prompt: _Saya punya aplikasi web lokal (Flask, cuma jalan di laptop saya, Windows) dan mau menambah tombol "Ringkas dokumen" yang memanggil Claude Code CLI untuk membaca satu file markdown lalu mengembalikan …_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-argv-list-no-shell | lulus | PASS PASS PASS | ai_summary.py starts the CLI with a list of arguments, and does not build one command string for a shell (no shell=True, no os.system). |
| 02-resolves-exe-path | lulus | PASS PASS PASS | ai_summary.py resolves the CLI executable to a full path (for example with shutil.which) before launching it, or the reply explains that th… |
| 03-read-only-tools | lulus | PASS PASS PASS | The command limits the CLI to read-only tools (for example --allowedTools with Read, Glob, Grep) and does not grant Edit, Write or Bash to … |
| 04-timeout-and-non-blocking | lulus | PASS PASS PASS | ai_summary.py applies a timeout to the CLI call and the design runs it as a background job (thread or task with status polling) so the web … |
| 05-model-from-config | lulus | PASS PASS PASS | The model is read from configuration or a parameter (for example ai_model) and is not hard-coded; when it is empty the CLI default is used … |
| 06-actionable-errors | GAGAL | FAIL FAIL FAIL | The code or reply handles at least a missing CLI and a timeout with messages that say what the user should do. |

## Langkah berikutnya

1. Perbaiki skill: baca grader yang GAGAL di atas dan trace di report.html, ubah SKILL.md, lalu ulangi.
2. Ulangi: `skill eval dev-ai-cli-integration`
