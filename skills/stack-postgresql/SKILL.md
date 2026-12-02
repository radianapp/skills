---
name: stack-postgresql
description: >-
  Panduan PostgreSQL 16 dengan Django ORM: tipe index dan kapan dipakai, EXPLAIN
  ANALYZE, diagnosis query lambat, pola query efisien (N+1, select/prefetch_related,
  keyset pagination, bulk), migrasi aman (index CONCURRENTLY, constraint NOT VALID),
  desain skema dan constraint, partisi, connection pooling (Django pool atau
  PgBouncer), konfigurasi server, backup + restore test + PITR, maintenance
  (autovacuum, pg_stat_statements), dan pgvector. Pakai setiap kali menulis atau
  me-review query, model, atau migrasi, mendesain tabel, query lambat atau timeout,
  "kenapa lambat", koneksi habis, menyiapkan backup/restore database, atau fitur
  similarity search, walau user tidak menyebut "PostgreSQL". Bukan untuk replikasi,
  HA cluster, atau DBA tingkat lanjut.
metadata:
  version: "2.1.0"
  status: active
  domain: stack
  type: knowledge
  phase: build
  roles: "developer, data-engineer, devops"
  tags: "postgresql, index, query-optimization, django-orm, partitioning, backup, pgvector"
  inputs: "model, query, atau masalah performa"
  outputs: "query, index, migrasi, dan konfigurasi database"
  dependencies: "PostgreSQL 16 + Django 5.1+ ORM (psycopg 3); pgvector (opsional)"
  limitations: "Bukan panduan DBA penuh (replikasi, HA cluster)"
  example: "Kenapa query daftar transaksi lambat? Ini EXPLAIN ANALYZE-nya"
  last-reviewed: "2026-12-02"
---

# PostgreSQL (Django)

> **Cara memakai**: prinsip, alur diagnosis, anti-pattern, dan checklist di file ini
> selalu berlaku. Detail per topik ada di `references/` (lihat Panduan Detail); baca
> hanya berkas yang sedang dikerjakan. Konvensi proyek (`AGENTS.md`, `CLAUDE.md`, ADR)
> menang jika berbeda dengan skill ini.

## 1. Prinsip Utama

1. **Measure first**: jangan optimasi tanpa `EXPLAIN (ANALYZE, BUFFERS)` pada data
   yang realistis. Planner memilih rencana berbeda di tabel kecil, jadi tebakan menyesatkan.
2. **Index untuk pola query, bukan untuk semua kolom**: tiap index menambah biaya
   INSERT/UPDATE dan storage.
3. **Django ORM dulu, raw SQL terakhir**: pakai `select_related`/`prefetch_related`
   sebelum raw SQL; bila raw SQL, selalu berparameter.
4. **Migrasi aman dan reversible**: operasi yang mengunci tabel besar dibuat non-blocking
   (`CONCURRENTLY`, `NOT VALID`) dan punya jalur rollback.
5. **Backup terverifikasi**: backup yang tidak pernah di-restore-test belum bisa diandalkan.
6. **Pooling untuk production**: Django + PostgreSQL tanpa pooling menghabiskan koneksi
   saat traffic atau jumlah worker naik.
7. **Constraint di database**: aturan integritas yang hanya hidup di kode aplikasi akan
   dilanggar oleh skrip, shell, dan job lain.

## 2. Alur Diagnosis Query Lambat

Ikuti urutan ini; setiap langkah mempersempit penyebab sebelum mengubah apa pun.

1. **Tangkap query asli**: `pg_stat_statements` (urut `total_exec_time`) atau
   `str(queryset.query)`. Jangan menebak dari kode ORM.
2. **Jalankan** `EXPLAIN (ANALYZE, BUFFERS) <query>`. Untuk INSERT/UPDATE/DELETE bungkus
   `BEGIN; ... ROLLBACK;` karena ANALYZE benar-benar mengeksekusi.
3. **Baca tanda masalah**: `Seq Scan` dengan `Rows Removed by Filter` besar; estimasi
   `rows=` jauh dari `actual rows=` (statistik usang, jalankan `ANALYZE`); `Sort Method:
   external merge` (naikkan `work_mem` atau tambah index); `loops` tinggi (N+1 atau nested
   loop); `Buffers: shared read` besar (data tidak di cache).
4. **Pilih perbaikan paling murah dulu**: tulis ulang query (kolom spesifik, hapus fungsi
   pada kolom ter-index, keyset) → index yang cocok → denormalisasi terukur → partisi.
