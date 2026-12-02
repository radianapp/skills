---
name: tool-figcraft
description: >-
  Pakai aplikasi desain FigCraft lewat server MCP-nya untuk membuat dan
  merevisi layar, wireframe, komponen, style, dan prototipe langsung di
  jendela FigCraft: alur spesifikasi ke gambar, aturan auto layout, daftar
  tool (create_node, batch, screenshot, save_file, export), verifikasi lewat
  screenshot, simpan dan ekspor, serta batas keamanan (port kontrol lokal,
  read/write root, tanpa rahasia di teks desain). Pakai saat user minta
  gambar wireframe atau mockup di FigCraft, menyambungkan FigCraft ke agen
  AI, atau mengubah spesifikasi layar menjadi desain visual. Spesifikasi
  tetap di design-wireframe-spec; FigCraft hanya hasil turunannya. Bila tool
  mcp figcraft tidak tersedia, jelaskan cara menyambung, jangan berpura-pura
  sudah menggambar.
metadata:
  version: "1.1.0"
  status: active
  domain: tool
  type: tool
  phase: design
  roles: "designer, developer, product-owner"
  tags: "figcraft, mcp, wireframe, mockup, auto-layout, design-tool"
  inputs: "spesifikasi layar (design-wireframe-spec) atau deskripsi layar; FigCraft terbuka dengan port kontrol; server MCP figcraft terhubung"
  outputs: "desain di dokumen .figcraft, ekspor PNG/SVG/PDF, catatan berkas dan id node untuk ditautkan ke spesifikasi"
  requires: "design-wireframe-spec"
  next: "dev-ai-assisted-workflow"
  dependencies: "design-wireframe-spec; aplikasi FigCraft desktop dengan server MCP (figcraft-cli mcp)"
  limitations: "Butuh aplikasi FigCraft terpasang dan berjalan di komputer user; nama tool dan perintah bergantung versi FigCraft; hasil visual perlu ditinjau manusia"
  example: "Gambarkan wireframe layar login di FigCraft dari spesifikasi docs/wireframe/login.md"
  last-reviewed: "2026-11-28"
---

# FigCraft lewat MCP

FigCraft adalah aplikasi desain desktop. Semua menu dan pintasannya adalah perintah bernama
yang bisa dijalankan program, dan ia punya server MCP bawaan, sehingga agen bisa membaca dan
mengubah desain di jendela yang sedang terbuka lalu melihat hasilnya lewat screenshot.

**Peran:** spesifikasi layar (`design-wireframe-spec`) adalah sumber kebenaran: ia ikut git,
bisa direview, dan terbaca semua agen. Desain di FigCraft adalah hasil turunan untuk dilihat
dan dipresentasikan. Bila keduanya berbeda, spesifikasi yang menang; ubah spesifikasi dulu,
lalu gambar ulang.

## 1. Cek sambungan dulu

1. Cari tool server `figcraft` (di Claude Code namanya `mcp__figcraft__...`: `list_commands`,
   `run_command`, `batch`, `create_node`, `screenshot`, dan seterusnya).
2. Ada: panggil `inspect_ui` atau `inspect_document` untuk memastikan aplikasi benar-benar
   merespons dan melihat dokumen yang terbuka.
3. Tidak ada, atau gagal terhubung: **berhenti dan jelaskan cara menyambung**
   (`references/sambungan.md`). Jangan menulis seolah-olah desain sudah dibuat, dan jangan
   mengarang hasil tool.

Alasan: server `--attach` hanya bisa menempel pada aplikasi yang dibuka dengan port kontrol,
dan klien baru melihat tool setelah terhubung. Pesan galat yang jujur menghemat waktu user.

## 2. Alur: spesifikasi ke gambar

1. **Baca spesifikasi** layar atau alur. Tanpa spesifikasi, usulkan membuatnya dulu
   (`design-wireframe-spec`) kecuali permintaannya hanya eksplorasi cepat.
2. **Tetapkan wadah:** dokumen dan halaman mana, ukuran frame perangkat, apakah berkas baru
   (butuh path simpan) atau yang sudah terbuka. Jangan menimpa berkas user tanpa persetujuan.
3. **Pilih tingkat gaya:** default-nya wireframe tingkat rendah (abu-abu, satu font, label asli
   bukan lorem ipsum, komponen bernama sama dengan design system proyek). Bila user meminta
   tampilan sesuai design system ("pakai Dasa UI", "on-brand", "hi-fi"), atau `AGENTS.md`
   proyek menetapkan satu, pakai **mode on-brand**: baca skill stack-nya (mis. `stack-dasa-ui`)
   dan ikuti `references/gaya-design-system.md` sebelum menggambar. Jangan menebak token;
   tanya bila design system proyek tidak jelas.
4. **Satu frame per state:** gambar keempat state wajib (empty, loading, error, success)
   sebagai frame terpisah yang diberi nama `Layar / state`, sejajar di halaman.
5. **Bangun dengan `batch`:** satu langkah undo per layar, memakai `as` dan `$ref` agar anak
   menunjuk induk yang baru dibuat. Contoh dan kelompok perintah: `references/perintah-dan-contoh.md`.
6. **Verifikasi:** `screenshot` untuk melihat hasil, `inspect_document` atau `get_node` untuk
   membaca ukuran dan layout. Perbaiki sampai sesuai spesifikasi. Jangan menyatakan selesai
   sebelum melihat screenshot sendiri.
