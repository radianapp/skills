# Blades: Status Proyek dan Keputusan Adopsi

## 1. Fakta (dari npm, README, dan blades.dev per 2 Desember 2026)

- Blades adalah fork langsung PicoCSS 2.1.1 (rilis final Pico, Maret 2025) dengan tambahan komponen. Lisensi MIT. Variabel `--pico-*` dipertahankan.
- npm: `@sveti/blades` dan `@anyblades/blades` sama-sama versi 3.1.4 (diubah 16 sampai 18 November 2026), isi berkas identik; hanya nama paket, URL repo, dan README yang berbeda. Tag `canary` `@sveti/blades` bernama `3.1.4-move`, tanda perpindahan organisasi sedang berlangsung. Repo: `open-sveti/blades` (dirujuk blades.dev) dan `anyblades/blades`.
- Riwayat versi menurut blades.dev (sumber sekunder, belum diverifikasi ke rilis): v2.2 Mei 2026, v3.0.0 September 2026, 3.1.x November 2026. Laju rilis tinggi dan sudah satu perubahan mayor dalam beberapa bulan.
- Situs dan README tidak menyebut dukungan browser. Untuk Pico dasar, dokumentasi fork Pico menyebut Chrome, Firefox, Edge, dan Safari stabil terbaru. Fitur baru (`light-dark()`, Invoker Commands, popover, `@starting-style`) butuh browser modern.
- Nama maintainer tidak tertera di halaman situs; satu orang atau kelompok kecil adalah dugaan yang belum terbukti. Jangan mengandalkan asumsi jumlah maintainer.

## 2. Penilaian Risiko

| Risiko | Dampak | Mitigasi |
|---|---|---|
| Proyek muda, mayor berganti dalam hitungan bulan | Perubahan gaya antar versi | Pin versi penuh, vendor, uji visual saat naik versi |
| Nama paket dan organisasi berpindah | Update lewat nama paket lama berhenti atau salah | Pilih satu nama, catat di ADR, vendor berkas |
| Maintainer berhenti (nasib yang sama dengan Pico) | Beku lagi | Rencana keluar di bawah; vendor membuat proyek tetap jalan |
| Fitur modern tidak didukung browser lama | Modal atau dropdown tidak berfungsi | Fallback JS statis atau gunakan `pico.min.css` dari paket Blades |
| Ninja eksperimental berubah | Pecah antar versi | Hindari kecuali perlu |
| Klaim dokumentasi belum teruji | Perilaku tak terduga | Uji komponen yang dipakai; skill ini mendaftar apa yang sudah diuji |

## 3. Pilihan dan Kriteria

| Pilihan | Cocok jika | Biaya |
|---|---|---|
| Tetap di Pico beku (`stack-picocss`) | Proyek stabil, tidak butuh fitur baru | Terendah; tidak ada perbaikan lagi |
| Blades (`pico.min.css` dari paketnya) | Ingin fork yang dirawat dengan perubahan minimal | Rendah; ikut risiko proyek muda |
| Blades (`blades.min.css`) | Butuh modal, popover, dan float label tanpa JS | Sedang; migrasi per halaman |
| Fondasi CSS milik sendiri | Banyak proyek berbagi standar dan ingin kendali penuh | Tertinggi; perawatan jangka panjang tim |

Kriteria sebelum memilih Blades untuk proyek berumur panjang:

1. Aktivitas commit dan rilis dalam 6 bulan terakhir, jumlah kontributor, isu terbuka (periksa langsung di repo).
2. Kejelasan nama paket final setelah perpindahan organisasi.
3. Hasil uji a11y dan CSP internal lolos dengan checklist skill ini.
4. Browser target mendukung fitur yang dipakai atau fallback tersedia.
5. Ada rencana keluar tertulis.

## 4. Rencana Keluar

1. Kode aplikasi hanya memakai `--brand-*` dan elemen semantik; jembatan ke `--pico-*` hanya di `brand.css`. Mengganti Blades, Pico, atau fondasi sendiri berarti mengganti jembatan itu.
2. Vendor berkas ke repo; pembaruan versi lewat PR dengan uji visual.
3. Batasi pemakaian atribut khas Blades (`command`, `commandfor`, `popover`, class ninja) ke partial yang mudah dicari.
4. Jika Blades berhenti: bekukan di versi terakhir yang dipin (sama seperti Pico), lalu evaluasi ulang pilihan di ADR.
