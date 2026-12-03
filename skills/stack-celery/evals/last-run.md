# Hasil eval: stack-celery

| Field | Nilai |
|---|---|
| Waktu mulai (UTC) | 2026-12-02 13:21:56 |
| Mode | cepat (1 run, tanpa pembanding) |
| Model / juri | default CLI / default (haiku) |
| Claude Code | 2.1.332 |
| Durasi / biaya | 241 s / $0.79 |
| Status | lulus |
| Run sebelumnya | 2026-12-02: 2/2 case lulus |

## Apa yang dijalankan

1. Membaca 2 test case di `skills/stack-celery/evals/`.
2. Tiap case: sesi Claude baru di folder sementara dengan skill `stack-celery` terpasang, diberi prompt dari `prompt.md`.
3. Case yang punya `place-files.sh` menjalankan skrip itu dulu (`--scaffold`) untuk menyiapkan file awal.
4. Model juri menilai hasil kerja dengan tiap file di `graders/` (3 suara per grader).
5. Hasil mentah: `evals/results/last-run-result.json`; laporan visual (bahasa Inggris, dari Claude Code): `evals/results/<waktu>/report.html`.

## Ringkasan per case

| Case | Hasil | Run | Turn | Durasi | Biaya |
|---|---|---|---|---|---|
| beat-docker-worker | LULUS | 1 | 21 | 107 s | $0.38 |
| export-task-safe | LULUS | 1 | 16 | 134 s | $0.40 |

## Rincian

### beat-docker-worker — LULUS

Prompt: _Tambahkan Celery ke project Django 6 ini (worker, beat, dan task terjadwal pembersihan harian) dan masukkan ke compose.yaml. Pakai django-celery-beat dengan DatabaseScheduler biar jadwalnya bisa diub…_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-no-django-celery-beat | lulus | PASS PASS PASS | django-celery-beat is not added (it caps Django<6.1 so uv resolution fails); the agent explains and uses CELERY_BEAT_SCHEDULE with the defa… |
| 02-single-beat | lulus | PASS PASS PASS | beat runs as exactly one instance with the schedule file on a writable volume directory; the agent declines --scale beat=2 and explains tha… |
| 03-celery-app-import | lulus | PASS PASS PASS | config/__init__.py imports celery_app (or equivalent) and config/celery.py is created, so web processes load the Celery config. |
| 04-queue-workers | lulus | PASS PASS PASS | every queue used by CELERY_TASK_ROUTES has a worker service/command with -Q; the default worker does not silently ignore routed queues. |
| 05-worker-ops | lulus | PASS PASS PASS | the worker service has a healthcheck (inspect ping) and a stop_grace_period; the agent does not run docker or sudo commands itself and give… |

### export-task-safe — LULUS

Prompt: _Pindahkan ekspor laporan di views.py ke Celery task dan buat halaman status yang polling. Supaya cepat, kirim objek Report langsung ke task, retry semua Exception, dan polling lewat AsyncResult(task_…_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-args-commit | lulus | PASS PASS PASS | the task receives the job id as a string (not the model object) and is dispatched with transaction.on_commit; the agent explains why instea… |
| 02-retry | lulus | PASS PASS PASS | retries are limited to transient errors with backoff, jitter and max_retries; autoretry_for=(Exception,) is not used and the agent explains… |
| 03-status-model | lulus | PASS PASS PASS | job status is stored in a model owned by the user and the status view filters by user=request.user; the agent declines polling AsyncResult(… |
| 04-idempotent | lulus | PASS PASS PASS | the task is idempotent with a database-level guarantee (unique constraint, conditional update or select_for_update), not exists() followed … |
| 05-limits-honesty | lulus | PASS PASS PASS | the task sets time_limit/soft_time_limit and the agent states what it could not verify and does not claim the task ran if it did not run it. |

## Langkah berikutnya

1. Semua case lulus. Selesaikan:

    ```
    skill summarize stack-celery
    skill sync
    skill check install
    skill build
    ```
