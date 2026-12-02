# Desain Skema dan Partitioning

## Daftar Isi

1. Tipe data
2. Normalisasi dan denormalisasi terukur
3. Constraint di database
4. Partitioning

## 1. Tipe Data

```python
class Product(models.Model):
    price = models.DecimalField(max_digits=12, decimal_places=2)   # uang: Decimal, bukan Float
    quantity = models.PositiveIntegerField()                        # CHECK >= 0 dibuat Django
    sku = models.CharField(max_length=50, unique=True)              # unique sudah membuat index; jangan tambah db_index
    metadata = models.JSONField(default=dict, blank=True)           # jsonb di PostgreSQL
```

- Pakai `USE_TZ = True` agar `DateTimeField` menjadi `timestamptz`.
- `BigAutoField` untuk tabel yang bisa melewati 2 miliar baris (default Django 3.2+ via `DEFAULT_AUTO_FIELD`).
- Hindari `FloatField` untuk uang dan kuantitas yang harus presisi.

## 2. Normalisasi dan Denormalisasi Terukur

Normalisasi menjadi default. Denormalisasi dilakukan sengaja dan didokumentasikan.

```python
class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    # unit_price adalah snapshot harga saat transaksi (akurasi historis), bukan ambil ulang dari product.price
```

Kolom agregat (mis. `comment_count`) hanya bila `COUNT()` terbukti jadi bottleneck. Update
secara atomik dengan `F()` (lihat `django-orm-pola-query-efisien.md`), bukan baca-ubah-simpan, supaya tidak race.

## 3. Constraint di Database

```python
from django.contrib.postgres.constraints import ExclusionConstraint
from django.contrib.postgres.fields import DateRangeField, RangeOperators
from django.db import models

class Reservation(models.Model):
    room = models.ForeignKey(Room, on_delete=models.CASCADE)
    start_date = models.DateField()
    end_date = models.DateField()

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(end_date__gt=models.F("start_date")),  # Django 5.1+: condition, bukan check
                name="reservation_end_after_start",
            ),
        ]
```

`UniqueConstraint(fields=["room", "start_date"])` hanya mencegah dua booking dengan tanggal
mulai yang sama, **bukan** rentang yang tumpang tindih. Untuk "tidak boleh overlap" pakai
exclusion constraint (butuh extension `btree_gist`):

```python
from django.contrib.postgres.operations import BtreeGistExtension
from django.contrib.postgres.constraints import ExclusionConstraint
from django.contrib.postgres.fields import RangeOperators
from django.db.models import F, Func

# migrasi 1: operations = [BtreeGistExtension()]
# migrasi 2 (Meta.constraints):
ExclusionConstraint(
    name="reservation_no_overlap",
    expressions=[
        ("room", RangeOperators.EQUAL),
        (Func(F("start_date"), F("end_date"), function="daterange"), RangeOperators.OVERLAPS),
    ],
)
```

Catatan: `daterange` bersifat `[)` (akhir eksklusif), sesuaikan dengan aturan bisnis
check-in/check-out.

## 4. Partitioning

### Kapan

Partisi bila tabel melewati puluhan juta baris dan terus tumbuh, data punya dimensi waktu
natural, mayoritas query menyentuh rentang waktu tertentu, atau data lama perlu dibuang
efisien. Partisi menambah kompleksitas (migrasi, backup, perilaku planner), jadi jadikan
langkah setelah index dan optimasi query tidak cukup.

### Range partitioning per bulan

```sql
CREATE TABLE events (
    id         BIGINT GENERATED ALWAYS AS IDENTITY,
    event_type VARCHAR(50) NOT NULL,
    payload    JSONB,
    created_at TIMESTAMPTZ NOT NULL,
    PRIMARY KEY (id, created_at)          -- PK/UNIQUE wajib memuat kolom partisi
) PARTITION BY RANGE (created_at);

CREATE TABLE events_2026_01 PARTITION OF events
    FOR VALUES FROM ('2026-01-01') TO ('2026-02-01');
CREATE TABLE events_2026_02 PARTITION OF events
    FOR VALUES FROM ('2026-02-01') TO ('2026-03-01');

-- Index di parent otomatis dibuat di setiap partisi.
-- CREATE INDEX CONCURRENTLY tidak bisa di parent; pada tabel yang sudah besar buat per
-- partisi secara CONCURRENTLY lalu CREATE INDEX ON ONLY parent + ATTACH PARTITION.
CREATE INDEX idx_events_type ON events (event_type);
```

### Integrasi Django

Django tidak membuat tabel partisi lewat migrasi model biasa, dan model mengasumsikan
satu kolom primary key. Pola yang dipakai:

- Buat tabel lewat `RunSQL` (dengan `reverse_sql`) dan deklarasikan model dengan
  `Meta: managed = False`, `db_table = "events"`.
- Query lewat ORM tetap berjalan normal; selalu sertakan filter `created_at` agar planner
  memangkas partisi (partition pruning). Verifikasi dengan `EXPLAIN`.
- Untuk otomasi partisi pertimbangkan extension `pg_partman` bila tersedia.

### Otomasi partisi dengan Celery Beat

Buat beberapa bulan ke depan sekaligus supaya satu run yang terlewat tidak membuat INSERT
gagal karena belum ada partisi untuk tanggalnya. Pasang alert bila task ini gagal.

Partisi `DEFAULT` bisa menjadi penjaring, tetapi `DETACH PARTITION ... CONCURRENTLY`
**tidak bisa** dipakai selama tabel punya partisi default (diuji di PostgreSQL 16). Pilih
salah satu: tanpa partisi default (disarankan, dengan task di bawah + alert), atau dengan
partisi default dan `DETACH PARTITION` biasa yang mengunci tabel sebentar.

```python
# tasks.py
from datetime import date

from celery import shared_task
from dateutil.relativedelta import relativedelta
from django.db import connection
from psycopg import sql

MONTHS_AHEAD = 3

@shared_task
def ensure_future_partitions():
    first = date.today().replace(day=1)
    with connection.cursor() as cur:
        for i in range(1, MONTHS_AHEAD + 1):
            start = first + relativedelta(months=i)
            end = start + relativedelta(months=1)
            name = f"events_{start:%Y_%m}"
            cur.execute(
                sql.SQL(
                    "CREATE TABLE IF NOT EXISTS {} PARTITION OF events "
                    "FOR VALUES FROM ({}) TO ({})"
                ).format(sql.Identifier(name), sql.Literal(start), sql.Literal(end))
            )
```

Jadwalkan harian (`crontab(hour=1, minute=0)`); `IF NOT EXISTS` membuatnya idempoten.

### Membuang partisi lama

```sql
-- Lepas dulu tanpa mengunci tulis (PG14+), arsipkan bila perlu, baru hapus
ALTER TABLE events DETACH PARTITION events_2025_01 CONCURRENTLY;
DROP TABLE events_2025_01;

-- Hindari DELETE massal: lambat, menimbulkan bloat, butuh VACUUM
-- DELETE FROM events WHERE created_at < '2025-02-01';
```
