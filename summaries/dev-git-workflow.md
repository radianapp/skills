---
name: dev-git-workflow
source_hash: 744afcdb4dc0
generated: 2026-12-03
model: "default CLI"
---

## Singkatnya
Skill ini membuat penyimpanan dan penggabungan perubahan kerja (lewat Git) berjalan rapi dan aman. Ia menjaga agar pekerjaan tidak hilang dan data rahasia tidak bocor.

## Untuk apa
Git adalah sistem yang mencatat setiap versi pekerjaan sebuah proyek. Bila salah pakai, riwayat pekerjaan bisa rusak. Kata sandi atau kunci rahasia juga bisa ikut tersimpan dan sulit ditarik kembali.

Skill ini memberi aturan main yang jelas, terutama untuk asisten AI yang bekerja sangat cepat. Isinya:
- cara memberi nama cabang kerja (branch);
- cara menyimpan perubahan dalam potongan kecil dengan catatan yang rapi;
- cara menggabungkan pekerjaan dua orang yang bentrok;
- cara menulis ringkasan permohonan penggabungan (pull request);
- cara memberi tanda versi rilis (tag).

## Dipakai di mana
Dipakai di proyek yang kodenya disimpan dengan Git. Ia aktif saat ada permintaan seperti "simpan perubahan ini", "kirim ke repositori", "gabungkan pekerjaan", "buat cabang baru", "buat pull request", "selesaikan bentrok", atau "bersihkan riwayat". Pengguna tidak perlu menyebut kata Git.

## Siapa yang memakai
- Pengembang (developer) yang ingin pekerjaannya tersimpan rapi.
- Agen AI pemimpin (lead agent) yang mengatur pekerjaan asisten AI lain.

Staf atau manajer tidak mengoperasikannya langsung. Mereka merasakan hasilnya: riwayat pekerjaan yang mudah dibaca dan dilacak.

## Contoh kasus
Budi, seorang pengembang, selesai memperbaiki cara pembulatan diskon. Ia meminta asisten AI: "Simpan perubahan ini dan buat permohonan penggabungan."

Asisten memeriksa dulu apa saja yang berubah. Ia menemukan sebuah berkas berisi kata sandi di antara perubahan itu. Berkas tersebut tidak ia sertakan, lalu ia memberi tahu Budi. Perubahan lain disimpan dengan catatan singkat yang menjelaskan alasannya. Ia juga membuat cabang kerja baru bernama `fix/diskon-pembulatan`, bukan bekerja langsung di jalur utama.

Hasilnya, riwayat pekerjaan bersih, kata sandi aman, dan rekan kerja mudah memeriksa perubahan Budi.

## Mengapa perlu
- Mencegah kebocoran kata sandi dan kunci rahasia.
- Mencegah pekerjaan hilang karena tindakan yang menghapus atau menimpa riwayat.
- Membuat riwayat pekerjaan mudah dipahami orang lain.
- Memastikan asisten AI tidak bertindak nekat. Tindakan berisiko hanya dijalankan setelah pengguna menyetujuinya secara jelas.

## Bekerja bersama skill lain
- `dev-code-review`: langkah berikutnya, untuk memeriksa hasil pekerjaan sebelum digabung.
- `ops-release`: dipakai untuk rilis versi penuh. Skill ini hanya memberi tanda versinya.
- `ops-ci-cd`: langkah berikutnya, untuk pemeriksaan otomatis setelah perubahan dikirim.
- `ops-deploy-vps`: dipakai untuk memasang aplikasi ke server. Itu di luar tugas skill ini.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Proyek yang memakai Git dan berisi perubahan yang belum disimpan.
- Permintaan yang jelas, misalnya menyimpan, menggabungkan, atau membuat permohonan penggabungan.
- Aturan cabang milik tim, bila ada. Aturan tim lebih diutamakan.

**Yang didapat**
- Perubahan yang sudah tersimpan rapi, atau cabang dan permohonan penggabungan yang siap diperiksa.
- Laporan singkat: apa yang dijalankan, apa yang ditunda, dan alasannya.
- Status hasil uji: lulus, gagal, atau belum dijalankan.

## Tips dan batasan
- Skill ini tidak menyimpan perubahan kalau tidak diminta. Sebutkan dengan jelas bila Anda ingin perubahan disimpan.
- Tindakan berisiko, seperti menimpa riwayat atau membuang pekerjaan yang belum disimpan, perlu persetujuan Anda secara khusus.
- Bila ada bentrokan yang tidak bisa digabung, asisten akan berhenti dan bertanya.
- Tidak cocok untuk memasang aplikasi ke server (pakai `ops-deploy-vps`) atau rilis versi penuh (pakai `ops-release`).
- Skill ini masih berstatus draf dan belum diuji bersama agen sungguhan.
