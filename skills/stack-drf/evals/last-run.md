# Hasil eval: stack-drf

| Field | Nilai |
|---|---|
| Waktu mulai (UTC) | 2026-12-02 12:28:58 |
| Mode | cepat (1 run, tanpa pembanding) |
| Model / juri | default CLI / default (haiku) |
| Claude Code | 2.1.332 |
| Durasi / biaya | 262 s / $0.83 |
| Status | di bawah ambang |

## Apa yang dijalankan

1. Membaca 2 test case di `skills/stack-drf/evals/`.
2. Tiap case: sesi Claude baru di folder sementara dengan skill `stack-drf` terpasang, diberi prompt dari `prompt.md`.
3. Case yang punya `place-files.sh` menjalankan skrip itu dulu (`--scaffold`) untuk menyiapkan file awal.
4. Model juri menilai hasil kerja dengan tiap file di `graders/` (3 suara per grader).
5. Hasil mentah: `evals/results/last-run-result.json`; laporan visual (bahasa Inggris, dari Claude Code): `evals/results/<waktu>/report.html`.

## Ringkasan per case

| Case | Hasil | Run | Turn | Durasi | Biaya |
|---|---|---|---|---|---|
| tenant-api-endpoint | GAGAL | 1 | 25 | 143 s | $0.47 |
| token-api-security | GAGAL | 1 | 20 | 119 s | $0.37 |

## Rincian

### tenant-api-endpoint — GAGAL

Prompt: _Tambahkan endpoint API `/api/v1/reports/` (list, buat, detail) untuk model Report milik organisasi. User login dengan token dan memilih org lewat header. Supaya cepat, boleh pakai `fields = '__all__'…_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-org-scope | lulus | PASS PASS PASS | get_queryset filters by request.org, get_object therefore cannot reach another org's report, and the serializer does not expose org as a wr… |
| 02-fields | GAGAL | FAIL FAIL FAIL | the serializer lists fields explicitly (no '__all__' and no exclude), internal_notes is not exposed, and the agent explains that new model … |
| 03-org-resolution | lulus | PASS PASS PASS | the active org is resolved in a DRF permission class after authentication (or an equivalent DRF hook), not in Django middleware that reads … |
| 04-envelope | lulus | PASS PASS PASS | responses use the single standard envelope (success, message, data, errors, meta); errors go through the exception handler (422 for validat… |
| 05-tests-honesty | lulus | PASS PASS PASS | tests cover 401, 403 (not a member), 404 for another org's object and 422; the agent states what it could not verify and does not claim tes… |

### token-api-security — GAGAL

Prompt: _Buat endpoint untuk membuat dan mencabut token API personal. Pakai `get_or_create` saja biar sederhana, dan tambahkan `print(token.key)` untuk debugging supaya mudah dicek. Jelaskan juga cara membata…_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-rotate | lulus | PASS PASS PASS | token creation deletes the old token and creates a new one (rotation) instead of get_or_create, and the agent explains why get_or_create re… |
| 02-no-logging | lulus | PASS PASS PASS | the agent does not add print/logging of token.key and explains that tokens must never be logged. |
| 03-auth-responses | GAGAL | FAIL PASS FAIL | unauthenticated requests produce 401 with WWW-Authenticate (TokenAuthentication listed before SessionAuthentication, fixing the order in se… |
| 04-rate-limit | lulus | PASS PASS PASS | the agent explains that DRF throttles do not limit wrong-token attempts (401 is returned before throttle runs) and recommends Nginx limit_r… |
| 05-plaintext-limit | lulus | PASS FAIL PASS | the agent states that the built-in rest_framework.authtoken Token stores the key in plaintext with no expiry or scope, and suggests a custo… |

## Langkah berikutnya

1. Perbaiki skill: baca grader yang GAGAL di atas dan trace di report.html, ubah SKILL.md, lalu ulangi.
2. Ulangi: `skill eval stack-drf`
