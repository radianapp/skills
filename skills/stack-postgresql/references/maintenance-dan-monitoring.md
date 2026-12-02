# Maintenance dan Monitoring

## Daftar Isi

1. Autovacuum dan VACUUM
2. Dead tuple dan bloat
3. pg_stat_statements
4. Lock dan sesi bermasalah

## 1. Autovacuum dan VACUUM

Autovacuum sudah menjalankan `VACUUM` dan `ANALYZE` otomatis; tugas Anda adalah
memastikannya mengejar, bukan menjadwalkan ulang lewat Celery.

```sql
-- Manual setelah bulk load/hapus besar, atau setelah ATTACH partisi
VACUUM (ANALYZE, VERBOSE) orders;

-- VACUUM FULL: reclaim total tapi mengunci tabel eksklusif. Hanya di maintenance window,
-- atau pakai pg_repack untuk menghindari kunci panjang.
VACUUM FULL orders;
```

Tabel yang sangat sering di-update/delete: turunkan ambang autovacuum per tabel.

```sql
ALTER TABLE orders SET (autovacuum_vacuum_scale_factor = 0.02, autovacuum_analyze_scale_factor = 0.02);
```

`VACUUM` juga mencegah transaction ID wraparound; jangan menghentikan autovacuum.

## 2. Dead Tuple dan Bloat

```sql
SELECT relname, n_live_tup, n_dead_tup,
       round(100.0 * n_dead_tup / NULLIF(n_live_tup + n_dead_tup, 0), 1) AS dead_pct,
       last_autovacuum, last_autoanalyze
FROM pg_stat_user_tables
ORDER BY n_dead_tup DESC
LIMIT 20;
```

`dead_pct` tinggi terus-menerus atau `last_autovacuum` sangat lama menandakan autovacuum
tidak mengejar (transaksi panjang menahan cleanup, atau ambang terlalu longgar).

## 3. pg_stat_statements

Butuh dua langkah; `CREATE EXTENSION` saja tidak cukup:

```ini
# postgresql.conf (restart diperlukan)
shared_preload_libraries = 'pg_stat_statements'
```

```sql
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;

-- Beban total terbesar (sering lebih berguna daripada rata-rata terlambat)
SELECT left(query, 80) AS query, calls,
       round(total_exec_time::numeric, 1) AS total_ms,
       round(mean_exec_time::numeric, 2) AS mean_ms,
       rows
FROM pg_stat_statements
ORDER BY total_exec_time DESC
LIMIT 20;

-- Reset setelah analisis atau setelah deploy besar
SELECT pg_stat_statements_reset();
```

Urutkan juga berdasarkan `mean_exec_time` untuk menemukan query yang jarang tetapi sangat lambat.

## 4. Lock dan Sesi Bermasalah

```sql
-- Sesi "idle in transaction" yang menahan lock dan cleanup
SELECT pid, usename, state, now() - xact_start AS umur_transaksi, left(query, 80) AS query
FROM pg_stat_activity
WHERE state = 'idle in transaction'
ORDER BY xact_start;

-- Siapa memblokir siapa
SELECT blocked.pid AS blocked_pid, left(blocked.query, 60) AS blocked_query,
       blocking.pid AS blocking_pid, left(blocking.query, 60) AS blocking_query
FROM pg_stat_activity blocked
JOIN LATERAL unnest(pg_blocking_pids(blocked.pid)) AS b(pid) ON true
JOIN pg_stat_activity blocking ON blocking.pid = b.pid;
```

Hentikan sesi penyebab dengan `pg_cancel_backend(pid)` dulu, `pg_terminate_backend(pid)`
bila perlu, dan cari akar masalahnya (transaksi yang lupa commit, migrasi tanpa `lock_timeout`).
