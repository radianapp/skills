# PostgreSQL: Django ORM — Pola Query Efisien

## 4. Django ORM — Pola Query Efisien

```python
# ❌ N+1 query — setiap iterasi memicu query baru
orders = Order.objects.all()
for o in orders:
    print(o.customer.name)  # query per baris

# ✅ select_related — untuk ForeignKey / OneToOneField (JOIN)
orders = Order.objects.select_related("customer").all()

# ✅ prefetch_related — untuk ManyToMany / reverse FK (query terpisah, di-cache)
orders = Order.objects.prefetch_related("items", "items__product").all()

# ✅ only() — ambil kolom yang dibutuhkan saja
orders = Order.objects.only("id", "status", "total", "created_at")

# ✅ values() / values_list() — untuk data non-model (export, dropdown)
data = Order.objects.values("status").annotate(count=Count("id"))

# ✅ Keyset pagination dengan Django ORM
from django.db.models import Q

def get_next_page(last_created_at, last_id, page_size=20):
    return (
        Order.objects
        .filter(
            Q(created_at__lt=last_created_at) |
            Q(created_at=last_created_at, id__lt=last_id)
        )
        .order_by("-created_at", "-id")[:page_size]
    )

# ✅ Bulk operations — hindari save() di loop
Order.objects.bulk_create([Order(...) for _ in range(1000)])
Order.objects.filter(status="pending").update(status="processed")  # 1 query, bukan N

# ✅ exists() lebih cepat dari len() / count() untuk cek keberadaan
if Order.objects.filter(user=user, status="pending").exists():
    ...

# ✅ Raw SQL hanya jika ORM tidak cukup — tetap parameterized
from django.db import connection

def get_monthly_revenue(year):
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT date_trunc('month', created_at) AS month, SUM(total) "
            "FROM orders WHERE EXTRACT(YEAR FROM created_at) = %s "
            "GROUP BY month ORDER BY month",
            [year],
        )
        return cursor.fetchall()
```

### Index via Django Migration

```python
# models.py
class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["user", "status"], name="idx_order_user_status"),
            models.Index(fields=["-created_at"], name="idx_order_created_desc"),
            # Partial index (Django 5+)
            models.Index(
                fields=["email"],
                name="idx_active_email",
                condition=models.Q(is_active=True),
            ),
        ]
```

```bash
# Buat index secara CONCURRENTLY agar tidak lock tabel production
uv run python manage.py makemigrations
# Edit migration: tambahkan atomic = False + CONCURRENTLY
```

```python
# migrations/0005_add_concurrent_index.py
from django.db import migrations

class Migration(migrations.Migration):
    atomic = False  # WAJIB untuk CONCURRENTLY

    dependencies = [("orders", "0004_previous")]

    operations = [
        migrations.RunSQL(
            sql="CREATE INDEX CONCURRENTLY idx_orders_status ON orders(status);",
            reverse_sql="DROP INDEX CONCURRENTLY idx_orders_status;",
        ),
    ]
```

---

## 5. Schema Design

### Tipe Data yang Tepat

```python
# ✅ Gunakan tipe spesifik, bukan generic
class Product(models.Model):
    price = models.DecimalField(max_digits=12, decimal_places=2)  # ✅ uang: Decimal
    # price = models.FloatField()  # ❌ floating point error untuk uang

    quantity = models.PositiveIntegerField()  # ✅ tidak bisa negatif
    sku = models.CharField(max_length=50, unique=True, db_index=True)
    metadata = models.JSONField(default=dict, blank=True)  # JSONB di Postgres
```

### Normalisasi vs Denormalisasi

```python
# ✅ Normalized — single source of truth
class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    # unit_price disimpan (snapshot), bukan diambil ulang dari product.price
    # → ini denormalisasi yang DISENGAJA untuk historical accuracy

# ✅ Denormalisasi terukur — kolom agregat untuk hindari COUNT() berulang
class Article(models.Model):
    comment_count = models.PositiveIntegerField(default=0)  # update via signal/service
```

### Constraint di Level Database

```python
class Reservation(models.Model):
    room = models.ForeignKey(Room, on_delete=models.CASCADE)
    start_date = models.DateField()
    end_date = models.DateField()

    class Meta:
        constraints = [
            models.CheckConstraint(
                check=models.Q(end_date__gt=models.F("start_date")),
                name="end_date_after_start_date",
            ),
            models.UniqueConstraint(
                fields=["room", "start_date"], name="unique_room_booking_per_date"
            ),
        ]
```

---

## 6. Partitioning

### Kapan Butuh Partitioning

Gunakan partitioning jika:
- Tabel >50-100 juta baris dan terus bertumbuh
- Data punya dimensi waktu natural (log, transaksi, sensor data)
- Query mayoritas hanya menyentuh rentang waktu tertentu (bulan ini, tahun ini)
- Butuh hapus data lama secara efisien (drop partition vs DELETE massal)

### Range Partitioning (Paling Umum — by Date)

```sql
-- Tabel induk (partitioned table)
CREATE TABLE events (
    id BIGSERIAL,
    event_type VARCHAR(50) NOT NULL,
    payload JSONB,
    created_at TIMESTAMPTZ NOT NULL,
    PRIMARY KEY (id, created_at)
) PARTITION BY RANGE (created_at);

-- Partisi per bulan
CREATE TABLE events_2026_01 PARTITION OF events
    FOR VALUES FROM ('2026-01-01') TO ('2026-02-01');

CREATE TABLE events_2026_02 PARTITION OF events
    FOR VALUES FROM ('2026-02-01') TO ('2026-03-01');

-- Index dibuat per partisi (otomatis inherit jika dibuat di parent)
CREATE INDEX idx_events_type ON events(event_type);
```

### Otomasi Partisi dengan Django + Celery Beat

```python
# tasks.py
from celery import shared_task
from django.db import connection
from dateutil.relativedelta import relativedelta
from datetime import date

@shared_task
def create_next_month_partition():
    """Dijalankan via Celery Beat setiap akhir bulan."""
    today = date.today()
    next_month = today.replace(day=1) + relativedelta(months=1)
    month_after = next_month + relativedelta(months=1)
    partition_name = f"events_{next_month.strftime('%Y_%m')}"

    with connection.cursor() as cursor:
        cursor.execute(f"""
            CREATE TABLE IF NOT EXISTS {partition_name} PARTITION OF events
            FOR VALUES FROM ('{next_month}') TO ('{month_after}');
        """)
```

### Drop Partisi Lama (Lebih Cepat dari DELETE)

```sql
-- ✅ Drop partisi: instant, tidak perlu VACUUM
DROP TABLE events_2025_01;

-- ❌ DELETE massal: lambat, bloat, butuh VACUUM
DELETE FROM events WHERE created_at < '2025-02-01';
```

> Pertimbangkan partitioning sebagai solusi terakhir setelah indexing dan query optimization tidak cukup — kompleksitas operasional bertambah (migration, backup, query planner behavior berbeda).

---

