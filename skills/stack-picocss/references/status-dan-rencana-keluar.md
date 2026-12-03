# PicoCSS: Status Beku dan Rencana Keluar

## 1. Fakta

- `picocss.com/docs/maintenance`: v2.1.1 adalah rilis final. Repositori diarsip (tanpa isu, PR, atau rilis baru). Paket npm, CDN jsDelivr, dan situs diharapkan tetap online. Alasan resmi: AI kini bisa menghasilkan HTML ringan dan CSS yang dibutuhkan saja, sehingga kerangka CSS minimal kurang relevan.
- Lisensi MIT; nama dan logo Pico tidak tercakup lisensi, fork harus bernama sendiri.
- Halaman itu tidak menunjuk pengganti. Tanggal arsip tidak tertulis di halaman resmi; satu artikel pihak ketiga mengutip halaman rilis GitHub dengan tanggal 4 Oktober 2026 (sumber sekunder).

## 2. Penilaian Risiko

| Risiko | Dampak | Mitigasi |
|---|---|---|
| Tidak ada perbaikan bug atau a11y | Rendah sampai sedang; CSS stabil | Perbaikan lokal di `app.css` lewat variabel |
| Fitur browser baru tidak didukung | Sedang dalam 1 sampai 2 tahun | Komponen baru ditulis di lapisan brand |
| CDN atau paket hilang | Rendah | Vendor file ke repo (sudah standar) |
| Pembaruan diam-diam lewat `@2` atau `@latest` | Tidak ada lagi, tetapi tetap tidak dianjurkan | Pin 2.1.1 plus SRI |
| Pengetahuan tim atau AI tentang "versi baru Pico" | Rekomendasi salah | Skill menyatakan 2.1.1 final |

Kesimpulan: aman dipakai sebagai dependensi beku untuk proyek yang berjalan. Untuk proyek baru berumur panjang, putuskan lewat ADR.

## 3. Memutuskan Pengganti

Kandidat yang sudah dievaluasi: **Blades** (`@sveti/blades` atau `@anyblades/blades`), fork Pico 2.1.1 dengan variabel `--pico-*` yang sama. Hasil uji browser, jalur migrasi, dan risikonya ada di skill `stack-blades`.

Kandidat lain (belum diuji; evaluasi sebelum dipakai): Pico Reforged (`@rusticstack/pico-reforged`), `Yohn/PicoCSS`, pustaka sejenis (Nimble, Sumi.css), atau fondasi CSS semantik milik sendiri.

Kriteria evaluasi sebelum memilih:

1. Aktivitas commit dan rilis dalam 6 bulan terakhir, jumlah maintainer, isu terbuka.
2. Kompatibilitas variabel `--pico-*` (apakah brand.css tetap bekerja tanpa ubah).
3. Hasil uji a11y dan CSP yang sama dengan checklist skill ini (ikon `data:`, tanpa inline).
4. Lisensi dan kejelasan penamaan.
5. Ukuran, dan apakah ada build tanpa Sass/toolchain.
6. Rencana perawatan jika maintainer berhenti (fork lagi dari mana?).

Fondasi sendiri masuk akal bila organisasi punya banyak proyek yang berbagi standar: satu paket CSS kecil dengan token `--dasa-*`, form, layout, dark mode. Biayanya perawatan jangka panjang oleh tim; cakupan setara Pico (form, accordion, dropdown, modal, tooltip, progress) cukup besar.

## 4. Jalur Migrasi Murah

1. **Satu pintu variabel**: kode aplikasi dan template hanya memakai `--brand-*` dan elemen semantik; jembatan ke `--pico-*` hanya di `brand.css`. Mengganti Pico berarti mengganti jembatan itu.
2. Hindari class khas Pico di komponen sendiri (`.contrast`, `.outline`, `[role=button]`) kecuali via partial yang mudah dicari; catat pemakaiannya (`grep -rn 'class="[^"]*\(secondary\|contrast\|outline\)'`).
3. Jangan menimpa selector Pico di `app.css`.
4. Tulis test visual atau checklist a11y per halaman utama sebelum migrasi, lalu bandingkan sesudah.
5. Migrasi per halaman, bukan sekaligus; pertahankan Pico sampai halaman terakhir pindah.
