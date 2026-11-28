# PostgreSQL: Anti-Pattern — Hindari Ini

## 12. Anti-Pattern — Hindari Ini

```sql
-- ❌ Index di setiap kolom "untuk jaga-jaga"
-- Setiap index = overhead write + storage + maintenance

-- ❌ VACUUM FULL di jam traffic tinggi — lock tabel total
VACUUM FULL orders;  -- hanya saat maintenance window

-- ❌ N+1 query dari Django ORM tanpa select_related/prefetch_related

-- ❌ Backup tanpa pernah di-restore-test
-- "Backup ada" ≠ "Backup berfungsi"

-- ❌ CONN_MAX_AGE tinggi tanpa PgBouncer pada app dengan banyak worker
-- → connection exhaustion

-- ❌ Foreign key tanpa index pada kolom yang di-reference
-- Django otomatis index FK, tapi raw SQL/migration manual sering lupa

-- ❌ Migration besar tanpa CONCURRENTLY di production
CREATE INDEX idx_big_table ON big_table(column);  -- ❌ lock tabel
CREATE INDEX CONCURRENTLY idx_big_table ON big_table(column);  -- ✅
```

---

