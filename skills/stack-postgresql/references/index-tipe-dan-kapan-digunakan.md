# Index dan Query Optimization

## Daftar Isi

1. Tipe index dan kapan dipakai
2. Kapan tidak membuat index
3. Contoh index
4. Jebakan index
5. Maintenance index
6. EXPLAIN
7. Anti-pattern query
8. Composite index: urutan kolom

## 1. Tipe Index dan Kapan Dipakai

| Tipe | Use case | Contoh |
|---|---|---|
| **B-Tree** (default) | `=`, `<`, `>`, `BETWEEN`, `IS NULL`, `ORDER BY`, prefix `LIKE` | FK, tanggal, status |
| **GIN** | Array, JSONB, full-text, trigram | `tags`, `metadata`, `LIKE '%kata%'` |
| **GiST** | Spasial, range types, exclusion constraint | Lokasi, rentang tanggal overlap |
| **BRIN** | Tabel sangat besar yang terurut natural di disk | Log/time-series append-only |
| **Hash** | Equality murni | Jarang dipakai; B-Tree biasanya cukup |
| **SP-GiST** | Data hierarkis/non-overlapping | Rentang IP, struktur tree |

## 2. Kapan Tidak Membuat Index

- Kolom low cardinality (boolean, gender): index biasa jarang dipakai planner. Bila yang
  dicari adalah *minoritas* baris (mis. `is_active = false` yang jarang), pakai **partial index**.
- Tabel sangat kecil: sequential scan lebih cepat.
- Tabel write-heavy ekstrem: tiap index menambah biaya tulis.
- Sudah ada index lain yang mencakup kolom yang sama (leading column sama).

## 3. Contoh Index

```sql
-- Composite: mendukung WHERE user_id = ? dan WHERE user_id = ? AND status = ?
-- TIDAK efisien untuk WHERE status = ? saja (leading column harus ada di filter)
CREATE INDEX idx_orders_user_status ON orders (user_id, status);

-- Partial index: hanya baris yang relevan, jauh lebih kecil
CREATE INDEX idx_active_users_email ON users (email) WHERE is_active;

-- Expression index: query harus memakai ekspresi yang persis sama
CREATE INDEX idx_users_lower_email ON users (LOWER(email));
-- SELECT ... WHERE LOWER(email) = LOWER($1)

-- Covering index (INCLUDE): memungkinkan index-only scan
CREATE INDEX idx_orders_user_created_inc ON orders (user_id, created_at DESC) INCLUDE (status, total);

-- GIN untuk array/JSONB
CREATE INDEX idx_articles_tags ON articles USING GIN (tags);
CREATE INDEX idx_items_metadata ON items USING GIN (metadata jsonb_path_ops);  -- hanya operator @>, @?, @@

-- GIN trigram untuk LIKE '%kata%' / ILIKE
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE INDEX idx_articles_title_trgm ON articles USING GIN (title gin_trgm_ops);

-- BRIN untuk log besar yang diinsert berurutan waktu
CREATE INDEX idx_logs_created_brin ON logs USING BRIN (created_at);
```

## 4. Jebakan Index

```sql
-- Prefix LIKE ('abc%') di kolom dengan collation locale-aware (mis. en_US.UTF-8)
-- tidak bisa memakai B-Tree biasa. Pilih salah satu:
CREATE INDEX idx_files_path_pattern ON files (path text_pattern_ops);  -- khusus LIKE 'prefix%'
CREATE INDEX idx_files_path_c ON files (path COLLATE "C");              -- juga untuk range (>=, <)
```

Index juga tidak terpakai bila kolomnya dibungkus fungsi atau di-cast implisit
(`WHERE created_at::date = '2026-06-15'`). Tulis sebagai rentang:
`created_at >= '2026-06-15' AND created_at < '2026-06-16'`.

## 5. Maintenance Index

```sql
-- Kandidat index yang bisa dihapus (cek juga bahwa statistik sudah cukup lama terkumpul,
-- dan abaikan index yang menjaga constraint UNIQUE/PK)
SELECT s.schemaname, s.relname AS tabel, s.indexrelname AS index,
       pg_size_pretty(pg_relation_size(s.indexrelid)) AS ukuran, s.idx_scan
FROM pg_stat_user_indexes s
JOIN pg_index i ON i.indexrelid = s.indexrelid
WHERE s.idx_scan = 0 AND NOT i.indisunique
ORDER BY pg_relation_size(s.indexrelid) DESC;

-- Ukuran index terbesar
SELECT indexname, pg_size_pretty(pg_relation_size(indexname::regclass)) AS ukuran
FROM pg_indexes WHERE schemaname = 'public'
ORDER BY pg_relation_size(indexname::regclass) DESC LIMIT 20;

-- Bangun ulang index yang membengkak, tanpa mengunci tulis
REINDEX INDEX CONCURRENTLY idx_orders_user_status;
```

