# Django ORM: Query Efisien dan Migrasi Aman

Berlaku untuk Django 5.1+ dengan psycopg 3.

## Daftar Isi

1. Pola query efisien
2. Keyset pagination
3. Raw SQL yang aman
4. Index lewat `Meta.indexes` dan migrasi CONCURRENTLY
5. Migrasi aman di production
6. Reversibility

## 1. Pola Query Efisien

```python
from django.db.models import Count, F, Prefetch

# N+1: tiap iterasi memicu query baru
for o in Order.objects.all():
    print(o.customer.name)

# select_related: ForeignKey / OneToOne (JOIN, satu query)
orders = Order.objects.select_related("customer")

# prefetch_related: M2M / reverse FK (query terpisah lalu digabung di Python)
orders = Order.objects.prefetch_related("items__product")

# Prefetch dengan filter atau urutan khusus
orders = Order.objects.prefetch_related(
    Prefetch("items", queryset=OrderItem.objects.filter(quantity__gt=0).select_related("product"))
)

# only()/defer(): ambil kolom yang dibutuhkan
orders = Order.objects.only("id", "status", "total", "created_at")

# values()/values_list(): data non-model (export, dropdown, agregasi)
stats = Order.objects.values("status").annotate(total=Count("id"))

# Tabel besar: stream, jangan muat semua ke memori
for o in Order.objects.filter(status="pending").iterator(chunk_size=2000):
    ...

# Bulk: hindari save() di dalam loop
Order.objects.bulk_create([Order(...) for _ in range(1000)], batch_size=500)
Order.objects.bulk_update(objs, ["status"], batch_size=500)
Order.objects.filter(status="pending").update(status="processed")   # satu query

# Counter atomik: hindari read-modify-write yang race
Article.objects.filter(pk=pk).update(comment_count=F("comment_count") + 1)

# Cek keberadaan
Order.objects.filter(user=user, status="pending").exists()          # bukan count() > 0
```

Uji N+1 di test dengan `self.assertNumQueries(n)` agar regresi tertangkap otomatis.

## 2. Keyset Pagination

```python
from django.db.models import Q

def next_page(last_created_at, last_id, size=20):
    return (
        Order.objects
        .filter(Q(created_at__lt=last_created_at) | Q(created_at=last_created_at, id__lt=last_id))
        .order_by("-created_at", "-id")[:size]
    )
```

Pasangkan dengan index `(created_at DESC, id DESC)`:
`models.Index(fields=["-created_at", "-id"], name="idx_order_created_id_desc")`.

## 3. Raw SQL yang Aman

Raw SQL hanya bila ORM tidak cukup, dan selalu berparameter. Jaga agar kondisi tetap
dapat memakai index (jangan bungkus kolom dengan fungsi):

```python
from django.db import connection

def monthly_revenue(year: int):
    with connection.cursor() as cur:
        cur.execute(
            """
            SELECT date_trunc('month', created_at) AS month, SUM(total)
            FROM orders
            WHERE created_at >= make_date(%s, 1, 1) AND created_at < make_date(%s + 1, 1, 1)
            GROUP BY month ORDER BY month
            """,
            [year, year],
        )
        return cur.fetchall()
```

Bentuk `WHERE EXTRACT(YEAR FROM created_at) = %s` terlihat setara tetapi tidak bisa
memakai index pada `created_at`.

## 4. Index lewat `Meta.indexes` dan Migrasi CONCURRENTLY

```python
class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    status = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["user", "status"], name="idx_order_user_status"),
            models.Index(fields=["-created_at", "-id"], name="idx_order_created_id_desc"),
            # Partial index
            models.Index(fields=["user"], name="idx_order_pending_user",
                         condition=models.Q(status="pending")),
        ]
```

`makemigrations` menghasilkan `AddIndex` yang mengunci tabel saat dibuat. Di production
ganti dengan `AddIndexConcurrently` dan matikan transaksi migrasi:

```python
from django.contrib.postgres.operations import AddIndexConcurrently
from django.db import migrations, models

class Migration(migrations.Migration):
    atomic = False                     # wajib untuk CONCURRENTLY

    dependencies = [("orders", "0004_previous")]

    operations = [
        AddIndexConcurrently(
            "order",
            models.Index(fields=["user", "status"], name="idx_order_user_status"),
        ),
    ]
```

`AddIndexConcurrently` otomatis reversible (`RemoveIndexConcurrently`). `RunSQL`
dengan `CREATE INDEX CONCURRENTLY` hanya perlu bila ekspresi index tidak bisa
dinyatakan lewat `models.Index`. Jika `CREATE INDEX CONCURRENTLY` gagal di tengah jalan,
ia meninggalkan index `INVALID`: hapus (`DROP INDEX CONCURRENTLY`) lalu ulangi.

## 5. Migrasi Aman di Production

Atur batas tunggu kunci supaya migrasi gagal cepat, tidak membuat antrean query lain
menunggu di belakangnya:

```python
migrations.RunSQL("SET lock_timeout = '5s'", reverse_sql=migrations.RunSQL.noop)
```

Menambah kolom NOT NULL ke tabel besar, tiga tahap (deploy terpisah bila perlu):

1. Tambah kolom `null=True` (instan di PostgreSQL 11+ bila default konstan).
2. Isi data lama secara batch lewat job atau `RunPython` per rentang id.
3. Tambah constraint tanpa memindai penuh sambil mengunci, lalu validasi:

```python
from django.contrib.postgres.operations import AddConstraintNotValid, ValidateConstraint
from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [("orders", "0006_backfill")]

    operations = [
        AddConstraintNotValid(
            "order",
            models.CheckConstraint(condition=models.Q(shipped_at__isnull=False),
                                   name="order_shipped_at_not_null"),
        ),
        ValidateConstraint("order", name="order_shipped_at_not_null"),
    ]
```

`AddConstraintNotValid` hanya menerima `CheckConstraint`. Pada Django 5.1+ argumen
`CheckConstraint(check=...)` sudah deprecated; pakai `condition=`.

## 6. Reversibility

- `RunPython(forward, backward)`: selalu beri fungsi mundur (atau `migrations.RunPython.noop`
  bila memang aman diabaikan, dan tulis alasannya di komentar).
- `RunSQL(sql, reverse_sql=...)`: sama.
- Uji `migrate app 0005` lalu `migrate app` di database salinan sebelum rilis.
- Migrasi yang menghapus kolom/tabel: pisahkan dari deploy kode yang berhenti memakainya
  (dua rilis), agar rollback aplikasi tidak menabrak skema.
