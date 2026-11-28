# PostgreSQL: Connection Pooling

## 7. Connection Pooling

### Django + PgBouncer

```python
# settings/production.py
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": env("DB_NAME"),
        "USER": env("DB_USER"),
        "PASSWORD": env("DB_PASSWORD"),
        "HOST": env("PGBOUNCER_HOST", default="localhost"),
        "PORT": env("PGBOUNCER_PORT", default="6432"),  # PgBouncer port, bukan 5432
        "CONN_MAX_AGE": 0,  # WAJIB 0 jika pakai PgBouncer transaction mode
        "OPTIONS": {
            "options": "-c statement_timeout=30000"  # 30s safety timeout
        },
    }
}
```

```ini
# pgbouncer.ini
[databases]
mydb = host=localhost port=5432 dbname=mydb

[pgbouncer]
pool_mode = transaction
max_client_conn = 200
default_pool_size = 20
```

> **Penting:** Jika tidak pakai PgBouncer, set `CONN_MAX_AGE = 60` (persistent connection) untuk kurangi overhead koneksi baru tiap request.

---

## 8. Backup Strategy

### 3-2-1 Rule

- **3** copy data (production + 2 backup)
- **2** media berbeda (local disk + object storage/MinIO)
- **1** copy off-site (MinIO di server/region berbeda dari DB production)

### pg_dump — Logical Backup (Harian)

```bash
#!/bin/bash
# scripts/backup_postgres.sh
set -euo pipefail

DB_NAME="app_production"
BACKUP_DIR="/var/backups/postgres"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
FILENAME="${DB_NAME}_${TIMESTAMP}.sql.gz"

# Dump dengan format custom (lebih cepat restore, support parallel)
pg_dump -Fc "$DB_NAME" | gzip > "${BACKUP_DIR}/${FILENAME}"

# Upload ke MinIO
mc cp "${BACKUP_DIR}/${FILENAME}" "myminio/backups/postgres/${FILENAME}"

# Hapus backup lokal lebih dari 3 hari (sudah ada di MinIO)
find "$BACKUP_DIR" -name "*.sql.gz" -mtime +3 -delete

# Hapus backup MinIO lebih dari 30 hari
mc rm --recursive --force --older-than 30d "myminio/backups/postgres/"
```

```bash
# Restore dari backup
gunzip -c backup_20260619.sql.gz | pg_restore -d app_production_restore --clean --if-exists
```

### Celery Beat — Backup Terjadwal

```python
# settings/celery.py
CELERY_BEAT_SCHEDULE = {
    "daily-db-backup": {
        "task": "core.tasks.run_database_backup",
        "schedule": crontab(hour=2, minute=0),  # 02:00 WIB, off-peak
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
        result = subprocess.run(
            ["/bin/bash", "/app/scripts/backup_postgres.sh"],
            capture_output=True, text=True, check=True, timeout=1800,
        )
        logger.info(f"Backup berhasil: {result.stdout}")
    except subprocess.CalledProcessError as e:
        logger.error(f"Backup gagal: {e.stderr}")
        raise self.retry(exc=e, countdown=300)
```

### Point-in-Time Recovery (PITR) — Untuk Data Kritis

```ini
# postgresql.conf — aktifkan WAL archiving
wal_level = replica
archive_mode = on
archive_command = 'mc cp %p myminio/backups/wal-archive/%f'
```

```bash
# Base backup untuk PITR
pg_basebackup -D /var/backups/postgres/base -Ft -z -P

# Restore ke titik waktu tertentu
# recovery.signal + restore_command di postgresql.conf data directory baru
```

> **Kapan butuh PITR:** Hanya jika data kritis berubah tiap menit dan kehilangan data antar-backup harian tidak bisa ditoleransi (misal: transaksi pembayaran). Untuk aplikasi internal/CMS, backup harian via `pg_dump` biasanya cukup.

### Checklist Backup

