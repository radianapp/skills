# Kontrak API Memori (Nakhoda / Lead Agent)

Dibaca saat tool `memory.*` tersedia. Backend menegakkan scope, status, dan izin; agen
tidak boleh mengandalkan prompt untuk itu.

## Tool untuk agen

| Tool | Input | Output | Catatan |
|---|---|---|---|
| `memory.recall` | `query`, `scope[]`, `kind[]`, `k` (default 6), `include_pending` (default false) | daftar catatan: `id`, `content`, `kind`, `scope`, `confidence`, `expires`, `status`, `score` | Hanya status `approved`. Filter scope dan izin diterapkan server |
| `memory.get` | `id` | satu catatan lengkap + rantai `supersedes` | |
| `memory.propose` | `scope`, `scope_id`, `kind`, `content`, `source`, `confidence`, `expires?`, `supersedes?`, `tags?` | `id`, `status: pending` | Server menolak bila ada pola rahasia atau scope di luar izin peran |
| `memory.retire` | `id`, `alasan` | `status: retired` | Agen hanya boleh me-retire catatan miliknya (scope sesi/agen); selain itu menjadi usulan |

## Tool untuk manusia / Lead Agent

| Tool | Fungsi |
|---|---|
| `memory.review` | Daftar `pending` per scope untuk ditinjau |
| `memory.approve` / `memory.reject` | Ubah status; mencatat pemberi keputusan dan waktu |
| `memory.promote` | Menandai catatan siap dipromosikan ke dokumen tetap (Nakhoda membuat draf PR ke repo proyek atau repo skill) |

## Izin per scope

| Scope | Agen pelaksana | Lead Agent | Manusia |
|---|---|---|---|
| sesi, agen | baca/tulis/retire sendiri | baca | baca/tulis |
| paket (job) | baca; propose | approve | approve |
| proyek | baca; propose (`pending`) | approve | approve |
| org, global | baca; propose | usulkan | approve (wajib) |

Mengikuti prinsip kontrak Nakhoda: gate ditegakkan job engine, bukan prompt agen.

## Aturan server

1. **Pindai rahasia** pada `content`, `data`, dan `source`; tolak bila cocok pola kunci, token, kata sandi, nomor kartu.
2. **Wajib metadata:** `scope`, `kind`, `source`, `confidence`. `expires` wajib untuk `kind` yang berubah (fakta teknis, status).
3. **Supersedes atomik:** `propose` dengan `supersedes` me-retire catatan lama hanya saat catatan baru `approved`.
4. **Deduplikasi:** kemiripan tinggi dengan catatan aktif mengembalikan catatan itu, bukan membuat baru.
5. **Anggaran konteks:** `recall` memotong hasil sesuai batas token per job.
6. **Audit:** setiap `propose`, `approve`, `reject`, `retire`, dan `recall` tercatat (siapa, kapan, job, versi paket).
7. **Embedding:** simpan nama dan versi model embedding per baris; ganti model berarti embed ulang, bukan campur.

## Pengambilan hibrida (urutan)

1. Filter `scope`, `kind`, `status = approved`, belum kedaluwarsa.
2. Pencarian eksak/teks (tag, id, full-text).
3. Kemiripan vektor pada sisa kandidat.
4. Rerank (kesegaran, confidence, kedekatan scope), potong top-k.

## Kode kesalahan

| Kode | Arti | Tindakan agen |
|---|---|---|
| `secret_detected` | Isi mengandung pola rahasia | Hapus nilai rahasia, simpan ulang tanpa nilainya |
| `scope_forbidden` | Peran tidak boleh menulis scope itu | Turunkan scope atau minta manusia |
| `duplicate` | Sudah ada catatan serupa | Pakai catatan yang dikembalikan |
| `conflict` | Bertentangan dengan catatan approved | Eskalasi ke user, jangan memaksa |
| `budget_exceeded` | Hasil dipotong | Persempit filter atau naikkan k bila diizinkan |
