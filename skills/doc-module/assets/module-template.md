# Modul: <Nama Modul/Fitur>

| Field | Value |
|---|---|
| Lokasi kode | `<path folder/paket>` |
| Status | Active / Experimental / Deprecated |
| PRD | <path atau -> |
| User story | <ID atau -> |
| Desain / ADR | <path atau -> |
| Commit acuan | <hash pendek commit saat kode dibaca, atau -> |
| Cakupan verifikasi | Kode dibaca / Test otomatis dijalankan / Langkah manual dijalankan (pilih yang benar) |
| Terakhir diperbarui | YYYY-MM-DD |

**Ringkasan:** <dua-tiga kalimat: apa yang dilakukan modul, untuk siapa, dan batas tanggung jawabnya>

## 1. Entry Point
| Pintu masuk | Handler | Akses |
|---|---|---|
| `<route / perintah / event / job>` | `<path::fungsi>` | <login, peran, atau publik> |

## 2. Alur Data
<Data masuk (request, form, payload, event) → proses → data keluar (response, partial, file, event). Sebutkan efek samping: email, task async, signal, panggilan layanan luar.>

## 3. Logika Bisnis Utama
<Fungsi/kelas inti (`path::nama`) dan ringkasan alurnya, termasuk aturan bisnis dan angka/ambang yang dipakai>

## 4. Data yang Terpengaruh
<Tabel/model/koleksi yang dibaca/ditulis, kolom penting, relasi, dan siapa yang boleh menulis>

## 5. Input Tidak Valid & Kegagalan
<Validasi dan perilaku nyata saat input salah, kosong, tidak berhak, atau saat layanan gagal. Telusuri setiap error yang dilempar sampai ke penangkapnya; bila tidak ada penangkap, tulis hasil akhirnya (mis. HTTP 500) di Limitasi.>

## 6. Cara Test Manual
- [ ] Langkah 1: ...
- [ ] Langkah 2: ...
- Hasil yang diharapkan: ...

Test otomatis: <path test, atau "belum ada">

## 7. Keputusan Teknis
<Keputusan penting yang terlihat di kode dan alasannya bila diketahui; tautan ADR bila ada>

## 8. Limitasi, Bug Diketahui & Pertanyaan Terbuka
**Limitasi & TODO:** <hal yang sengaja/belum dibuat, TODO di kode>

**Bug diketahui:** <perilaku salah yang terlihat di kode, dengan `path::fungsi` dan akibatnya; dilaporkan, tidak diperbaiki oleh dokumentasi ini>

**Pertanyaan terbuka (belum diketahui):** <hal yang tidak bisa dipastikan dari kode, untuk pemilik kode>

## 9. Dependensi & Konfigurasi
<Modul lain, library, layanan eksternal, dan nama variabel env/setting yang dibutuhkan (nama saja, tanpa nilai)>
