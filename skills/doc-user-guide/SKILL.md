---
name: doc-user-guide
description: 'Menyusun paket dokumentasi pengguna akhir (User Guide, Alur Kerja End-to-End, FAQ/Troubleshooting, Glosarium, Panduan Admin, dan modul bantuan opsional) melalui reverse-engineering codebase yang sudah ada serta merapikan dokumen mentah yang tersebar atau minim. Pakai saat user minta "buat user guide dari kode", "dokumentasi pengguna", "reverse-engineer dokumentasi", "rapikan dokumentasi acak", "buat panduan pemakaian/FAQ/help center", atau ingin membuat panduan lengkap dari landing page, autentikasi (login/register/lupa password), dashboard, hingga fitur utama aplikasi. Bukan untuk dokumentasi teknis developer (pakai doc-module), kontrak API (doc-api), atau PRD/ADR sebelum kode ada.'
metadata:
    dependencies: 'Opsional: doc-html-render untuk merender Markdown ke HTML mandiri (mis. tema dasa-ui-v3)'
    domain: doc
    example: Reverse-engineer codebase aplikasi ini menjadi paket User Guide lengkap dari login, dashboard, fitur utama, sampai FAQ dan troubleshooting dalam format HTML
    inputs: codebase aplikasi (atau dokumen/screenshot mentah yang tersebar); target pembaca; konteks bisnis opsional di luar kode
    last-reviewed: "2026-12-11"
    limitations: Tidak bisa menebak SOP manual, SLA dukungan, atau kebijakan bisnis di luar kode; tangkapan layar asli tidak otomatis terbuat tanpa menjalankan aplikasi; dokumentasi perlu diperbarui ulang saat ada rilis fitur besar
    outputs: paket Markdown dokumentasi pengguna (docs/user-guide/) yang terverifikasi ke kode, plus opsional HTML mandiri via doc-html-render dan satu ZIP
    phase: any
    roles: tech-writer, product-manager, developer, content-strategist
    status: active
    tags: user-guide, documentation-recovery, reverse-engineering, diataxis, help-center, faq, onboarding
    type: process
    version: 1.0.1
---
# Doc User Guide

Mengubah codebase yang sudah berjalan (serta dokumen mentah yang tersebar, tidak terstruktur, atau sangat minim) menjadi paket dokumentasi pengguna akhir yang runtut, bebas jargon teknis, dan terverifikasi langsung terhadap perilaku kode.

## Prinsip

- **Kode adalah sumber kebenaran utama.** Dokumen lama, catatan rapat, atau README yang tersebar dipakai untuk memahami konteks bisnis dan istilah pengguna. Jika dokumen lama bertentangan dengan kode, kode yang menang dan selisihnya dicatat agar info basi tidak ikut terbawa.
- **Ikuti perjalanan pengguna dari nol sampai mahir.** Susun dokumentasi mengikuti urutan pakai nyata (pengenalan & cara akses -> halaman publik -> autentikasi -> dashboard -> alur fitur utama -> admin -> FAQ & troubleshooting), bukan struktur folder kode.
- **Bahasa manusia, bukan bahasa kode.** Jelaskan tujuan, langkah, hasil yang terlihat di layar, dan cara mengatasi kendala. Hindari jargon internal (controller, query, foreign key, endpoint) kecuali memang dokumentasi untuk pengguna teknis.
- **Jangan mengarang aturan di luar kode.** Kebijakan manual, kontak helpdesk, atau SOP non-sistem yang tidak tertulis di repo wajib ditandai `[Perlu Konfirmasi]` dan ditanyakan ringkas ke pemilik aplikasi.
- **Adaptif terhadap ukuran proyek.** Hanya buat bab atau modul yang benar-benar ada di aplikasi. Jangan menulis bab "Panduan Admin" jika aplikasi tidak punya peran Admin.

## Kapan Digunakan

- User meminta pembuatan User Guide, panduan pemakaian, Help Center, FAQ, atau dokumen onboarding dari proyek yang sudah berjalan.
- Dokumentasi lama acak-acakan, tersebar di banyak file, terlalu teknis (PRD/ADR/ERD), atau hampir tidak ada sama sekali.
- User ingin panduan lengkap end-to-end dari landing page, autentikasi (register, login, lupa password), dashboard, hingga alur fitur utama.

