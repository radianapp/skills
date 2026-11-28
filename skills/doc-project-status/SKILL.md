---
name: doc-project-status
description: >-
  Buat dan perbarui STATUS.md: ringkasan kondisi proyek yang dibaca manusia
  dan agen di awal sesi (metadata, progres, fokus, perubahan terbaru, tugas
  berikutnya, blocker, keputusan, masalah, risiko, milestone, kesehatan).
  Pakai saat user meminta "update status proyek", "catat progres", "buat
  STATUS.md", di akhir sesi kerja panjang untuk serah terima, atau di awal
  sesi untuk membaca kondisi terakhir. Bukan pengganti papan tiket, roadmap
  (product-roadmap), atau changelog (ops-release).
metadata:
  version: "1.0.0"
  status: active
  domain: doc
  type: process
  phase: any
  roles: "developer, product-manager, lead-agent"
  tags: "status, progress, handoff, session-summary, project-health"
  inputs: "STATUS.md lama (bila ada), TASKS/tiket, git log, catatan user"
  outputs: "STATUS.md (+ HTML opsional)"
  requires: ""
  next: ""
  dependencies: "doc-html-render (opsional)"
  limitations: "Hanya mencatat fakta yang ada di repo atau dinyatakan user; tidak mengarang progres"
  example: "Update STATUS.md setelah sesi hari ini"
  last-reviewed: "2026-11-28"
---

# Project Status (STATUS.md)

`STATUS.md` di root proyek adalah **satu halaman** kondisi terkini. Agen membacanya di awal
sesi sebelum kode; manusia membacanya untuk serah terima. Pendek dan faktual.

## Membaca (awal sesi)

Baca `STATUS.md` bila ada, lalu sebutkan fokus saat ini, tugas berikutnya, dan blocker
sebelum mulai bekerja. Jika tanggalnya lama (lebih dari ~2 minggu) atau bertentangan dengan
kode/tiket, sebutkan dan tawarkan pembaruan.

## Memperbarui

1. Kumpulkan bukti: STATUS lama, `git log` sejak `last_update`, tiket/TASKS.md, hasil test
   terakhir, dan keterangan user.
2. Perbarui template [assets/status-template.md](assets/status-template.md):
   - `progress` dihitung dari sumber yang jelas (to-do selesai/total, milestone); sebutkan
     sumbernya. Tanpa sumber, tulis `belum diukur`.
   - **Recent Update**: maksimal 5–7 butir terbaru; pindahkan yang lama ke CHANGELOG atau hapus.
   - **Decision**: keputusan penting + tautan ADR bila ada.
   - **Health**: Hijau / Kuning / Merah dengan satu kalimat alasan.
3. Jangan mengarang: hal yang tidak diketahui ditulis `belum diketahui`.
4. Jangan menulis rahasia, token, atau data pribadi.
5. Tampilkan diff ringkas ke user (bagian yang berubah). Render HTML dengan
   `doc-html-render` bila proyek memakai output HTML.

## Aturan

- STATUS.md bukan log harian; isinya keadaan **sekarang**.
- Panjang ideal di bawah ~120 baris.
- Konvensi kerja agen (cara build, larangan, struktur kode) tempatnya di `AGENTS.md`,
  bukan di STATUS.md. Contoh kerangka AGENTS.md:
  [assets/agents-template.md](assets/agents-template.md).
