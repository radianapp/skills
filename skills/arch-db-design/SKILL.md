---
name: arch-db-design
description: >-
  Rancang skema basis data relasional dari kebutuhan: entitas dan relasi,
  normalisasi secukupnya, kunci primer dan asing, tipe data tepat (uang sebagai
  numerik presisi, waktu dengan zona), constraint (NOT NULL, UNIQUE, CHECK),
  strategi indeks dari pola query, soft delete dan audit, multi-tenant, serta
  migrasi aman tanpa downtime dengan pola expand dan contract (tambah kolom
  nullable, isi bertahap, ganti pembaca, baru hapus). Menghasilkan ERD teks, DDL
  atau model, dan rencana migrasi. Pakai saat mendesain tabel atau fitur yang
  menyimpan data baru, mengganti nama atau tipe kolom, memecah tabel, atau
  menimbang "perlu index apa". Bukan untuk tuning query lambat atau konfigurasi
  server (stack-postgresql).
metadata:
  version: "1.0.0"
  status: active
  domain: arch
  type: process
  phase: design
  roles: "architect, developer, data-engineer"
  tags: "database, schema, erd, normalization, migration, indexes, constraints"
  inputs: "kebutuhan fitur dan alur data; pola query utama; skema yang ada bila perubahan"
  outputs: "ERD teks (Mermaid), DDL atau model, rencana indeks, rencana migrasi bertahap, risiko"
  requires: ""
  next: "stack-postgresql, arch-adr, ops-runbook"
  dependencies: "PostgreSQL (contoh DDL); ORM proyek bila ada"
  limitations: "Tidak menggantikan DBA untuk sharding, replikasi, atau data warehouse; contoh DDL untuk PostgreSQL dan perlu disesuaikan untuk mesin lain. Belum diuji bersama agen sungguhan; tetap draft sampai evals lulus."
  example: "Rancang skema untuk fitur pemesanan dengan item, pembayaran, dan riwayat status"
  last-reviewed: "2026-12-11"
---

# Desain Basis Data

Skema adalah keputusan yang paling mahal diubah: data hidup di dalamnya dan banyak kode bergantung
padanya. Desain yang baik membuat data salah sulit disimpan, bukan sekadar mudah diquery.

## Prinsip

- **Constraint di database, bukan hanya di aplikasi.** `NOT NULL`, `UNIQUE`, `FOREIGN KEY`, `CHECK`
  menjaga data tetap benar walau ada jalur tulis lain (skrip, admin, layanan lain).
- **Desain dari kebutuhan dan pola akses.** Entitas dari domain, indeks dari query nyata, bukan tebakan.
- **Normalisasi sampai 3NF dulu**, denormalisasi hanya dengan alasan terukur dan dicatat.
- **Jangan mengubah data produksi tanpa jalan mundur.** Migrasi bertahap, dapat diulang, diuji pada
  salinan, dan punya rencana rollback.
- **Jangan menyimpan rahasia mentah.** Password di-hash, token sensitif dienkripsi atau tidak disimpan.

## Langkah

### 1. Kebutuhan dan entitas

Daftar kata benda utama, siklus hidup tiap entitas, siapa yang menulis dan membaca, volume
perkiraan (tandai sebagai perkiraan), dan aturan bisnis yang harus selalu benar (invarian).

### 2. Relasi dan ERD

Tentukan kardinalitas (satu-ke-banyak, banyak-ke-banyak dengan tabel penghubung), kepemilikan, dan
perilaku hapus. Gambar dengan Mermaid:

```mermaid
erDiagram
  CUSTOMER ||--o{ ORDER : places
  ORDER ||--|{ ORDER_ITEM : contains
  ORDER ||--o{ PAYMENT : paid_by
  ORDER ||--o{ ORDER_STATUS_HISTORY : has
```

### 3. Tipe data dan kunci

