---
name: design-ai-composer-ux
description: >-
  Rancang dan review UI/UX input prompt AI (composer) serta tampilan hasilnya:
  popover perintah slash dengan auto-select dan chip, pratinjau lampiran
  multimodal sebelum dikirim (gambar clipboard, berkas, URL, audio), pemisahan
  alur mode Tanya AI vs simpan catatan, visualisasi mikrofon real-time, tombol
  kirim kontekstual, urutan kronologis auto-scroll, serta detail catatan dan
  pratinjau lampiran inline dengan toggle RAW/Code. Pakai saat membangun atau
  meninjau input prompt AI, chat composer multimodal, atau halaman detail hasil
  catatan dan lampirannya.
metadata:
  version: "0.1.0"
  status: active
  domain: design
  type: process
  phase: design
  roles: "designer, developer"
  tags: "design, ui, ux, composer, prompt, multimodal, a2ui"
  inputs: "spesifikasi fitur atau template/komponen composer dan tampilan hasil AI"
  outputs: "rancangan atau kode UI/UX composer multimodal dan tampilan detail hasil yang konsisten"
  dependencies: "design-wireframe-spec (opsional untuk wireframe layar baru)"
  limitations: "Berfokus pada pola interaksi UI/UX composer dan tampilan hasil; implementasi CSS/JS/backend mengikuti stack proyek dan aturan CSP yang berlaku."
  example: "Buatkan atau review UI/UX input prompt AI multimodal beserta tampilan hasil dan detail lampirannya"
  last-reviewed: "2026-12-11"
---

# Design AI Composer UX

Standar interaksi dan tata letak untuk kotak input prompt AI (*composer*), alur pengiriman multimodal, serta tampilan hasil di kanvas chat maupun halaman detail catatan agar perilaku aplikasi konsisten, tidak mengejutkan pengguna, dan langsung bisa dipakai tanpa menebak.

## Prinsip

1. **Pratinjau sebelum kirim, jangan langsung simpan.** Tempel gambar dari clipboard (`paste`), lampiran berkas, URL/web clip, dan rekaman suara harus masuk ke area pratinjau di dalam composer (thumbnail, pemutar audio, nama, ukuran, tombol hapus `×`) sebelum dikirim—bukan langsung tersimpan ke database tanpa konfirmasi. Alasannya: pengguna sering menempel atau merekam sesuatu untuk ditanyakan atau diperiksa dulu, bukan otomatis membuat catatan permanen.
2. **Satu input, dua niat yang dibedakan jelas.** Bila composer memiliki mode **Tanya AI** dan **Catatan** (atau padanannya), proses di belakangnya harus mengikuti niat masing-masing:
   - **Mode Tanya AI:** mikrofon melakukan transkripsi *speech-to-text* langsung ke kolom teks prompt; berkas, gambar, dan URL menjadi **konteks pertanyaan** untuk AI tanpa membuat catatan baru.
   - **Mode Catatan:** mikrofon merekam suara menjadi **berkas audio** dan dilampirkan bersama berkas, gambar, dan URL sebagai **satu kesatuan catatan** (1 entitas induk + lampiran anak), bukan dipecah menjadi kartu terpisah. Saat dikirim, kanvas dibersihkan dan catatan baru ditampilkan agar fokus tetap terjaga.
