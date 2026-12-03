---
name: stack-docker
source_hash: 21763795a2ee
generated: 2026-12-03
model: "default CLI"
---

## Singkatnya
Skill ini adalah panduan untuk "mengemas" aplikasi ke dalam kontainer (paket siap jalan) dengan cara yang aman, kecil, dan rapi. Fokus utamanya: tidak ada kata sandi atau kunci rahasia yang ikut terbawa di dalam paket.

## Untuk apa
Bayangkan kontainer seperti kotak bekal. Isinya aplikasi beserta semua yang dibutuhkan agar bisa jalan di komputer mana pun. Docker adalah alat untuk membuat kotak itu.

Kotak yang dibuat asal-asalan bisa berbahaya. Kata sandi bisa ikut masuk dan terbaca orang lain. Ukurannya juga bisa membengkak dan lambat dibuat.

Skill ini memberi aturan agar kotak itu:
- tidak membawa rahasia;
- berjalan dengan hak akses terbatas, bukan hak penuh;
- kecil dan cepat dibuat;
- punya pemeriksaan otomatis apakah aplikasinya masih sehat.

## Dipakai di mana
Dipakai pada proyek yang aplikasinya dijalankan dalam kontainer. Skill ini membantu saat:
- membuat atau memeriksa berkas resep kontainer (Dockerfile) dan berkas penata beberapa kontainer sekaligus (compose);
- kemasan aplikasi terlalu besar atau lambat dibuat;
- ada permintaan seperti "kontainerkan aplikasi ini";
- menyiapkan lingkungan kerja programmer di komputer sendiri.

## Siapa yang memakai
Terutama programmer (developer) dan petugas yang mengurus server (devops). Staf dan manajer tidak menjalankannya sendiri. Mereka cukup tahu bahwa ada pegangan yang menjaga keamanan aplikasi.

## Contoh kasus
Dimas adalah programmer di sebuah tim. Ia diminta mengemas aplikasi data pelanggan agar bisa dipasang di server kantor.

Ia meminta asisten AI membuat kemasannya memakai skill ini. Asisten membuat resep kemasan bertahap, sehingga alat bantu pembuatan tidak ikut terbawa. Berkas kata sandi dikecualikan dari kemasan. Aplikasi dijalankan dengan akun terbatas.

Asisten lalu mengecek bahwa tidak ada rahasia yang tertinggal dan memindai kemasan untuk mencari celah keamanan. Perintah yang belum sempat dijalankan dicatat sebagai "belum diperiksa".

Hasilnya: kemasan lebih kecil, aman dibagikan, dan tim tahu persis apa yang sudah dan belum diuji.

## Mengapa perlu
Satu kata sandi yang ikut terbawa bisa terbaca siapa pun yang menerima kemasan. Menghapusnya belakangan pun tidak cukup, karena jejaknya tetap tersimpan di lapisan kemasan sebelumnya.

Dengan panduan ini, kesalahan umum dicegah sejak awal. Kemasan juga lebih kecil dan lebih cepat dibuat ulang.

## Bekerja bersama skill lain
- **ops-ci-cd**: langkah berikutnya, yaitu membuat proses otomatis untuk membangun dan menguji kemasan.
- **ops-deploy-vps**: langkah berikutnya, yaitu memasang aplikasi ke server. Skill ini juga dipakai bila server tidak memakai kontainer.
- **sec-baseline**: langkah berikutnya, yaitu pemeriksaan keamanan dasar yang lebih luas.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Kode aplikasi beserta daftar kebutuhannya.
- Berkas resep kontainer atau compose yang sudah ada, bila ada.
- Docker (alat pembuat kontainer) di komputer, agar hasilnya bisa diuji.

**Yang didapat**
- Berkas resep kontainer (Dockerfile) yang aman.
- Berkas daftar pengecualian, supaya berkas rahasia tidak ikut masuk.
- Berkas penata beberapa kontainer sekaligus (compose).
- Catatan keamanan dan perintah pemeriksaan.
- Laporan singkat: apa yang sudah diperiksa dan apa yang belum.

## Tips dan batasan
- Skill ini hanya cocok bila proyek memang memakai kontainer. Untuk server tanpa kontainer, pakai ops-deploy-vps.
- Tidak cocok untuk mengatur kontainer dalam skala besar (Kubernetes). Registri privat juga tidak dibahas.
- Nomor versi di contoh perlu dicek ulang ke versi resmi terbaru sebelum dipakai.
- Statusnya masih draf. Skill ini belum diuji bersama asisten AI sungguhan, jadi hasilnya sebaiknya ditinjau manusia.
