---
name: doc-workflow
source_hash: f57475917d46
generated: 2026-12-06
model: "claude-sonnet-5-5"
---

## Singkatnya
Skill ini mengubah keluhan, ide, atau saran yang masih mentah menjadi satu laporan rapi. Isinya menjelaskan bagaimana alur kerja berjalan sekarang dan apa yang sebaiknya diubah.

## Untuk apa
Masukan dari pengguna sering berantakan. Bentuknya bisa tangkapan layar, keluhan singkat, atau ide yang belum matang.

Skill ini merapikannya. Hasilnya laporan yang menjawab lima hal:
- Apa masalahnya?
- Bagaimana alur kerja berjalan sekarang?
- Mengapa masalah itu muncul?
- Apa saran perbaikannya?
- Apa yang belum diketahui?

Skill ini mengikuti alur dari awal sampai akhir, lintas beberapa halaman atau bagian aplikasi. Skill ini tidak hanya melihat satu layar.

## Dipakai di mana
- Saat ada tangkapan layar masalah yang perlu dicatat dan dianalisis.
- Saat ada ide atau saran perbaikan proses yang perlu ditulis resmi.
- Saat tim ingin memeriksa seluruh alur kerja sebuah aplikasi.

Hasilnya satu halaman web yang bisa dibuka di peramban (browser). Halaman itu punya daftar isi di samping, pilihan tampilan terang atau gelap, dan tombol cetak. Naskah sumbernya disimpan di folder dokumen proyek.

## Siapa yang memakai
Penulis dokumen, analis bisnis, manajer produk, penguji (QA), dan agen AI utama yang mengoordinasi pekerjaan. Pembaca hasilnya bisa siapa saja, termasuk manajer yang bukan ahli teknis.

## Contoh kasus
Sari adalah staf SDM. Ia mengeluh bahwa pengajuan cuti sering "menggantung" dan atasan tidak tahu ada pengajuan baru. Ia menempelkan tangkapan layar halaman persetujuan dan meminta masalah ini dicatat.

Skill ini membaca keluhan dan gambarnya. Lalu skill ini menelusuri kode aplikasi untuk melihat apa yang terjadi setelah tombol "Ajukan" ditekan. Skill ini menggambar alur yang berjalan sekarang. Skill ini juga menandai mana yang sudah terbukti di kode dan mana yang baru dugaan.

Hasilnya satu laporan dengan ringkasan, diagram alur, penyebab masalah, dan beberapa opsi perbaikan. Setiap opsi dilengkapi dampak dan tingkat risikonya. Manajer bisa langsung memilih opsi. Bagian yang belum jelas masuk daftar pertanyaan terbuka.

## Mengapa perlu
- Keluhan jadi punya bukti, karena setiap klaim fakta dikaitkan dengan bagian kode tertentu.
- Fakta, dugaan, dan usulan dipisahkan tegas, jadi tidak ada tebakan yang tampil seperti kepastian.
- Keputusan lebih cepat karena ringkasan dan rekomendasi ada di bagian awal.
- Bahasanya mudah dipahami non-teknis, tetapi tim teknis tetap mendapat nama berkas untuk ditindaklanjuti.
- Skill ini hanya menulis dokumen. Aplikasinya tidak diubah kecuali diminta.

## Bekerja bersama skill lain
- **doc-page**: untuk analisis satu halaman atau satu form saja. Skill ini untuk alur lintas halaman.
- **doc-html-render**: mengubah naskah menjadi halaman web bila proyek belum punya alat sendiri.
- **product-prd**: langkah lanjutan bila usulan disetujui dan perlu dijadikan dokumen kebutuhan produk resmi.
- **doc-module** dan **arch-adr**: untuk dokumentasi modul teknis murni dan catatan keputusan arsitektur. Keduanya tidak digantikan skill ini.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Tangkapan layar, catatan masalah, ide, atau saran. Bisa juga permintaan audit alur kerja.
- Akses untuk membaca kode aplikasi.
- Opsional: server percobaan dan peramban, agar gejala bisa diuji langsung.

**Yang didapat**
- Satu laporan web mandiri tentang alur kerja, dengan naskah sumbernya.
- Laporan berisi ringkasan, alur saat ini, akar masalah, usulan solusi, bagian yang terdampak, pertanyaan terbuka, dan bukti.
- Ringkasan singkat bahwa laporan sudah jadi, beserta hal yang belum diverifikasi atau butuh keputusan.

## Tips dan batasan
- Analisis hanya sebaik bahan yang diberikan. Perilaku nyata aplikasi baru pasti benar bila sudah diuji langsung.
- Bila server percobaan tidak tersedia, laporan akan menyebut bahwa isinya hanya dari gambar dan pembacaan kode.
- Tidak cocok untuk menganalisis satu halaman atau form saja (pakai doc-page), dokumentasi teknis modul, dokumen kebutuhan produk resmi, atau catatan keputusan arsitektur.
- Skill ini tidak memperbaiki kode. Ia hanya mendokumentasikan dan menyarankan.
