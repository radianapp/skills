---
name: meta-ai-token-strategy
source_hash: a55f9cb534ff
generated: 2026-12-03
model: "default CLI"
---

## Singkatnya
Skill ini membantu memilih "tingkat" alat AI yang pas untuk setiap pekerjaan. Tujuannya agar biaya dan jatah pemakaian AI (disebut token, semacam "pulsa" AI) tidak boros.

## Untuk apa
AI itu seperti pulsa. Makin banyak yang dibaca dan ditulis, makin cepat habis.

Skill ini mengatur agar pulsa dipakai di tempat yang tepat:

- **Pekerjaan yang butuh pertimbangan** memakai AI yang paling pintar. Contohnya keputusan, desain, dan pekerjaan yang berisiko.
- **Pekerjaan berpola** memakai AI yang lebih ringan. Contohnya memecah dokumen menjadi daftar tugas. Hasilnya tetap perlu diperiksa orang.
- **Pekerjaan mekanis** memakai alat yang paling sederhana. Contohnya mengganti nama massal atau merapikan format.

Skill ini juga memberi tahu kapan boleh pindah ke AI yang lebih murah. Bila dua kali mencoba di AI murah masih gagal, pindah lagi ke yang lebih pintar.

Skill ini mengajarkan cara menghemat:

- Jangan membaca ulang berkas yang sudah dibaca.
- Baca hanya bagian yang perlu.
- Gabungkan pertanyaan yang berkaitan dalam satu permintaan.
- Simpan hasil panjang di berkas, jangan diulang di percakapan.

Skill ini juga bisa memeriksa berkas aturan yang selalu dibaca AI di setiap sesi. Bila terlalu panjang, skill menyarankan untuk memindahkan bagian yang panjang ke tempat lain. Isinya dipindah, bukan dihapus.

Terakhir, skill ini membuat **catatan serah terima sesi** (disebut checkpoint). Isinya maksimal 15 baris. Catatan ini dipakai saat kerja dilanjutkan besok atau pindah ke alat AI lain.

## Dipakai di mana
- Saat sesi kerja bersama AI sudah panjang atau terasa mahal.
- Saat jatah pemakaian AI cepat habis.
- Saat ada pertanyaan seperti "AI mana yang cocok untuk tugas ini?" atau "boleh pakai yang lebih murah?"
- Saat berkas aturan AI atau daftar skill terasa terlalu besar.
- Saat membagi pekerjaan ke beberapa AI.
- Saat akan berhenti dan melanjutkan di lain waktu.

## Siapa yang memakai
- Pengembang (developer), yaitu orang yang membuat aplikasi bersama AI.
- Arsitek, yaitu orang yang merancang bentuk sistem.
- Agen utama (lead agent), yaitu AI yang mengatur pembagian kerja ke AI lain.

Manajer dan staf non-teknis tidak memakainya langsung. Mereka bisa memakai penjelasan ini untuk memahami cara tim mengatur biaya AI.

## Contoh kasus
Dimas adalah pengembang di sebuah tim kecil. Sesinya dengan AI sudah berjalan tiga jam. Jatah pemakaiannya menipis.

Ia meminta skill ini membantu. Skill memeriksa berkas aturan proyek dan menemukan bahwa berkas itu terlalu panjang. Skill menyarankan memindahkan bagian yang bertele-tele ke folder dokumentasi. Aturan wajibnya tetap di tempat semula.

Skill lalu membagi pekerjaan yang tersisa. Memecah dokumen menjadi daftar tugas diserahkan ke AI yang lebih ringan, lalu diperiksa. Keputusan desain tetap dipegang AI yang paling pintar.

Sebelum Dimas menutup laptop, skill membuat catatan serah terima singkat. Isinya tujuan, yang sudah selesai, dan langkah berikutnya. Besoknya sesi baru membaca catatan itu dan langsung lanjut.

## Mengapa perlu
AI paling murah belum tentu paling hemat. Bila ia salah pada keputusan penting, biaya memperbaikinya lebih besar. Sebaliknya, memakai AI paling pintar untuk pekerjaan mekanis itu boros.

Skill ini juga menjaga pemakaian tetap jujur. Nama AI diambil dari daftar milik proyek, bukan karangan. Skill tidak menjanjikan angka hemat tertentu. Hasil hematnya diukur lebih dulu, baru dilaporkan.

## Bekerja bersama skill lain
- **meta-agent-memory:** menyimpan fakta penting yang harus diingat lama. Checkpoint hanya catatan sementara.
- **doc-project-status:** menyimpan kondisi proyek yang lebih lengkap. Ini juga langkah lanjutan setelah skill ini.
- **meta-developer-profile:** menyimpan preferensi pribadi pengembang tentang AI yang disukai, berlaku lintas proyek.
- **meta-skill-library:** memasang skill ke AI. Makin banyak skill terpasang, makin besar biaya yang selalu dibayar.
- **agent-ask-human:** dipakai saat perlu bertanya ke manusia, misalnya saat terus gagal atau pilihan AI butuh keputusan orang.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- Jenis pekerjaan yang akan dikerjakan.
- Daftar AI yang tersedia, ditulis dalam berkas `ai-models.yaml`, atau disebutkan langsung oleh pengguna.
- Berkas aturan proyek yang ingin diperiksa.
- Catatan atau log sesi, bila ingin membuat catatan serah terima.

**Yang didapat**
- Saran tingkat AI untuk tiap jenis pekerjaan.
- Laporan pemeriksaan berkas aturan, lengkap dengan usulan perbaikan.
- Catatan serah terima sesi, maksimal 15 baris.

## Tips dan batasan
- Angka token hanya perkiraan kasar. Gunakan untuk membandingkan berkas, bukan untuk menghitung tagihan.
- Bila tidak ada daftar AI, skill tidak akan menyebut nama AI atau harga. Pengguna diminta menyebutkannya.
- Harga dan kemampuan AI cepat berubah. Skill ini tidak menyimpannya.
- Tidak cocok untuk memilih vendor AI secara permanen atau menghitung tagihan resmi. Penghematan nyata juga belum diukur pada proyek sungguhan.
