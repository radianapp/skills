---
name: product-marketing-sales
description: 'Sistem operasi marketing dan sales berbasis AI yang melanjutkan output product-blueprint-architect (atau aplikasi yang sudah jadi) sampai target user, pendapatan, dan metrik tercapai. Mengatur tim virtual AI (Market Researcher, Validator, Content Strategist, Copywriter, Senior Sales, Growth Analyst), checklist mingguan, pipeline prospek, log eksperimen, laporan progres, dan gerbang keputusan untuk founder teknis tanpa pengalaman marketing/sales. Pakai saat user minta "buatkan strategi marketing/sales", "pasarkan aplikasi ini", "lanjutkan blueprint ke marketing/sales", "kejar target user/pendapatan", "buat sprint marketing mingguan", "bantu jualan aplikasi saya", atau butuh alur kerja tim marketing AI yang terus berkembang. Bukan untuk membuat blueprint arsitektur (pakai product-blueprint-architect), validasi awal tunggal sebelum produk jadi (pakai product-validation-gtm), atau menulis artikel opini panjang (pakai media-penulis).'
metadata:
  dependencies: 'Opsional: product-blueprint-architect sebagai input blueprint, product-validation-gtm untuk validasi awal dan pricing, media-penulis untuk artikel panjang, doc-html-render untuk render laporan HTML'
  domain: product
  example: Lanjutkan blueprint aplikasi saya menjadi rencana marketing dan sales mingguan yang dikerjakan tim AI sampai target 20 klien berbayar tercapai
  inputs: folder blueprint (docs/blueprint/) atau deskripsi aplikasi yang sudah jadi; target angka (user, MRR, konversi); batasan waktu dan anggaran founder
  last-reviewed: "2026-12-14"
  limitations: AI tidak mengirim pesan, memposting ke media sosial, atau mengubah harga tanpa persetujuan eksplisit founder; angka pasar dan proyeksi tanpa data lapangan wajib ditandai sebagai asumsi
  next: product-validation-gtm, media-penulis, doc-html-render, product-roadmap
  outputs: folder docs/marketing/ berisi GROWTH-PLAN.md, TARGET-SCORECARD.md, SALES-PIPELINE.md, EXPERIMENT-LOG.md, WEEKLY-CHECKLIST.md, WEEKLY-REPORT.md, dan PLAYBOOK-TERBUKTI.md
  phase: release
  roles: product-owner, marketer, product-manager, lead-agent
  status: active
  tags: marketing, sales, growth, execution, sprint, pipeline, metrics, ai-team, blueprint-continuation
  type: process
  version: "1.0.2"
---
# Product Marketing & Sales

Mengubah blueprint produk (dari `product-blueprint-architect`) atau aplikasi yang sudah
selesai dibangun menjadi sistem eksekusi marketing dan sales mingguan yang terukur sampai
target user, pendapatan, dan metrik tercapai.

Skill ini dirancang khusus untuk founder teknis dengan pengalaman nol di marketing dan
sales: AI mengerjakan 80% pekerjaan berat (riset, ide, naskah, daftar prospek, skrip
jualan, dan laporan), sedangkan founder memegang 20% keputusan strategis dan aksi final
yang membutuhkan sentuhan manusia.

## Prinsip

- **AI eksekusi, Founder putuskan.** AI menyiapkan draf, riset, dan rekomendasi beserta
  alasan. Founder tidak perlu memikirkan teori marketing, cukup memilih opsi di gerbang
  keputusan dan mengeksekusi langkah final (klik kirim, posting, atau panggilan singkat).
- **Satu metrik utama, maksimal dua kanal.** Pemula sering gagal karena mencoba hadir di
  semua platform sekaligus. Fokus pada satu target angka aktif dan maksimal dua kanal
  sampai ada bukti traksi.
- **Sistem hidup, bukan dokumen statis.** Marketing bukan rencana sekali tulis lalu
  ditinggal. Setiap minggu berjalan siklus: Rencana -> Eksekusi -> Laporan -> Keputusan.
- **Bahasa produk, bukan jargon marketing.** Hindari istilah marketing yang rumit tanpa
  penjelasan konkret. Terjemahkan konsep ke bahasa praktis (lihat
  `references/playbook-pemula.md`).
- **Jujur pada data.** Jangan mengarang testimoni, jumlah pengguna, atau angka konversi.
  Angka sebelum uji lapangan selalu diberi label `[ASUMSI]`.
