# pgvector (RAG dan Similarity Search)

## Daftar Isi

1. Tabel dan index
2. Query similarity
3. Model Django
4. Catatan operasional

## 1. Tabel dan Index

```sql
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE document_embeddings (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    document_id BIGINT NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    embedding   VECTOR(1536) NOT NULL,        -- samakan dengan dimensi model embedding
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- HNSW: recall dan kecepatan query lebih baik daripada IVFFlat, build lebih lambat dan memakai lebih banyak memori
CREATE INDEX idx_embedding_hnsw ON document_embeddings
    USING hnsw (embedding vector_cosine_ops);
```

Operator class harus cocok dengan operator query: `vector_cosine_ops` untuk `<=>`,
`vector_l2_ops` untuk `<->`, `vector_ip_ops` untuk `<#>`. Index `vector` dibatasi 2000
dimensi; untuk dimensi lebih besar pakai `halfvec`.

## 2. Query Similarity

```sql
SELECT document_id, 1 - (embedding <=> %s::vector) AS similarity
FROM document_embeddings
ORDER BY embedding <=> %s::vector
LIMIT 10;
```

Index hanya dipakai bila ada `ORDER BY <operator> ... LIMIT`. Verifikasi dengan `EXPLAIN`
bahwa `idx_embedding_hnsw` muncul.

## 3. Model Django

```python
from pgvector.django import CosineDistance, HnswIndex, VectorField

class DocumentEmbedding(models.Model):
    document = models.ForeignKey(Document, on_delete=models.CASCADE)
    embedding = VectorField(dimensions=1536)

    class Meta:
        indexes = [
            HnswIndex(
                name="idx_embedding_hnsw",
                fields=["embedding"],
                m=16,
                ef_construction=64,
                opclasses=["vector_cosine_ops"],
            )
        ]

# Pencarian lewat ORM
results = (
    DocumentEmbedding.objects
    .order_by(CosineDistance("embedding", query_vector))[:10]
)
```

Migrasi awal memerlukan `pgvector.django.VectorExtension()` di `operations`.

## 4. Catatan Operasional

- **Bangun index setelah bulk load** data awal, bukan sebelum; naikkan `maintenance_work_mem`
  sementara untuk mempercepat build.
- **Recall vs kecepatan**: atur `SET hnsw.ef_search = 100` (default 40) per query/sesi bila recall kurang.
- **Filter + ANN**: filter `WHERE` diterapkan setelah pencarian index sehingga hasil bisa
  kurang dari `LIMIT`. Pada pgvector 0.8+ aktifkan `SET hnsw.iterative_scan = relaxed_order`;
  untuk filter yang sangat selektif pertimbangkan partial index atau partisi per kategori.
- **Embedding berubah** (ganti model): dimensi dan ruang vektor berbeda, jadi isi ulang
  semua baris dan bangun ulang index; simpan nama/versi model di kolom terpisah.
- **Ukuran**: 1536 dimensi float4 ~ 6 KB per baris; perkirakan ukuran tabel dan index sebelum skala.
