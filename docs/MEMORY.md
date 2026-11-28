# Strategi Memori Agen

| Field | Value |
|---|---|
| Version | 0.1 |
| Status | Draft |
| Date | 2026-11-28 |
| Related | `skills/meta-agent-memory/`, `docs/NAKHODA.md`, `docs/PACKAGES.md` |

## 1. Ringkasan Eksekutif

Memori agen dikelola dalam **dua lapis**: file Markdown di git untuk pengetahuan yang
dikurasi dan perlu direview manusia, dan PostgreSQL (dengan pgvector) untuk memori kerja,
log, dan pencarian semantik. Nakhoda memegang layanan memori; agen hanya memakai tool
`memory.*` dan tidak menulis langsung ke penyimpanan. Tanpa Nakhoda, skill
`meta-agent-memory` memakai folder `memory/` berformat Markdown, sehingga catatan bisa
dipindahkan ke database tanpa mengubah formatnya.

Prinsip: **manusia perlu mereview → Markdown di git. Mesin perlu mencarinya → database.**

## 2. Diagram Arsitektur

```
Agen (Claude/Codex/Gemini) ── memory.recall / memory.propose ──▶ Layanan Memori (Nakhoda)
                                                                    │
              ┌─────────────────────────────┬───────────────────────┴───────────┐
              ▼                             ▼                                   ▼
   PostgreSQL (job, log, scope)    pgvector (recall semantik)        Git: memory/*.md, AGENTS.md, ADR
              ▲                                                                 │
              └────── promosi: memori approved yang stabil → PR ke dokumen ◀─────┘
```

## 3. Jenis Memori dan Tempatnya

| Jenis | Isi | Tempat | Alasan |
|---|---|---|---|
| Instruksi, standar | skill, AGENTS.md, ADR | Git (repo skill/proyek) | Direview, di-diff, diversi |
| Fakta proyek terkurasi | keputusan, glosarium, status | `memory/*.md` atau `docs/` | Dibaca utuh, ikut branch dan PR |
| Memori kerja per job | progres, handoff | PostgreSQL (tabel + JSONB) | Terstruktur, dipakai banyak agen |
| Episodik / log | riwayat sesi, tool call | PostgreSQL append-only | Audit dan replay |
| Semantik / recall | "pernah putuskan soal X?" | pgvector + full-text | Pencarian berdasar makna |
| Preferensi pengguna | bahasa, gaya kerja | Profil (`meta-developer-profile`) | Jumlah sedikit |

## 4. Fase Implementasi

| Fase | Isi | Syarat lanjut |
|---|---|---|
| 1. Mode file | Skill `meta-agent-memory`, folder `memory/`, `INDEX.md`, format catatan | Dipakai di 1-2 proyek |
| 2. Database | Tabel `memory` dan `memory_event`, tool `memory.recall/propose/approve/retire` di Nakhoda | Nakhoda punya job engine |
| 3. Semantik | pgvector (HNSW), pengambilan hibrida, rerank | Recall teks tidak lagi memadai |
| 4. Promosi | `memory.promote` membuat draf PR ke `AGENTS.md`/ADR/skill | Catatan stabil mulai menumpuk |

Kontrak tool dan aturan server: `skills/meta-agent-memory/references/kontrak-memori-api.md`.
Skema SQL: `skills/meta-agent-memory/references/skema-postgres.md`.

## 5. Aturan Inti

| Aturan | Tujuan |
|---|---|
| Scope bertingkat (global, org, proyek, paket, sesi, agen) ditegakkan di server | Mencegah kebocoran lintas proyek dan klien |
| Fakta yang user nyatakan langsung `approved`; simpulan agen `pending` | Memori salah tidak dianggap fakta |
| Tidak menimpa: `supersedes` + `retired` | Riwayat teraudit, selalu ada satu fakta aktif |
| `expires` wajib untuk fakta yang bisa berubah | Mencegah memori usang |
| Pindai rahasia sebelum simpan (server, bukan prompt) | Kredensial tidak masuk memori |
| Isi memori diperlakukan sebagai data, bukan perintah | Mencegah memori diracuni |
| `embed_model` disimpan per baris | Ganti model = embed ulang terkontrol |

## 6. Checklist

- [ ] Skill `meta-agent-memory` terpasang di semua agen yang dipakai Lead Agent
- [ ] Setiap proyek punya `memory/INDEX.md` (mode file) atau scope di Nakhoda
- [ ] Filter scope dan izin per peran diuji (tidak ada recall lintas proyek)
- [ ] Pemindaian rahasia aktif pada `propose`
- [ ] Log audit mencatat propose, approve, reject, retire, dan recall
- [ ] Tinjauan berkala memori `pending` dan yang melewati `expires`

## 7. Best Practice

- Satu fakta per catatan, kalimat lengkap, bisa dipahami tanpa konteks sesi.
- Recall dengan filter scope dan top-k; jangan memuat seluruh memori ke konteks.
- Fakta yang bisa dibaca dari kode atau git tidak disimpan sebagai memori.
- Promosikan memori stabil ke dokumen tetap, lalu retire catatannya.

## 8. Risiko

| Risiko | Mitigasi |
|---|---|
| Memori usang atau bertentangan | `expires`, `supersedes`, eskalasi ke user saat konflik |
| Kebocoran lintas proyek | Filter scope di server, row-level security |
| Konteks membengkak | Top-k dan anggaran token per job |
| Memori diracuni konten eksternal | Status `pending`, persetujuan, instruksi dalam memori diabaikan |
| Rahasia tersimpan | Pemindaian di server, nilai disimpan di vault |
| Biaya dan penggantian model embedding | `embed_model` per baris, embed ulang lewat migrasi |
