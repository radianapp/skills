# Kontrak Integrasi: Repo Skill ↔ Nakhoda

| Field | Value |
|---|---|
| Version | 0.2 |
| Status | Draft |
| Date | 2026-11-28 |
| Related | `docs/PACKAGES.md`, `docs/MEMORY.md`, `schemas/`, `catalog.json` |

## 1. Ringkasan

Nakhoda adalah aplikasi pengatur **Lead Agent, agen, skill, paket, dan kerjaan**. Repo ini
dan Nakhoda punya peran yang berbeda dan saling melengkapi:

| | Repo skill (ini) | Nakhoda |
|---|---|---|
| Peran | Sumber kebenaran **definisi**: skill, role, paket | **Runtime** dan UI: menjalankan kerjaan, persetujuan, audit |
| Berubah lewat | Git (review, versi, CHANGELOG) | Aksi pengguna dan agen |
| Isi | `skills/`, `vendor/`, `roles/`, `packages/`, `catalog.json` | Kerjaan, tahap, artefak, persetujuan, log, biaya |

Prinsipnya: **Nakhoda membaca definisi dari repo, tidak menyimpan versi definisi sendiri.**
Perubahan skill atau paket selalu lewat repo agar tetap teraudit dan bisa dipakai AI
agent lain di luar Nakhoda.

## 2. Arsitektur

```
 Repo skill (git) ──build──▶ catalog.json + roles/ + packages/ + skills/
        │                                   │ sinkron (webhook / pull berkala)
        ▼                                   ▼
  skills_check preflight            ┌──────── Nakhoda ─────────┐
                                    │ Registry  (skill, role, paket, versi)
 Manusia ◀── UI web / mobile ──────▶│ Job engine (Lead Agent loop, gate)
   (kerjaan, persetujuan gate)      │ Artefak & audit log, biaya token
                                    └───────┬──────────────────┘
                                            │ delegasi tahap
                     ┌──────────────┬───────┴───────┬───────────────┐
                     ▼              ▼               ▼               ▼
              Agen (Claude)   Agen (Codex)   Agen (Gemini)   Executor lain (RAKIT, CI)
              + skill + tools sesuai role
```

## 3. Model Data Minimum

| Entitas | Sumber | Isi utama |
|---|---|---|
| Skill | `catalog.json` → skills, vendor | nama, versi, domain, tipe, fase, tag, dependensi, keterbatasan, path |
| Role | `roles/*.yaml` | skill wajib/opsional, tools, serah terima |
| Package | `packages/*.yaml` | tahapan, agen per tahap, output, gate |
| Runtime | Nakhoda | penyedia AI agent (Claude, Codex, Gemini), model, folder skill |
| Job (kerjaan) | Nakhoda | paket + versi, input, status, pemilik, biaya |
| JobStage | Nakhoda | tahap, agen, status, mulai/selesai, handoff |
| Approval | Nakhoda | gate, pemberi persetujuan, keputusan, catatan |
| Artifact | Nakhoda | file hasil (MD, HTML, video), tahap asal, checksum |
| Event | Nakhoda | log audit setiap aksi agen dan manusia |
| Memory | Nakhoda (PostgreSQL + pgvector) | catatan memori per scope: fakta, keputusan, handoff; status pending/approved/retired (lihat bagian 11) |

Skema file definisi: `schemas/catalog.schema.json`, `schemas/role.schema.json`,
`schemas/package.schema.json`.

## 4. Siklus Hidup Kerjaan

| Status | Masuk ketika | Keluar ke |
|---|---|---|
| draft | Kerjaan dibuat | planned |
| planned | Lead Agent menyusun rencana dari paket | running, cancelled |
| running | Tahap sedang dikerjakan agen | waiting_human, review, failed |
| waiting_human | Gate atau eskalasi (`agent-ask-human`) | running, cancelled |
| review | Semua tahap selesai, menunggu penerimaan akhir | done, running |
| done / failed / cancelled | Akhir | - |

## 5. Paket, Kerjaan Terdefinisi, dan Kerjaan Kustom

| Jenis | Sumber rencana | Kapan |
|---|---|---|
| **Paket** | `packages/<id>.yaml` di repo | Pekerjaan berulang yang sudah distandarkan |
| **Kerjaan dari paket** | Paket + input pengguna | Mayoritas penggunaan |
| **Kerjaan kustom** | Lead Agent menyusun rencana ad-hoc dari katalog; manusia menyetujui rencana | Permintaan unik |
| **Kustom → paket** | Rencana ad-hoc yang sukses diekspor jadi YAML dan diajukan ke repo (PR) | Pola mulai berulang |

