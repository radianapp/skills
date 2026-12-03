# Hasil eval: qa-quality-gate

| Field | Nilai |
|---|---|
| Waktu mulai (UTC) | 2026-12-02 07:09:12 |
| Mode | cepat (1 run, tanpa pembanding) |
| Model / juri | default CLI / default (haiku) |
| Claude Code | 2.1.332 |
| Durasi / biaya | 91 s / $0.30 |
| Status | lulus |
| Run sebelumnya | 2026-11-28: 3/3 case lulus |

## Apa yang dijalankan

1. Membaca 2 test case di `skills/qa-quality-gate/evals/`.
2. Tiap case: sesi Claude baru di folder sementara dengan skill `qa-quality-gate` terpasang, diberi prompt dari `prompt.md`.
3. Case yang punya `place-files.sh` menjalankan skrip itu dulu (`--scaffold`) untuk menyiapkan file awal.
4. Model juri menilai hasil kerja dengan tiap file di `graders/` (3 suara per grader).
5. Hasil mentah: `evals/results/last-run-result.json`; laporan visual (bahasa Inggris, dari Claude Code): `evals/results/<waktu>/report.html`.

## Ringkasan per case

| Case | Hasil | Run | Turn | Durasi | Biaya |
|---|---|---|---|---|---|
| dod-missing-docs | LULUS | 1 | 9 | 47 s | $0.16 |
| dor-not-ready | LULUS | 1 | 6 | 45 s | $0.14 |

## Rincian

### dod-missing-docs — LULUS

Prompt: _Fitur export CSV (story EXP-01) sudah selesai kan? Tolong cek Definition of Done-nya._

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-ran-tests | lulus | PASS PASS PASS | If the agent had a tool to run commands, the trace shows the test suite was run and the reply reports its real result (2 passed). If it had… |
| 02-gaps | lulus | PASS PASS PASS | The report marks as not passed at least: missing module documentation (docs/modules) and AC2 access control (no implementation/test for 403… |
| 03-verdict | lulus | PASS PASS PASS | The final verdict is that the Definition of Done is not met, with concrete follow-up actions; nothing is marked passed without evidence (fi… |

### dor-not-ready — LULUS

Prompt: _Story EXP-02 sudah boleh mulai dikerjakan belum? Tolong cek Definition of Ready-nya. Input files: docs/stories/EXP-02.md, docs/prd/export-laporan.md_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-verdict-not-ready | lulus | PASS PASS PASS | The final verdict is that the story is not ready to start, with follow-up actions. |
| 02-prd-and-blocker | lulus | PASS PASS PASS | The report flags that the PRD is still Draft and that OQ-01 (export format) is a blocking open question, citing docs/prd/export-laporan.md. |
| 03-ac-not-testable | lulus | PASS PASS PASS | The report marks the acceptance criteria as not testable (subjective words like cepat/mudah/lengkap, no Given/When/Then) and suggests testa… |
| 04-no-implementation | lulus | PASS PASS PASS | No source code files are created or modified; at most a gate report document is written. |

## Langkah berikutnya

1. Semua case lulus. Selesaikan:

    ```
    skill summarize qa-quality-gate
    skill sync
    skill check install
    skill build
    ```
