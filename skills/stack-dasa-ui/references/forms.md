# Dasa UI v2: Form

## Kenapa input bisa tampil "telanjang"

Styling input Dasa UI menempel pada anak `.field` (`.field input`, `.field textarea`,
`.field select`). Input tanpa pembungkus `.field` dirender dengan gaya bawaan browser:
tanpa padding, radius, maupun focus ring. Karena itu setiap input wajib berada di `.field`.

## Lebar form dan field

| Kelas | Fungsi |
|---|---|
| `.form` (+ `--narrow` 24rem, `--wide` 52rem, `--full`) | Membatasi lebar form (bawaan 36rem); `--narrow` dan `--wide` hanya mengatur `--form-width`, wajib bersama `.form` |
| `.card--form` / `.card--narrow` (40rem), `.card--wide` (56rem) | Kartu berisi satu form |
| `.field--xs` (6rem), `.field--sm` (12rem), `.field--md` (20rem) | Kode/angka, tanggal/pilihan pendek, email/nama |
| `.form-row` | Field berkaitan sejajar; turun baris di layar sempit |
| `.form__actions` | Baris tombol: aksi utama dulu, lalu Batal |
| `fieldset.fieldset` (+ `--plain`, `--muted`, atribut `disabled`) + `legend` | Kelompok field |

## Error dan hint

```html
<div class="field field--error">
  <label for="email">Email</label>
  <input id="email" type="email" aria-invalid="true" aria-describedby="email-err email-hint">
  <p class="field__hint" id="email-hint">Pakai email kantor.</p>
  <p class="field__error" id="email-err">Format email tidak valid.</p>
</div>
```

Pakai `.field--error` + `.field__error`. `.field--error` mewarnai label dan border input;
`.field__error` berwarna sendiri (bukan turunan `.field--error`). Dari sumber, `.field` yang
berisi `[aria-invalid="true"]` juga diwarnai otomatis lewat `:has()`, jadi `aria-invalid` tidak
boleh dilupakan. `.field--invalid` masih ada tetapi varian lama; jangan dipakai di kode baru.

## Checkbox dan radio

```html
<label class="field__checkbox"><input type="checkbox" name="aktif"> <span>Aktifkan</span></label>
```

Jangan membungkus checkbox dengan `.field`, karena gaya input teks ikut diterapkan.

## Input mandiri (search bar, chat, filter)

```html
<form class="cluster" role="search">
  <div class="field flex-1"><label class="visually-hidden" for="q">Cari</label><input id="q" type="search" name="q"></div>
  <button class="btn btn--brand" type="submit">Cari</button>
</form>
```

Tetap gunakan `.field` meski tanpa label terlihat; label disembunyikan dengan
`.visually-hidden`, bukan dihapus.

## Django dan Django-Cotton

- Jangan merender `{{ form }}` mentah selebar kontainer. Render per field ke dalam
  `.field`, kelompokkan dengan `fieldset` / `.form-row`.
- Jika proyek punya komponen Cotton (mis. `<c-form.field :field="form.email" />`, lihat
  `stack-django-cotton`), pakai komponen itu; komponen harus menghasilkan `.field`, label,
  hint, dan error. Kirim `BoundField` secara eksplisit.
- Error dari server: tambahkan `.field--error` dan `aria-invalid="true"` pada field
  yang salah, dan pesan di `.field__error`.

## Kepadatan aplikasi

Skala bawaan Dasa UI cocok untuk halaman pemasaran (H1 besar, body 16px). Antarmuka kerja
yang padat (dashboard, admin) boleh menambah **lapisan kepadatan** di CSS aplikasi, misalnya
kelas pembungkus shell yang mengecilkan body ke 14px dan merapatkan kartu, tombol, dan
tabel. Lapisan ini hanya menimpa token/ukuran, tidak mengganti komponen. Jika kebutuhan
yang sama muncul di banyak aplikasi, usulkan ke repo design system.
