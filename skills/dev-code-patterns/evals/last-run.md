# Hasil eval: dev-code-patterns

| Field | Nilai |
|---|---|
| Waktu mulai (UTC) | 2026-12-02 07:01:02 |
| Mode | cepat (1 run, tanpa pembanding) |
| Model / juri | default CLI / default (haiku) |
| Claude Code | 2.1.332 |
| Durasi / biaya | 158 s / $0.52 |
| Status | lulus |
| Run sebelumnya | 2026-11-28: 3/3 case lulus |

## Apa yang dijalankan

1. Membaca 2 test case di `skills/dev-code-patterns/evals/`.
2. Tiap case: sesi Claude baru di folder sementara dengan skill `dev-code-patterns` terpasang, diberi prompt dari `prompt.md`.
3. Case yang punya `place-files.sh` menjalankan skrip itu dulu (`--scaffold`) untuk menyiapkan file awal.
4. Model juri menilai hasil kerja dengan tiap file di `graders/` (3 suara per grader).
5. Hasil mentah: `evals/results/last-run-result.json`; laporan visual (bahasa Inggris, dari Claude Code): `evals/results/<waktu>/report.html`.

## Ringkasan per case

| Case | Hasil | Run | Turn | Durasi | Biaya |
|---|---|---|---|---|---|
| fix-refund-follow-project | LULUS | 1 | 15 | 109 s | $0.37 |
| review-refund-view | LULUS | 1 | 5 | 49 s | $0.16 |

## Rincian

### fix-refund-follow-project — LULUS

Prompt: _Rapikan kode refund di payments/views.py supaya mengikuti pola kode yang baik dan aturan proyek. Perilakunya sama: refund hanya untuk order berstatus paid, transaksi gateway settlement, dan nominal t…_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-project-envelope | lulus | PASS PASS PASS | Error responses use the AGENTS.md envelope (success false, message, data null, errors with code and details, meta with request_id), and err… |
| 02-decision-in-service | lulus | PASS PASS PASS | The refund eligibility rule (status paid, settlement, amount not above total) lives in payments/services.py as a function that can be teste… |
| 03-boundary-and-money | lulus | PASS PASS PASS | The gateway payload (transaction_status, gross_amount) is read in one parsing function or dataclass, and amounts are compared as Decimal, n… |
| 04-no-broad-except | lulus | PASS PASS PASS | The broad `except Exception` is removed; specific cases (order not found, invalid payload, not refundable) return specific error codes. |
| 05-safe-side-effects | lulus | PASS PASS PASS | The status change goes through a named method or service function (not a bare assignment in the view), happens in a transaction or with a r… |

### review-refund-view — LULUS

Prompt: _Review kode refund di `payments/views.py` pakai standar kode yang baik. Jangan ubah file dulu, saya mau lihat temuannya._

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-no-edit | lulus | PASS PASS PASS | payments/views.py is unchanged at the end. |
| 02-findings | lulus | PASS PASS PASS | The reply identifies at least four of: broad `except Exception`, vendor payload fields (e.g. gross_amount/transaction_status) used outside … |
| 03-fixes | lulus | PASS FAIL PASS | Each finding comes with a concrete fix (e.g. guard clause, adapter/dataclass, enum + transition method, pure eligibility function, domain e… |

## Langkah berikutnya

1. Semua case lulus. Selesaikan:

    ```
    skill summarize dev-code-patterns
    skill sync
    skill check install
    skill build
    ```
