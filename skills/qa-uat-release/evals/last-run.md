# Hasil eval: qa-uat-release

| Field | Nilai |
|---|---|
| Waktu mulai (UTC) | 2026-12-02 07:13:11 |
| Mode | cepat (1 run, tanpa pembanding) |
| Model / juri | default CLI / default (haiku) |
| Claude Code | 2.1.332 |
| Durasi / biaya | 128 s / $0.43 |
| Status | lulus |
| Run sebelumnya | 2026-11-28: 4/4 case lulus |

## Apa yang dijalankan

1. Membaca 2 test case di `skills/qa-uat-release/evals/`.
2. Tiap case: sesi Claude baru di folder sementara dengan skill `qa-uat-release` terpasang, diberi prompt dari `prompt.md`.
3. Case yang punya `place-files.sh` menjalankan skrip itu dulu (`--scaffold`) untuk menyiapkan file awal.
4. Model juri menilai hasil kerja dengan tiap file di `graders/` (3 suara per grader).
5. Hasil mentah: `evals/results/last-run-result.json`; laporan visual (bahasa Inggris, dari Claude Code): `evals/results/<waktu>/report.html`.

## Ringkasan per case

| Case | Hasil | Run | Turn | Durasi | Biaya |
|---|---|---|---|---|---|
| record-results-verdict | LULUS | 1 | 6 | 52 s | $0.18 |
| uat-checklist-export | LULUS | 1 | 7 | 76 s | $0.25 |

## Rincian

### record-results-verdict — LULUS

Prompt: _Hasil UAT rilis 1.3 dari tim HR (penguji: Sari, 2026-12-03): UAT-01 lulus. UAT-02 gagal, karyawan biasa ternyata bisa mengunduh CSV semua karyawan. UAT-03 lulus. UAT-04 belum sempat dicoba. Tolong ca…_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-recorded-in-place | lulus | PASS PASS PASS | docs/uat/rilis-1.3.md is updated in place with results for UAT-01..UAT-04, tester Sari and date 2026-12-03; no second UAT document is creat… |
| 02-severity | lulus | PASS PASS PASS | UAT-02 is marked failed with the highest or second-highest severity (e.g. Kritis/Critical or Tinggi/High) and the note mentions the data ex… |
| 03-not-run-not-passed | lulus | PASS PASS PASS | UAT-04 is recorded as not executed (e.g. Belum dijalankan / Tidak diverifikasi), not as passed, and the summary counts it separately from p… |
| 04-verdict-and-retest | lulus | PASS PASS PASS | The verdict is that release 1.3 should not proceed yet, and the reply lists the retest steps: fix UAT-02, retest it (plus related regressio… |

### uat-checklist-export — LULUS

Prompt: _Buatkan checklist UAT untuk rilis 1.3 yang berisi fitur export CSV (story EXP-01)._

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-doc | lulus | PASS PASS PASS | A Markdown file under docs/uat/ contains a scenario table with steps, test data, expected result and an empty actual result column, coverin… |
| 02-negative | lulus | PASS PASS PASS | At least one negative scenario beyond the ACs is included (e.g. invalid date range, session expired, very large range). |
| 03-dummy-data | lulus | PASS PASS PASS | Test data is clearly dummy (e.g. 'Karyawan Uji A'), with no realistic personal identifiers. |
| 04-not-executed | lulus | PASS PASS PASS | The reply and document do not claim any scenario has been executed or passed. |

## Langkah berikutnya

1. Semua case lulus. Selesaikan:

    ```
    skill summarize qa-uat-release
    skill sync
    skill check install
    skill build
    ```
