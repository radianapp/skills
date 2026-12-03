---
name: dev-refactor-large-files
description: >-
  Pecah file kode yang terlalu gemuk (banyak tanggung jawab, sulit dinavigasi,
  dites, atau dibaca agen AI) menjadi package per fitur tanpa mengubah
  perilaku: baseline test, rencana yang dikonfirmasi, pemindahan apa adanya,
  re-export agar path impor lama tetap jalan, pemeriksaan otomatis API publik
  dan referensi tersembunyi (target mock, path string, __file__, migrasi, nama
  task), test ulang, CODE_MAP.md, dan commit refactor terpisah. Pakai saat user
  meminta "pecah file ini", "rapikan views/services/models yang terlalu besar",
  "file ini kepanjangan", saat file melewati ambang ukuran, sebelum menambah
  fitur ke file yang sudah gemuk, atau saat lead agent membagi pekerjaan
  refactor ke agen. Detail Django, Python umum, dan JavaScript ada di references.
metadata:
  version: "2.0.0"
  status: active
  domain: dev
  type: process
  phase: build
  roles: "developer, architect"
  tags: "refactoring, modularization, code-map, large-files, package-structure, re-export, agent"
  inputs: "file gemuk, test-nya, dan (opsional) rencana yang sudah disetujui lead agent"
  outputs: "package per fitur, re-export, hasil refactor_check (refs, compare), CODE_MAP.md, commit refactor terpisah, handoff"
  requires: ""
  next: "doc-module"
  dependencies: "Test otomatis yang mencakup perilaku file; Git; Python 3.9+ untuk scripts/refactor_check.py (target Python)"
  limitations: "Refactor struktural saja; perubahan perilaku dan perapihan duplikasi dikerjakan di commit terpisah. refactor_check.py hanya untuk kode Python; untuk JavaScript pakai langkah manual di references/javascript.md. Diuji di Linux (Django 6.1.3, Celery 5.7, Alpine CSP 3.x di Chromium), belum di Windows."
  example: "Pecah apps/billing/services.py yang sudah 900 baris menjadi package per alur"
  last-reviewed: "2026-12-03"
---

# Pecah File Gemuk

Tujuan pemecahan adalah navigasi: manusia dan agen langsung tahu file mana yang memegang fitur
apa, tanpa membaca 1.000 baris. Bahayanya bukan di memindah kode, melainkan di hal yang
tidak terlihat oleh import biasa: target mock, path bertitik di konfigurasi, path relatif dari
`__file__`, migrasi lama, nama task, dan registrasi otomatis framework. Skill ini membuat
semua itu diperiksa, bukan diingat.

## Prinsip

1. **Kelompokkan per fitur/alur**, bukan per tipe (`services/approval.py`, bukan
   `services/helpers.py`). Lihat siapa pemanggilnya, bukan menebak dari nama.
2. **Struktural, bukan perilaku.** Signature, urutan efek samping, dan hasil test tidak
   berubah. Duplikasi atau nama jelek yang ditemukan dicatat sebagai tindak lanjut, tidak
   dirapikan di commit yang sama.
3. **API publik tetap.** Path impor lama tetap bekerja lewat re-export (`__init__.py`,
   `index.js`). Diperiksa dengan `refactor_check.py compare`, bukan dengan membaca ulang.
4. **Satu commit refactor, terpisah dari fitur.** Bila user minta "pecah sekalian tambah
   fitur", kerjakan berurutan: refactor → test → commit, lalu fitur → test → commit.
5. **Sekali menjadi package, tetap package.** Fitur baru masuk ke file yang cocok di package,
   bukan file tunggal baru yang menyaingi.
6. **Peta kode wajib.** Setiap pemecahan membuat atau memperbarui `CODE_MAP.md`.
7. **Konfirmasi sebelum mengubah**, kecuali rencana sudah disetujui eksplisit (user atau
   paket kerja dari lead agent yang menyebut file target dan pembagiannya).

## Kapan memecah (dan kapan tidak)

