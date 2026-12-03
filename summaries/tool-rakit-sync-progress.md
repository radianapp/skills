---
name: tool-rakit-sync-progress
source_hash: bdca6d69a4c1
generated: 2026-12-03
model: "default CLI"
---

## Singkatnya
Skill ini melaporkan kemajuan pekerjaan Anda ke sistem RAKIT (papan kerja tim), lengkap dengan catatan singkat. Jadi atasan dan rekan bisa melihat sudah sampai mana pekerjaan itu.

## Untuk apa
Saat Anda mengerjakan sebuah tiket (tugas) di RAKIT, daftar pekerjaannya ada di sebuah berkas bernama TASKS.md. Skill ini mengirim isi kemajuan itu ke server RAKIT. Server itu juga menampilkannya di Web Console (halaman pantau di browser).

Yang dikirim ada dua hal:
- Persentase kemajuan, dihitung dari seluruh daftar pekerjaan di TASKS.md.
- Catatan satu atau dua kalimat tentang apa yang sudah selesai dan buktinya.

Skill ini juga menjaga agar rahasia tidak ikut terkirim. Kata sandi, token (kunci akses), dan data pribadi disensor dulu dari catatan.

## Dipakai di mana
Dipakai di proyek yang memakai RAKIT. Skill ini jalan saat satu butir pekerjaan selesai. Skill ini juga jalan saat Anda mengetik `/rakit-sync-progress` atau meminta "update progres ke RAKIT".

## Siapa yang memakai
- Pengembang (developer), yang mengerjakan tiket.
- Agen AI pemimpin (lead agent), yang mengatur pekerjaan.

Manajer dan atasan tidak menjalankannya. Mereka menikmati hasilnya, yaitu kemajuan yang tampil di Web Console.

## Contoh kasus
Dina mengerjakan tiket untuk fitur laporan. Dari lima butir pekerjaan, tiga sudah selesai. Salah satunya, "buat tampilan data", selesai dan 12 pengujiannya lulus.

Dina meminta asisten AI mengirim progres ke RAKIT. Asisten mencentang butir yang benar-benar sudah terbukti selesai. Asisten lalu menulis catatan: "Tampilan data selesai, 12 pengujian lulus." Setelah itu asisten mengirimnya.

Hasilnya, Web Console menampilkan kemajuan 3 dari 5 butir (60%). Manajer Dina bisa melihatnya tanpa bertanya. Asisten juga memberi tahu butir pekerjaan berikutnya.

## Mengapa perlu
- Kemajuan terlihat tanpa rapat atau pesan tanya-jawab.
- Hanya pekerjaan yang terbukti selesai yang dihitung. Butir yang pengujiannya belum lulus tidak boleh dicentang.
- Rahasia terlindungi karena catatan disensor sebelum dikirim.
- Bila internet atau server sedang tidak tersedia, laporan disimpan dulu di komputer. Laporan itu akan terkirim nanti dan tidak akan ganda.
- Skill ini jujur soal hasil. Skill ini membaca status sebenarnya, jadi tidak mengaku "terkirim" padahal gagal.

## Bekerja bersama skill lain
- **tool-rakit**: skill dasar RAKIT yang harus ada lebih dulu. Skill ini juga memuat aturan menjaga rahasia.
- **tool-rakit-verify**: dipakai setelah semua pekerjaan selesai, untuk mengajukan tiket ke tim penguji (QA). Skill sinkron progres tidak melakukan itu.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Berkas TASKS.md dengan butir yang selesai sudah dicentang.
- Catatan singkat tentang apa yang selesai (boleh kosong).
- Akses ke server RAKIT (kunci akses atau token yang masih berlaku).

**Yang didapat**
- Kemajuan terkirim ke server RAKIT dan tampil di Web Console.
- Laporan persentase, misalnya "3/5 (60%)".
- Status pengiriman: terkirim, antre karena tidak ada koneksi, atau ditolak.
- Status "kepemilikan" tiket, yaitu apakah hak Anda mengerjakan tiket itu masih berlaku.
- Pemberitahuan bila daftar TASKS.md ikut berubah karena disesuaikan dengan server.
- Butir pekerjaan berikutnya.

## Tips dan batasan
- Skill ini tidak mengajukan tiket ke penguji. Untuk itu pakai skill **tool-rakit-verify**.
- Jangan mencentang butir yang belum diuji. Persentase jadi tidak jujur.
- Bila kunci akses kedaluwarsa atau ditolak, pengiriman gagal. Anda perlu memperbarui kunci itu.
- Bila hasilnya menyatakan hak atas tiket sudah hilang, berhenti dulu dan tanyakan ke atasan atau pemilik tiket. Jangan lanjut sendiri.
