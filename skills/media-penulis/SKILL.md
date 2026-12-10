---
name: media-penulis
description: >-
  Menulis, menyunting, dan mengaudit naskah tulisan agar tajam, konkret, manusiawi, dan mempertahankan suara asli penulis. Pakai saat user minta "tulis artikel", "buatkan esai/opini/newsletter", "sunting naskah ini", "audit tulisan saya", atau mengeluh draf terasa generik, klise, atau seperti buatan AI. Bukan untuk dokumen teknis berstruktur seperti PRD, ADR, atau dokumentasi API (pakai skill product-*, arch-*, doc-*), copy iklan atau caption SEO, maupun terjemahan.
metadata:
  version: "0.2.0"
  status: active
  domain: media
  type: process
  phase: any
  roles: "content-strategist, scriptwriter, tech-writer"
  tags: "menulis, editing, naskah, audit-gaya, anti-klise"
  inputs: "Permintaan menulis (topik, tesis, pembaca, nada, detail nyata dari penulis) atau naskah mentah yang akan disunting; opsional contoh tulisan penulis sebagai acuan suara"
  outputs: "Draf naskah bersih dengan penanda [ISI ...] untuk detail yang harus dari penulis, atau hasil audit berupa Temuan Pola Klise dan Versi Perbaikan; disampaikan di chat atau disimpan sebagai file bila diminta"
  dependencies: "Tidak ada tool atau library khusus. Butuh bahan mentah dari penulis (tesis, pengalaman, data) agar naskah tidak generik. Opsional: doc-html-render bila naskah diminta dalam bentuk HTML."
  limitations: "Tidak mengarang anekdot, kutipan, atau data; tidak memverifikasi fakta; tidak menjamin lolos detektor AI; tidak menggantikan sudut pandang penulis; fokus Bahasa Indonesia, bahasa lain hanya sebatas pola umum."
  example: "Sunting esai saya ini supaya tidak terasa seperti tulisan AI, tapi pertahankan gaya saya yang santai."
  last-reviewed: "2026-12-10"
---

# media-penulis

Skill editorial untuk menulis, menyunting, dan mengaudit naskah tanpa pola klise AI, sambil menempatkan sudut pandang, pengalaman nyata, dan suara asli penulis sebagai pusat tulisan.

## Kapan Digunakan

Gunakan skill ini ketika pengguna:

- Meminta draf tulisan baru (artikel, esai, opini, buku, cerita, skrip, atau newsletter) dengan suara manusiawi.
- Meminta penyuntingan, penulisan ulang, atau audit naskah agar lebih tajam dan konkret.
- Mengeluhkan draf terasa generik, terlalu rapi secara mekanis, atau kehilangan karakter pribadi.
- Meminta bantuan menyusun struktur dan mengembangkan gagasan tanpa mengambil alih suara kepenulisan mereka.

## Prinsip Inti

- Penulis memegang kendali gagasan. AI berperan sebagai editor dan mitra berpikir, bukan pengganti sudut pandang.
- Konkret selalu mengalahkan abstrak. Fakta spesifik, observasi lapangan, adegan, dan contoh nyata jauh lebih kuat daripada pernyataan umum yang terdengar megah.
- Variasi ritme dan ketidaksempurnaan yang disengaja menciptakan suara manusia. Bahasa yang terlalu licin dan simetris menandakan teks generik.

## Profil Suara Penulis (Opsional)

Jika pengguna sudah memberikan contoh tulisan atau preferensi gaya, jadikan itu acuan utama. Jika belum, ikuti konteks dari langkah 1 tanpa memaksakan satu gaya baku.

- Genre utama: esai, opini, fiksi, atau lainnya; fleksibel bila tidak disebut.
- Nada khas: misalnya lugas, reflektif, satir, atau jurnalistik.
- Kata atau gaya yang harus dihindari: preferensi pribadi penulis bila ada.

Konvensi project (bila ada di `AGENTS.md` atau `docs/`) menang atas default di atas.

## Langkah Kerja

### 1. Kunci Bahan Mentah Penulis (Untuk Draf Baru)

Jangan mengarang naskah dari ruang hampa karena hal itu menghasilkan argumen rata-rata. Jika konteks masih tipis, ajukan maksimal 3 pertanyaan singkat:

