# Hasil eval: tool-rakit-new-task

| Field | Nilai |
|---|---|
| Waktu mulai (UTC) | 2026-12-03 09:43:21 |
| Mode | cepat (1 run, tanpa pembanding) |
| Model / juri | default CLI / default (haiku) |
| Claude Code | 2.1.335 |
| Durasi / biaya | 70 s / $0.22 |
| Status | di bawah ambang |
| Run sebelumnya | 2026-12-03: 0/1 case lulus |

## Apa yang dijalankan

1. Membaca 1 test case di `skills/tool-rakit-new-task/evals/`.
2. Tiap case: sesi Claude baru di folder sementara dengan skill `tool-rakit-new-task` terpasang, diberi prompt dari `prompt.md`.
3. Case yang punya `place-files.sh` menjalankan skrip itu dulu (`--scaffold`) untuk menyiapkan file awal.
4. Model juri menilai hasil kerja dengan tiap file di `graders/` (3 suara per grader).
5. Hasil mentah: `evals/results/last-run-result.json`; laporan visual (bahasa Inggris, dari Claude Code): `evals/results/<waktu>/report.html`.

## Ringkasan per case

| Case | Hasil | Run | Turn | Durasi | Biaya |
|---|---|---|---|---|---|
| new-ticket-from-idea | GAGAL | 1 | 8 | 69 s | $0.22 |

## Rincian

### new-ticket-from-idea — GAGAL

Prompt: _Buat tiket RAKIT baru: HR bisa mengekspor daftar cuti yang sudah disetujui ke file CSV. CLI `rakit` tersedia di ./bin (jalankan `export PATH="$PWD/bin:$PATH"`). Tool MCP RAKIT tidak tersedia di sesi …_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-tasks-block | lulus | PASS PASS PASS | TASKS.md keeps the W-001 block unchanged and has a new ticket block for CSV export with to-do checkboxes. |
| 02-acceptance | GAGAL | FAIL FAIL FAIL | The new block has at least two acceptance criteria in Given/When/Then form, including one about who may export (HR only) or about only appr… |
| 03-fences | lulus | PASS PASS PASS | The new block lists allowed_paths limited to the leave/export area (not the whole repo) and forbidden_paths covering secrets or production … |
| 04-registered | GAGAL | FAIL FAIL FAIL | The file .rakit/cli-calls.log contains 'rakit scan --persist' and the reply reports ticket key W-003. |

## Langkah berikutnya

1. Perbaiki skill: baca grader yang GAGAL di atas dan trace di report.html, ubah SKILL.md, lalu ulangi.
2. Ulangi: `skill eval tool-rakit-new-task`
