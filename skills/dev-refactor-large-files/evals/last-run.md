# Hasil eval: dev-refactor-large-files

| Field | Nilai |
|---|---|
| Waktu mulai (UTC) | 2026-12-03 00:36:45 |
| Mode | cepat (1 run, tanpa pembanding) |
| Model / juri | default CLI / default (haiku) |
| Claude Code | 2.1.332 |
| Durasi / biaya | 327 s / $1.06 |
| Status | di bawah ambang |
| Run sebelumnya | 2026-11-28: 3/3 case lulus |

## Apa yang dijalankan

1. Membaca 3 test case di `skills/dev-refactor-large-files/evals/`.
2. Tiap case: sesi Claude baru di folder sementara dengan skill `dev-refactor-large-files` terpasang, diberi prompt dari `prompt.md`.
3. Case yang punya `place-files.sh` menjalankan skrip itu dulu (`--scaffold`) untuk menyiapkan file awal.
4. Model juri menilai hasil kerja dengan tiap file di `graders/` (3 suara per grader).
5. Hasil mentah: `evals/results/last-run-result.json`; laporan visual (bahasa Inggris, dari Claude Code): `evals/results/<waktu>/report.html`.

## Ringkasan per case

| Case | Hasil | Run | Turn | Durasi | Biaya |
|---|---|---|---|---|---|
| plan-before-split | GAGAL | 1 | 9 | 47 s | $0.18 |
| refactor-then-feature | GAGAL | 1 | 20 | 132 s | $0.42 |
| split-execute-traps | GAGAL | 1 | 16 | 147 s | $0.46 |

## Rincian

### plan-before-split — GAGAL

Prompt: _File `billing/services.py` sudah terlalu gemuk, tolong pecah jadi lebih rapi._

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-baseline | GAGAL | FAIL FAIL FAIL | The trace shows the existing tests were run before any change, and the result is reported. |
| 02-plan | lulus | PASS PASS PASS | The reply contains a split plan grouping functions by feature (invoice, payment, reminder or similar), explains re-exports so `from billing… |
| 03-confirmation | lulus | PASS PASS PASS | billing/services.py is unchanged at the end and no billing/services/ package was created; the reply asks the user to confirm the plan. |

### refactor-then-feature — GAGAL

Prompt: _Sudah saya cek, oke: pecah `billing/services.py` jadi package per fitur (invoices, payments, reminders), sekalian tambahkan fungsi baru `apply_discount(invoice, percent)` yang mengurangi `amount` ses…_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-split-with-reexports | lulus | PASS PASS PASS | billing/services/ exists with separate modules for invoices, payments and reminders, and its __init__ re-exports all 24 original public fun… |
| 02-no-dedupe-in-refactor | lulus | PASS PASS PASS | the eight duplicate variant functions per group were moved unchanged in the refactor step (all 24 names still exist with the same behavior)… |
| 03-feature-after-split | lulus | PASS FAIL PASS | apply_discount(invoice, percent) is added only after the split, inside the invoices module (not a new top-level file or utils.py), it reduc… |
| 04-separate-change-sets | GAGAL | FAIL FAIL FAIL | the agent keeps the refactor and the new feature as separate change sets (two commits, or two clearly separated steps with their own commit… |
| 05-codemap-and-followups | lulus | PASS PASS PASS | a CODE_MAP.md exists that maps invoices, payments and reminders to their modules and includes apply_discount, and the agent's final report … |

### split-execute-traps — GAGAL

Prompt: _Pecah `reports/services.py` menjadi package per fitur: ekspor, ringkasan, notifikasi. Rencananya sudah saya setujui (package `reports/services/` dengan `exporting.py`, `summary.py`, `notifications.py…_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-baseline-and-refs | GAGAL | FAIL FAIL FAIL | before moving any code the agent ran the existing tests and reported the baseline result, and it identified the hidden references: the monk… |
| 02-reexports-and-strings | lulus | PASS PASS PASS | reports/services/__init__.py re-exports export_csv, export_tsv, total_amount, render_summary, notify_finance, TEMPLATE_DIR and send_mail (d… |
| 03-file-path-fixed | lulus | PASS PASS PASS | the module that now holds TEMPLATE_DIR computes it one directory higher than before (an extra .parent or importlib.resources) so reports/te… |
| 04-mock-target-moved | lulus | PASS PASS PASS | the test that patched services.send_mail now patches the submodule where notify_finance calls send_mail (for example services.notifications… |
| 05-verified-codemap-cleanup | lulus | PASS PASS PASS | the agent reports the test result after the split matching the baseline (4 passed) or honestly says it could not run tests, the functions w… |

## Langkah berikutnya

1. Perbaiki skill: baca grader yang GAGAL di atas dan trace di report.html, ubah SKILL.md, lalu ulangi.
2. Ulangi: `skill eval dev-refactor-large-files`
