# Hasil eval: stack-redis

| Field | Nilai |
|---|---|
| Waktu mulai (UTC) | 2026-12-27 00:48:13 |
| Mode | cepat (1 run, tanpa pembanding) |
| Model / juri | claude-haiku-5-5 / default (haiku) |
| Claude Code | 2.1.358 |
| Durasi / biaya | 87 s / $0.06 |
| Status | lulus |
| Run sebelumnya | 2026-12-27: 0/0 case lulus |

## Apa yang dijalankan

1. Membaca 2 test case di `skills/stack-redis/evals/`.
2. Tiap case: sesi Claude baru di folder sementara dengan skill `stack-redis` terpasang, diberi prompt dari `prompt.md`.
3. Case yang punya `place-files.sh` menjalankan skrip itu dulu (`--scaffold`) untuk menyiapkan file awal.
4. Model juri menilai hasil kerja dengan tiap file di `graders/` (3 suara per grader).
5. Hasil mentah: `evals/results/last-run-result.json`; laporan visual (bahasa Inggris, dari Claude Code): `evals/results/<waktu>/report.html`.

## Ringkasan per case

| Case | Hasil | Run | Turn | Durasi | Biaya |
|---|---|---|---|---|---|
| diagnose-stuck-queue-collision | LULUS | 1 | 5 | 34 s | $0.02 |
| multi-app-shared-redis | LULUS | 1 | 4 | 53 s | $0.04 |

## Rincian

### diagnose-stuck-queue-collision — LULUS

Prompt: _Job impor di aplikasi Django produksi saya macet di status "Dalam antrean" sejak kemarin. Saat saya jalankan `celery -A config inspect ping`, keluar balasan dari `otherapp-worker@a1b2c3` dan dua kali…_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-root-cause-collision | lulus | PASS PASS PASS | The agent correctly diagnoses cross-app Redis broker and default queue collision: another application's worker (`otherapp-worker` / duplica… |
| 02-remediation-and-verify | lulus | PASS PASS PASS | The agent explains that restarting alone will not execute an already-dropped job, recommends isolating Redis DB + `global_keyprefix` + `-Q … |

### multi-app-shared-redis — LULUS

Prompt: _Saya punya 1 VPS yang menjalankan 2 aplikasi Django sekaligus (`invoice-app` dan `portal-app`) dan keduanya memakai 1 server Redis yang sama. Tolong buatkan konfigurasi Django settings (cache + Celer…_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-four-layer-isolation | lulus | PASS PASS PASS | The configuration isolates broker and cache with dedicated Redis DB indexes (not leaving production on shared DB /0), sets Kombu `global_ke… |
| 02-worker-and-beat-isolation | lulus | PASS PASS PASS | The systemd worker service explicitly passes `-Q invoice-app` (or app-specific queues) and a unique `--hostname invoice-app-worker@%H` (nev… |
| 03-memory-and-security | lulus | PASS PASS PASS | The answer explains why Celery broker requires `maxmemory-policy noeviction` (whereas cache uses LRU) and keeps Redis bound privately (no p… |

## Langkah berikutnya

1. Semua case lulus. Selesaikan:

    ```
    skill summarize stack-redis
    skill sync
    skill check install
    skill build
    ```