## 6. EXPLAIN

```sql
EXPLAIN (ANALYZE, BUFFERS)
SELECT id, status, total FROM orders
WHERE user_id = 123 AND created_at >= '2026-01-01';

-- Untuk DML: ANALYZE benar-benar mengeksekusi, jadi bungkus transaksi lalu batalkan
BEGIN;
EXPLAIN (ANALYZE, BUFFERS) UPDATE orders SET status = 'processed' WHERE status = 'pending';
ROLLBACK;
```

Yang dibaca dari output:

| Tanda | Artinya | Tindakan |
|---|---|---|
| `Seq Scan` + `Rows Removed by Filter` besar | Banyak baris dibaca lalu dibuang | Index yang cocok dengan filter |
| `rows=` (estimasi) jauh beda dari `actual rows=` | Statistik usang atau korelasi kolom | `ANALYZE`; pertimbangkan `CREATE STATISTICS` |
| `Sort Method: external merge Disk` | Sort tumpah ke disk | Index sesuai `ORDER BY`, atau naikkan `work_mem` untuk sesi itu |
| `loops=` besar pada Nested Loop | Pola N+1 di level SQL | Periksa join dan index sisi dalam |
| `Buffers: shared read` besar | Banyak baca dari disk, cache dingin | Jalankan dua kali; bandingkan yang kedua |
| `Index Scan` tetapi `Heap Fetches` tinggi | Visibility map belum bersih | `VACUUM`; pertimbangkan `INCLUDE` |

Contoh bentuk output (ilustrasi, angka bukan hasil ukur):

```
Seq Scan on orders  (cost=0.00..15629.12 rows=1000 width=24) (actual time=0.02..61.4 rows=980 loops=1)
  Filter: (user_id = 123)
  Rows Removed by Filter: 229432
Execution Time: 62.1 ms
```

Lakukan pengecekan di tabel berisi data realistis. Pada tabel kecil atau kosong planner
bisa memilih strategi yang tidak mewakili production.

## 7. Anti-Pattern Query

```sql
-- SELECT * : sebutkan kolom yang dibutuhkan (mengurangi I/O, memungkinkan index-only scan)
SELECT id, status, total, created_at FROM orders WHERE user_id = 123;

-- OFFSET dalam: baris sebelumnya tetap dibaca lalu dibuang
--   SELECT ... ORDER BY created_at DESC LIMIT 20 OFFSET 10000;
-- Keyset: performa konstan di semua halaman. Pakai tiebreaker agar urutan unik
SELECT id, status, created_at FROM orders
WHERE (created_at, id) < ('2026-06-15 10:30:00+00', 12345)
ORDER BY created_at DESC, id DESC
LIMIT 20;
-- Index pendukung (arah urutan sama dengan ORDER BY):
CREATE INDEX idx_orders_created_id_desc ON orders (created_at DESC, id DESC);
```

Subquery `IN (SELECT ...)` tidak otomatis lebih lambat dari JOIN: planner PostgreSQL
mengubahnya menjadi semi-join, dan hasil `JOIN` bisa menduplikasi baris. Pakai
`EXISTS`/`IN` bila hanya perlu menyaring, `JOIN` bila butuh kolom tabel lain, lalu ukur.

```sql
SELECT o.id, o.total FROM orders o
WHERE EXISTS (SELECT 1 FROM customers c WHERE c.id = o.customer_id AND c.city = 'Jakarta');
```

## 8. Composite Index: Urutan Kolom

Aturan praktis: kolom dengan filter **equality** dulu, kolom **range** atau `ORDER BY`
terakhir. Leading column harus muncul di `WHERE`, kalau tidak index hampir tidak membantu.
Untuk dua kolom equality, taruh yang lebih sering dipakai sendirian di depan; "paling
selektif di depan" bukan aturan tetap dan harus dibuktikan dengan `EXPLAIN`.

```sql
-- WHERE user_id = ? AND status = ? AND created_at >= ?
CREATE INDEX idx_orders_user_status_created ON orders (user_id, status, created_at);
```