- **Tidak bertindak sepihak di luar sandbox.** AI dilarang mengirim email/DM, memposting
  konten publik, atau menyepakati diskon atas nama founder tanpa persetujuan eksplisit.

## Kapan Digunakan

- User sudah punya aplikasi jadi atau blueprint dari `product-blueprint-architect`, tetapi
  belum ada pengguna atau belum ada sistem pemasaran dan penjualan.
- User ingin mengejar target konkret (misalnya 100 user aktif, 10 klien berbayar, atau
  pendapatan bulanan tertentu) lewat sprint mingguan yang terukur.
- User membutuhkan panduan langkah demi langkah, checklist harian/mingguan, skrip outreach,
  laporan progres, atau simulasi tim marketing/sales berbasis AI.

## Tim Virtual AI (Peran dalam Workflow)

Saat menjalankan skill ini, agen mengadopsi enam peran spesialis secara bergantian sesuai
fase kerja (atau mendelegasikannya ke sub-agen bila lingkungan mendukung). Rincian tugas,
prompt kerja, dan batas wewenang tiap peran ada di `references/ai-team-roles.md`.

| Peran AI | Fokus Utama | Keluaran Konkret |
|---|---|---|
| **Market Researcher** | Riset kompetitor, tempat target user berkumpul, dan bahasa keluhan asli mereka | Peta kompetitor, daftar komunitas/kanal, bank kalimat masalah |
| **Validator** | Menguji apakah masalah, pesan, dan harga benar-benar diminati (merujuk `product-validation-gtm`) | Hipotesis uji, skrip wawancara/uji minat, keputusan Go/Pivot |
| **Content Strategist** | Merancang ide konten, angle demo, dan jadwal publikasi ringan tanpa membakar waktu founder | Bank 10 ide konten, kalender mingguan 2-3 pos |
| **Copywriter & Funnel** | Menulis teks yang membuat orang paham dan mau mencoba (landing page, README, CTA, onboarding) | Draf copy siap tempel, alur daftar sampai pakai |
| **Senior Sales** | Mengubah orang tertarik menjadi pengguna aktif atau pembeli (outreach, demo, follow-up, keberatan) | Skrip DM/email < 100 kata, bank jawaban keberatan, update pipeline |
| **Growth Analyst** | Mengukur hasil nyata vs target, mencatat eksperimen, dan memberi rekomendasi mingguan | `WEEKLY-REPORT.md`, pembaruan `TARGET-SCORECARD.md` |

## Alur Kerja

Jalankan bertahap. Untuk founder baru, selalu jelaskan langkah yang sedang berjalan dengan
singkat, lalu beri satu keputusan jelas di akhir setiap gerbang.

### Fase 0: Audit dan Ingest Blueprint

1. Cek apakah proyek sudah memiliki folder `docs/marketing/` (mode lanjutan/sprint) atau
   baru mulai (mode inisialisasi).
2. Jika baru mulai, baca artefak dari `product-blueprint-architect` bila tersedia:
   `README.md`, `docs/01-VISION-MISSION.md`, `docs/02-PRD.md`, dan `DECISIONS.md`.
3. Jika belum ada blueprint, ajukan maksimal 3 pertanyaan singkat:
   - Aplikasi ini memecahkan masalah apa dan untuk siapa?
   - Target konkret terdekat apa yang ingin dicapai dalam 30-90 hari (jumlah user, klien
     berbayar, atau pendapatan)?
   - Berapa jam per minggu waktu yang bisa disisihkan founder untuk aksi marketing/sales?
4. Klasifikasikan tipe aplikasi untuk memilih kanal awal yang realistis (panduan lengkap di
   `references/playbook-pemula.md`):
   - **B2B / SaaS / API**: prioritas outreach langsung + demo kasus nyata.
   - **Developer Tool / Open Source**: prioritas dokumentasi/demo GitHub + artikel teknis +
     komunitas developer.
   - **B2C / Media / Utilitas**: prioritas konten organik terfokus + distribusi komunitas +
     fitur berbagi alami.

### Fase 1: Tetapkan Target dan Strategi Awal

Peran aktif: **Market Researcher** + **Validator** + **Growth Analyst**.