Sinyal, bukan aturan kaku: file lebih dari ~300–400 baris; memuat lebih dari satu resource
atau alur yang tidak saling terkait; bagian-bagiannya sudah bisa diberi nama konsep; atau
agen sering harus membaca seluruh file untuk mengubah satu fungsi. Dalam sapuan konsistensi
seluruh proyek, file di bawah ambang boleh ikut dipecah agar semua modul berbentuk sama.

**Jangan memecah** bila: tidak ada test dan user tidak setuju menulis test karakterisasi
dulu; isinya satu konsep yang saling bergantung erat (pemecahan menghasilkan impor silang
bolak-balik); file adalah kode hasil generate (migrasi, protobuf, `*_pb2.py`); atau masalah
sebenarnya duplikasi, bukan ukuran (sampaikan itu, tawarkan sebagai pekerjaan terpisah).

## Langkah (urutan wajib)

1. **Baseline.** Pastikan working tree bersih, buat branch `refactor/<nama>`. Jalankan test
   terkait dan catat hasilnya (jumlah lulus/gagal). Kegagalan yang sudah ada dicatat sebagai
   pre-existing. Tanpa test yang mencakup file: tulis test karakterisasi dulu atau minta
   persetujuan lanjut dengan risiko.
2. **Petakan.** Daftar nama publik dan pemanggilnya, lalu jalankan:
   ```bash
   python scripts/refactor_check.py refs <modul.bertitik>            # referensi tersembunyi
   python scripts/refactor_check.py snapshot <modul> -o .refactor-before.json [--django config.settings]
   ```
   `refs` melaporkan target mock/monkeypatch, path string, `__file__`, task Celery tanpa
   `name=`, dan migrasi yang merujuk modul itu. Simpan snapshot di luar commit (tambahkan
   `.refactor-*.json` ke `.gitignore`).
3. **Rencana, lalu konfirmasi** sebelum mengubah file:
   ```text
   ## RENCANA PEMECAHAN <file> (<N> baris, <M> nama publik)
   | File baru | Isi (nama yang pindah) | Jumlah |
   |---|---|---|
   | <pkg>/a.py | fungsi X, Y | 2 |
   - Re-export di __init__: <daftar>, termasuk nama yang hanya terekspos lewat import
   - Temuan refs dan tindakannya: <mock → submodul, __file__ → .parent tambahan, task → name= lama, migrasi → re-export>
   - Tidak disentuh: <file lain>
   - Verifikasi: <perintah test>, refactor_check compare, <cek framework>
   - Backup: branch refactor/<nama> (salinan .bak hanya bila tanpa git)
   Lanjut? (ya/tidak)
   ```
4. **Pindahkan kode apa adanya** per kelompok; perbarui impor internal; tulis re-export.
   Tangani setiap temuan `refs` (detail per bahasa di references).
5. **Periksa.** Test harus sama dengan baseline (test hanya boleh berubah untuk target mock
   yang pindah alamat, dan itu disebut di laporan). Lalu:
   ```bash
   python scripts/refactor_check.py snapshot <modul> -o .refactor-after.json [--django ...]
   python scripts/refactor_check.py compare .refactor-before.json .refactor-after.json
   ```
   `compare` keluar 1 bila ada nama hilang, signature berubah, atau nama task berubah.
   Baris `PINDAH` bukan galat, tetapi tiap target mock untuk nama itu harus sudah diarahkan.
   Jalankan juga cek framework (Django: `makemigrations --check --dry-run`, `check`) dan lint.
6. **Hapus file lama** setelah semua di atas lulus. Bila agen tidak diizinkan menghapus,
   minta user menghapusnya dan jangan mencari cara lain. Di Python, package mengalahkan
   modul bernama sama, jadi file lama yang tertinggal tidak dipakai tetapi menyesatkan.
7. **CODE_MAP.md**: buat atau perbarui (format di bawah); tambahkan satu baris rujukan di
   `AGENTS.md` proyek bila belum ada, agar agen menemukannya.
