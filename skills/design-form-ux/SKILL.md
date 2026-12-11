---
name: design-form-ux
description: >-
  Rancang dan review UI/UX form web atau aplikasi agar jelas membedakan field
  wajib, opsional, dan pilih-salah-satu (OR-required), pengelompokan fieldset
  yang logis, kontrol tab/radio untuk sumber alternatif, pencegahan error
  lewat hint dan placeholder, serta pesan error kontekstual dan aksesibel.
  Pakai saat membuat atau meninjau form input kompleks, form multi-sumber, atau
  saat user mengeluhkan form membingungkan.
metadata:
  version: "0.1.0"
  status: active
  domain: design
  type: process
  phase: design
  roles: "designer, developer, product-owner"
  tags: "forms, ux, ui, accessibility, validation, fieldset"
  inputs: "tujuan form, daftar field dan aturan validasi (wajib, opsional, kondisional, alternatif)"
  outputs: "rekomendasi atau struktur form yang jelas, terkelompok, dan aksesibel"
  dependencies: "Design system proyek (mis. stack-dasa-ui, stack-picocss) dan AGENTS.md"
  limitations: "Berfokus pada arsitektur informasi, kejelasan input, dan validasi form; bukan desain visual final atau logika backend"
  example: "Tinjau form impor data yang punya 4 pilihan sumber agar user tidak bingung mana yang wajib"
  last-reviewed: "2026-12-11"
---

# Design Form UX

Membantu desainer dan developer menyusun form yang langsung dipahami pada pandangan
pertama: user tahu persis apa yang wajib diisi, apa yang opsional, pilihan mana yang
saling menggantikan, dan bagaimana mencegah kesalahan sebelum menekan tombol simpan.

## Prinsip Utama

1. **Jangan buat user menebak status wajib/opsional.**
   Ketidakjelasan memicu kecemasan pengisian dan kegagalan submit berulang. Gunakan satu
   konvensi yang konsisten di seluruh form—misalnya tanda `*` untuk wajib disertai
   keterangan *"Kolom bertanda `*` wajib diisi"* di atas form, dan label `(opsional)` yang
   seragam untuk kolom tidak wajib (jangan hanya menulis *"Opsional:"* di sebagian hint).
2. **Pisahkan input alternatif (*OR-required*) dengan kontrol pilihan tunggal.**
   Jika user hanya perlu mengisi **1 dari N sumber** (mis. unggah berkas, pilih folder,
   URL, atau tempel teks), jangan menumpuk semuanya sebagai field biasa yang tampak harus
   diisi semua. Bungkus dalam **Tabs** atau **Radio / Segmented Control** dengan keterangan
   *(pilih salah satu)* agar niat sistem jelas dan tidak ada konflik prioritas tersembunyi.
3. **Kelompokkan field secara logis dalam `fieldset`.**
   Form panjang yang datar melelahkan secara kognitif. Kelompokkan field berdasarkan tujuan
   (mis. *Sumber Data*, *Metadata*, *Opsi Lanjutan*) menggunakan `<fieldset>` + `<legend>`,
   dan tempatkan field kondisional dekat dengan pemicunya—bukan menyelip di antara
   bagian lain.
4. **Cegah error sebelum terjadi (*error prevention*).**
   Jika sebuah field menuntut format ketat (mis. SemVer, frontmatter YAML, atau pola URL),
   tampilkan contoh ringkas di `placeholder` atau `field__hint` yang selalu terlihat, bukan
   baru memberitahu lewat pesan error setelah submit gagal.
5. **Pesan error harus kontekstual dan menjaga state.**
   Error level field ditampilkan tepat di bawah field terkait dengan `aria-invalid="true"`
   dan `aria-describedby`. Saat submit gagal (mis. HTTP 422), pertahankan nilai isian dan
   tab/pilihan sumber yang sedang aktif agar user tidak kehilangan konteks.
6. **Aksesibel secara bawaan.**
   Setiap input wajib punya `<label for="...">`; tanda visual `*` diberi `aria-hidden="true"`
   dengan teks tersembunyi `(wajib)` untuk pembaca layar; tombol tab di dalam `<form>`
   wajib memakai `type="button"` agar tidak memicu submit form.

## Alur Kerja (Rancang & Review Form)

1. **Audit aturan validasi nyata.**
   Petakan setiap field ke salah satu dari 4 kategori:
   - **Wajib mutlak**: harus selalu diisi.
   - **Pilih salah satu (*OR-required*)**: minimal satu dari kelompok alternatif.
   - **Kondisional**: hanya relevan/wajib bila opsi atau mode tertentu dipilih.
   - **Opsional**: boleh kosong.
2. **Susun arsitektur informasi form.**
   - Letakkan legenda aturan singkat di atas form bila ada campuran wajib dan opsional.
   - Kelompokkan menjadi 2–4 `<fieldset>` yang bermakna.
   - Ubah kelompok *OR-required* menjadi Tabs (`role="tablist"`) atau Radio Card.
3. **Terapkan komponen & penanda konsisten.**
   - Pastikan komponen field proyek merender indikator wajib/opsional secara otomatis dari
     status `required` field agar tidak perlu ditulis manual berulang kali.
   - Tambahkan hint pencegahan error pada format yang rawan salah.
4. **Verifikasi perilaku gagal (422) dan aksesibilitas.**
   - Uji submit kosong, submit salah format pada tab non-default (pastikan tab tetap aktif),
     serta navigasi keyboard (`Tab`, `ArrowLeft`/`ArrowRight` pada tabs).

## Checklist Review Cepat

- [ ] Setiap field jelas statusnya: wajib (`*`), pilih salah satu, atau opsional (`(opsional)`).
- [ ] Tidak ada penandaan setengah-setengah (sebagian pakai *"Opsional:"* di hint, sebagian tidak).
- [ ] Input alternatif (*OR-required*) dibungkus Tabs/Radio, bukan ditumpuk datar.
- [ ] Field kondisional tidak menyelip di luar konteksnya.
- [ ] Format ketat (YAML, SemVer, CSV, URL) punya contoh di hint/placeholder.
- [ ] Re-render saat error (422) mempertahankan nilai input dan tab aktif.
- [ ] Tombol tab di dalam `<form>` memakai `type="button"`, dan `<label>` terhubung ke `id` input.
