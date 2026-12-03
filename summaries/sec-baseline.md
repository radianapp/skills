---
name: sec-baseline
source_hash: e6ec5efcd4be
generated: 2026-12-02
model: "default CLI"
---

## Singkatnya
Skill ini adalah daftar pegangan keamanan untuk aplikasi web dan layanan data. Dipakai saat merancang fitur atau memeriksa kode, supaya data pengguna tidak bocor, dicuri, atau disalahgunakan.

## Untuk apa
Skill ini membantu memastikan aplikasi tidak mudah dibobol. Isinya 14 area yang diperiksa satu per satu. Contohnya:
- Siapa boleh melihat data siapa.
- Apakah kata sandi dan kunci rahasia tersimpan dengan aman.
- Apakah ada celah di formulir, unggah berkas, atau unduh berkas.
- Apakah login dijaga dari tebakan berulang.
- Apakah kejadian mencurigakan dicatat dan memicu peringatan.
- Apakah fitur kecerdasan buatan (AI) bisa disuruh melakukan hal yang tidak semestinya.

Acuannya adalah standar keamanan internasional yang umum dipakai (OWASP). Skill ini punya dua mode: membantu mendesain fitur yang aman, dan memeriksa (me-review) kode yang sudah ada.

## Dipakai di mana
- Saat merancang fitur yang menyimpan data sensitif atau data pribadi.
- Saat membuat pintu masuk data baru (endpoint, yaitu alamat layanan yang bisa dipanggil aplikasi lain).
- Saat memeriksa keamanan kode yang sudah ditulis.
- Sebelum aplikasi dirilis.

## Siapa yang memakai
Pemakai langsungnya adalah pengembang (developer), perancang sistem (architect), dan penguji (QA). Staf dan manajer tidak perlu menjalankannya. Mereka menerima hasilnya berupa daftar temuan yang jelas, dengan tingkat keparahan dan saran perbaikan.

## Contoh kasus
Tim HR akan merilis fitur unduh dokumen karyawan. Seorang penguji meminta skill ini memeriksa fitur itu.

Penguji menelusuri jalur datanya. Ia menemukan satu masalah: alamat unduhan memuat nomor dokumen, dan sistem tidak mengecek apakah dokumen itu milik orang yang meminta. Siapa pun yang login bisa mengganti nomor dan mengunduh slip gaji orang lain.

Skill menggolongkan temuan ini sebagai **Kritis**, karena data bocor antar pengguna. Perbaikannya: sistem harus memastikan dokumen itu milik si peminta sebelum diberikan. Fitur ditahan sampai diperbaiki, lalu dirilis dengan aman.

## Mengapa perlu
- Kebocoran data pribadi bisa merugikan karyawan dan pelanggan, dan merusak nama baik organisasi.
- Celah paling umum sering baru ketahuan setelah ada kejadian. Skill ini mengajak memeriksanya lebih awal.
- Hasil pemeriksaan selalu berbentuk tabel yang sama: lokasi, masalah, tingkat keparahan, dan perbaikan. Jadi mudah dipahami dan ditindaklanjuti.
- Skill ini jujur soal cakupan. Ia tidak menyatakan "aman" untuk bagian yang tidak diperiksa.

## Bekerja bersama skill lain
- **arch-design**: untuk fitur berisiko tinggi seperti pembayaran atau data pribadi dalam jumlah besar, risiko dan cara penyalahgunaan dicatat dulu di dokumen desain.
- **qa-quality-gate**: langkah sesudahnya, yaitu pemeriksaan kelayakan sebelum rilis.
- **qa-uat-release**: skala tingkat keparahan temuan sama dengan skala di uji penerimaan pengguna.
- **ops-deploy-vps**: menangani pengamanan server. Skill ini tidak membahasnya.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Rancangan fitur atau kode yang akan diperiksa.
- Batas pemeriksaan: bagian mana yang dicek.
- Aturan keamanan khusus organisasi, bila ada. Aturan itu diutamakan jika lebih ketat.

**Yang didapat**
- Keputusan desain yang lebih aman.
- Tabel temuan, diurutkan dari yang paling parah: Kritis, Tinggi, Sedang, Rendah.
- Catatan tentang bagian yang diperiksa dan yang dilewati.

## Tips dan batasan
- Skill ini **bukan pengganti audit keamanan profesional** atau pemodelan ancaman secara formal.
- Skill ini tidak cocok untuk mengamankan server. Untuk itu pakai ops-deploy-vps.
- Contohnya memakai Python dan Django. Keamanan aplikasi ponsel dan infrastruktur tidak dibahas mendalam.
- Saat diminta memeriksa, skill ini hanya melaporkan temuan. Kode tidak diubah kecuali diminta.
