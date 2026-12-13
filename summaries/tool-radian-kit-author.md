---
name: tool-radian-kit-author
source_hash: a68c8805238b
generated: 2026-12-13
model: "claude-haiku-5-5"
---

## Singkatnya
Skill ini membantu membuat "paket siap pasang" untuk radian-kit, yaitu halaman, fitur, atau kerangka proyek yang bisa dipakai ulang di banyak aplikasi. Skill ini juga memeriksa paket itu agar aman dan sesuai aturan.

## Untuk apa
Tim sering membuat halaman atau fitur yang sama berulang kali. Skill ini membantu mengubah hasil kerja itu menjadi komponen yang bisa dipasang lagi di proyek lain. Ada beberapa jenis:

- **Kerangka proyek baru** (disebut *template*): dipakai sekali di awal proyek.
- **Fitur backend yang stabil** (disebut *package*): bisa diperbarui dari satu tempat.
- **Halaman atau tampilan** (disebut *ui-copy*): disalin ke proyek, lalu boleh diubah bebas.
- **Perintah harian atau fungsi kecil** (*command* atau *utility*).

Skill ini juga membuat lembar identitas komponen (berkas `kit-object.yaml`). Lembar ini berisi judul, ringkasan, syarat, dan cara pasang. Pemasangan dibuat satu klik dengan nilai default.

## Dipakai di mana
Skill ini dipakai di proyek yang memakai radian-kit. Komponen bisa disimpan di tiga tempat: `@local` (milik sendiri), `@official` (resmi), atau `@community` (bersama). Stack yang didukung adalah Django, FastAPI, Flutter, Next.js/React, dan Laravel.

## Siapa yang memakai
- **Arsitek** yang menentukan bentuk dan aturan komponen.
- **Developer** yang membuat dan memeriksa komponen.

Staf non-teknis biasanya tidak menjalankan skill ini sendiri. Mereka bisa meminta developer membuatnya, lalu memakai komponen yang sudah jadi.

## Contoh kasus
Ibu Sari, pengelola sebuah aplikasi internal, ingin halaman Pengaturan yang berisi profil, tema tampilan, dan informasi aplikasi. Halaman ini dibutuhkan di tiga proyek lain. Developer memakai skill ini untuk membuat komponen bernama `settings-hub` di workspace `@local`. Skill menghasilkan folder berisi lembar identitas dan berkas tampilan. Hasilnya, halaman bisa dipasang di proyek lain tanpa menulis ulang dari nol.

## Mengapa perlu
Tanpa aturan yang jelas, setiap tim membuat komponen dengan cara berbeda. Hasilnya sulit dipakai ulang dan rawan salah. Skill ini memberi satu format yang sama. Format itu juga memeriksa hal-hal penting, seperti tidak ada kunci rahasia tertulis di dalam berkas dan tidak ada perintah yang jalan otomatis.

## Bekerja bersama skill lain
Berdiri sendiri. Skill ini tidak merujuk skill lain. Ia memakai alat pendukung, yaitu radian-kit CLI (untuk memeriksa berkas) dan Copier (untuk membuat kerangka proyek).

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Stack yang dipakai, misalnya Django atau Flutter.
- Jenis komponen, misalnya halaman atau kerangka proyek.
- Nama singkat komponen, misalnya `settings-hub`.
- Tujuan atau halaman yang ingin dijadikan komponen.
- Tempat penyimpanan: `@local` atau `@official`.

**Yang didapat**
- Folder komponen berisi lembar identitas (`kit-object.yaml`) versi 1.1.
- Berkas salinan tampilan, atau kerangka proyek beserta pengaturannya.
- Titik sambung kosong (disebut *Isolated Registry*) agar komponen bisa tersambung ke proyek tanpa mengubah file inti.
- Hasil pemeriksaan keamanan dan kelengkapan.

## Tips dan batasan
- **Pilih jenis yang tepat.** Halaman yang sering diubah tampilannya sebaiknya berjenis salinan (*ui-copy*), bukan *package*. Dengan begitu, developer bebas mengubahnya di proyeknya.
- **Tidak cocok untuk fitur biasa.** Jika fitur hanya dibuat untuk satu proyek dan tidak memakai format radian-kit, skill ini tidak perlu dipakai.
- **Tidak mengubah data otomatis.** Skill tidak menjalankan perubahan struktur database secara diam-diam. Perintahnya dicantumkan di petunjuk pemakaian agar developer menjalankannya sendiri.
- **Bukan audit keamanan resmi.** Pemeriksaan di skill ini membantu, tetapi tidak menggantikan audit keamanan profesional.
