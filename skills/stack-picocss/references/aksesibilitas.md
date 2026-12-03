# PicoCSS: Aksesibilitas, HTMX, Tanggung Jawab Layer

## 1. Aksesibilitas

Pico menangani focus-visible, kontras, dan banyak ARIA. Tugas kita tidak merusaknya:

```html
<label for="input-id">Label</label>
<input id="input-id" type="text">

<button type="button" aria-label="Tutup dialog">&times;</button>

<th scope="col">Kolom</th>

<fieldset>
  <legend>Metode pembayaran</legend>
  <label><input type="radio" name="pay" value="transfer"> Transfer</label>
  <label><input type="radio" name="pay" value="cod"> COD</label>
</fieldset>

<div id="results" aria-live="polite"></div>
<img src="avatar.jpg" alt="Foto profil Ahmad">
<img src="divider.svg" alt="">
```

- Jangan menghapus focus outline (`*:focus { outline: none }`).
- Tombol tanpa teks butuh `aria-label`.
- Satu `<h1>`, heading berurutan.
- Jangan hardcode warna; pakai `var(--pico-*)` atau `var(--brand-*)` agar dark mode tidak pecah.
- Status tombol toggle tema: `aria-pressed`.

## 2. Integrasi HTMX

Pico dan HTMX berjalan bersama tanpa konfigurasi khusus. Hal yang perlu diperhatikan:

- Spinner: set `aria-busy` lewat event, bukan atribut statis (lihat `komponen-native-pico.md`).
- Region yang diganti HTMX diberi `aria-live="polite"`.
- Form error 422 harus dirender dengan struktur `input` lalu `<small>` agar warna error Pico bekerja (lihat `navigation.md`); respons 422 hanya tampil jika `htmx-config` benar (`stack-htmx`).
- CSP: gunakan `htmx-config` dengan `allowEval: false` dan `includeIndicatorStyles: false`.

```html
<form hx-post="{% url 'app:create' %}" hx-target="#form-area" hx-swap="outerHTML">
  {% include "includes/form_fields.html" %}
  <button type="submit" hx-disabled-elt="this">Simpan</button>
</form>
```

`{% csrf_token %}` tidak perlu jika `<body hx-headers=...>` sudah mengirim token (`stack-htmx`); tetap pasang untuk fallback tanpa JS.

## 3. Tabel Tanggung Jawab Layer

| Kebutuhan | Gunakan |
|---|---|
| Reset, elemen semantik, form native | Pico (otomatis) |
| Dark/light mode | Pico (`data-theme`) plus `theme.js` |
| Container dan grid sederhana | Pico (`.container`, `.grid`) |
| Tabel lebar | Pico `.overflow-auto` |
| Token warna dan komponen brand (badge, alert) | Lapisan brand |
| Grid kompleks | Lapisan brand |
| Komposisi komponen | Django-Cotton |
| Interaktivitas async | HTMX |
| Kustomisasi | Variabel `--pico-*` (warna dengan selector tema) |