## Alur Kerja

### 1. Inventarisasi & Triase Sumber (Discovery)

Pindai seluruh bahan yang tersedia sebelum menulis satu kalimat pun:

1. **Identifikasi peta aplikasi dari kode:**
   - Daftar rute/URL publik dan terautentikasi (landing page, about, privacy, terms, auth, dashboard, fitur utama, panel admin).
   - Peran dan hak akses (role, permission, guard) untuk memisahkan siapa boleh melakukan apa.
   - Model/entitas utama dan daftar status (enum, state machine) untuk bahan Glosarium & Arti Status.
   - Form, aturan validasi, dan pesan error/notifikasi untuk bahan langkah akurat serta FAQ & Troubleshooting.
   - Menu navigasi, label tombol, dan teks UI agar istilah di panduan persis sama dengan yang dilihat pengguna di layar.

2. **Kumpulkan dokumen mentah yang tersebar (bila ada):**
   - README lama, catatan rapat, changelog, issue, atau screenshot.
   - Pisahkan konteks bisnis yang masih relevan dari info yang sudah tidak sesuai kode.

3. **Tentukan profil pembaca & modul:**
   - Jika belum jelas, ajukan maksimal 2-3 pertanyaan singkat: siapa pembaca utamanya (user umum, staf internal, klien B2B, admin), apakah ada kontak dukungan/SOP di luar sistem, dan apakah butuh modul tambahan selain 6 dokumen inti.

### 2. Rancang Peta Dokumen (User Journey Map)

Petakan isi dokumentasi ke struktur berbasis perjalanan pengguna di `docs/user-guide/` (atau lokasi sesuai konvensi proyek):

| # | Berkas | Isi Inti | Sifat |
|---|---|---|---|
| 00 | `README.md` (atau `index.md`) | Beranda Help Center: ringkasan aplikasi, cara akses, peta panduan per peran | Wajib |
| 01 | `01-PENGENALAN-DAN-AKSES.md` | Tentang aplikasi, perangkat/browser didukung, halaman publik (Landing, About, Privacy, Terms), dan Quick Start 5 menit | Wajib |
| 02 | `02-AKUN-DAN-AUTENTIKASI.md` | Registrasi/undangan, Login, Lupa Password, verifikasi/2FA (bila ada), profil, dan Logout | Wajib (bila ada auth) |
| 03 | `03-DASHBOARD-DAN-NAVIGASI.md` | Peta menu utama, arti indikator/notifikasi, pencarian, dan pengaturan dasar | Wajib |
| 04 | `04-ALUR-KERJA-DAN-FITUR.md` | Alur kerja end-to-end per peran dan panduan tugas (How-to Guides) mengikuti urutan pakai nyata di aplikasi, dilengkapi diagram alur | Wajib |
| 05 | `05-PANDUAN-ADMIN.md` | Pengelolaan pengguna, hak akses, pengaturan sistem, impor/ekspor, dan pemeliharaan dasar | Opsional (hanya jika ada peran Admin) |
| 06 | `06-FAQ-TROUBLESHOOTING-GLOSARIUM.md` | Solusi masalah umum yang digali dari validasi & pesan error kode, kamus istilah, arti status, dan kontak bantuan | Wajib |

**Modul Opsional Tambahan (buat hanya jika diminta atau relevan):**

- `07-ONBOARDING-CHECKLIST.md` - daftar periksa hari pertama untuk pengguna/klien baru.
- `08-CHEAT-SHEET.md` - ringkasan 1 halaman siap cetak untuk operasional harian.
- `09-RELEASE-NOTES.md` - catatan "Apa yang Baru" versi non-teknis dari git log/changelog.
- `10-SOP-SUPPORT.md` - panduan triase dan eskalasi tingkat 1 untuk tim support/CS.

### 3. Susun Dokumen Berbasis Bukti

Tulis setiap berkas dengan aturan berikut:

