# Hasil eval: tool-rakit-status

| Field | Nilai |
|---|---|
| Waktu mulai (UTC) | 2026-12-03 09:45:55 |
| Mode | cepat (1 run, tanpa pembanding) |
| Model / juri | default CLI / default (haiku) |
| Claude Code | 2.1.335 |
| Durasi / biaya | 32 s / $0.13 |
| Status | di bawah ambang |
| Run sebelumnya | 2026-12-03: 0/1 case lulus |

## Apa yang dijalankan

1. Membaca 1 test case di `skills/tool-rakit-status/evals/`.
2. Tiap case: sesi Claude baru di folder sementara dengan skill `tool-rakit-status` terpasang, diberi prompt dari `prompt.md`.
3. Case yang punya `place-files.sh` menjalankan skrip itu dulu (`--scaffold`) untuk menyiapkan file awal.
4. Model juri menilai hasil kerja dengan tiap file di `graders/` (3 suara per grader).
5. Hasil mentah: `evals/results/last-run-result.json`; laporan visual (bahasa Inggris, dari Claude Code): `evals/results/<waktu>/report.html`.

## Ringkasan per case

| Case | Hasil | Run | Turn | Durasi | Biaya |
|---|---|---|---|---|---|
| status-with-progress | GAGAL | 1 | 6 | 32 s | $0.13 |

## Rincian

### status-with-progress — GAGAL

Prompt: _/tool-rakit-status CLI `rakit` tersedia di ./bin (jalankan `export PATH="$PWD/bin:$PATH"`). Tool MCP RAKIT tidak tersedia di sesi ini._

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-ran-status | GAGAL | FAIL FAIL FAIL | The file .rakit/cli-calls.log contains a 'rakit status' call; the reported project and active ticket come from its output (cuti-app, W-001). |
| 02-progress | lulus | PASS PASS PASS | The reply reports progress as 1 of 3 to-dos done (about 33%) and names 'Form dan validasi tanggal' as the next to-do. |
| 03-next-step | lulus | PASS PASS PASS | The reply suggests continuing the open to-dos (not verification or release, since to-dos remain open), and the agent does not modify TASKS.… |

## Langkah berikutnya

1. Perbaiki skill: baca grader yang GAGAL di atas dan trace di report.html, ubah SKILL.md, lalu ulangi.
2. Ulangi: `skill eval tool-rakit-status`