3. **Perintah cepat `/` bebas hambatan.** Saat pengguna mengetik `/`, popover perintah terbuka dan **item pertama yang cocok otomatis terpilih**. Menekan `Enter` atau `Tab` langsung mengubah perintah menjadi **chip perintah** (mis. `/dashboard ×`) yang mengaktifkan tombol kirim dan mendukung argumen tambahan; `Backspace` pada input kosong menghapus chip.
4. **Hasil perintah tampil di tempat, bukan melempar halaman.** Perintah di dalam chat (seperti `/dashboard` atau statistik) dirender langsung di utas chat memakai komponen UI terstruktur (mis. A2UI), bukan mengalihkan pengguna keluar ke halaman terpisah.
5. **Status tombol dan arah aliran selalu jelas.** Tombol **Kirim** harus `disabled` (dan tampak redup secara visual) saat input teks, lampiran, dan chip perintah kosong. Daftar chat/stream disusun **kronologis** (terlama di atas, terbaru di paling bawah) dan otomatis *scroll* ke item terbaru beserta fokus kursor ke input saat dibuka.
6. **Fokus ke isi, sembunyikan metadata teknis.** Pada halaman detail catatan, informasi teknis (path berkas mentah, hash integritas, zona AI, byte keluar) dibungkus komponen *collapse/expand* yang **tertutup secara default** dengan ikon chevron yang jelas di ujung kanan.
7. **Lampiran bisa dipratinjau tanpa mengunduh.** Setiap lampiran menampilkan ikon tipe berkas (PDF, MD, TXT, gambar, audio, web), cuplikan 5 baris pertama (atau pemutar audio inline), serta tombol **Preview** yang membuka modal isi berkas/halaman secara langsung; untuk konten teks/Markdown/web, sediakan tombol **RAW / Code** di header kanan modal untuk melihat sumber aslinya.
8. **Transparansi routing AI & keselarasan tema.** Lencana kebijakan AI (mis. `Routing: Hybrid` / `100% Lokal`) harus bisa diklik/disorot untuk menampilkan penjelasan singkat dalam bahasa awam. Pastikan `color-scheme` mengikuti tema aktif (`light`/`dark`) agar *scrollbar* peramban tidak tetap gelap di mode terang.

## Alur Kerja

1. Baca konteks dan konvensi proyek (`AGENTS.md`, design system, dan kebijakan CSP proyek).
2. Petakan kontrol composer yang ada: input teks, popover `/`, tombol mode, tombol lampiran/URL/mikrofon, lencana routing, dan tombol kirim.
3. Pastikan perilaku mikrofon, lampiran, dan submit dibedakan sesuai mode (**Tanya AI** vs **Catatan**), lengkap dengan area staging pratinjau dan visualisasi gelombang mikrofon real-time (`AnalyserNode` + timer durasi, patuh `prefers-reduced-motion`).
4. Pastikan halaman daftar/detail catatan menyatukan lampiran di bawah teks utama, menyembunyikan metadata teknis dalam *collapse* default tertutup, dan menyediakan modal pratinjau inline + toggle `RAW / Code`.
5. Periksa seluruh poin menggunakan checklist di bawah sebelum menyatakan selesai.

## Checklist

- [ ] Popover `/` otomatis menyorot item pertama; `Enter`/`Tab` mengubahnya menjadi chip perintah dengan tombol hapus (`×` / `Backspace`).
- [ ] Paste gambar clipboard, pilih berkas, input URL, dan rekaman suara (mode Catatan) tampil di area pratinjau composer sebelum dikirim.
- [ ] Mode **Tanya AI**: mic menjadi teks langsung di input prompt; berkas/URL menjadi konteks pertanyaan tanpa membuat catatan baru.
- [ ] Mode **Catatan**: mic merekam audio dan tersimpan bersama berkas/URL sebagai **satu catatan terpadu**; layar bersih saat kirim.
- [ ] Visualisasi gelombang audio real-time + durasi tampil saat merekam (patuh `prefers-reduced-motion`).
- [ ] Tombol **Kirim** `disabled` (redup) saat input & lampiran kosong; badge routing AI punya penjelasan jelas.
- [ ] Daftar chat/stream berurutan kronologis (terbaru di bawah) dan auto-scroll ke bawah saat dibuka.
- [ ] Perintah `/dashboard` (atau sejenisnya) dirender inline di chat (mis. A2UI), bukan redirect.
- [ ] Detail catatan membungkus metadata teknis dalam *collapse/expand* default tertutup dengan ikon chevron.
- [ ] Lampiran menampilkan ikon tipe, pratinjau 5 baris / pemutar audio, dan modal **Preview** tanpa download dengan tombol **RAW / Code**.
- [ ] `color-scheme` disetel per tema agar *scrollbar* mengikuti tema terang/gelap.
