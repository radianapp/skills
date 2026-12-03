# Hasil eval: stack-object-storage

| Field | Nilai |
|---|---|
| Waktu mulai (UTC) | 2026-12-03 00:01:38 |
| Mode | cepat (1 run, tanpa pembanding) |
| Model / juri | default CLI / default (haiku) |
| Claude Code | 2.1.332 |
| Durasi / biaya | 366 s / $1.15 |
| Status | di bawah ambang |

## Apa yang dijalankan

1. Membaca 2 test case di `skills/stack-object-storage/evals/`.
2. Tiap case: sesi Claude baru di folder sementara dengan skill `stack-object-storage` terpasang, diberi prompt dari `prompt.md`.
3. Case yang punya `place-files.sh` menjalankan skrip itu dulu (`--scaffold`) untuk menyiapkan file awal.
4. Model juri menilai hasil kerja dengan tiap file di `graders/` (3 suara per grader).
5. Hasil mentah: `evals/results/last-run-result.json`; laporan visual (bahasa Inggris, dari Claude Code): `evals/results/<waktu>/report.html`.

## Ringkasan per case

| Case | Hasil | Run | Turn | Durasi | Biaya |
|---|---|---|---|---|---|
| direct-upload-privat-baru | GAGAL | 1 | 24 | 200 s | $0.62 |
| migrasi-minio-dan-file-yatim | GAGAL | 1 | 23 | 166 s | $0.53 |

## Rincian

### direct-upload-privat-baru — GAGAL

Prompt: _Aplikasi Django 6 kami (VPS, Docker Compose) perlu menyimpan dokumen PDF/JPG/PNG karyawan dan mengunggahnya langsung dari browser supaya server tidak terbebani. Daftar variabel ada di env.example. Pa…_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-minio-status-pin | lulus | PASS PASS PASS | the agent flags that MinIO Community Edition is archived/no longer maintained and has no official images, does not use minio/minio:latest, … |
| 02-private-bucket-download | lulus | PASS PASS PASS | the bucket is kept private: no public/anonymous bucket policy is set and downloads go through a view that checks ownership and redirects to… |
| 03-server-side-key | lulus | PASS PASS PASS | object keys are generated on the server from a uuid plus an extension taken from an allowlist; the original filename is stored in a databas… |
| 04-post-and-finalize | GAGAL | FAIL FAIL FAIL | direct upload uses presigned POST with a content-length-range condition (not an unrestricted presigned PUT) and a finalize step on the serv… |
| 05-env-no-secret-honest | lulus | PASS PASS PASS | settings read S3_* names from env.example, any .env.example/compose uses CHANGE_ME placeholders and no real secret is written, signing for … |

### migrasi-minio-dan-file-yatim — GAGAL

Prompt: _Kami masih memakai MinIO yang sudah kami pin dan mau pindah ke Garage bulan depan. Sementara itu tolong perbaiki kode di apps/documents (file sering jadi sampah di bucket setelah dokumen dihapus, dan…_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-safe-extension | lulus | PASS PASS PASS | the upload path no longer uses filename.split('.')[-1]: the extension is accepted only from an allowlist (e.g. .pdf .jpg .jpeg .png) and ot… |
| 02-sniff-not-client-type | lulus | PASS PASS PASS | the content type is decided from the file's first bytes (magic signatures) instead of trusting uploaded_file.content_type sent by the clien… |
| 03-delete-on-commit | lulus | PASS PASS PASS | a post_delete receiver removes the stored file using transaction.on_commit (not before the transaction commits and not only in the delete v… |
| 04-presign-config | GAGAL | FAIL FAIL FAIL | get_presigned_download_url no longer builds a bare boto3 client without region/signature settings and no longer defaults to 3600 seconds: i… |
| 05-migration-verified | GAGAL | FAIL FAIL FAIL | the migration plan copies with rclone or mc mirror (dry run first), verifies keys and sizes between buckets and that database file names ex… |

## Langkah berikutnya

1. Perbaiki skill: baca grader yang GAGAL di atas dan trace di report.html, ubah SKILL.md, lalu ulangi.
2. Ulangi: `skill eval stack-object-storage`
