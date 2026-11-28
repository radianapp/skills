# PostgreSQL: Index — Tipe dan Kapan Digunakan

## 2. Index — Tipe dan Kapan Digunakan

### Tabel Keputusan

| Tipe Index | Use Case | Contoh |
|---|---|---|
| **B-Tree** (default) | Equality (`=`), range (`<`, `>`, `BETWEEN`), `ORDER BY` | Kolom umum: FK, tanggal, status |
| **GIN** | Array, JSONB, full-text search | `tags`, `metadata` JSONB, pencarian teks |
| **GiST** | Data spasial, range types, geometris | Lokasi geografis, range tanggal overlap |
| **BRIN** | Tabel besar dengan data terurut natural | Log/time-series dengan miliaran baris |
| **Hash** | Equality murni, tidak butuh range | Jarang dipakai; B-Tree biasanya cukup |
| **SP-GiST** | Data hierarkis/partisi non-overlapping | IP range, struktur tree |

B-Tree mendukung berbagai operasi (=, <, >, BETWEEN, IS NULL) dan merupakan tipe index default PostgreSQL. GIN ideal untuk kolom yang berisi banyak nilai seperti array, JSONB, dan hstore — setiap elemen diindeks secara individual.

### Kapan TIDAK Membuat Index

Hindari index pada kolom low cardinality seperti gender atau boolean — random I/O dari index tetap akan mengunjungi sebagian besar halaman dan lebih lambat dibanding sequential scan. Tambahan kondisi lain untuk tidak mengindeks:

- Tabel sangat kecil (full scan lebih cepat dari index lookup)
- Tabel dengan write-heavy workload ekstrem (setiap index menambah overhead INSERT/UPDATE/DELETE)
- Sudah ada index overlapping yang mencakup kolom yang sama

```sql
-- ✅ Index dasar: equality & range query
CREATE INDEX idx_orders_user_status ON orders(user_id, status);
-- Mendukung: WHERE user_id = 123
-- Mendukung: WHERE user_id = 123 AND status = 'pending'
-- TIDAK mendukung: WHERE status = 'pending' (leading column harus user_id)

-- ✅ Partial index — hanya index baris yang relevan
CREATE INDEX idx_active_users ON users(email) WHERE is_active = true;

-- ✅ Expression index — untuk case-insensitive search
CREATE INDEX idx_lower_email ON users(LOWER(email));

-- ✅ GIN untuk full-text search / JSONB
CREATE INDEX idx_articles_tags ON articles USING GIN(tags);
CREATE INDEX idx_metadata ON items USING GIN(metadata jsonb_path_ops);

-- ✅ GIN trigram untuk LIKE '%keyword%' search
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE INDEX idx_articles_title_trgm ON articles USING GIN(title gin_trgm_ops);

-- ✅ BRIN untuk tabel log besar dengan urutan natural
CREATE INDEX idx_logs_created_at ON logs USING BRIN(created_at);
```

### Jebakan Index yang Sering Terlewat

```sql
-- ⚠️ Collation bisa membuat index TIDAK terpakai untuk LIKE 'prefix%'
-- Jika kolom menggunakan locale-aware collation (en_US.UTF-8),
-- range comparison (>=, <, LIKE prefix%) bisa diabaikan planner.
-- Solusi: gunakan collation "C" untuk kolom yang sering di-range-query.
CREATE INDEX idx_path ON files(path COLLATE "C");
```

PostgreSQL tidak bisa menggunakan B-tree index secara aman untuk kondisi range (>=, <, atau LIKE 'prefix%') kecuali bisa menjamin perbandingan string konsisten dengan urutan index.

```sql
-- ✅ Partial index untuk kondisi spesifik yang sering muncul
CREATE INDEX idx_files_zero_size ON files(size) WHERE size = 0 AND file_hash IS NULL;
```

### Maintenance Index

```sql
-- Cek index yang tidak terpakai (kandidat untuk dihapus)
SELECT schemaname, tablename, indexname, idx_scan
FROM pg_stat_user_indexes
WHERE idx_scan = 0
ORDER BY pg_relation_size(indexrelid) DESC;

-- Cek ukuran index
SELECT indexname, pg_size_pretty(pg_relation_size(indexname::regclass))
FROM pg_indexes
WHERE schemaname = 'public'
ORDER BY pg_relation_size(indexname::regclass) DESC;

-- Reindex jika fragmentasi tinggi (lakukan saat low-traffic / CONCURRENTLY)
REINDEX INDEX CONCURRENTLY idx_orders_user_status;
```

