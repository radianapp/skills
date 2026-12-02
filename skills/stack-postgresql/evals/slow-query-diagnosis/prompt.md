---
tags: [stack-postgresql]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Halaman daftar transaksi per user lambat (sekitar 2 detik). Tabel transactions punya sekitar 40 juta baris. Ini query dan EXPLAIN ANALYZE-nya, tolong cari penyebabnya dan beri perbaikannya:

```sql
SELECT * FROM transactions
WHERE user_id = 42 AND created_at >= '2026-01-01'
ORDER BY created_at DESC
LIMIT 20 OFFSET 4000;
```

```
Limit  (cost=912345.10..912345.15 rows=20 width=212) (actual time=1987.4..1987.5 rows=20 loops=1)
  ->  Sort  (cost=912335.10..912360.20 rows=10040 width=212) (actual time=1986.9..1987.2 rows=4020 loops=1)
        Sort Key: created_at DESC
        Sort Method: external merge  Disk: 38120kB
        ->  Seq Scan on transactions  (cost=0.00..911000.00 rows=10040 width=212) (actual time=0.05..1890.2 rows=10213 loops=1)
              Filter: ((user_id = 42) AND (created_at >= '2026-01-01'::timestamptz))
              Rows Removed by Filter: 39989787
Execution Time: 1990.1 ms
```