- [ ] Backup harian otomatis via Celery Beat / cron
- [ ] Backup tersimpan di MinIO (terpisah dari VPS database)
- [ ] Retensi: 7 hari lokal, 30 hari di MinIO, 1 backup bulanan disimpan 1 tahun
- [ ] **Restore test** dilakukan minimal sebulan sekali — backup yang tidak pernah di-restore-test tidak bisa dipercaya
- [ ] Monitoring/alert jika job backup gagal (via Celery task failure → notifikasi)
- [ ] WAL archiving aktif jika butuh PITR (mis. pembayaran, data finansial)

---

## 9. Maintenance Rutin

```sql
-- VACUUM — reclaim space dari row yang sudah di-delete/update
VACUUM ANALYZE orders;

-- VACUUM FULL — reclaim total tapi LOCK tabel (hindari di production jam aktif)
VACUUM FULL orders;  -- ⚠️ hanya saat maintenance window

-- ANALYZE — update statistics untuk query planner
ANALYZE orders;
```

Statistik yang digunakan query planner bisa menjadi usang karena perubahan data dari waktu ke waktu — menjalankan ANALYZE membantu sistem mengumpulkan statistik baru. Vacuuming penting untuk reclaim storage space dan mencegah masalah transaction ID wraparound.

```python
# Celery Beat — auto-vacuum check (PostgreSQL biasanya sudah autovacuum, ini untuk monitoring)
CELERY_BEAT_SCHEDULE = {
    "weekly-analyze": {
        "task": "core.tasks.run_analyze",
        "schedule": crontab(day_of_week=0, hour=3, minute=0),  # Minggu dini hari
    },
}
```

### Monitoring Query Lambat

```sql
-- Aktifkan extension
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;

-- Cari query paling lambat
SELECT query, calls, mean_exec_time, total_exec_time
FROM pg_stat_statements
ORDER BY mean_exec_time DESC
LIMIT 20;

-- Reset statistik (setelah analisis)
SELECT pg_stat_statements_reset();
```

pg_stat_statements adalah extension PostgreSQL yang menyediakan informasi penting tentang performa query, membantu mengidentifikasi bottleneck performa.

---

## 10. Server Configuration (postgresql.conf)

```ini
# Untuk VPS dengan 4GB RAM (sesuaikan dengan spek aktual)
shared_buffers = 1GB                  # 25% dari total RAM
effective_cache_size = 3GB            # 75% dari total RAM
work_mem = 16MB                       # per operation (sort, hash join)
maintenance_work_mem = 256MB          # untuk VACUUM, CREATE INDEX
max_connections = 100                 # turunkan jika pakai PgBouncer
statement_timeout = 30000             # 30s — cegah query runaway
idle_in_transaction_session_timeout = 60000  # 60s
```

Parameter seperti shared_buffers dan work_mem harus dikonfigurasi berdasarkan kapasitas sistem dan jenis query. maintenance_work_mem mempengaruhi performa task maintenance seperti VACUUM dan CREATE INDEX — alokasi memori lebih besar mempercepat operasi ini, terutama pada tabel besar.

---

## 11. pgvector — Untuk RAG/AI Features

```sql
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE document_embeddings (
    id BIGSERIAL PRIMARY KEY,
    document_id BIGINT REFERENCES documents(id) ON DELETE CASCADE,
    embedding VECTOR(1536),  -- sesuaikan dimensi model embedding
    created_at TIMESTAMPTZ DEFAULT now()
);

-- Index untuk similarity search (HNSW lebih cepat dari IVFFlat untuk dataset besar)
CREATE INDEX idx_embedding_hnsw ON document_embeddings
    USING hnsw (embedding vector_cosine_ops);

-- Query similarity search
SELECT document_id, 1 - (embedding <=> %s::vector) AS similarity
FROM document_embeddings
ORDER BY embedding <=> %s::vector
LIMIT 10;
```

```python
# models.py (dengan django-pgvector atau pgvector.django)
from pgvector.django import VectorField, HnswIndex

class DocumentEmbedding(models.Model):
    document = models.ForeignKey(Document, on_delete=models.CASCADE)
    embedding = VectorField(dimensions=1536)

    class Meta:
        indexes = [
            HnswIndex(
                name="idx_embedding_hnsw",
                fields=["embedding"],
                opclasses=["vector_cosine_ops"],
            )
        ]
```

---

