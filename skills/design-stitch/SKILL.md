---
name: design-stitch
description: >-
  Susun prompt terstruktur, arah visual, strategi iterasi, dan alur DESIGN.md
  untuk memaksimalkan Google Stitch (Stitch Agent dan Stitch Rapid) saat
  me-redesign halaman aplikasi atau membuat antarmuka baru. Pakai setiap kali
  user menyebut Google Stitch, minta dibuatkan prompt Stitch, menempelkan
  screenshot halaman aplikasi untuk di-redesign di Stitch, ingin mengubah
  permintaan visual yang masih umum ("kekinian", "tidak ribet", "enak dilihat",
  "mudah digunakan") menjadi prompt Stitch siap tempel, atau mengekspor
  DESIGN.md dan handoff hasil Stitch ke kode. Bukan untuk spesifikasi wireframe
  formal lintas tim (pakai design-wireframe-spec), validasi kontras WCAG dan
  kompilasi token DESIGN.md (pakai tool-radian-design), atau implementasi kode
  UI langsung.
metadata:
  version: "1.1.0"
  status: "active"
  domain: "design"
  type: "tool"
  phase: "design"
  roles: "designer, developer, product-manager"
  tags: "stitch, ui-ux, redesign, prompt-engineering, design-system"
  inputs: "Screenshot halaman lama atau deskripsi layar, tujuan pengguna, elemen fungsional wajib, dan arah visual atau DESIGN.md proyek"
  outputs: "Rekomendasi mode Stitch, Master Prompt terstruktur siap tempel, 2-3 prompt iterasi mikro, dan panduan handoff DESIGN.md"
  next: "tool-radian-design, tool-radian-kit-use"
  dependencies: "Google Stitch (opsional: DESIGN.md proyek atau screenshot referensi)"
  limitations: "Tidak menghasilkan spesifikasi wireframe formal lintas tim (pakai design-wireframe-spec), tidak mengaudit WCAG atau mengekspor token kode (pakai tool-radian-design), dan tidak menulis kode komponen UI produksi secara langsung"
  example: "User menempelkan screenshot halaman login lama dan meminta redesign yang kekinian dan mudah digunakan; agen menghasilkan Master Prompt Stitch Agent beserta prompt iterasi mikro"
  last-reviewed: "2026-12-25"
---
# design-stitch

Panduan menyusun prompt Google Stitch yang presisi agar hasil redesign atau pembuatan layar baru langsung tepat sasaran, konsisten dengan design system proyek, dan tidak menghilangkan elemen fungsional penting.

## Kapan Dipakai

- User ingin me-redesign halaman aplikasi yang sudah ada di Google Stitch (dengan atau tanpa screenshot referensi).
- User menulis permintaan desain yang masih subjektif seperti "kekinian", "tidak ribet", "rapi", "enak dilihat", atau "mudah digunakan" dan butuh diterjemahkan ke prompt Stitch siap tempel.
- User ingin memilih mode yang tepat di Stitch (Stitch Agent vs Stitch Rapid) dan merancang urutan iterasi layar demi layar.
- User ingin mengekstrak atau menyuntikkan `DESIGN.md` agar semua layar di Stitch tetap seragam dan siap dibawa ke implementasi kode.

Bukan untuk menyusun dokumen spesifikasi wireframe lengkap (pakai `design-wireframe-spec`), audit WCAG atau kompilasi token `DESIGN.md` (pakai `tool-radian-design`), audit satu halaman dari codebase (pakai `doc-page`), atau menulis kode komponen UI secara langsung.

## Memilih Mode Google Stitch

Tentukan mode di awal agar alur kerja efisien:

- **Start with your design + Stitch Agent**: Pilihan default untuk redesign dari screenshot aplikasi lama atau ketika butuh konsistensi ketat antar layar, revisi terarah pada elemen spesifik, dan ekspor `DESIGN.md`.
- **Stitch Rapid**: Pakai saat eksplorasi awal (brainstorming 2-3 alternatif layout atau alur layar cepat) sebelum memilih satu arah final untuk dipoles.
- **Prototype Mode**: Pakai setelah beberapa layar jadi untuk menguji alur klik antar layar (mis. Login -> Lupa Password -> Dashboard) sebelum masuk tahap coding.

## Alur Kerja

### 1. Audit Input dan Petakan Elemen Wajib

Jika user melampirkan screenshot atau menjelaskan halaman lama, lakukan audit singkat terlebih dahulu sebelum menulis prompt:

- **Daftar elemen wajib dipertahankan**: Catat seluruh field, tombol aksi utama, aksi sekunder (mis. Lupa Password, Daftar, SSO/Google Login), indikator status, dan teks penting agar Stitch tidak menghapus fungsi bisnis saat merapikan tampilan.
- **Diagnosis masalah utama**: Identifikasi 3-4 masalah konkret pada desain lama (mis. terlalu padat, hierarki tombol utama vs sekunder tidak jelas, form terlalu lebar di desktop, kontras rendah, atau terlalu banyak distraksi).
- **Viewport target**: Tentukan eksplisit apakah layar untuk **Desktop Web** (mis. 1440px), **Mobile App**, atau **Responsive Web**.

