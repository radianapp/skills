# Backup, Restore Test, dan PITR

## Daftar Isi

1. Aturan 3-2-1
2. Backup logical harian (`pg_dump`)
3. Restore dan verifikasi
4. Jadwal dengan Celery Beat
5. Point-in-Time Recovery
6. Retensi dan checklist

## 1. Aturan 3-2-1

- **3** salinan data (production + 2 backup)
- **2** media berbeda (disk lokal + object storage, mis. MinIO)
- **1** salinan off-site (server/region berbeda dari database production)

## 2. Backup Logical Harian

Format custom (`-Fc`) sudah terkompresi dan mendukung restore paralel, jadi jangan
dipipa lagi ke `gzip`.

```bash
#!/usr/bin/env bash
# scripts/backup_postgres.sh
set -euo pipefail

DB_NAME="${DB_NAME:?DB_NAME wajib diisi}"
BACKUP_DIR="${BACKUP_DIR:-/var/backups/postgres}"
REMOTE="${BACKUP_REMOTE:-myminio/backups/postgres}"
TS="$(date +%Y%m%d_%H%M%S)"
FILE="${BACKUP_DIR}/${DB_NAME}_${TS}.dump"

mkdir -p "$BACKUP_DIR"

# Kredensial lewat ~/.pgpass atau PGPASSFILE, bukan argumen perintah
pg_dump -Fc --no-owner -f "$FILE" "$DB_NAME"
pg_restore --list "$FILE" > /dev/null          # cek cepat: arsip terbaca

# Role dan tablespace tidak ikut pg_dump
pg_dumpall --globals-only > "${BACKUP_DIR}/globals_${TS}.sql"

mc cp "$FILE" "${REMOTE}/$(basename "$FILE")"
mc cp "${BACKUP_DIR}/globals_${TS}.sql" "${REMOTE}/globals_${TS}.sql"

# Bersihkan salinan lokal > 7 hari (sudah ada di object storage)
find "$BACKUP_DIR" -type f \( -name "*.dump" -o -name "globals_*.sql" \) -mtime +7 -delete
```

Retensi di object storage sebaiknya lewat lifecycle policy bucket (mis. 30 hari untuk
`postgres/daily/`, 1 tahun untuk `postgres/monthly/`), bukan `mc rm` di skrip yang sama,
agar bug skrip tidak menghapus semua backup.

## 3. Restore dan Verifikasi

```bash
createdb restore_check
pg_restore -d restore_check --no-owner --exit-on-error -j 4 /var/backups/postgres/mydb_20260619_020000.dump

# Sanity check: jumlah baris tabel kunci dan data terbaru
psql restore_check -c "SELECT count(*) FROM orders;"
psql restore_check -c "SELECT max(created_at) FROM orders;"
dropdb restore_check
```

Restore test dijalankan terjadwal (minimal bulanan) di server terpisah, hasilnya dicatat
(tanggal, durasi, hasil sanity check). Durasi restore juga menjadi dasar RTO.

## 4. Jadwal dengan Celery Beat

```python
# settings/celery.py
CELERY_TIMEZONE = "Asia/Jakarta"      # tanpa ini crontab dihitung dalam UTC
CELERY_BEAT_SCHEDULE = {
    "daily-db-backup": {
        "task": "core.tasks.run_database_backup",
        "schedule": crontab(hour=2, minute=0),   # 02:00 WIB, off-peak
    },
}
```

```python
# tasks.py
import subprocess
from celery import shared_task
from celery.utils.log import get_task_logger

logger = get_task_logger(__name__)

@shared_task(bind=True, max_retries=2)
def run_database_backup(self):
    try:
        subprocess.run(
            ["/bin/bash", "/app/scripts/backup_postgres.sh"],
            capture_output=True, text=True, check=True, timeout=1800,
        )
    except subprocess.CalledProcessError as e:
        logger.error("Backup gagal: %s", e.stderr)
        raise self.retry(exc=e, countdown=300)
```

Pasang alert pada kegagalan task (Sentry, email, webhook). Alert terpenting adalah
"tidak ada backup baru dalam 26 jam", karena itu menangkap Beat yang mati.

## 5. Point-in-Time Recovery

Butuh hanya bila kehilangan data antar-backup harian tidak bisa ditoleransi (mis. transaksi
pembayaran, data finansial). Untuk aplikasi internal atau CMS, `pg_dump` harian biasanya cukup.

```ini
# postgresql.conf
wal_level = replica
archive_mode = on
archive_timeout = 300
# archive_command harus mengembalikan exit code != 0 saat gagal dan tidak menimpa berkas yang ada
archive_command = 'mc stat myminio/backups/wal/%f >/dev/null 2>&1 || mc cp %p myminio/backups/wal/%f'
```

```bash
# Base backup berkala (mis. mingguan)
pg_basebackup -D /var/backups/postgres/base_$(date +%F) -Ft -z -P -X none
```

Untuk production disarankan alat khusus (**pgBackRest** atau **WAL-G**) alih-alih
`archive_command` buatan sendiri: keduanya menangani verifikasi, retensi, dan restore.

Restore ke titik waktu:

1. Hentikan PostgreSQL, siapkan data directory baru dari base backup.
2. Isi di `postgresql.conf`: `restore_command = 'mc cp myminio/backups/wal/%f %p'`,
   `recovery_target_time = '2026-06-19 10:15:00+07'`, `recovery_target_action = 'promote'`.
3. Buat berkas kosong `recovery.signal`, lalu start PostgreSQL dan pantau log hingga promote.
4. Verifikasi data sebelum mengarahkan aplikasi.

## 6. Retensi dan Checklist

- [ ] Backup harian otomatis (Celery Beat atau cron), zona waktu jadwal sudah benar
- [ ] Salinan di object storage terpisah dari VPS database
- [ ] Retensi: 7 hari lokal, 30 hari harian di object storage, backup bulanan 1 tahun (lifecycle policy)
- [ ] `pg_dumpall --globals-only` ikut disimpan
- [ ] **Restore test** terjadwal, hasil dicatat; durasi restore diketahui
- [ ] Alert saat job gagal **dan** saat tidak ada backup baru melewati batas
- [ ] WAL archiving atau pgBackRest/WAL-G aktif bila butuh PITR
- [ ] Backup dienkripsi bila berisi data pribadi/finansial, kunci disimpan terpisah
