---
name: stack-blades
source_hash: dad8a0b3ae74
generated: 2026-12-02
model: "default CLI"
---

## Singkatnya
Skill ini adalah panduan memakai Blades, kerangka tampilan (CSS) yang membuat halaman web rapi dan nyaman dipakai. Blades melanjutkan PicoCSS dan menambah komponen modern, misalnya jendela pop-up dan kolom isian dengan label melayang, tanpa banyak program tambahan.

## Untuk apa
Skill ini membantu tim memilih, memasang, dan merawat Blades di proyek web. Isinya:
- Berkas Blades mana yang dipakai.
- Cara mengunci versi supaya tampilan tidak berubah sendiri.
- Cara berpindah dari PicoCSS yang lama.
- Cara mengatur warna agar tetap enak dilihat di mode terang dan mode gelap.
- Daftar jebakan yang sudah ditemukan lewat uji coba.

## Dipakai di mana
Skill ini dipakai pada proyek web berbasis Django yang halamannya disusun di sisi server dan memakai HTMX. Ia berguna saat tim:
- sedang mencari pengganti PicoCSS;
- ingin memigrasikan halaman lama berbasis Pico;
- butuh jendela pop-up, menu turun, atau label melayang tanpa JavaScript.

## Siapa yang memakai
Pemakainya developer dan desainer. Manajer atau staf cukup memahami garis besarnya untuk ikut memutuskan apakah Blades layak dipakai.

## Contoh kasus
Sinta adalah developer di sebuah tim kecil. Aplikasi internal timnya masih memakai PicoCSS, yang sudah tidak diperbarui lagi. Tombol-tombol pop-up di aplikasi itu bergantung pada program tambahan yang ribet.

Sinta meminta agen AI memakai skill ini. Agen memilih satu nama paket Blades dan mengunci versi penuhnya (3.1.4). Agen lalu mengganti berkas lama dengan berkas Blades. Pop-up dibuat dengan fitur bawaan browser, tanpa program tambahan. Agen juga mengatur warna supaya tidak rusak di mode gelap, dan mengingatkan bahwa browser lama mungkin tidak mendukung fitur ini.

Hasilnya, tampilan tetap sama, kode lebih sederhana, dan ada catatan keputusan yang jelas untuk tim.

## Mengapa perlu
PicoCSS sudah berhenti dikembangkan. Blades adalah penerusnya, tetapi masih sangat muda. Rilis utamanya berganti dalam hitungan bulan, dan nama paketnya sedang berpindah pemilik. Tanpa panduan, tim bisa kena kejutan: tampilan berubah sendiri saat versi bergeser, warna kacau di mode gelap, atau tombol tidak berfungsi di browser lama. Skill ini mencatat risiko itu beserta cara menghindarinya, termasuk rencana keluar bila Blades suatu saat berhenti dikembangkan.

## Bekerja bersama skill lain
- **stack-picocss**: dasar PicoCSS (susunan halaman, formulir), karena Blades mewarisinya.
- **stack-htmx**: langkah berikutnya, untuk membuat halaman terasa hidup tanpa memuat ulang seluruhnya.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Berkas halaman (template HTML) dan CSS proyek, yang memakai Pico atau belum memakai kerangka CSS.
- Daftar browser yang harus didukung.

**Yang didapat**
- Halaman dengan susunan yang rapi, memakai Blades.
- Pengaturan CSS dan versi yang terkunci.
- Rencana migrasi dari Pico.
- Daftar periksa (checklist) untuk memastikan semuanya beres.

## Tips dan batasan
- Proyek yang sudah stabil dengan Pico dan tidak butuh fitur baru boleh tetap memakai Pico. Skill ini tidak wajib dipakai di sana.
- Bagi proyek jangka panjang, periksa dulu apakah Blades masih aktif dirawat. Tulis juga rencana keluarnya.
- Fitur eksperimental ("ninja") sebaiknya dihindari kecuali benar-benar perlu. Bagian lain, seperti garis waktu, blok kode, dan ikon, belum diuji di skill ini.
- Skill ini tidak cocok untuk proyek yang memakai kerangka tampilan lain atau yang harus mendukung browser sangat lama tanpa cadangan.
