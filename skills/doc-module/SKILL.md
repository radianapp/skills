---
name: doc-module
description: >-
  Buat atau perbarui dokumentasi modul/fitur di docs/modules/NAMA-MODUL.md dari
  kode yang benar-benar ada: entry point, alur data, logika bisnis, data yang
  terpengaruh, penanganan input tidak valid, cara test manual, keputusan
  teknis, limitasi, dan dependensi. Pakai setelah fitur selesai atau berubah
  signifikan, saat user meminta "dokumentasikan modul ini", atau untuk
  dokumentasi retroaktif kode lama. Bukan untuk dokumentasi API publik (pakai
  doc-api) atau keputusan arsitektur (pakai arch-adr).
metadata:
  version: "1.0.0"
  status: active
  domain: doc
  type: process
  phase: build
  roles: "developer, architect, lead-agent"
  tags: "documentation, module, walkthrough, retroactive-docs, definition-of-done"
  inputs: "kode modul; PRD/user story terkait (opsional)"
  outputs: "docs/modules/<modul>.md (+ HTML)"
  requires: ""
  next: "qa-quality-gate"
  dependencies: "doc-html-render (opsional, untuk HTML)"
  limitations: "Hanya mendokumentasikan kode yang ada; tidak menebak perilaku yang tidak terlihat di kode"
  example: "Dokumentasikan modul pengajuan cuti"
  last-reviewed: "2026-11-28"
---

# Dokumentasi Modul

Dokumen modul menjawab "bagaimana fitur ini bekerja dan di mana kodenya" untuk developer
atau agen berikutnya. **Dokumentasi 70% yang ada lebih baik dari 100% yang tidak pernah
dibuat**, tetapi isinya harus benar.

## Langkah

1. **Baca kodenya**, bukan rencana awal: routing/entry point, handler/view, service/use case,
   model/tabel, task/job, template/komponen, dan test.
2. Bila `docs/modules/<modul>.md` sudah ada, **perbarui** bagian yang berubah dan naikkan
   tanggal; jangan menulis ulang dari nol.
3. Isi template di [assets/module-template.md](assets/module-template.md). Untuk hal yang
   tidak bisa dipastikan dari kode, tulis "belum diketahui" dan masukkan ke Limitasi;
   jangan mengarang.
4. Rujuk PRD, user story, dan ADR terkait bila ada (path relatif).
5. **Cara test manual** berupa langkah yang bisa diikuti orang non-developer, dengan hasil
   yang diharapkan.
6. Render HTML dengan `doc-html-render` bila proyek memakai output HTML.
7. Laporkan ringkas: file yang dibuat/diubah dan bagian yang masih "belum diketahui".

## Aturan

- Path file dan nama fungsi ditulis persis seperti di kode (bisa dicari dengan grep).
- Bagian **Limitasi & TODO** diperbarui saat debug menemukan edge case baru.
- Tidak menyalin rahasia, isi `.env`, atau data pribadi ke dokumen.
- Fitur dianggap selesai (Definition of Done, `qa-quality-gate`) bila dokumen modulnya
  ada dan sesuai kode.

## Dokumentasi Retroaktif

Untuk kode lama tanpa dokumentasi, mulai dari entry point dan ikuti alur ke bawah. Tandai
bagian yang perilakunya ambigu sebagai pertanyaan terbuka untuk pemilik kode.