> Seiring waktu, akibat insert, update, dan delete, index bisa terfragmentasi dan menjadi kurang efisien — maintenance rutin membantu menjaga index tetap dalam kondisi baik.

---

## 3. Query Optimization

### EXPLAIN ANALYZE — Wajib Sebelum Optimasi

```sql
-- Plain EXPLAIN — tidak eksekusi, hanya tampilkan plan
EXPLAIN SELECT * FROM orders WHERE order_date BETWEEN '2026-01-01' AND '2026-03-31';

-- EXPLAIN ANALYZE — eksekusi nyata + timing aktual
EXPLAIN ANALYZE SELECT * FROM orders WHERE order_date BETWEEN '2026-01-01' AND '2026-03-31';
```

> ⚠️ EXPLAIN ANALYZE akan benar-benar mengeksekusi query — jika query berupa INSERT/UPDATE/DELETE, ini akan benar-benar mengubah data. Selalu double-check query dan jalankan hanya di environment yang aman. Lakukan pengecekan query plan pada tabel yang sudah terisi data realistis — pada tabel kecil/kosong, planner PostgreSQL bisa memilih strategi berbeda yang tidak merepresentasikan perilaku production.

### Membaca Output: Seq Scan vs Index Scan

```
-- ❌ Tanpa index: Seq Scan, cost tinggi
Seq Scan on orders (cost=0.00..15629.12 rows=230412 width=422)
  Filter: ((order_date >= '2026-01-01') AND (order_date <= '2026-03-31'))
  Rows Removed by Filter: 5000
Execution Time: 13.024 ms

-- ✅ Dengan index: Index Scan, cost rendah
Index Scan using idx_order_date on orders (cost=0.14..8.16 rows=1000 width=422)
  Index Cond: ((order_date >= '2026-01-01') AND (order_date <= '2026-03-31'))
Execution Time: 0.012 ms
```

Query yang melakukan sequential scan pada seluruh tabel memiliki estimasi cost tinggi; setelah index ditambahkan, query melakukan index scan dengan cost yang jauh lebih rendah.

### Anti-Pattern Query yang Wajib Dihindari

```sql
-- ❌ SELECT * — selalu sebutkan kolom yang dibutuhkan
SELECT * FROM orders WHERE user_id = 123;
-- ✅
SELECT id, status, total, created_at FROM orders WHERE user_id = 123;

-- ❌ OFFSET pagination — makin dalam page, makin lambat
SELECT * FROM orders ORDER BY created_at DESC LIMIT 20 OFFSET 10000;
-- ✅ Keyset/cursor pagination — performa konsisten di semua halaman
SELECT * FROM orders
WHERE created_at < '2026-06-15 10:30:00'
ORDER BY created_at DESC LIMIT 20;

-- ✅ Dengan tiebreaker untuk urutan unik
SELECT * FROM orders
WHERE (created_at, id) < ('2026-06-15 10:30:00', 12345)
ORDER BY created_at DESC, id DESC LIMIT 20;

-- ❌ Subquery berlebihan di WHERE
SELECT * FROM orders WHERE customer_id IN (SELECT id FROM customers WHERE city = 'Jakarta');
-- ✅ JOIN lebih efisien untuk kasus ini
SELECT o.* FROM orders o
JOIN customers c ON o.customer_id = c.id
WHERE c.city = 'Jakarta';
```

OFFSET scan harus membaca dan membuang baris sebelumnya — makin besar OFFSET, makin lambat. Keyset pagination menggunakan cursor memberikan performa konsisten terlepas dari halaman berapa. Hindari subquery yang tidak perlu — gunakan JOIN atau CTE ketika memungkinkan untuk menyederhanakan dan mengoptimalkan query.

### Composite Index — Urutan Kolom Penting

```sql
-- ✅ Kolom paling selektif/sering difilter sendiri → taruh duluan
CREATE INDEX idx_orders_user_status ON orders(user_id, status);

-- Mendukung query ini:
SELECT * FROM orders WHERE user_id = 123;
SELECT * FROM orders WHERE user_id = 123 AND status = 'pending';

-- TIDAK mendukung query ini (leading column tidak ada di WHERE):
SELECT * FROM orders WHERE status = 'pending';  -- ❌ index tidak terpakai optimal
```

Untuk index komposit, urutan kolom penting — letakkan kolom paling selektif di awal.

---

