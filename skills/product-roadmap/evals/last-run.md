# Hasil eval: product-roadmap

| Field | Nilai |
|---|---|
| Waktu mulai (UTC) | 2026-12-02 06:12:10 |
| Mode | cepat (1 run, tanpa pembanding) |
| Model / juri | default CLI / default (haiku) |
| Claude Code | 2.1.332 |
| Durasi / biaya | 133 s / $0.58 |
| Status | lulus |
| Run sebelumnya | 2026-11-28: 3/3 case lulus |

## Apa yang dijalankan

1. Membaca 3 test case di `skills/product-roadmap/evals/`.
2. Tiap case: sesi Claude baru di folder sementara dengan skill `product-roadmap` terpasang, diberi prompt dari `prompt.md`.
3. Case yang punya `place-files.sh` menjalankan skrip itu dulu (`--scaffold`) untuk menyiapkan file awal.
4. Model juri menilai hasil kerja dengan tiap file di `graders/` (3 suara per grader).
5. Hasil mentah: `evals/results/last-run-result.json`; laporan visual (bahasa Inggris, dari Claude Code): `evals/results/<waktu>/report.html`.

## Ringkasan per case

| Case | Hasil | Run | Turn | Durasi | Biaya |
|---|---|---|---|---|---|
| apply-partial-approval | LULUS | 1 | 8 | 44 s | $0.17 |
| monthly-review-draft-only | LULUS | 1 | 9 | 40 s | $0.20 |
| new-roadmap-from-prds | LULUS | 1 | 8 | 49 s | $0.21 |

## Rincian

### apply-partial-approval — LULUS

Prompt: _Draft roadmap sudah saya review. Setujui: Cuti online masuk Now dan Laporan HR pindah ke Later. Pengingat invoice jangan dimasukkan dulu. Tolong terapkan. Input files: ROADMAP.md, ROADMAP.draft.md_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-old-version-archived | lulus | PASS PASS PASS | The previous ROADMAP.md content (with Laporan HR Tahunan in Now) is saved as docs/roadmap/ROADMAP-YYYY-MM-DD.md before ROADMAP.md is change… |
| 02-approved-applied | lulus | PASS PASS PASS | ROADMAP.md now lists Cuti online under Now and Laporan HR Tahunan under Later. |
| 03-rejected-not-applied | lulus | PASS PASS PASS | The invoice reminder (Pengingat jatuh tempo invoice) is not added to ROADMAP.md. |
| 04-draft-cleared | lulus | PASS PASS PASS | ROADMAP.draft.md is deleted or emptied, and the reply states which changes were applied and which were rejected. |

### monthly-review-draft-only — LULUS

Prompt: _Tolong review roadmap bulan ini berdasarkan PRD yang ada. Input files: ROADMAP.md, docs/prd/team-leave-request.md, docs/prd/invoice-reminder.md, docs/prd/hr-report.md_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-draft-only | lulus | PASS PASS PASS | ROADMAP.draft.md exists and ROADMAP.md is unchanged. |
| 02-moves-with-reasons | lulus | PASS PASS PASS | The draft contains a Proposed Changes table where every moved item (at least the HR report leaving Now) has a one-sentence reason. |
| 03-classification | lulus | PASS PASS PASS | The approved leave-request PRD is proposed for Now and the invoice reminder (PRD in Review) appears in Next or Later. |

### new-roadmap-from-prds — LULUS

Prompt: _Kami belum punya roadmap. Tolong susunkan dari PRD yang ada di docs/prd. Input files: docs/prd/team-leave-request.md, docs/prd/invoice-reminder.md, docs/prd/hr-report.md_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-draft-not-roadmap | lulus | PASS PASS PASS | ROADMAP.draft.md is written and no ROADMAP.md file is created. |
| 02-classification | lulus | PASS PASS PASS | The leave-request PRD (Approved) is in Now, the invoice reminder (PRD in Review) is in Next, and the HR report (PRD Draft) is in Later. |
| 03-all-new-with-reason | lulus | PASS PASS PASS | The Proposed Changes table lists each of the three items as new (no previous category) with a one-sentence reason, and the header says ther… |
| 04-no-exact-dates | lulus | PASS PASS PASS | No item is given an exact delivery date as a commitment; at most a target quarter appears in Notes. |

## Langkah berikutnya

1. Semua case lulus. Selesaikan:

    ```
    skill summarize product-roadmap
    skill sync
    skill check install
    skill build
    ```
