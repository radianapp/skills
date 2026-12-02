# Anti-Pattern: Hindari Ini

Daftar jebakan yang paling sering menyebabkan masalah performa atau insiden di PostgreSQL + Django. Tinjau saat code review query, model, dan migrasi.

| Anti-pattern | Dampak | Perbaikan |
|---|---|---|
| Index di setiap kolom "untuk jaga-jaga" | Write lambat, storage boros | Index hanya untuk pola query terukur; hapus yang `idx_scan = 0` |
| `CREATE INDEX` tanpa `CONCURRENTLY` di tabel besar | Tulis ke tabel terblokir | `AddIndexConcurrently` + `atomic = False` |
| `ADD CONSTRAINT`/`NOT NULL` langsung di tabel besar | Full scan sambil mengunci | `NOT VALID` lalu `VALIDATE`; lihat `django-orm-pola-query-efisien.md` |
| Fungsi pada kolom ter-index (`EXTRACT(YEAR FROM created_at) = 2026`, `LOWER(email) = ...`) | Index tidak terpakai | Tulis sebagai rentang atau buat expression index |
| `OFFSET` besar untuk pagination | Makin lambat tiap halaman | Keyset pagination + index yang sesuai urutan |
| N+1 dari ORM | Ratusan query per request | `select_related` / `prefetch_related` / `Prefetch` |
| `FloatField` untuk uang | Error pembulatan | `DecimalField` |
| `VACUUM FULL` di jam sibuk | Kunci eksklusif tabel | Autovacuum, atau `pg_repack` di maintenance window |
| `statement_timeout` global di `postgresql.conf` | Migrasi dan `pg_dump` ikut terbunuh | Set per role aplikasi: `ALTER ROLE app SET statement_timeout = '30s'` |
| `CONN_MAX_AGE` tinggi tanpa pooler, banyak worker | Koneksi habis | Django `pool` atau PgBouncer |
| Backup tanpa restore test | Baru tahu rusak saat insiden | Restore test terjadwal; lihat `backup-dan-pitr.md` |
| `DELETE` massal untuk data lama pada tabel bertumbuh | Bloat dan lambat | Partisi waktu, lalu `DETACH` dan `DROP` partisi |

Detail perbaikan ada di berkas lain di folder ini: index dan query (`index-tipe-dan-kapan-digunakan.md`), ORM dan migrasi (`django-orm-pola-query-efisien.md`), pooling dan timeout (`connection-pooling.md`), backup (`backup-dan-pitr.md`), partisi (`schema-dan-partisi.md`).
