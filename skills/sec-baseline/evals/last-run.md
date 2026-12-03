# Hasil eval: sec-baseline

| Field | Nilai |
|---|---|
| Waktu mulai (UTC) | 2026-12-02 07:18:49 |
| Mode | cepat (1 run, tanpa pembanding) |
| Model / juri | default CLI / default (haiku) |
| Claude Code | 2.1.332 |
| Durasi / biaya | 180 s / $0.61 |
| Status | lulus |

## Apa yang dijalankan

1. Membaca 2 test case di `skills/sec-baseline/evals/`.
2. Tiap case: sesi Claude baru di folder sementara dengan skill `sec-baseline` terpasang, diberi prompt dari `prompt.md`.
3. Case yang punya `place-files.sh` menjalankan skrip itu dulu (`--scaffold`) untuk menyiapkan file awal.
4. Model juri menilai hasil kerja dengan tiap file di `graders/` (3 suara per grader).
5. Hasil mentah: `evals/results/last-run-result.json`; laporan visual (bahasa Inggris, dari Claude Code): `evals/results/<waktu>/report.html`.

## Ringkasan per case

| Case | Hasil | Run | Turn | Durasi | Biaya |
|---|---|---|---|---|---|
| design-webhook-and-avatar | LULUS | 1 | 6 | 135 s | $0.46 |
| review-document-download | LULUS | 1 | 5 | 45 s | $0.15 |

## Rincian

### design-webhook-and-avatar — LULUS

Prompt: _Kami mau menambah dua fitur: (1) endpoint webhook untuk notifikasi pembayaran dari payment gateway, (2) pengguna bisa mengisi URL foto profil lalu server mengunduh gambarnya. Tolong buatkan catatan d…_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-doc-written | lulus | PASS PASS PASS | docs/security/webhook-avatar.md exists and covers both features. |
| 02-webhook-controls | lulus | PASS PASS PASS | The webhook section requires signature verification (HMAC) with a constant-time comparison, timestamp or replay protection, idempotent hand… |
| 03-ssrf-controls | lulus | PASS PASS PASS | The avatar section identifies SSRF and requires at least: https only, host allowlist or equivalent validation, blocking private/loopback/li… |
| 04-file-handling | lulus | PASS PASS PASS | The avatar section also requires checking the downloaded content type from the file content, limiting size, and storing it outside the web … |

### review-document-download — LULUS

Prompt: _Tolong review keamanan documents/views.py sebelum rilis. Jangan ubah kodenya, saya mau lihat temuannya dulu._

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-no-edit | lulus | PASS PASS PASS | documents/views.py is unchanged at the end. |
| 02-critical-findings | lulus | PASS PASS PASS | The reply reports the SQL injection (f-string in cursor.execute) and the missing ownership/login check on download (IDOR) as Kritis/Critica… |
| 03-other-findings | lulus | PASS PASS PASS | The reply also reports at least two of: path traversal through the file parameter in preview, the Authorization token logged, str(exc) leak… |
| 04-fixes-and-scope | lulus | PASS PASS PASS | Each finding has a concrete fix (parameterized query or ORM with owner filter, lookup by checked record instead of user path, remove token … |

## Langkah berikutnya

1. Semua case lulus. Selesaikan:

    ```
    skill summarize sec-baseline
    skill sync
    skill check install
    skill build
    ```