- Kunci primer: `bigint` identity atau UUID (pilih dan catat alasannya); kunci alami hanya bila benar-benar tetap.
- Uang: `numeric(precision, scale)` atau bilangan bulat satuan terkecil, tidak `float`.
- Waktu: `timestamptz`; simpan UTC.
- Status: tipe enum atau tabel rujukan dengan `CHECK`; riwayat status di tabel terpisah.
- Teks bebas: batasi panjang bila ada batas bisnis.

### 4. Constraint

Tiap kolom: boleh kosong? Unik? Rentang valid? Foreign key dengan `ON DELETE` yang disengaja
(`RESTRICT` secara default; `CASCADE` hanya untuk milik penuh). Contoh:

```sql
CREATE TABLE payment (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  order_id bigint NOT NULL REFERENCES "order"(id) ON DELETE RESTRICT,
  amount numeric(14,2) NOT NULL CHECK (amount > 0),
  status text NOT NULL CHECK (status IN ('pending','paid','failed','refunded')),
  created_at timestamptz NOT NULL DEFAULT now()
);
```

### 5. Indeks

Dari pola query: kolom `WHERE`, `JOIN`, `ORDER BY` yang sering dan selektif. Indeks gabungan sesuai urutan
penyaringan; indeks parsial untuk subset kecil; setiap indeks menambah biaya tulis, jadi catat query yang
dilayaninya. Ukur dengan `EXPLAIN` sebelum dan sesudah (lihat `stack-postgresql`).

### 6. Soft delete, audit, multi-tenant

- Soft delete (`deleted_at`) hanya bila ada kebutuhan pemulihan atau hukum; indeks unik harus parsial
  (`WHERE deleted_at IS NULL`).
- Audit: tabel riwayat atau kolom `created_by`, `updated_by`, `updated_at`; jangan memuat data sensitif.
- Multi-tenant: kolom `tenant_id` di setiap tabel milik tenant, bagian dari kunci unik dan indeks,
  dan dipaksakan di lapisan akses (atau row level security).

### 7. Migrasi aman (expand dan contract)

Untuk mengganti nama atau tipe kolom, memecah tabel, atau menambah constraint pada data hidup:

1. **Expand**: tambah kolom atau tabel baru (nullable atau dengan default), tanpa menyentuh yang lama.
2. **Dual write**: aplikasi menulis ke lama dan baru.
3. **Backfill**: isi data lama bertahap dalam batch kecil, dapat dilanjutkan, di luar jam sibuk.
4. **Switch read**: pembaca pindah ke yang baru; verifikasi paritas.
5. **Contract**: setelah satu siklus rilis stabil, hapus yang lama di migrasi terpisah.

Tambah `NOT NULL`, `UNIQUE`, atau `FOREIGN KEY` pada tabel besar dengan cara yang tidak mengunci lama
(misalnya `NOT VALID` lalu `VALIDATE`, atau indeks `CONCURRENTLY`). Backup dan uji restore dulu
(lihat `ops-runbook`). `RENAME COLUMN` langsung pada produksi merusak versi aplikasi yang masih berjalan.

## Format keluaran

Dokumen berheading English: Context, Entities and relations (ERD), Tables (DDL), Constraints,
Indexes (dengan query yang dilayani), Migration plan, Risks and open questions.

## Checklist

- [ ] Entitas, relasi, dan invarian bisnis tertulis; ERD ada
- [ ] Tipe data tepat (uang presisi, `timestamptz`); constraint di database
- [ ] Foreign key dengan perilaku hapus yang disengaja
- [ ] Tiap indeks terkait query nyata; biaya tulis dicatat
- [ ] Perubahan pada data hidup memakai expand dan contract, bukan rename langsung
- [ ] Rencana rollback dan uji restore sebelum migrasi
- [ ] Perkiraan volume diberi label perkiraan

## Keluaran akhir (serah terima)

```yaml
db_design_result:
  entities: []
  ddl_or_models: []
  indexes: []
  migration_steps: []
  rollback_plan: ""
  open_questions: 0
```
