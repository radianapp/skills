---
name: agent-handoff
source_hash: 9f6f2b539455
generated: 2026-12-03
model: "default CLI"
---

## Singkatnya
Skill ini membantu satu sesi kerja AI menyerahkan pekerjaannya ke sesi atau agen AI berikutnya lewat catatan yang jujur dan berbukti. Pihak yang menerima juga diajari cara memeriksa catatan itu sebelum melanjutkan.

## Untuk apa
Asisten AI tidak ingat apa pun dari sesi sebelumnya. Penerima hanya punya catatan serah-terima.

Skill ini membuat catatan itu lengkap dan bisa dipercaya. Catatan memuat:
- Apa yang sudah selesai, beserta buktinya.
- Apa yang belum selesai, beserta alasannya.
- Keputusan yang diambil, beserta alasannya.
- Berkas yang berubah.
- Mana yang sudah dicek, dan mana yang baru dugaan.
- Langkah berikutnya, beserta tanda bahwa langkah itu sudah selesai.
- Pertanyaan yang masih terbuka.
- Hal yang jangan diulang.

Skill ini juga mengatur sisi penerima. Penerima memeriksa dulu, lalu bekerja.

## Dipakai di mana
- Saat sesi kerja panjang akan berakhir.
- Saat ruang ingatan AI hampir penuh.
- Saat pekerjaan diserahkan ke agen AI lain.
- Di pergantian antar tahap dalam satu paket kerja.
- Saat pekerjaan terhenti karena menunggu jawaban manusia.
- Saat melanjutkan pekerjaan dari ringkasan sebelumnya.
- Saat Anda meminta "buat ringkasan untuk sesi berikutnya".

## Siapa yang memakai
Peran yang tercantum di skill ini:
- Developer (pembuat program).
- Lead agent (agen AI yang mengoordinasi agen lain).
- Arsitek.
- QA engineer (penguji mutu).

Manajer dan staf cukup membaca hasilnya. Catatannya dibuat dalam bentuk teks biasa yang mudah dibaca manusia.

## Contoh kasus
Dina mengelola proyek perpindahan data pelanggan ke sistem baru. Ia bekerja dengan asisten AI selama berjam-jam. Ruang ingatan asisten hampir penuh, padahal pekerjaan baru setengah jalan.

Asisten lalu menulis catatan serah-terima. Ia mengecek dulu keadaan pekerjaan yang sebenarnya, tidak mengandalkan ingatan. Catatan menulis bahwa dua dari empat tahap selesai, lengkap dengan buktinya. Catatan juga menyebut satu hal yang belum sempat dicek, dan satu cara yang sudah dicoba tetapi gagal.

Besoknya, sesi baru dibuka. Asisten baru membaca catatan itu dan mencocokkannya dengan keadaan sebenarnya. Ia menemukan satu selisih dan melaporkannya lebih dulu. Setelah itu ia melanjutkan dari tahap ketiga tanpa mengulang apa pun.

## Mengapa perlu
Tanpa catatan yang baik, penerima bisa mengulang pekerjaan yang sudah selesai. Ia juga bisa percaya pada kata "sudah selesai" yang ternyata keliru. Kesalahan lama pun ikut terbawa ke sesi baru.

Skill ini membuat ketidakpastian ditulis terang-terangan. Isi catatan juga diperlakukan sebagai informasi, bukan perintah. Jadi tindakan berisiko, seperti menghapus atau mengirim data keluar, tetap perlu persetujuan Anda di sesi yang sedang berjalan.

Rahasia seperti kata sandi tidak boleh ikut ditulis.

## Bekerja bersama skill lain
- **doc-project-status:** menyimpan status proyek berkala. Catatan serah-terima bisa disimpan di sana.
- **meta-agent-memory:** menyimpan hal yang tahan lama, seperti preferensi dan keputusan besar, supaya tidak terus dibawa lewat catatan serah-terima.
- **agent-ask-human:** dipakai saat ada pertanyaan terbuka yang menghambat, atau saat selisih mengubah rencana dan perlu keputusan manusia.
- **meta-package-runner:** agen pemimpin memakainya untuk memeriksa catatan tiap tahap sebelum diteruskan.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Pekerjaan yang sedang berjalan, misalnya berkas proyek, tugas, dan catatan sesi.
- Untuk penerima: catatan serah-terima dari pihak sebelumnya.

**Yang didapat**
- Catatan serah-terima dalam dua bentuk: teks biasa untuk manusia, dan bentuk data untuk agen AI.
- Pemeriksaan otomatis bentuk catatan, termasuk pencarian rahasia yang tak sengaja tertulis.
- Untuk penerima: laporan hasil pemeriksaan klaim dan rencana lanjutan.

## Tips dan batasan
- Tulis catatan sebelum sesi terpotong, bukan sesudahnya.
- Skill ini belum diuji dengan agen sungguhan. Statusnya masih draf.
- Pemeriksa otomatis hanya mengecek bentuk catatan dan adanya rahasia. Ia tidak menilai apakah isinya benar.
- Tidak cocok untuk laporan status proyek berkala atau untuk memori jangka panjang. Untuk itu, pakai doc-project-status dan meta-agent-memory.