5. **Verifikasi**: jalankan ulang EXPLAIN dan bandingkan waktu serta buffers, bukan hanya
   cost. Index yang tidak dipakai planner dihapus lagi.
6. **Catat** query, plan sebelum/sesudah, dan alasan index di PR atau ADR.

## Panduan Detail

| File | Isi | Baca saat |
|---|---|---|
| `references/index-tipe-dan-kapan-digunakan.md` | Tipe index, composite, partial, covering, EXPLAIN, anti-pattern query | memilih index, membaca plan, menulis query SQL |
| `references/django-orm-pola-query-efisien.md` | N+1, bulk, keyset di ORM, raw SQL aman, `Meta.indexes`, migrasi aman | menulis query atau migrasi Django |
| `references/schema-dan-partisi.md` | Tipe data, constraint (termasuk exclusion), denormalisasi, partitioning | mendesain model atau tabel besar |
| `references/connection-pooling.md` | Django pool, PgBouncer, timeout, `postgresql.conf` | koneksi habis, setup production |
| `references/backup-dan-pitr.md` | `pg_dump`, restore test, retensi, Celery Beat, PITR | menyiapkan atau mengaudit backup |
| `references/anti-pattern-hindari-ini.md` | Tabel anti-pattern, dampak, perbaikan | code review query, model, migrasi |
| `references/maintenance-dan-monitoring.md` | Autovacuum, `pg_stat_statements`, lock, dead tuple | database melambat bertahap, monitoring |
| `references/pgvector.md` | Tabel embedding, HNSW, query similarity | fitur RAG atau pencarian semantik |

## 3. Anti-Pattern

Tabel anti-pattern lengkap (dampak dan perbaikan) ada di `references/anti-pattern-hindari-ini.md`. Tiga yang paling mahal: index tanpa `CONCURRENTLY` di tabel besar, fungsi pada kolom ter-index (index tidak terpakai), dan backup yang tidak pernah di-restore-test. Baca berkas itu saat me-review query, model, atau migrasi.

## 4. Checklist Sebelum Deploy Perubahan Skema

**Query dan index**

- [ ] `EXPLAIN (ANALYZE, BUFFERS)` dijalankan untuk query baru yang kompleks, pada data realistis
- [ ] Tidak ada N+1 (`django-debug-toolbar`, `nplusone`, atau `assertNumQueries` di test)
- [ ] Index baru dibuat `CONCURRENTLY` dan terbukti dipakai planner

**Skema dan migrasi**

- [ ] Tipe data sesuai (`DecimalField` untuk uang)
- [ ] Constraint database (`CheckConstraint`, `UniqueConstraint`, `ExclusionConstraint`) untuk integritas
- [ ] Migrasi diuji `migrate` maju dan mundur; `RunPython`/`RunSQL` punya reverse
- [ ] `lock_timeout` diset untuk migrasi yang menyentuh tabel ramai
- [ ] Partitioning dipertimbangkan jika tabel > 50 juta baris dengan dimensi waktu

**Operasional**

- [ ] Backup otomatis terjadwal, dan restore test terakhir tercatat
- [ ] `pg_stat_statements` aktif (`shared_preload_libraries` + restart)
- [ ] Connection pooling dikonfigurasi jika traffic tinggi

## 5. Referensi Cepat

| Kebutuhan | Tool/Command |
|---|---|
| Lihat query plan | `EXPLAIN (ANALYZE, BUFFERS) <query>` |
| Index equality/range | B-Tree (default) |
| Index JSONB/array | `GIN` |
| Index full-text/trigram | `GIN` + `pg_trgm` |
| Index tabel log besar terurut waktu | `BRIN` |
| Buat index tanpa lock | `CREATE INDEX CONCURRENTLY` / `AddIndexConcurrently` |
| Cari query lambat | `pg_stat_statements` |
| Index tidak terpakai | `pg_stat_user_indexes WHERE idx_scan = 0` |
| Backup logical | `pg_dump -Fc` |
| Backup PITR | `pg_basebackup` + WAL archiving (atau pgBackRest/WAL-G) |
| Connection pooling | Django `OPTIONS["pool"]` atau PgBouncer |
| Similarity search (AI) | `pgvector` + HNSW index |

---

*Stack: PostgreSQL 16 + Django 5.1+ ORM + pgvector. Lihat skill `stack-django` untuk
service/selector layer dan `stack-celery` untuk task terjadwal (backup, partisi otomatis).*
