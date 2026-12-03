---
name: qa-uat-release
source_hash: db8c22283bf4
generated: 2026-12-02
model: "default CLI"
---

## Singkatnya
Skill ini membantu menyusun rencana uji coba sebelum sebuah fitur dirilis. Hasil uji dari penguji dicatat, lalu disimpulkan apakah fitur itu siap dirilis atau belum.

## Untuk apa
Sebelum fitur baru sampai ke pengguna, kita perlu memastikan fitur itu bekerja seperti yang dijanjikan. Skill ini membuat daftar skenario uji yang jelas. Setiap skenario punya langkah, data contoh, dan hasil yang diharapkan.

Skill ini juga mencatat hasilnya dengan rapi. Ada penguji, tanggal, dan tingkat keparahan untuk setiap masalah. Di akhir, skill ini menyusun laporan: **siap rilis** atau **belum siap**, lengkap dengan alasannya.

## Dipakai di mana
- Saat fitur sudah jadi dan siap dicoba.
- Saat rilis sudah dekat.
- Saat ada permintaan "buat rencana uji", "buat daftar cek penerimaan (UAT)", atau "buat skenario uji alur lengkap".

UAT berarti uji penerimaan. Pengguna atau wakilnya mencoba fitur itu sendiri, seperti pemakai biasa.

Hasil disimpan di satu dokumen per versi atau per fitur, di folder `docs/uat/`.

## Siapa yang memakai
- Penguji kualitas (QA).
- Pengembang.
- Manajer produk.
- Pengguna atau perwakilannya, yang menjalankan uji manual dan memberi hasil.

## Contoh kasus
Bu Rina adalah manajer produk. Timnya baru selesai membuat fitur pengajuan cuti karyawan. Rilis dijadwalkan minggu depan.

Ia meminta skill ini membuat daftar uji. Skill menyusun skenario dari syarat penerimaan fitur itu. Ada skenario biasa, misalnya karyawan mengajukan cuti lalu statusnya menjadi "Menunggu". Ada juga skenario yang sengaja salah, misalnya isian kosong, pengguna tanpa izin, atau sesi yang habis. Semuanya memakai data palsu seperti "Karyawan Uji A".

Dua staf HRD mencoba fitur itu seperti pemakai biasa. Satu skenario gagal: pengajuan tidak tersimpan. Masalah itu dicatat sebagai keparahan Tinggi, lengkap dengan tangkapan layar.

Karena masih ada masalah Tinggi yang terbuka, laporan menyatakan **belum siap rilis**. Tim memperbaikinya, lalu skenario yang gagal diuji ulang pada versi baru. Hasil putaran pertama tetap tersimpan. Setelah semua lulus, laporan menyatakan **siap rilis**, dan persetujuan dicatat dengan nama pemberi dan tanggal.

## Mengapa perlu
- Masalah ditemukan sebelum pengguna sungguhan mengalaminya.
- Keputusan rilis berdasarkan aturan yang jelas, bukan perasaan.
- Hasil terikat pada versi tertentu, jadi tidak ada salah paham tentang apa yang sudah diuji.
- Skenario yang belum dijalankan tidak pernah dihitung lulus.

## Bekerja bersama skill lain
- `product-user-story`: dijalankan lebih dulu. Skill ini menyediakan cerita pengguna dan syarat penerimaan yang menjadi bahan skenario uji.
- `ops-release`: dijalankan sesudahnya. Skill ini mengurus nomor versi dan catatan perubahan setelah fitur dinyatakan siap.
- `qa-quality-gate`: istilah "Tidak diverifikasi" di skill itu setara dengan "Belum dijalankan" di sini.
- `doc-html-render`: opsional. Skill ini mengubah dokumen uji menjadi halaman yang mudah dibaca di browser.
- `tool-rakit-uat`: dipakai sebagai pengganti untuk proyek RAKIT.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Cerita pengguna beserta syarat penerimaannya.
- Versi fitur yang sudah terpasang di lingkungan uji (staging), yaitu tempat latihan yang terpisah dari sistem asli.
- Penguji, yaitu pengguna atau wakilnya.
- Alat uji otomatis bila ada (opsional).

**Yang didapat**
- Dokumen rencana dan hasil uji di `docs/uat/`.
- Skenario uji otomatis alur lengkap (opsional).
- Laporan ringkas: jumlah lulus, gagal, dan belum dijalankan, temuan per tingkat keparahan, serta keputusan siap atau belum siap rilis.

## Tips dan batasan
- Skenario manual hanya boleh dinyatakan lulus oleh penguji. Skill ini tidak menandainya sendiri.
- Rilis baru boleh jalan jika semua skenario lulus. Tidak boleh ada masalah Kritis atau Tinggi yang terbuka. Masalah Sedang yang dibiarkan harus disetujui pemilik produk.
- Skill ini tidak menggantikan uji oleh pengguna nyata. Skill ini juga tidak memakai data asli atau data pribadi.
- Tidak cocok untuk mengurus nomor versi dan catatan perubahan. Pakai `ops-release` untuk itu.