Jika tidak ada screenshot, tentukan langsung tujuan utama layar, tipe pengguna, dan 3 elemen terpenting yang harus langsung terlihat dalam 3 detik pertama.

### 2. Terjemahkan Kata Subjektif ke Spesifikasi UI/UX

Stitch menghasilkan desain generik bila diberi kata sifat kabur. Selalu konversi keinginan user ke parameter desain yang terukur:

| Ungkapan User | Terjemahan Konkret untuk Prompt Stitch |
| --- | --- |
| Kekinian / modern | Layout bersih dengan whitespace lega, sudut membulat halus (8-12px), elevasi lembut atau border tipis 1px, tipografi sans-serif tegas dengan skala kontras jelas |
| Tidak ribet / simpel | Satu fokus tugas utama per layar, hapus elemen dekoratif berlebih, kelompokkan aksi sekunder sebagai link teks halus, tampilkan hanya field esensial |
| Enak dilihat | Rasio kontras tinggi (WCAG AA), palet 1 warna aksen utama + netral tenang, jarak antar komponen konsisten (grid 8px), keseimbangan visual asimetris atau terpusat yang rapi |
| Mudah digunakan | Label field eksplisit di atas input (bukan placeholder saja), tombol CTA utama menonjol dan selebar kontainer form, urutan tab dan alur baca atas-ke-bawah yang jelas, ikon bantu (mis. toggle tampilkan password) |
| Profesional / enterprise | Kepadatan informasi terukur, latar belakang netral terang/gelap yang stabil, status badge semantik jelas, hindari gradasi mencolok atau ilustrasi kartun |

### 3. Kunci Arah Visual atau DESIGN.md

Jangan biarkan Stitch menebak gaya visual dari nol jika proyek sudah punya identitas:

- Jika proyek memakai design system tertentu (mis. Dasa UI, Material 3, atau panduan warna/font internal), masukkan token utama (warna primer, surface, radius, font, gaya tombol) secara ringkas ke prompt, atau minta user menempelkan `DESIGN.md` proyek.
- Jika proyek belum punya design system, tetapkan 1 arah visual yang konsisten (mis. "Clean Minimalist SaaS", "Editorial Neutral", atau "Dark Technical Workspace") lengkap dengan 1 warna primer, 1 warna latar, dan gaya tipografi.
- Kunci **bahasa label UI**: Tulis instruksi prompt dalam Bahasa Inggris agar Stitch paling patuh pada istilah UI/UX, tetapi nyatakan eksplisit bila seluruh teks di dalam layar harus memakai Bahasa Indonesia (atau bahasa target aplikasi).

### 4. Susun Master Prompt Siap Tempel

Berikan **satu Master Prompt utama** yang siap langsung disalin ke Google Stitch. Gunakan struktur Zoom-Out ke Zoom-In berikut:

```text
[Task & Context]
Redesign the attached [screen name] for a [web/mobile] [product type] used by [target users].

[Goal & UX Improvements]
Make the screen effortless to scan and complete in seconds by [2-3 specific UX fixes from audit].

[Must-Keep Functional Elements]
Preserve all existing functional elements from the reference image: [comma-separated list of fields, buttons, links, logos]. Do not drop or invent unrelated features.

[Layout & Visual Hierarchy]
- Viewport: [Desktop web 1440px / Mobile 390px].
- Structure: [e.g., Centered single-card layout max-width 420px on soft neutral canvas, OR balanced 2-column split layout].
- Top-to-bottom hierarchy: [1. Brand header, 2. Clear title & short subtitle, 3. Form inputs with top labels, 4. Full-width primary CTA, 5. Subtle secondary actions].

[Visual Direction & Components]
- Style: [e.g., Clean modern minimalist, high visual clarity, generous whitespace].
- Color & Surface: [Primary accent, neutral background, subtle 1px borders, soft shadow].
- Typography & Inputs: [Clean geometric sans-serif, clear input height 44-48px, visible focus ring, password visibility toggle].
- UI Language: Keep all visible UI text, labels, placeholders, and buttons in [Bahasa Indonesia / English].

[Constraints]
Avoid visual clutter, heavy gradients, unnecessary marketing banners, or cramped spacing.
```

### 5. Siapkan 2-3 Prompt Iterasi Mikro

Stitch bekerja paling stabil bila revisi dilakukan **satu perubahan spesifik per prompt**. Sertakan 2-3 contoh follow-up prompt siap pakai yang relevan dengan layar tersebut agar user tahu cara memoles hasil pertama tanpa merusak layout:

- **Iterasi layout atau kepadatan**: Misal mengatur ulang ruang kosong atau lebar kartu.
- **Iterasi hierarki atau komponen**: Misal memperjelas tombol CTA utama atau menambah toggle/ikon.
- **Iterasi tema atau state**: Misal membuat versi Dark Mode atau menampilkan state error validasi.

