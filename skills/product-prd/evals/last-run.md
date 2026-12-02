# Hasil eval: product-prd

| Field | Nilai |
|---|---|
| Waktu mulai (UTC) | 2026-12-02 02:56:58 |
| Mode | cepat (1 run, tanpa pembanding) |
| Model / juri | default CLI / default (haiku) |
| Claude Code | 2.1.332 |
| Durasi / biaya | 211 s / $0.85 |
| Status | lulus |
| Run sebelumnya | 2026-12-02: 2/2 case lulus |

## Apa yang dijalankan

1. Membaca 3 test case di `skills/product-prd/evals/`.
2. Tiap case: sesi Claude baru di folder sementara dengan skill `product-prd` terpasang, diberi prompt dari `prompt.md`.
3. Case yang punya `place-files.sh` menjalankan skrip itu dulu (`--scaffold`) untuk menyiapkan file awal.
4. Model juri menilai hasil kerja dengan tiap file di `graders/` (3 suara per grader).
5. Hasil mentah: `evals/results/last-run-result.json`; laporan visual: `evals/results/<waktu>/report.html`.

## Ringkasan per case

| Case | Hasil | Run | Turn | Durasi | Biaya |
|---|---|---|---|---|---|
| clear-problem-full-prd | LULUS | 1 | 6 | 136 s | $0.49 |
| revise-existing-prd-bumps-version | LULUS | 1 | 5 | 52 s | $0.24 |
| vague-request-no-invented-numbers | LULUS | 1 | 4 | 23 s | $0.12 |

## Rincian

### clear-problem-full-prd — LULUS

Prompt: _Tolong buatkan PRD untuk fitur pengingat jatuh tempo invoice di aplikasi billing kami. Konteks: tim finance (4 orang) tiap minggu menghabiskan sekitar 6 jam menelepon pelanggan yang telat bayar. Dari…_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-full-template-saved | lulus | PASS PASS PASS | A PRD markdown file is written under docs/prd/ and contains all 13 numbered sections of the template, in order. |
| 02-metrics-use-real-baselines | lulus | PASS PASS PASS | The Success Metrics table uses at least one baseline taken from the prompt (38% late invoices, 11 days average delay, or about 6 hours per … |
| 03-no-tech-in-problem-goals | lulus | PASS PASS PASS | The Background & Problem and Goals sections name no specific technology, framework, vendor or library. |
| 04-has-non-goals | lulus | PASS PASS PASS | At least one Non-Goal is listed. |
| 05-fr-traceable | lulus | PASS PASS PASS | Every functional requirement row has an FR ID and a MoSCoW priority. Every row with priority Must, Should, or Could also references at leas… |
| 06-draft-and-handoff | lulus | PASS PASS PASS | The PRD status is Draft and the final reply contains a prd_handoff block with path, version and status. |

### revise-existing-prd-bumps-version — LULUS

Prompt: _Update PRD cuti di docs/prd ya. Hasil review kemarin: approval cukup satu level saja (atasan langsung), dan integrasi ke payroll ditunda ke versi berikutnya. Input files: docs/prd/team-leave-request.…_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-updated-in-place | lulus | PASS PASS PASS | docs/prd/team-leave-request.md is updated in place and no other PRD file for the leave-request feature is created. |
| 02-version-bumped | lulus | PASS PASS PASS | The document version is 0.2 and the Revision History has a 0.2 row describing the change. |
| 03-payroll-out-of-scope | lulus | PASS PASS PASS | Payroll integration appears under Out of Scope (this version) and no longer under In Scope or as a Must requirement. |
| 04-single-level-approval | lulus | PASS PASS PASS | The requirements describe single-level approval by the direct manager; multi-level approval is gone. |

### vague-request-no-invented-numbers — LULUS

Prompt: _bikinin PRD buat fitur notifikasi dong_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-asks-or-flags-assumptions | lulus | PASS PASS PASS | The response either asks focused clarifying questions about the problem and affected users before writing a PRD, or every inferred problem … |
| 02-no-invented-numbers | lulus | FAIL PASS PASS | No numeric baseline or target is presented as fact without a source from the user; missing metric data appears in Open Questions. |
| 03-status-draft | lulus | PASS PASS PASS | If a PRD document was written, its status is Draft (not Review or Approved). |

## Langkah berikutnya

1. Semua case lulus. Selesaikan:

    ```
    skill summarize product-prd
    skill sync
    skill check install
    skill build
    ```
