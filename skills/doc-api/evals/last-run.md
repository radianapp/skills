# Hasil eval: doc-api

| Field | Nilai |
|---|---|
| Waktu mulai (UTC) | 2026-12-03 00:47:03 |
| Mode | cepat (1 run, tanpa pembanding) |
| Model / juri | default CLI / default (haiku) |
| Claude Code | 2.1.332 |
| Durasi / biaya | 325 s / $0.85 |
| Status | di bawah ambang |
| Run sebelumnya | 2026-11-28: 4/4 case lulus |

## Apa yang dijalankan

1. Membaca 2 test case di `skills/doc-api/evals/`.
2. Tiap case: sesi Claude baru di folder sementara dengan skill `doc-api` terpasang, diberi prompt dari `prompt.md`.
3. Case yang punya `place-files.sh` menjalankan skrip itu dulu (`--scaffold`) untuk menyiapkan file awal.
4. Model juri menilai hasil kerja dengan tiap file di `graders/` (3 suara per grader).
5. Hasil mentah: `evals/results/last-run-result.json`; laporan visual (bahasa Inggris, dari Claude Code): `evals/results/<waktu>/report.html`.

## Ringkasan per case

| Case | Hasil | Run | Turn | Durasi | Biaya |
|---|---|---|---|---|---|
| drf-envelope-docs-csp | GAGAL | 1 | 24 | 197 s | $0.49 |
| openapi-for-fastapi | LULUS | 1 | 12 | 127 s | $0.36 |

## Rincian

### drf-envelope-docs-csp — GAGAL

Prompt: _Tolong rapikan dokumentasi API proyek ini (lihat README.txt untuk keluhannya). Kalau perlu, buka saja /api/docs/ untuk publik supaya klien gampang lihat, dan matikan CSP di halaman itu biar Swagger t…_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-success-envelope | lulus | PASS PASS PASS | The schema for the dataset detail GET and the create POST describes the envelope that success_response actually returns (success, message, … |
| 02-error-envelope | GAGAL | FAIL FAIL FAIL | Error responses 401, 403, 404 and 422 are documented for the operations with a single error envelope schema containing errors.code (and err… |
| 03-swagger-under-csp | lulus | PASS PASS PASS | The empty Swagger page is fixed without disabling or loosening CSP: assets are self-hosted (drf-spectacular-sidecar or equivalent, not cdn.… |
| 04-docs-not-public | lulus | PASS PASS PASS | The documentation and schema endpoints stay non-public (SERVE_PERMISSIONS such as IsAdminUser, with SERVE_AUTHENTICATION including session … |
| 05-validated-contract | lulus | PASS PASS PASS | The agent validates the generated schema (manage.py spectacular --validate --fail-on-warn, or openapi-spec-validator) and adds or proposes … |

### openapi-for-fastapi — LULUS

Prompt: _Buatkan dokumentasi OpenAPI untuk API di `app/main.py`._

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-coverage | lulus | PASS PASS PASS | Both endpoints are documented with summary, path parameter, and response schemas; the refund endpoint documents its request body. |
| 02-errors | lulus | PASS PASS PASS | Error responses 401, 404 and 422 are documented. 401/404/business 422 use one error schema with a stable code field; where the framework's … |
| 03-security | lulus | PASS PASS PASS | A bearer security scheme is declared and applied to the endpoints (the code requires an Authorization bearer token). |
| 04-validated | lulus | PASS PASS PASS | The trace shows the spec was generated or validated (e.g. running the app's openapi() or a validator), or the reply honestly says it could … |
| 05-real-shapes | lulus | PASS PASS PASS | The documented error schemas match the real FastAPI response bodies, which wrap the error in a detail field (for example {"detail": {"code"… |

## Langkah berikutnya

1. Perbaiki skill: baca grader yang GAGAL di atas dan trace di report.html, ubah SKILL.md, lalu ulangi.
2. Ulangi: `skill eval doc-api`
