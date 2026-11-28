---
name: dev-refactor-large-files
description: >-
  Pecah file kode yang terlalu gemuk (banyak tanggung jawab, sulit
  dinavigasi/dites) menjadi modul atau package per fitur tanpa mengubah
  perilaku, dengan rencana dan backup yang dikonfirmasi, test sebelum dan
  sesudah, re-export agar API publik tetap, serta peta kode (CODE_MAP.md)
  fitur → file. Pakai saat user meminta "pecah file ini", "rapikan
  views/services yang terlalu besar", saat file melewati ambang ukuran, atau
  sebelum menambah fitur ke file yang sudah gemuk. Detail Django (views,
  services, models, admin) ada di references.
metadata:
  version: "1.0.0"
  status: active
  domain: dev
  type: process
  phase: build
  roles: "developer, architect"
  tags: "refactoring, modularization, code-map, large-files, package-structure"
  inputs: "file gemuk dan test-nya"
  outputs: "package per fitur, re-export, CODE_MAP.md, commit refactor terpisah"
  requires: ""
  next: "doc-module"
  dependencies: "Test otomatis yang mencakup perilaku file; Git"
  limitations: "Refactor struktural saja; perubahan perilaku dikerjakan di commit terpisah"
  example: "Pecah services.py app reimbursement yang sudah 1000 baris"
  last-reviewed: "2026-11-28"
---

# Pecah File Gemuk

## Prinsip

1. **Kelompokkan per fitur/alur**, bukan per tipe (`services/approval.py`, bukan
   `services/helpers.py`).
2. **Refactor struktural, bukan perilaku.** Signature publik, urutan efek samping, dan hasil
   test tidak berubah. Commit refactor dipisah dari perubahan perilaku.
3. **API publik tetap.** Modul lama tetap bisa diimpor dengan path yang sama (re-export di
   `__init__`/`index`), sehingga pemanggil tidak berubah.
4. **Jangan pecah sambil menambah fitur** di commit yang sama.
5. **Sekali menjadi package, tetap package**: fitur baru masuk ke file yang cocok di package
   itu, bukan file tunggal baru yang menyaingi.
6. **Peta kode wajib**: setiap pemecahan membuat/memperbarui `CODE_MAP.md` di folder modul.

## Kapan Memecah

Sinyal (bukan aturan kaku): file utama lebih dari ~300–400 baris, berisi lebih dari satu
resource/alur yang tidak saling terkait, atau bagian-bagiannya sudah bisa diberi nama
konsep yang jelas. Untuk sapuan konsistensi seluruh proyek, file di bawah ambang boleh
ikut dipecah agar semua modul berbentuk sama.

## Langkah (urutan wajib)

1. **Baseline:** jalankan test terkait dan catat hasilnya. Tanpa test yang mencakup file,
   tulis test karakterisasi dulu atau minta persetujuan untuk lanjut dengan risiko.
2. **Rencana + backup, minta konfirmasi** sebelum mengubah file:
   ```text
   ## RENCANA PEMECAHAN <file>
   - Package target: <folder>/ dengan file: <a.py: fungsi X, Y>, <b.py: ...>
   - Re-export di __init__: <daftar nama publik>
   - Risiko: impor melingkar, registrasi otomatis framework, path di string
   - Backup: branch refactor/<nama> (atau salinan <file>.bak bila tanpa git)
   Lanjut? (ya/tidak)
   ```
3. **Pindahkan kode** apa adanya per kelompok; perbarui impor internal; re-export nama publik.
4. **Cari referensi berbasis string** (path di konfigurasi, mock target di test, task name,
   template tag) dan sesuaikan.
5. **Test ulang**: hasil harus sama dengan baseline. Jalankan lint/format.
6. **Tulis CODE_MAP.md**: tabel fitur → file → fungsi/kelas utama → test.
7. **Commit** `refactor(<modul>): pecah <file> menjadi package per fitur` tanpa perubahan lain.

## Larangan

- Mengubah nama publik, perilaku, atau urutan efek samping saat memecah.
- File `utils.py`/`helpers.py`/`misc.py` sebagai tempat buangan.
- Menghapus file lama sebelum semua referensi dipindah dan test lulus.

## Checklist Sebelum Commit

- [ ] Test sama dengan baseline; lint bersih
- [ ] Path impor lama masih bekerja
- [ ] Tidak ada impor melingkar baru
- [ ] CODE_MAP.md sesuai struktur baru
- [ ] Commit hanya berisi refactor

## Framework

| Framework | Detail |
|---|---|
| Django (views, services, models, serializers, admin) | [references/django.md](references/django.md) |