### 6. Handoff dan Konsistensi Multi-Layar

Setelah desain layar pertama disetujui di Stitch, ingatkan langkah lanjutan singkat bila relevan:

1. **Ekspor `DESIGN.md`**: Minta Stitch mengekstrak atau mengekspor `DESIGN.md` dari layar terbaik agar menjadi sumber kebenaran warna, tipografi, dan komponen untuk layar berikutnya maupun AI coding assistant.
2. **Replikasi ke layar lain**: Gunakan `DESIGN.md` tersebut di awal prompt layar berikutnya (mis. Register, Lupa Password, Dashboard) agar gaya tetap satu keluarga.
3. **Validasi WCAG & kompilasi token (`tool-radian-design`)**: Jalankan `radian-design lint DESIGN.md --fix` untuk memastikan kontras WCAG AA/AAA dan kalibrasi OKLCH, lalu `radian-design export DESIGN.md --target dasa-ui|tailwind|theme.css` agar token siap dipakai kode.
4. **Sinkronisasi ke proyek (`tool-radian-kit-use`) & pemetaan kode**: Bila proyek memakai `radian-kit`, jalankan `kit design sync` agar `DESIGN.md` dan `AGENTS.md` proyek terbarui. Unduh HTML/CSS dari Stitch hanya sebagai referensi struktur visual, lalu petakan ke komponen stack proyek (mis. Dasa UI / Django-Cotton / Tailwind / Flutter) tanpa menyalin mentah.

## Contoh Transformasi Prompt

**Permintaan mentah user (dengan screenshot halaman login lama):**
"Redesign halaman login ini supaya kekinian dan tidak ribet, enak dilihat dan mudah digunakan?"

**Output yang harus diberikan agen:**

1. **Mode disarankan**: Upload screenshot via **Start with your design** dan aktifkan **Stitch Agent**.
2. **Master Prompt siap tempel**:

```text
Redesign the attached login page for a modern desktop web application so it feels clean, welcoming, and effortless to use.

Must-keep functional elements:
Preserve the app logo, email/username input, password input, "Ingat saya" checkbox (if present in the reference), "Lupa password?" link, primary "Masuk" button, and any SSO or registration link shown in the original screenshot.

Layout & hierarchy:
- Desktop web viewport (1440px) with a calm, uncluttered neutral background.
- Centered login card (max-width 420px) with generous internal padding (32px) and clear visual separation from the background.
- Top-to-bottom order: compact brand logo, clear heading ("Masuk ke Akun Anda") with a 1-line subtitle, stacked form inputs with explicit labels above each field, inline password visibility toggle, "Lupa password?" aligned cleanly on the password label row, full-width primary CTA button, and subtle footer link for account registration.

Visual direction:
- Modern minimalist aesthetic with generous whitespace, soft 12px card radius, subtle 1px border, and crisp contrast (WCAG AA).
- Use one confident primary brand color for the main CTA and focus rings; keep secondary actions muted.
- Comfortable 44px input and button height for easy clicking.
- Keep all visible UI labels, headings, placeholders, and buttons in Bahasa Indonesia.

Constraints:
Avoid heavy gradients, stock photo clutter, cramped spacing, or floating placeholder-only inputs.
```

3. **Contoh Prompt Iterasi Mikro (pilih satu per giliran di Stitch)**:

- `Change the layout into a balanced 2-column split screen: keep the clean login form on the left (45% width) and add a calm, minimalist brand visual panel on the right (55% width).`
- `Increase vertical spacing between input fields and make the primary "Masuk" button slightly taller (48px) with stronger contrast.`
- `Show an inline validation error state below the password input in Bahasa Indonesia without changing the overall layout.`

## Hal yang Harus Dihindari (Gotchas)

- **Menggabungkan banyak revisi dalam satu prompt iterasi**: Mencampur perubahan struktur grid, palet warna, dan penambahan fitur baru sekaligus sering membuat Stitch mereset bagian yang sudah bagus. Pecah jadi satu fokus per prompt.
- **Lupa mencantumkan elemen wajib dari screenshot**: Saat diminta "buat lebih simpel", Stitch cenderung menghapus link sekunder, checkbox, atau tombol SSO. Selalu tulis daftar elemen yang wajib dipertahankan.
- **Membiarkan bahasa UI tidak terkunci**: Prompt berbahasa Inggris tanpa aturan bahasa UI akan mengubah seluruh label aplikasi Indonesia menjadi Bahasa Inggris. Selalu sebutkan bahasa teks UI secara eksplisit.
- **Menggunakan kata sifat abstrak tanpa patokan visual**: Kata seperti "elegan", "kekinian", atau "bagus" selalu diterjemahkan ke ukuran, jarak, kontras, dan struktur komponen.
- **Lupa menyimpan checkpoint sebelum eksperimen besar**: Ingatkan user untuk menyimpan screenshot atau memakai cabang terpisah di Stitch sebelum mencoba variasi layout yang drastis.
