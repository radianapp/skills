---
name: stack-postgresql
description: >-
  Panduan PostgreSQL 16 dengan Django ORM: tipe index dan kapan dipakai, EXPLAIN ANALYZE, pola query efisien (N+1, select/prefetch_related, keyset pagination, bulk), index CONCURRENTLY, desain skema, partisi, connection pooling, backup dan PITR, serta pgvector. Pakai saat menulis query atau migrasi, mendesain tabel, memperbaiki query lambat, atau menyiapkan backup database.
metadata:
  version: "2.0.1"
  status: active
  domain: stack
  type: knowledge
  phase: build
  roles: "developer, data-engineer, devops"
  tags: "postgresql, index, query-optimization, django-orm, partitioning, backup"
  inputs: "model, query, atau masalah performa"
  outputs: "query, index, migrasi, dan konfigurasi database"
  dependencies: "PostgreSQL 16 + Django ORM; pgvector (opsional)"
  limitations: "Bukan panduan DBA penuh (replikasi, HA cluster)"
  example: "Kenapa query daftar transaksi lambat? Ini EXPLAIN ANALYZE-nya"
  last-reviewed: "2026-11-28"
---
# PostgreSQL

---

> **Cara memakai**: prinsip dan checklist di file ini selalu berlaku. Detail per topik ada di `references/` (lihat tabel Panduan Detail); baca hanya bagian yang sedang dikerjakan. Konvensi proyek (`AGENTS.md`, `CLAUDE.md`, ADR) menang jika berbeda dengan skill ini.

## 1. Prinsip Utama (Selalu Aktif)

1. **Measure first** — Jangan optimasi tanpa `EXPLAIN ANALYZE`. Asumsi tanpa data adalah anti-pattern.
2. **Index untuk query pattern, bukan untuk semua kolom** — Over-indexing merusak performa write.
3. **Django ORM dulu, raw SQL terakhir** — Gunakan `select_related`/`prefetch_related` sebelum lompat ke raw SQL.
4. **Migration reversible** — Setiap migration harus bisa di-rollback dengan aman.
5. **Backup terverifikasi** — Backup yang tidak pernah di-restore-test bukan backup yang bisa diandalkan.
6. **Connection pooling untuk production** — Django + PostgreSQL tanpa pooling akan exhaust connection di traffic tinggi.

---

## Panduan Detail

Isi lengkap dipecah per topik agar hanya bagian yang relevan dibaca. Buka file sesuai kebutuhan:

| File | Bagian | Baca saat |
|---|---|---|
| `references/index-tipe-dan-kapan-digunakan.md` | 2. Index — Tipe dan Kapan Digunakan; 3. Query Optimization | mengerjakan topik tersebut |
| `references/django-orm-pola-query-efisien.md` | 4. Django ORM — Pola Query Efisien; 5. Schema Design; 6. Partitioning | mengerjakan topik tersebut |
| `references/connection-pooling.md` | 7. Connection Pooling; 8. Backup Strategy; 9. Maintenance Rutin; 10. Server Configuration (postgresql.conf); 11. pgvector — Untuk RAG/AI Features | mengerjakan topik tersebut |
| `references/anti-pattern-hindari-ini.md` | 12. Anti-Pattern — Hindari Ini | mengerjakan topik tersebut |

## 13. Checklist Sebelum Deploy Schema Changes

- [ ] `EXPLAIN ANALYZE` dijalankan untuk query baru yang kompleks
- [ ] Index baru dibuat dengan `CONCURRENTLY` di production
- [ ] Tipe data sesuai (DecimalField untuk uang, bukan FloatField)
- [ ] Constraint database (CheckConstraint, UniqueConstraint) untuk data integrity
- [ ] Migration sudah ditest rollback-nya
- [ ] Tidak ada N+1 query (cek dengan `django-debug-toolbar` atau `nplusone`)
- [ ] Backup otomatis terjadwal dan tervalidasi
- [ ] `pg_stat_statements` aktif untuk monitoring production
- [ ] Connection pooling dikonfigurasi jika traffic tinggi
- [ ] Partitioning dipertimbangkan jika tabel >50 juta baris dengan dimensi waktu

---

## Referensi Cepat

| Kebutuhan | Tool/Command |
|---|---|
| Lihat query plan | `EXPLAIN ANALYZE <query>` |
| Index equality/range | B-Tree (default) |
| Index JSONB/array | `GIN` |
| Index full-text/trigram | `GIN` + `pg_trgm` |
| Index tabel log besar | `BRIN` |
| Buat index tanpa lock | `CREATE INDEX CONCURRENTLY` |
| Cari query lambat | `pg_stat_statements` |
| Index tidak terpakai | `pg_stat_user_indexes WHERE idx_scan = 0` |
| Backup logical | `pg_dump -Fc` |
| Backup PITR | `pg_basebackup` + WAL archiving |
| Connection pooling | PgBouncer |
| Similarity search (AI) | `pgvector` + HNSW index |

---

*Skill ini dirancang untuk stack: PostgreSQL 16 + Django 5 ORM + pgvector. Lihat skill `stack-django` untuk service/selector layer dan skill `stack-celery` untuk task terjadwal (backup, partisi otomatis).*
