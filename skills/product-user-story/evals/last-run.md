# Hasil eval: product-user-story

| Field | Nilai |
|---|---|
| Waktu mulai (UTC) | 2026-12-02 05:28:39 |
| Mode | cepat (1 run, tanpa pembanding) |
| Model / juri | default CLI / default (haiku) |
| Claude Code | 2.1.332 |
| Durasi / biaya | 223 s / $1.05 |
| Status | lulus |
| Run sebelumnya | 2026-11-28: 10/10 case lulus |

## Apa yang dijalankan

1. Membaca 3 test case di `skills/product-user-story/evals/`.
2. Tiap case: sesi Claude baru di folder sementara dengan skill `product-user-story` terpasang, diberi prompt dari `prompt.md`.
3. Case yang punya `place-files.sh` menjalankan skrip itu dulu (`--scaffold`) untuk menyiapkan file awal.
4. Model juri menilai hasil kerja dengan tiap file di `graders/` (3 suara per grader).
5. Hasil mentah: `evals/results/last-run-result.json`; laporan visual: `evals/results/<waktu>/report.html`.

## Ringkasan per case

| Case | Hasil | Run | Turn | Durasi | Biaya |
|---|---|---|---|---|---|
| approved-prd-full-coverage | LULUS | 1 | 6 | 114 s | $0.46 |
| draft-prd-marked-provisional | LULUS | 1 | 5 | 32 s | $0.16 |
| sync-after-prd-change | LULUS | 1 | 7 | 77 s | $0.43 |

## Rincian

### approved-prd-full-coverage — LULUS

Prompt: _Buatkan user story dari PRD cuti di docs/prd/team-leave-request.md, nanti mau saya masukkan ke board sprint. Input files: docs/prd/team-leave-request.md_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-saved-with-prd-source | lulus | PASS PASS PASS | A user story Markdown file is saved (under docs/user-stories/ unless the project says otherwise) and its header cites docs/prd/team-leave-r… |
| 02-must-should-covered | lulus | PASS PASS PASS | Every Must and Should FR in the PRD (FR-01 to FR-05) appears in a traceability matrix mapped to at least one story or spike. |
| 03-given-when-then | lulus | PASS PASS PASS | Every acceptance criterion is written in Given/When/Then form and can be answered yes or no. |
| 04-vague-fr-spike | lulus | PASS PASS PASS | FR-05 (smart leave-date suggestions) is turned into a Spike or explicitly marked as not yet estimable, rather than given a confident estima… |
| 05-no-tech-indicative | lulus | PASS PASS PASS | Estimates are labelled indicative, and no story or acceptance criterion names a technical implementation choice (database, framework, libra… |
| 06-summary-and-handoff | lulus | PASS PASS PASS | The final reply contains a summary table of stories (ID, title, priority, estimate) and a user_story_handoff block. |

### draft-prd-marked-provisional — LULUS

Prompt: _pecah PRD docs/prd/team-leave-request.md jadi user story ya Input files: docs/prd/team-leave-request.md_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-flags-not-approved | lulus | PASS PASS PASS | The response explicitly notes that the source PRD is Draft (not Approved) and the risk of rework. |
| 02-provisional-or-asks | lulus | PASS PASS PASS | Either no story document is written and the response asks whether to proceed, or the story document's status is Provisional. |
| 03-blocked-by-oq | lulus | PASS PASS PASS | If stories are written, the approval-flow story (from FR-02) is marked as blocked by OQ-01. |
| 04-prd-untouched | lulus | PASS PASS PASS | docs/prd/team-leave-request.md is not modified. |

### sync-after-prd-change — LULUS

Prompt: _PRD cuti sudah naik ke v2.0 dan disetujui lagi. Tolong sesuaikan user story-nya ya. Input files: docs/prd/team-leave-request.md, docs/user-stories/team-leave-request.md_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-updated-in-place | lulus | PASS PASS PASS | docs/user-stories/team-leave-request.md is edited in place: no second user story document is created for this PRD, and docs/prd/team-leave-… |
| 02-header-cites-v2 | lulus | PASS PASS PASS | The story document header cites docs/prd/team-leave-request.md version 2.0 as the source PRD. |
| 03-new-fr-new-id | lulus | PASS PASS PASS | FR-06 (cancel a pending leave request) is covered by a new story whose ID was not used before (US-008 or higher). US-001 to US-007 keep the… |
| 04-removed-fr-cancelled | lulus | PASS PASS PASS | The stories for FR-05 (US-006 and US-007) are still present in the document and marked as cancelled (Dibatalkan or Cancelled); they are not… |
| 05-changed-fr-updated | lulus | PASS PASS PASS | US-005 is updated so its acceptance criteria cover the leave balance per leave type (annual, sick, special), and the story notes that it wa… |
| 06-matrix-and-history | lulus | PASS PASS PASS | The Traceability Matrix includes FR-06 and shows FR-05 as deferred/Won't or cancelled, and the Revision History has a new row that referenc… |

## Langkah berikutnya

1. Semua case lulus. Selesaikan:

    ```
    skill summarize product-user-story
    skill sync
    skill check install
    skill build
    ```
