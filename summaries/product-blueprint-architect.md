---
name: product-blueprint-architect
source_hash: 1b5eeb095301
generated: 2026-12-10
model: "claude-sonnet-5-5"
---

## Singkatnya
Skill ini membantu mengubah ide aplikasi, produk, atau layanan yang masih mentah menjadi satu paket dokumen rancangan yang rapi. Ide diuji dan dikritik jujur lebih dulu, baru dituliskan.

## Untuk apa
Banyak ide bagus gagal karena masalahnya baru ketahuan setelah banyak waktu terpakai. Misalnya soal biaya, aturan hukum, atau tim yang terlalu kecil.

Skill ini mencegah hal itu. Ia bertanya dulu, lalu menguji ide, lalu menyusun dokumen.

Hasil akhirnya satu berkas ZIP berisi rancangan lengkap. Isinya ringkasan, visi, kebutuhan produk, cerita pengguna, keputusan teknis, sketsa layar, desain data, rencana uji coba, rencana peluncuran, dan aspek hukum.

## Dipakai di mana
- Saat ide masih di kepala dan belum ada dokumen apa pun.
- Saat Anda ingin ide atau rancangan yang sudah ada dikritik dengan jujur.
- Saat Anda butuh paket rancangan lengkap sebelum pekerjaan pembuatan dimulai.

## Siapa yang memakai
- Manajer produk dan analis bisnis.
- Perancang sistem (arsitek).
- Pemilik ide atau calon pemakai yang ingin rancangan dibuat dari nol.
- Agen AI lain yang meminta rancangan produk.

## Contoh kasus
Seorang pemilik usaha punya ide aplikasi pelacak harga tanah per kecamatan. Timnya hanya dua orang.

Skill mulai dengan satu sampai tiga pertanyaan tajam. Siapa yang akan membayar? Berapa banyak pengguna dalam setahun? Data apa yang sensitif?

Jawabannya dirangkum dalam ringkasan awal, lalu pemilik usaha mengoreksinya.

Setelah itu skill menguji ide secara jujur. Ia memeriksa apakah bisnisnya masuk akal, apakah ada masalah hukum, dan apakah biayanya sanggup ditanggung dua orang. Tiap temuan disertai dampak dan saran perbaikan.

Pemilik usaha memilih lanjut dengan lingkup yang dipotong. Skill lalu menyusun dokumen satu per satu, memeriksa agar semuanya sejalan, dan menyerahkan satu ZIP.

## Mengapa perlu
- Ide diuji sebelum ditulis, sehingga dokumen tidak hanya merapikan anggapan yang keliru.
- Anda diberi satu rekomendasi yang jelas dan alasannya, bukan daftar pilihan yang membingungkan.
- Angka pasar atau biaya yang tidak Anda berikan tidak dikarang. Angka itu ditandai sebagai perkiraan, lengkap dengan cara memeriksanya.
- Setiap keputusan dicatat sekali, dan perubahan otomatis diikuti di semua dokumen.

## Bekerja bersama skill lain
- **doc-html-render** (opsional): mengubah dokumen menjadi halaman yang enak dibaca di browser.
- **product-prd**: memperdalam dokumen kebutuhan produk.
- **product-user-story**: memperdalam cerita pengguna.
- **arch-adr**: memperdalam catatan keputusan teknis.
- **arch-design**: memperdalam rancangan sistem dan data.
- **design-wireframe-spec**: memperdalam rancangan layar.
- **qa-uat-release**, **ops-deploy-vps**, dan **sec-baseline**: memperdalam rencana uji coba, peluncuran, dan keamanan.
- **tool-rakit-new-task**: memindahkan hasil rancangan ke daftar pekerjaan bila proyek memakai RAKIT.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Ide produk, dalam bentuk apa pun.
- Siapa target penggunanya.
- Batasan tim, waktu, dan biaya.
- Keputusan yang sudah Anda ambil.

**Yang didapat**
- Satu berkas ZIP berisi folder rancangan lengkap.
- Dokumen dalam bentuk teks dan tampilan web, serta diagram alur interaktif bila perlu.
- Ringkasan keputusan dan daftar hal yang masih berupa perkiraan.
- Penilaian akhir: layak, layak dengan syarat, atau perlu ganti arah.

## Tips dan batasan
- Jawab pertanyaan awal dengan jujur. Kualitas seluruh paket bergantung pada jawaban itu.
- Siap mendengar kritik. Bila ide dinilai tidak layak, skill akan mengatakannya terus terang dan menawarkan jalan lain.
- Hasilnya rancangan tingkat konsep, bukan desain final tiap fitur. Skill ini tidak menulis program dan tidak mengambil keputusan atas nama Anda.
- Tidak cocok bila masalahnya sudah jelas dan Anda hanya butuh satu dokumen kebutuhan produk, satu keputusan teknis, atau rancangan satu fitur. Untuk itu pakai skill yang lebih khusus.
