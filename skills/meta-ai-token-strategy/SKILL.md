---
name: meta-ai-token-strategy
description: >-
  Pilih tingkat model/tool AI yang tepat per jenis tugas dan hemat
  token/biaya: pemetaan tugas ke tier (reasoning berat, draft templated,
  autocomplete lokal), teknik batching, checkpoint ringkasan untuk berpindah
  sesi atau tool, pemuatan skill seperlunya, dan menjaga file instruksi tetap
  ringkas. Pakai saat sesi mulai panjang atau mahal, saat user bertanya
  model/tool mana yang cocok untuk suatu tugas, atau saat merancang pembagian
  kerja agen. Tidak merekomendasikan vendor tertentu secara permanen; nama
  model dibaca dari konfigurasi proyek.
metadata:
  version: "1.0.0"
  status: active
  domain: meta
  type: meta
  phase: any
  roles: "developer, lead-agent, architect"
  tags: "tokens, cost, model-selection, context-management, checkpoint, efficiency"
  inputs: "jenis tugas; daftar model/tool yang tersedia (konfigurasi proyek atau user)"
  outputs: "rekomendasi tier per tugas; ringkasan checkpoint sesi"
  requires: ""
  next: ""
  dependencies: "-"
  limitations: "Harga dan kemampuan model berubah; pemetaan tier harus ditinjau berkala"
  example: "Sesi ini sudah panjang, buatkan checkpoint untuk dilanjutkan besok"
  last-reviewed: "2026-11-28"
---

# Strategi Tooling AI & Efisiensi Token

## 1. Tier Tugas

| Tier | Cocok untuk | Contoh artefak | Catatan |
|---|---|---|---|
| **Reasoning berat** | Keputusan bisnis/teknis, analisis trade-off, desain | PRD, desain arsitektur, ADR, prioritas roadmap, debug sulit | Jangan diturunkan ke tier murah |
| **Draft templated** | Pekerjaan berpola dari input yang sudah jelas | Pecah PRD jadi user story, draft wireframe spec, draft catatan rilis, dokumentasi modul | Hasil wajib direview |
| **Lokal/ringan** | Autocomplete, refactor mekanis, pencarian | Rename, format, boilerplate | Tidak untuk dokumen keputusan |

Pemetaan nama model ke tier ditulis di konfigurasi proyek atau profil developer
(`meta-developer-profile`), bukan di skill ini, karena model dan harga cepat berubah.
Bila user bertanya model mana, jawab dengan tier dan kriterianya, lalu cocokkan dengan
model yang tersedia baginya.

## 2. Teknik Hemat

- **Batch:** gabungkan pertanyaan terkait dalam satu permintaan.
- **Muat seperlunya:** baca SKILL.md yang relevan saja; buka `references/` hanya bagian
  yang dikerjakan; jangan membaca seluruh repo bila peta kode/dokumen modul tersedia.
- **Instruksi ringkas:** `AGENTS.md`/`CLAUDE.md` berperan sebagai indeks yang menunjuk ke
  dokumen detail.
- **Delegasi:** pekerjaan baca-banyak (riset, pencarian luas) ke sub-agent atau konteks
  terpisah bila tool mendukung, agar sesi utama tetap pendek.
- **Output ke file:** dokumen panjang ditulis ke file, bukan diulang di percakapan.

## 3. Checkpoint Sesi

Saat sesi panjang mendekati batas atau akan berpindah tool, tulis ringkasan maksimal
~10 baris (atau perbarui `STATUS.md` dengan `doc-project-status`):

```markdown
## Checkpoint YYYY-MM-DD
- Tujuan: ...
- Selesai: ...
- File berubah: ...
- Keputusan: ...
- Berikutnya: 1) ... 2) ...
- Pertanyaan terbuka: ...
```

Sesi baru dimulai dengan membaca checkpoint itu, bukan mengulang dari awal.

## 4. Skill sebagai Tool vs Konten

| Jenis | Isi | Distribusi |
|---|---|---|
| Tool (skill, cara kerja AI) | Repo skill sumber tunggal | Dipasang ke agen lewat CLI pustaka (`meta-skill-library`) |
| Konten (PRD, ADR, kode) | Unik per proyek | Tinggal di repo proyek |