## 6. Hubungan dengan RAKIT

RAKIT sudah mengelola tiket, lease, progres, dan gerbang G1–G3 untuk pekerjaan software.
Pilihan yang perlu diputuskan lewat ADR:

| Opsi | Penjelasan | Catatan |
|---|---|---|
| A. Nakhoda di atas RAKIT | Nakhoda mengatur paket; tahap software didelegasikan ke RAKIT lewat `tool-rakit-*` | Paling cepat, memakai yang sudah ada |
| B. RAKIT dilebur ke Nakhoda | Tiket dan gerbang menjadi bagian job engine Nakhoda | Satu sistem, tapi migrasi lebih besar |

## 7. Ruang Lingkup MVP yang Disarankan

| Fitur | MVP | Nanti |
|---|---|---|
| Sinkron katalog dari repo (versi, preflight) | ✓ | webhook otomatis |
| Daftar skill, role, paket + kesiapan | ✓ | |
| Membuat kerjaan dari paket, menjalankan tahap, gate persetujuan | ✓ | paralel antar tahap |
| Artefak + laporan HTML (doc-html-render) | ✓ | |
| Log audit dan biaya token per kerjaan | ✓ | anggaran per tim |
| Kerjaan kustom (rencana ad-hoc) | | ✓ |
| Banyak runtime (Claude, Codex, Gemini) | 1 runtime | ✓ |
| Notifikasi mobile untuk gate | | ✓ |

## 8. Keputusan yang Perlu Dibuat (kandidat ADR)

- Runtime agen pertama dan cara memasang skill ke runtime (folder skill vs upload).
- Nakhoda di atas RAKIT atau melebur RAKIT (bagian 6).
- Model izin tools per role (shell, jaringan, file) dan siapa boleh menyetujui gate.
- Penyimpanan artefak (filesystem, object storage) dan retensinya.
- Batas biaya token per kerjaan dan perilaku saat batas tercapai.

## 9. Checklist Integrasi

- [ ] Nakhoda hanya membaca definisi dari repo (tidak mengedit skill di database)
- [ ] Setiap kerjaan mencatat versi paket dan versi skill yang dipakai
- [ ] Gate ditegakkan oleh job engine, bukan oleh prompt agen
- [ ] `skills_check.py preflight` lulus sebelum versi katalog baru dipakai
- [ ] Log audit mencakup aksi agen, tools yang dipanggil, dan persetujuan manusia
- [ ] Layanan memori menegakkan scope, status, dan pemindaian rahasia di server (bagian 11)

## 10. Risiko

| Risiko | Mitigasi |
|---|---|
| Definisi skill bercabang antara repo dan Nakhoda | Repo sebagai satu-satunya sumber; Nakhoda read-only untuk definisi |
| Agen melewati gate | Gate di job engine; agen tidak punya izin mengubah status gate |
| Biaya token tidak terkendali | Anggaran per kerjaan, laporan biaya per tahap |
| Skill pihak ketiga berbahaya | Hanya skill dari `skills/` dan `vendor/` yang lolos `skills_check` |

## 11. Memori Agen

Nakhoda menjadi pemilik layanan memori; agen tidak menulis langsung ke penyimpanan.
Strategi lengkap: `docs/MEMORY.md`. Skill agen: `meta-agent-memory`.

| Hal | Ketentuan |
|---|---|
| Tool untuk agen | `memory.recall`, `memory.get`, `memory.propose`, `memory.retire` |
| Tool untuk manusia / Lead Agent | `memory.review`, `memory.approve`, `memory.reject`, `memory.promote` |
| Penyimpanan | PostgreSQL (`memory`, `memory_event`) + pgvector; memori stabil dipromosikan ke Markdown di git lewat PR |
| Scope | global, org, proyek, paket (job), sesi, agen; filter diterapkan server berdasarkan peran |
| Persetujuan | Fakta yang user nyatakan langsung `approved`; simpulan agen `pending`; scope org/global wajib disetujui manusia |
| Keamanan | Pindai rahasia sebelum simpan; isi memori diperlakukan sebagai data; audit semua aksi |
| Fase MVP | Mode file dulu (folder `memory/`); tabel dan tool `memory.*` saat job engine siap; pgvector belakangan |

Kontrak tool dan kode kesalahan: `skills/meta-agent-memory/references/kontrak-memori-api.md`.
Skema SQL: `skills/meta-agent-memory/references/skema-postgres.md`.