7. **Simpan:** auto-save FigCraft biasanya mati, jadi desain hanya ada di memori sampai
   `save_file` dipanggil dengan path absolut (usulkan folder proyek seperti `docs/desain/`
   agar ikut git). Ekspor PNG atau PDF bila diminta.
8. **Tautkan balik ke spesifikasi:** tulis path berkas `.figcraft`, nama frame, dan hasil
   ekspor di bagian "Jembatan desain" pada spesifikasi layar.

## 3. Aturan layout

- 1 unit = 1 px pada zoom 100%; x ke kanan, y ke bawah. `x`/`y` relatif terhadap induk;
  tanpa induk berarti koordinat halaman.
- Anak dari frame auto layout diposisikan oleh layout. Atur `layout`, `gap`, `padding`,
  `mainAlign`, `crossAlign`, `sizingH`/`sizingV` (`fixed`, `hug`, `fill`), bukan `x`/`y`.
  Mengatur posisi manual di auto layout membuat layer menumpuk.
- Warna `#RRGGBB` atau `#RRGGBBAA`. Nama layer bermakna (`Tombol / Kirim`), bukan `Frame 12`.
- Perintah yang gagal tidak mengubah dokumen; perubahan yang berhasil bisa di-`undo`.
- Properti tidak dikenal menghasilkan galat "Unknown keys": cek nama dengan `list_commands`
  (filter `node`, `layout`, `style`, `component`, `variable`, `proto`) sebelum menebak.

## 4. Tool utama

| Tool | Fungsi |
|---|---|
| `list_commands`, `run_command` | Cari dan jalankan perintah (sekitar 645) dengan parameter JSON |
| `batch` | Banyak perintah sebagai satu langkah undo; `$ref`, `onError: abort` atau `continue` |
| `create_node`, `set_properties` | Buat layer; ubah fill, stroke, radius, layout, font |
| `inspect_document`, `get_node`, `select` | Baca struktur; pilih layer |
| `screenshot` | Render halaman atau layer menjadi PNG untuk diperiksa |
| `export`, `save_file`, `open_file` | Ekspor; simpan; buka berkas |
| `undo`, `redo` | Batalkan atau ulangi |
| `pointer`, `key`, `type_text` | Meniru input pengguna; pakai hanya bila perintah bernama tidak ada |
| `wait_for_changes` | Menunggu komentar baru (alur revisi dari komentar) |

Utamakan perintah bernama dan `batch` daripada `pointer`/`key`: lebih tepat, bisa diulang,
dan tidak bergantung posisi jendela.

## 4a. Revisi dari komentar

FigCraft membaca komentar pada desain (`figcraft://comments`). Alurnya: daftar komentar yang
masih terbuka, perbaiki satu per satu, balas, tandai selesai, lalu screenshot ulang. Jangan
menandai selesai komentar yang belum benar-benar teratasi.

## 5. Keamanan dan batas

- Port kontrol hanya mendengarkan `127.0.0.1`, tapi program lain dengan akun yang sama bisa
  memakainya. Sarankan menutup FigCraft saat tidak dipakai bersama agen.
- Aplikasi bisa dibatasi folder baca/tulisnya (`--automation-read-root`,
  `--automation-write-root`, atau `-ReadRoot`/`-WriteRoot` di skrip peluncur). Sarankan itu
  bila user belum memakainya; jangan menulis ke luar folder proyek.
- Jangan memasukkan rahasia (token, kata sandi, data pribadi nyata) ke teks desain. Pakai data
  contoh, dan jangan mengulang nilai rahasia dari user di balasan (sebut "token yang kamu berikan");
  sarankan merotasinya bila sudah tertempel di tempat yang tidak aman. Jangan membagikan tautan sesi kolaborasi (`figcraft://join?...`) untuk desain rahasia.
- Impor `.fig` dan `.sketch` hanya "sebisanya" dan ekspor `.fig` eksperimental; sebutkan
  bagian yang tidak terimpor dan jangan menjanjikan hasil sama persis.
- Tanyakan sebelum menghapus halaman atau banyak layer, menimpa berkas, atau memakai
  `pointer`/`key` pada dialog yang tidak dikenal.

## 6. Hasil yang diharapkan

- Frame per state dan per ukuran perangkat, bernama jelas, sesuai spesifikasi.
- Berkas `.figcraft` tersimpan di folder proyek dan tercatat di spesifikasi.
- Ringkasan singkat ke user: apa yang digambar, apa yang berbeda dari spesifikasi (bila ada),
  dan pertanyaan terbuka. Tanpa mengulang isi layar.

## Pemecahan masalah singkat

| Gejala | Tindakan |
|---|---|
| Server `figcraft` gagal terhubung | FigCraft belum dibuka dengan port kontrol; buka ulang dengan `--control <port>` lalu sambungkan ulang |
| Tool tidak muncul di sesi berjalan | Hubungkan ulang server MCP atau mulai sesi baru |
| Teks memakai font lain | Font belum terpasang; periksa `warnings` pada hasil dan sebutkan font pengganti |
| Layer menumpuk | Hapus `x`/`y` pada anak auto layout; atur `gap`, `padding`, `sizing` |

Detail lengkap dan penyambungan per klien: `references/sambungan.md`,
`references/perintah-dan-contoh.md`.