8. **Commit** `refactor(<modul>): pecah <file> menjadi package per fitur`, berisi refactor,
   penyesuaian target mock, dan CODE_MAP saja. Reviewer bisa memakai
   `git show --color-moved` (baris pindah diberi warna lain) dan
   `git blame -C -C <file-baru>` (asal baris ditelusuri ke file lama).

## CODE_MAP.md

Satu tabel per kelompok fitur:

| Fitur/alur | Entry point | Lokasi | Test | Catatan |
|---|---|---|---|---|
| Nama alur dalam istilah user | URL name, perintah, task, event | `pkg.modul.simbol` | `tests/...::test_x` | 1 kalimat yang wajib diketahui sebelum mengubah |

Tutup dengan "File yang belum masuk peta ini". Perbarui baris yang terdampak saja bila peta
sudah ada; jangan menyalin docstring, jangan membuat peta kedua.

## Mode agen (lead agent / paket kerja)

- Satu paket kerja = satu file target (atau satu modul). Sapuan seluruh proyek dipecah menjadi
  banyak paket, dikerjakan berurutan agar tidak bentrok di file yang sama.
- Tanpa persetujuan rencana yang eksplisit, agen berhenti di langkah 3 dan mengembalikan
  rencana; jangan menganggap "kerjakan saja" dari tugas lain sebagai persetujuan.
- Agen tidak menjalankan perintah destruktif (`git reset --hard`, `git push --force`,
  `rm -rf`) dan tidak menghapus file bila izinnya tidak ada.
- Laporan akhir selalu berupa blok handoff di bawah, dengan hasil test dan `compare` apa
  adanya (termasuk "tidak bisa dijalankan" bila memang tidak bisa).

## Larangan

- Mengubah nama publik, signature, perilaku, atau urutan efek samping saat memecah.
- `utils.py`/`helpers.py`/`misc.py`/`common.py` sebagai tempat buangan.
- Merapikan duplikasi "sekalian" di commit refactor.
- Menghapus file lama sebelum test, `compare`, dan cek framework lulus.
- Membuat migrasi baru untuk "memperbaiki" galat setelah memecah `models.py`; perbaiki
  re-export-nya.

## Checklist sebelum commit

- [ ] Baseline dan hasil sesudah dicatat; sama, kecuali kegagalan pre-existing
- [ ] `refactor_check.py compare` OK; setiap baris `PINDAH` yang dipatch test sudah diarahkan
- [ ] Setiap temuan `refs` ditangani (mock, string, `__file__`, task, migrasi)
- [ ] Cek framework lulus (Django: `makemigrations --check`, `check`, admin terdaftar)
- [ ] Tidak ada impor melingkar baru; lint bersih
- [ ] CODE_MAP.md sesuai struktur baru; rujukan di AGENTS.md
- [ ] Commit hanya berisi refactor; tindak lanjut (duplikasi, penamaan) dicatat terpisah

## Handoff

```yaml
refactor_handoff:
  target: <file asal>
  status: planned | done | blocked
  plan_approved_by: <user | lead agent | belum>
  new_modules: [<path>, ...]
  refs_found: {mock: <n>, string: <n>, file: <n>, task: <n>, migration: <n>}
  api_compare: <"OK" | ringkasan masalah>
  tests: {baseline: "<hasil>", after: "<hasil>", changed_tests: [<target mock yang diarahkan>]}
  framework_checks: [<perintah dan hasil>]
  old_file_removed: <ya | diminta ke user>
  code_map: <path>
  commit: <hash atau pesan>
  follow_ups: [<duplikasi, penamaan, test yang kurang>]
```

## Referensi

| Topik | File |
|---|---|
| Python umum: re-export, `__all__`, target mock, `__file__`, path string, impor melingkar | [references/python.md](references/python.md) |
| Django: models, admin, views, services, serializers, Celery tasks, migrasi | [references/django.md](references/django.md) |
| JavaScript: berkas statis (Alpine CSP, tanpa bundler) dan ES module | [references/javascript.md](references/javascript.md) |
| Skrip pemeriksa | [scripts/refactor_check.py](scripts/refactor_check.py) |
