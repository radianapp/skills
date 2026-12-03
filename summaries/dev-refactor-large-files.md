---
name: dev-refactor-large-files
source_hash: baa609b8fba5
generated: 2026-12-03
model: "default CLI"
---

## Singkatnya
Skill ini membantu memecah satu file kode yang terlalu besar menjadi beberapa file kecil yang tertata per fitur. Cara kerja aplikasi tidak berubah sama sekali.

## Untuk apa
File kode yang terlalu besar sulit dicari dan dipahami. Orang, atau asisten AI, harus membaca ribuan baris hanya untuk mengubah satu hal kecil. Skill ini merapikannya.

Bayangkan satu buku tebal yang isinya campur aduk, lalu dipecah menjadi beberapa bab dengan daftar isi. Isi bukunya sama, hanya lebih mudah dicari.

Skill ini menjaga supaya semua tetap berjalan seperti sebelumnya:
- Sebelum mulai, hasil pengujian dicatat sebagai pembanding.
- Rencana pemecahan ditunjukkan dan harus disetujui dulu.
- Kode dipindahkan apa adanya, tanpa diubah isinya.
- Alamat lama tetap bisa dipakai, jadi bagian lain aplikasi tidak rusak.
- Ada pemeriksaan otomatis untuk menemukan keterkaitan tersembunyi yang mudah terlewat.
- Hasilnya dicatat dalam sebuah "peta kode" (CODE_MAP.md), yaitu daftar yang menunjukkan fitur apa ada di file mana.

## Dipakai di mana
Dipakai saat bekerja dengan kode program, terutama proyek berbahasa Python (termasuk Django) dan JavaScript. Skill ini cocok untuk:
- file yang sudah terlalu panjang, kira-kira lebih dari 300–400 baris;
- file yang memuat beberapa urusan yang tidak saling berkaitan;
- persiapan sebelum menambah fitur baru ke file yang sudah gemuk;
- pekerjaan pembersihan satu proyek yang dibagi-bagi oleh agen pemimpin (lead agent) ke beberapa agen.

Pemeriksa otomatisnya hanya untuk kode Python. Untuk JavaScript, pemeriksaan dilakukan manual mengikuti panduan yang ada.

## Siapa yang memakai
Pemakai langsungnya adalah pengembang (developer) dan arsitek sistem, atau asisten AI yang bekerja untuk mereka. Staf dan manajer tidak menjalankannya sendiri. Mereka bisa meminta pekerjaan ini dan menyetujui rencananya.

## Contoh kasus
Sebuah tim punya satu file layanan penagihan sepanjang 900 baris. Setiap kali ada yang menambah fitur, ada saja yang rusak. Pengembang baru butuh berhari-hari untuk memahaminya.

Pengembang meminta asisten AI memecah file itu. Asisten menjalankan pengujian dan mencatat hasilnya. Ia lalu menyusun rencana: file baru apa saja yang akan dibuat dan isi masing-masing. Pengembang menyetujui rencana itu.

Setelah kode dipindahkan, pengujian dijalankan lagi dan hasilnya sama dengan catatan awal. Pemeriksa otomatis memastikan tidak ada fungsi yang hilang atau berubah. Asisten membuat peta kode, dan semua dicatat dalam satu catatan perubahan yang terpisah dari pekerjaan fitur.

Hasilnya, file 900 baris menjadi beberapa file kecil per alur kerja. Aplikasi berjalan seperti semula dan lebih mudah dirawat.

## Mengapa perlu
Memindahkan kode kelihatannya sederhana, tetapi ada keterkaitan tersembunyi yang gampang terlewat. Contohnya pengaturan pengujian yang menunjuk ke alamat lama, nama tugas otomatis, atau catatan riwayat database. Kalau terlewat, aplikasi bisa rusak diam-diam.

Skill ini mengubah semua itu dari "diingat-ingat" menjadi "diperiksa". Risiko kejutan pun turun.

## Bekerja bersama skill lain
- **doc-module**: dipakai sesudahnya untuk mendokumentasikan modul yang baru ditata.

Selain itu, skill ini bisa menerima paket kerja dari lead agent, yaitu agen pemimpin yang membagi pekerjaan. Namun lead agent itu bukan skill.

## Bahan masuk dan hasil
**Yang perlu disiapkan**
- File kode yang gemuk.
- Pengujian otomatis yang mencakup perilaku file itu.
- Git (pencatat versi kode).
- Persetujuan rencana, dari pengguna atau dari lead agent.

**Yang didapat**
- Beberapa file kecil yang tertata per fitur.
- Alamat lama yang tetap berfungsi.
- Hasil pemeriksaan bahwa tidak ada yang berubah atau hilang.
- Peta kode (CODE_MAP.md).
- Satu catatan perubahan khusus untuk pemecahan ini.
- Laporan serah terima yang ringkas.

## Tips dan batasan
- **Tidak cocok** bila file tidak punya pengujian dan tidak ada yang mau membuatnya dulu. Tanpa pengujian, tidak ada cara membuktikan tidak ada yang rusak.
- **Tidak cocok** bila isi file satu kesatuan yang saling bergantung erat, atau file hasil buatan mesin. Masalah yang sebenarnya mungkin kode yang berulang, bukan ukuran file.
- Skill ini hanya menata ulang struktur. Perubahan perilaku dan perapihan lain dikerjakan terpisah supaya mudah ditinjau.
- Skill ini baru diuji di Linux, belum di Windows. Tanpa persetujuan rencana yang jelas, agen berhenti dulu dan hanya menyerahkan rencana.
