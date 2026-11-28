# Skema PostgreSQL + pgvector

Daftar isi: Skema · Indeks · Query hibrida · Retensi · Catatan operasional

## Skema

```sql
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE memory (
  id            uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  scope         text NOT NULL CHECK (scope IN ('global','org','proyek','paket','sesi','agen')),
  scope_id      text,
  kind          text NOT NULL CHECK (kind IN ('fakta','keputusan','preferensi','handoff','episode')),
  content       text NOT NULL,
  data          jsonb NOT NULL DEFAULT '{}',
  tags          text[] NOT NULL DEFAULT '{}',
  embedding     vector(1024),
  embed_model   text,                       -- nama+versi model embedding
  status        text NOT NULL DEFAULT 'pending'
                CHECK (status IN ('pending','approved','rejected','retired')),
  source        jsonb NOT NULL,             -- {by, agent, session, job, ref}
  confidence    text NOT NULL DEFAULT 'sedang' CHECK (confidence IN ('rendah','sedang','tinggi')),
  expires_at    timestamptz,
  supersedes    uuid REFERENCES memory(id),
  decided_by    text,
  decided_at    timestamptz,
  created_at    timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE memory_event (               -- audit append-only
  id         bigserial PRIMARY KEY,
  memory_id  uuid REFERENCES memory(id),
  action     text NOT NULL,               -- propose|approve|reject|retire|recall
  actor      text NOT NULL,
  job_id     text,
  detail     jsonb,
  at         timestamptz NOT NULL DEFAULT now()
);
```

Sesuaikan dimensi `vector(N)` dengan model embedding yang dipakai. `memory_event` hanya
di-INSERT (cabut UPDATE/DELETE dari peran aplikasi).

## Indeks

```sql
CREATE INDEX memory_active_idx ON memory (scope, scope_id, kind)
  WHERE status = 'approved';
CREATE INDEX memory_fts_idx ON memory USING gin (to_tsvector('simple', content));
CREATE INDEX memory_tags_idx ON memory USING gin (tags);
CREATE INDEX memory_vec_idx ON memory USING hnsw (embedding vector_cosine_ops);
```

Mulai tanpa indeks vektor bila baris di bawah beberapa ribu; pencarian eksak sudah cukup
dan lebih mudah diaudit. Tambahkan HNSW saat recall teks tidak lagi memadai.

## Query hibrida

```sql
WITH kandidat AS (
  SELECT * FROM memory
  WHERE status = 'approved'
    AND (expires_at IS NULL OR expires_at > now())
    AND scope = ANY(:scopes) AND (scope_id = :scope_id OR scope_id IS NULL)
    AND kind = ANY(:kinds)
)
SELECT id, content, kind, confidence,
       ts_rank(to_tsvector('simple', content), plainto_tsquery('simple', :q)) AS teks,
       1 - (embedding <=> :q_vec) AS vektor
FROM kandidat
ORDER BY (0.4 * teks + 0.6 * vektor) DESC
LIMIT :k;
```

Filter di CTE dilakukan lebih dulu agar scope dan izin selalu berlaku sebelum kemiripan.
Terapkan juga row-level security per proyek bila satu database melayani banyak klien.

## Retensi

- `episode`: simpan 90 hari lalu arsipkan; ringkasan yang berguna dipromosikan jadi `fakta`.
- `retired`/`rejected`: simpan untuk audit sesuai kebijakan (mis. 1 tahun), jangan tampil di recall.
- `pending` > 30 hari: tandai untuk ditinjau, bukan dihapus otomatis.

## Catatan operasional

- Simpan `embed_model`; ganti model = embed ulang seluruh baris dalam satu migrasi.
- Cadangkan bersama database aplikasi; memori adalah data bisnis.
- Pindai rahasia di lapisan aplikasi sebelum INSERT, bukan hanya di prompt.