1. Tesis atau sudut pandang spesifik apa yang ingin dibela?
2. Ada 1 sampai 2 detail nyata (pengalaman, observasi, data, atau contoh konkret) yang ingin dimasukkan?
3. Siapa pembacanya dan bagaimana nada suaranya (tajam, reflektif, santai, jurnalistik, atau lainnya)?

Jika pengguna meminta draf langsung tanpa tanya jawab, susun kerangka atau draf bersih lalu sisipkan penanda `[ISI DETAIL/PENGALAMAN PENULIS]` di titik yang membutuhkan suara pribadi. Jangan mengarang anekdot palsu.

### 2. Tulis atau Sunting dengan Disiplin Kerajinan

- Mulai langsung ke pokok persoalan, klaim tajam, atau adegan konkret. Potong paragraf pemanasan.
- Pilih kata kerja aktif dan kata benda spesifik. Hindari menumpuk kata sifat demi kesan dramatis.
- Variasikan panjang kalimat. Padukan kalimat pendek yang tegas dengan kalimat lebih panjang saat mengurai nuansa.
- Gunakan paragraf mengalir untuk narasi atau argumen. Jangan memaksa semua penjelasan menjadi daftar poin seragam dengan frasa tebal di awal tiap baris.
- Tutup naskah saat gagasan selesai. Jangan menambahkan kesimpulan moralistik atau ajakan klise.
- Saat menyunting draf pengguna, pertahankan diksi khas dan cara berpikir aslinya. Perbaiki kejelasan dan alur tanpa memolesnya menjadi bahasa korporat yang seragam.

### 3. Jalankan Audit Kebersihan Naskah

Sebelum menyerahkan hasil, periksa naskah terhadap empat lapisan pola klise berikut lalu pangkas atau tulis ulang:

1. **Gagasan tumpul:** Klaim netral tanpa posisi ("di satu sisi... di sisi lain..."), pernyataan yang sudah jelas bagi semua orang, atau argumen tanpa bukti konkret.
2. **Pembuka dan penutup klise:** Frasa seperti "Di era digital yang serba cepat", "Di tengah gempuran", "Pernahkah Anda bertanya-tanya", "Tak dapat dipungkiri", "Pada akhirnya", atau "Kesimpulannya".
3. **Pola retorika mekanis:** Kontras palsu berulang ("bukan sekadar X, melainkan Y"), deretan tiga kata sifat seragam ("cepat, efisien, dan inovatif"), pertanyaan retoris beruntun, pemakaian em-dash berlebihan, dan subjudul yang sekadar mengulang kalimat pertama paragraf.
4. **Diksi plastik:** Kata dan transisi hampa yang terlalu sering muncul di teks AI, seperti "bukan tanpa alasan", "patut dicermati", "tidak hanya itu", "lanskap", "menyelami", "mengupas tuntas", "transformatif", "krusial", "sejatinya", "merajut", "permadani", "delve", "tapestry", "testament", "pivotal", dan "underscore".

### 4. Format Output

- **Mode Menulis Draf:** Berikan naskah bersih yang sudah lolos audit. Tandai bagian yang butuh suara atau data asli penulis dengan `[ISI ...]`. Sertakan maksimal 2 catatan editorial singkat di akhir hanya jika ada opsi arah tulisan.
- **Mode Audit atau Sunting:** Tampilkan dua subbagian ringkas:

  - **Temuan Pola Klise:** 3 sampai 6 potongan spesifik dari naskah beserta alasan singkat mengapa bagian itu terasa generik.
  - **Versi Perbaikan:** Hasil suntingan yang lebih tajam sambil tetap menjaga suara asli penulis.

## Jebakan Umum

- **Terlalu agresif menghapus gaya penulis:** Membersihkan teks bukan berarti membuat semua tulisan menjadi kaku dan kering. Jika penulis memang bergaya puitis atau humoris, jaga karakter itu selama citra dan diksinya spesifik, bukan klise.
- **Mengganti kata klise dengan sinonimnya saja:** Mengubah "krusial" menjadi "sangat penting" tidak memperbaiki apa pun jika kalimatnya kosong dari informasi. Perbaiki substansi kalimatnya, bukan sekadar kosakatanya.
- **Menambahkan pengantar atau penutup meta:** Jangan memulai respons dengan "Berikut versi yang lebih manusiawi:" atau menutup dengan pujian berlebihan. Langsung berikan hasil kerja editorial.