- Awali setiap dokumen dengan tabel metadata singkat (`Version`, `Status`, `Date`, `Target Audience`) agar kompatibel dengan renderer HTML.
- Gunakan **nama menu, label tombol, dan nama status persis** seperti yang tampil di antarmuka kode (misalnya cetak tebal **Simpan**, **Buat Catatan Baru**).
- Untuk setiap panduan tugas (*How-to Guide*), ikuti pola ringkas: **Tujuan -> Prasyarat/Peran -> Langkah Bernomor -> Hasil yang Diharapkan -> Jika Gagal**.
- Sertakan diagram alur sederhana (Mermaid atau SVG) untuk alur kerja multi-langkah atau lintas peran.
- Tandai posisi tangkapan layar yang disarankan dengan keterangan spesifik, misalnya `[Screenshot: Halaman Dashboard dengan sorotan tombol Buat Baru]`, kecuali aplikasi sedang berjalan dan tangkapan layar asli dapat diambil.
- Catat setiap bagian yang tidak ada di kode pada daftar singkat **"Butuh Konfirmasi Pemilik Aplikasi"** di akhir ringkasan (jangan pernah mengarang kontak CS, jam operasional, atau kebijakan manual).

### 4. Audit Akurasi & Konsistensi

Sebelum diserahkan, lakukan pemeriksaan silang terhadap kode:

- Pastikan tidak ada fitur yang didokumentasikan padahal belum ada di kode (nol halusinasi).
- Pastikan semua pesan error dan aturan wajib di bagian FAQ/Troubleshooting benar-benar sesuai validasi di kode.
- Pastikan tidak ada jargon teknis yang bocor ke panduan non-teknis (nama tabel, fungsi, class, stack trace).
- Pastikan nama menu, tombol, dan status konsisten di seluruh dokumen.
- Catat daftar temuan selisih jika ada dokumen lama yang ternyata sudah basi dibanding kode saat ini.

### 5. Render & Serahkan

- Jika skill `doc-html-render` tersedia (atau proyek memiliki `.doc-html-render.yaml`, mis. tema `dasa-ui-v3`), render seluruh Markdown ke HTML mandiri dan jalankan `--check` untuk memastikan HTML sinkron.
- Jika lingkungan tidak memiliki eksekusi skrip/renderer, serahkan berkas Markdown yang rapi dan sebutkan bahwa versi HTML belum dirender.
- Opsional: kemas paket Markdown + HTML menjadi satu file `.zip` bila user memintanya untuk dibagikan.
- Akhiri dengan ringkasan singkat: daftar dokumen yang dibuat, selisih dengan dokumen lama (bila ada), daftar item `[Perlu Konfirmasi]`, dan catatan verifikasi visual.

## Gotchas

- **Jangan menjiplak struktur folder/controller:** Pengguna tidak peduli fitur "Import" ada di modul `settings` atau `vault`; kelompokkan berdasarkan cara pengguna bekerja.
- **Jangan mencampur panduan Admin dan User biasa dalam satu langkah tanpa label peran:** Selalu sebutkan peran mana yang bisa melihat menu atau menjalankan aksi tersebut.
- **Jangan membuang pesan error di kode:** Blok validasi form dan exception handler adalah tambang emas terbaik untuk menyusun bagian Troubleshooting yang benar-benar membantu.
- **Jangan menyalin dokumen lama tanpa cek kode:** Dokumen lama yang tersebar sering kali sudah tidak cocok dengan versi aplikasi terbaru.
- **Jangan membanjiri chat dengan seluruh isi dokumen:** Tulis dokumen ke berkas (atau paket ZIP), lalu tampilkan ringkasan terstruktur di chat.

## Checklist

- [ ] Sumber kebenaran (kode dan dokumen tersebar) sudah diinventarisasi dan direkonsiliasi
- [ ] Struktur mengikuti perjalanan pengguna end-to-end (pengenalan, akses, auth, dashboard, alur fitur, admin bila ada, FAQ/glosarium)
- [ ] Semua label menu, tombol, validasi, dan status diverifikasi langsung dari kode
- [ ] Bahasa ramah non-teknis, bebas jargon kode, tanpa fitur karangan
- [ ] Kebijakan di luar kode ditandai `[Perlu Konfirmasi]`
- [ ] Selisih dengan dokumen lama (bila ada) dilaporkan secara transparan
- [ ] HTML mandiri dirender via `doc-html-render` (bila tersedia) atau dinyatakan belum dirender