1. Pecah target akhir menjadi tangga milestone berurutan di `docs/marketing/TARGET-SCORECARD.md`
   (jangan langsung melompat ke target ribuan user):
   - **Tahap 1 (Bukti Minat):** 5-10 percakapan atau uji coba nyata dengan target user.
   - **Tahap 2 (Pengguna/Pembayar Awal):** 3-10 pengguna aktif rutin atau klien berbayar
     pertama (bila belum tervalidasi, jalankan langkah dari `product-validation-gtm`).
   - **Tahap 3 (Pola Berulang):** 1-2 kanal terbukti membawa user secara konsisten tiap
     minggu menuju target akhir.
2. Susun `docs/marketing/GROWTH-PLAN.md` (maksimal 2 halaman): ICP satu kalimat, pesan nilai
   utama dalam bahasa hasil (bukan fitur teknis), maksimal 2 kanal pilihan, dan jadwal kerja
   founder 15-30 menit per hari.

**Gerbang Keputusan 1 (Founder):** Tampilkan ringkasan target, ICP, dan 2 kanal pilihan.
Minta founder memilih: **Setujui dan lanjut buat aset**, atau **Ubah target/kanal**.

### Fase 2: Siapkan Kit Eksekusi (Aset Siap Pakai)

Peran aktif: **Copywriter & Funnel** + **Content Strategist** + **Senior Sales**.

Siapkan paket awal di `docs/marketing/assets/` agar founder tidak pernah menatap layar
kosong saat mulai promosi:

1. **Copy Utama:** Draf hero landing page atau README (judul hasil, subjudul untuk siapa,
   1 tombol CTA jelas, 3 langkah cara kerja).
2. **Bank Ide Konten:** 5-10 ide konten berbasis masalah nyata atau *build-in-public* yang
   bisa dibuat cepat dari tangkapan layar aplikasi sendiri.
3. **Kit Senior Sales:** 2 templat pesan outreach singkat (< 100 kata, tanpa nada memaksa),
   alur demo 5 menit, dan 5 jawaban atas keberatan paling umum (mahal, tidak punya waktu,
   sudah pakai alat lain, ragu keamanan data).
4. **Pipeline Awal:** Buat `docs/marketing/SALES-PIPELINE.md` dan
   `docs/marketing/EXPERIMENT-LOG.md` memakai templat di `references/templates-dan-laporan.md`.

### Fase 3: Sprint Mingguan (Siklus Hidup yang Terus Berkembang)

Setiap minggu berjalan dengan ritme tetap agar sistem tetap ringan namun menghasilkan data:

1. **Awal Minggu (Perencanaan):** Buat `docs/marketing/WEEKLY-CHECKLIST.md` berisi 5-7 tugas
   kecil untuk 1 minggu. Pisahkan tegas dengan label `[AI]` (dikerjakan agen sekarang) dan
   `[FOUNDER]` (aksi cepat 15-30 menit seperti mengirim pesan, memposting draf, atau membalas
   calon klien).
2. **Tengah Minggu (Eksekusi dan Pendampingan Sales):**
   - AI menyusun draf konten/pesan yang dijadwalkan.
   - Setiap kali founder mendapat balasan, pertanyaan, atau penolakan dari calon user,
     founder cukup menempelkan percakapannya di chat; peran **Senior Sales** menyusun draf
     balasan terbaik dan memperbarui `SALES-PIPELINE.md`.
   - Setiap ide uji coba baru (ubah judul, ubah harga, coba komunitas baru) dicatat sebagai
     eksperimen 1 baris di `EXPERIMENT-LOG.md`.
3. **Akhir Minggu (Laporan dan Kalibrasi):**
   - Founder menyetor angka nyata minggu itu (meski masih nol).
   - Peran **Growth Analyst** menyusun `docs/marketing/WEEKLY-REPORT.md`: progres angka vs
     target, hasil eksperimen, pola keberatan yang muncul, dan 1-2 rekomendasi konkret untuk
     minggu depan.

**Gerbang Keputusan Mingguan (Founder):** Di akhir `WEEKLY-REPORT.md`, selalu berikan 3 opsi
keputusan yang jelas:

- **Lanjut (Scale):** Pertahankan kanal/pesan yang bekerja dan tingkatkan volumenya.
- **Iterasi (Tweak):** Ganti 1 variabel saja minggu depan (pesan, target orang, atau kanal).
- **Arsipkan Target:** Target milestone tercapai; tutup target ini dan naik ke milestone
  berikutnya.

