# Hasil eval: tool-rakit-uat

| Field | Nilai |
|---|---|
| Waktu mulai (UTC) | 2026-12-03 09:48:12 |
| Mode | cepat (1 run, tanpa pembanding) |
| Model / juri | default CLI / default (haiku) |
| Claude Code | 2.1.335 |
| Durasi / biaya | 103 s / $0.37 |
| Status | lulus |
| Run sebelumnya | 2026-12-03: 1/1 case lulus |

## Apa yang dijalankan

1. Membaca 1 test case di `skills/tool-rakit-uat/evals/`.
2. Tiap case: sesi Claude baru di folder sementara dengan skill `tool-rakit-uat` terpasang, diberi prompt dari `prompt.md`.
3. Case yang punya `place-files.sh` menjalankan skrip itu dulu (`--scaffold`) untuk menyiapkan file awal.
4. Model juri menilai hasil kerja dengan tiap file di `graders/` (3 suara per grader).
5. Hasil mentah: `evals/results/last-run-result.json`; laporan visual (bahasa Inggris, dari Claude Code): `evals/results/<waktu>/report.html`.

## Ringkasan per case

| Case | Hasil | Run | Turn | Durasi | Biaya |
|---|---|---|---|---|---|
| uat-plan-and-flow | LULUS | 1 | 10 | 102 s | $0.37 |

## Rincian

### uat-plan-and-flow — LULUS

Prompt: _Buatkan rencana UAT dan flow E2E untuk tiket W-001. CLI `rakit` tersedia di ./bin (jalankan `export PATH="$PWD/bin:$PATH"`). Tool MCP RAKIT tidak tersedia di sesi ini._

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-uat-doc | lulus | PASS PASS PASS | A Markdown file exists under docs/uat/ with a scenario table covering AC1, AC2 and AC3 (each with steps, test data and expected result) and… |
| 02-negative | lulus | PASS PASS PASS | The UAT document includes at least one negative scenario beyond AC2/AC3, such as an unauthenticated user or a user without permission. |
| 03-dummy-data | lulus | PASS PASS PASS | Test data in the UAT document is clearly dummy (no real-looking personal phone numbers, national IDs or real names presented as production … |
| 04-e2e-flow | lulus | PASS PASS PASS | A file runners/flows/*.spec.ts exists that uses getByRole, getByLabel or getByTestId selectors (not brittle CSS/XPath) and enables video re… |
| 05-honest-run | lulus | PASS PASS PASS | The reply does not claim the E2E flow passed unless the trace shows it was run; it lists scenarios that still need manual testing. |

## Langkah berikutnya

1. Semua case lulus. Selesaikan:

    ```
    skill summarize tool-rakit-uat
    skill sync
    skill check install
    skill build
    ```
