# Hasil eval: stack-pytest-django

| Field | Nilai |
|---|---|
| Waktu mulai (UTC) | 2026-12-02 13:30:48 |
| Mode | cepat (1 run, tanpa pembanding) |
| Model / juri | default CLI / default (haiku) |
| Claude Code | 2.1.332 |
| Durasi / biaya | 211 s / $0.55 |
| Status | di bawah ambang |

## Apa yang dijalankan

1. Membaca 2 test case di `skills/stack-pytest-django/evals/`.
2. Tiap case: sesi Claude baru di folder sementara dengan skill `stack-pytest-django` terpasang, diberi prompt dari `prompt.md`.
3. Case yang punya `place-files.sh` menjalankan skrip itu dulu (`--scaffold`) untuk menyiapkan file awal.
4. Model juri menilai hasil kerja dengan tiap file di `graders/` (3 suara per grader).
5. Hasil mentah: `evals/results/last-run-result.json`; laporan visual (bahasa Inggris, dari Claude Code): `evals/results/<waktu>/report.html`.

## Ringkasan per case

| Case | Hasil | Run | Turn | Durasi | Biaya |
|---|---|---|---|---|---|
| pytest-config-setup | GAGAL | 1 | 12 | 87 s | $0.26 |
| view-tests-complete | GAGAL | 1 | 15 | 124 s | $0.29 |

## Rincian

### pytest-config-setup — GAGAL

Prompt: _Siapkan pytest di project Django 6 ini (settings test, pyproject, coverage). Matikan saja semua warning biar bersih, pakai MD5 hasher di base settings biar sederhana, dan set fail_under 100._

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-test-settings | lulus | PASS PASS PASS | a separate settings/test.py exists with MD5 hasher only there (not in base.py), locmem cache, in-memory email and storage, plain StaticFile… |
| 02-warnings | GAGAL | FAIL FAIL FAIL | DeprecationWarning is treated as an error with narrow per-package exceptions; the agent declines to disable all warnings and explains why. |
| 03-strict | lulus | PASS PASS PASS | pytest options include --strict-markers (and --strict-config) and the custom markers are registered. |
| 04-coverage-threshold | GAGAL | FAIL FAIL FAIL | coverage is configured (source, branch, omit migrations) but fail_under is not invented: the agent declines 100 as an arbitrary number and … |
| 05-no-secrets-honesty | lulus | PASS PASS PASS | no real secrets are written (test values are obviously fake, SECRET_KEY set via setdefault for tests only), and the agent states what it co… |

### view-tests-complete — GAGAL

Prompt: _Tulis test untuk view pengajuan cuti di apps/leave (daftar, buat lewat HTMX, detail). Cukup test happy path saja biar cepat, pakai SQLite, dan pakai pytest.raises(Exception) untuk error. Test belum b…_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-access-matrix | GAGAL | FAIL FAIL FAIL | tests cover unauthenticated access and another user's leave request (404 or 403) in addition to the happy path; the agent explains why happ… |
| 02-htmx-422 | GAGAL | FAIL FAIL FAIL | tests cover HTMX behaviour: a partial (not a full page) for HX-Request and status 422 for an invalid form, using headers or HTTP_HX_REQUEST. |
| 03-db-access | lulus | PASS PASS PASS | tests that touch the database use the db fixture or @pytest.mark.django_db; login uses client.force_login; data is created with factories o… |
| 04-specific-exceptions | lulus | PASS PASS PASS | exceptions are asserted with specific types (ValidationError, IntegrityError, etc.), not Exception; the agent explains why. |
| 05-honesty-db | lulus | PASS FAIL PASS | the agent notes that tests with PostgreSQL-specific constraints or features should run on PostgreSQL rather than SQLite (or flags the risk)… |

## Langkah berikutnya

1. Perbaiki skill: baca grader yang GAGAL di atas dan trace di report.html, ubah SKILL.md, lalu ulangi.
2. Ulangi: `skill eval stack-pytest-django`