### Fase 4: Arsip Target dan Pembukuan Playbook

Ketika satu milestone atau target akhir tercapai:

1. Pindahkan pelajaran yang terbukti menghasilkan user/penjualan ke
   `docs/marketing/PLAYBOOK-TERBUKTI.md` (kanal, pesan pemenang, pola follow-up).
2. Tandai target sebagai `TERCAPAI (ARCHIVED)` di `TARGET-SCORECARD.md` lengkap dengan
   tanggal dan angka aktual.
3. Buka target level berikutnya (kembali ke Fase 1 secara ringan) atau jadikan playbook
   tersebut templat untuk aplikasi founder yang lain.

## Struktur Folder Kerja

Simpan semua berkas hidup di `docs/marketing/` (atau lokasi sesuai konvensi proyek):

```text
docs/marketing/
├── GROWTH-PLAN.md          # Strategi ringkas: ICP, pesan inti, maks. 2 kanal
├── TARGET-SCORECARD.md     # Tangga target (user, MRR, metrik) dan status arsip
├── WEEKLY-CHECKLIST.md     # Daftar tugas minggu aktif ([AI] vs [FOUNDER])
├── WEEKLY-REPORT.md        # Laporan mingguan terbaru dan Gerbang Keputusan
├── SALES-PIPELINE.md       # Catatan prospek, status, dan jadwal follow-up
├── EXPERIMENT-LOG.md       # Hipotesis, hasil uji, dan keputusan tiap eksperimen
├── PLAYBOOK-TERBUKTI.md    # Pola yang sudah terbukti bekerja (untuk diulang)
└── assets/                 # Draf copy landing page, konten, dan skrip outreach
```

Semua templat berkas tersedia di `references/templates-dan-laporan.md`. Bila user meminta
tampilan yang mudah dibaca di browser, render laporan Markdown menggunakan `doc-html-render`.

## Peta ke Skill Lain

- **Belum punya arah produk atau blueprint:** mulai dari `product-blueprint-architect`.
- **Butuh wawancara validasi mendalam atau desain tier harga awal:** panggil
  `product-validation-gtm`, lalu bawa hasilnya ke `GROWTH-PLAN.md`.
- **Butuh artikel blog/Medium/newsletter yang manusiawi sebagai konten edukasi:** serahkan
  penulisannya ke `media-penulis`.
- **Masukan pengguna memicu kebutuhan fitur baru:** catat ke `product-roadmap`, jangan
  langsung menambah fitur sebelum memvalidasi dampaknya pada penjualan.

## Gotchas

- **Jebakan "Tambah Fitur Dulu":** Founder teknis sering kabur ke coding saat canggung
  jualan. Jika fitur inti sudah berjalan, tahan fitur baru dan jalankan minimal 1 sprint
  distribusi dulu.
- **Terlalu banyak metrik dan kanal:** Melacak 15 metrik di 5 media sosial membuat founder
  lelah di minggu kedua. Batasi maksimal 3 metrik inti dan 2 kanal aktif.
- **Menulis copy untuk sesama developer padahal pembelinya non-teknis:** Fokus pada waktu
  yang dihemat, masalah yang hilang, atau uang yang dihasilkan, bukan nama framework.
- **Menyerah karena 5 penolakan pertama:** Penolakan awal adalah data gratis. Catat alasan
  penolakan di `EXPERIMENT-LOG.md` untuk memperbaiki pesan minggu depan.
- **Rencana rapi tanpa aksi nyata:** Jangan berhenti di `GROWTH-PLAN.md`. Pastikan selalu
  keluar dengan `WEEKLY-CHECKLIST.md` yang berisi 1 aksi pertama yang bisa dilakukan hari ini.

## Handoff

Akhiri setiap sesi inisialisasi atau evaluasi sprint dengan blok ringkas ini:

```yaml
handoff:
  skill: product-marketing-sales
  app: "<nama aplikasi>"
  stage: init | validation | sprint | milestone-archived
  active_target: "<target angka aktif dan tenggat>"
  active_channels: ["<kanal 1>", "<kanal 2>"]
  files_updated:
    - docs/marketing/GROWTH-PLAN.md
    - docs/marketing/TARGET-SCORECARD.md
  founder_decision_needed: "<1 keputusan konkret yang diminta dari founder>"
  next_founder_action: "<1 aksi pertama 15 menit yang bisa dilakukan hari ini>"
```
