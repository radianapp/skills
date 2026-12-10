# Form Dasa UI v3

Diverifikasi dari `v3/styles.css` (bagian "Form Controls", "Switch", "Auth Suite").
v3 tidak punya `.form`, `.card--form`, `.field--sm`, `.form-row`, `.fieldset`, atau
`.field__checkbox` (itu v2). Pembatasan lebar dan pengelompokan dibuat di CSS aplikasi.

## Anatomi field

```html
<div class="field">
  <label class="field__label" for="email">Email</label>
  <input class="input" id="email" name="email" type="email" autocomplete="email"
         aria-describedby="email-hint">
  <p class="field__hint" id="email-hint">Dipakai untuk notifikasi.</p>
</div>
```

- Setiap input (`.input`, `.textarea`, `.select`) berada di dalam `.field` dengan `label for`.
  Input telanjang tampil dengan gaya bawaan browser dan melebar penuh.
- `.input`/`.textarea`/`.select` berlebar 100% dari induk, jadi lebar form ditentukan pembungkus.

## Error

```html
<div class="field is-invalid">
  <label class="field__label" for="nama">Nama</label>
  <input class="input" id="nama" name="nama" aria-invalid="true" aria-describedby="nama-err">
  <p class="field__error" id="nama-err">Nama wajib diisi.</p>
</div>
```

`.field__error` **tersembunyi** (`display: none`) sampai `.field` diberi `is-invalid`.
Border merah hanya untuk `.input`; `.textarea` dan `.select` tidak ikut berubah, jadi tambahkan
aturan di CSS aplikasi (`.field.is-invalid .textarea, .field.is-invalid .select`) dengan
`var(--color-danger)`. Selalu set `aria-invalid="true"` dan `aria-describedby`; gaya saja tidak
cukup untuk pembaca layar. Template Django: render `is-invalid` dari `field.errors`.

## Lebar dan pengelompokan (CSS aplikasi)

Form tidak boleh selebar halaman. Buat satu pembungkus di CSS aplikasi, hanya dengan token:

```css
.form-narrow { max-width: 560px; display: flex; flex-direction: column; gap: var(--sp-4); }
.form-narrow .field--short { max-width: 220px; }
.form-actions { display: flex; gap: var(--sp-3); flex-wrap: wrap; }
```

```html
<section class="card">
  <form class="form-narrow" method="post">
    <fieldset class="field-group"><legend>Data anggota</legend> … </fieldset>
    <div class="form-actions">
      <button type="submit" class="btn btn--cta btn--lg">Simpan</button>
      <a class="btn btn--outline" href="…">Batal</a>
    </div>
  </form>
</section>
```

Gunakan `fieldset` + `legend` untuk kelompok field. Usulkan pembungkus yang berguna ke repo
design system supaya semua aplikasi seragam.

## Checkbox, radio, switch

- Checkbox/radio: tidak ada kelas khusus; bungkus `<label>` berisi input + teks dalam `.field`
  atau baris flex, jangan taruh input tanpa label.
- Toggle: `.switch` > `input[type=checkbox]` + `.switch__track` > `.switch__thumb` + teks.
  Input disembunyikan visual (opacity 0, bukan `display:none`) sehingga tetap fokus-able,
  tetapi **tidak ada indikator fokus** pada track; tambahkan
  `.switch input:focus-visible + .switch__track { outline: 2.5px solid var(--color-primary); }`.

## Pola khusus

- **OTP**: `.otp-row` > 6 × `input.otp-input` (`inputmode="numeric"`, `maxlength="1"`,
  `aria-label="Digit n"`); `DasaUI.initOtpInputs()` otomatis (angka saja, maju/mundur).
  Tidak menangani paste kode utuh; tambahkan bila perlu.
- **Kekuatan password**: `.strength-bar` > `.strength-bar__fill` (atur `width` dan warna dari JS).
- **Pilihan kartu**: `.choice-card` + `is-selected` (gaya saja; pakai `<button>` atau radio
  sungguhan agar bisa diakses keyboard).
- **Wizard**: `.stepper` > `.step-pill` (`is-active`, `is-done`) > `.step-pill__num`.
- **Form ringkas satu baris** (aksi sekunder): `display: grid` di CSS aplikasi, kolom turun
  ke satu di mobile.

## Pesan dan tombol

- Satu tombol utama per form; `btn--cta` atau `btn--primary`. `btn--cta` putih di atas oranye
  kontrasnya terbatas: pakai `btn--lg` dan periksa kontras bila teks kecil.
- Keberhasilan: `DasaUI.toast("Tersimpan")`. Kegagalan validasi: tampilkan di field
  (`is-invalid`) dan ringkasan di atas form; jangan hanya toast yang hilang sendiri.
- Tanpa `alert()`, `confirm()`, `prompt()`, `hx-confirm`.

## Django-Cotton / HTMX

Buat komponen `<c-field>` yang menghasilkan struktur `.field` di atas (label, kontrol, hint,
error dengan `is-invalid` + `aria-*`) agar halaman tidak menulis markup berulang. Untuk HTMX,
render ulang `.field` dari server dengan error; indikator pemuatan (`.htmx-indicator`) tidak
disediakan v3, tambahkan di CSS aplikasi.
