# PicoCSS: Navigasi dan Form

Diuji di Chromium dengan Pico 2.1.1 dan Django 6.1.3.

## 1. Navigasi

```html
<nav>
  <ul><li><strong>Nama Aplikasi</strong></li></ul>
  <ul>
    <li><a href="/" aria-current="page">Beranda</a></li>
    <li><a href="/profil/">Profil</a></li>
  </ul>
</nav>

<nav aria-label="breadcrumb">
  <ul>
    <li><a href="/">Beranda</a></li>
    <li><a href="/items/">Item</a></li>
    <li>Detail Item</li>
  </ul>
</nav>
```

Dua `<ul>` di dalam `<nav>` menempatkan grup kiri dan kanan. Tandai halaman aktif dengan `aria-current="page"`.

## 2. Form

Label wajib terasosiasi: dibungkus (`<label>Nama <input></label>`) atau `for`/`id`. Radio dan checkbox berkelompok memakai `<fieldset>` dan `<legend>`.

```html
<form method="post">
  {% csrf_token %}
  <label>Nama lengkap <input type="text" name="name" required></label>

  <label for="email">Email</label>
  <input type="email" id="email" name="email" required>

  <label>Kategori
    <select name="category">
      <option value="" disabled selected>Pilih kategori</option>
      <option value="a">A</option>
    </select>
  </label>

  <fieldset>
    <legend>Status</legend>
    <label><input type="radio" name="status" value="active"> Aktif</label>
    <label><input type="radio" name="status" value="inactive"> Nonaktif</label>
  </fieldset>

  <label><input type="checkbox" role="switch" name="notify"> Aktifkan notifikasi</label>
  <button type="submit">Simpan</button>
</form>
```

Range dengan nilai tampil: jangan pakai `oninput=` (diblokir CSP). Tulis listener di JS statis yang membaca `data-output`:

```html
<label>Prioritas: <output id="prio-out">5</output>
  <input type="range" name="priority" min="1" max="10" value="5" data-output="prio-out">
</label>
```

```javascript
document.addEventListener("input", (e) => {
  const id = e.target.dataset && e.target.dataset.output;
  if (id) document.getElementById(id).value = e.target.value;
});
```

## 3. Status Validasi dan Error Django

Aturan Pico yang diuji:

- `aria-invalid="true"` mewarnai `input`, `select`, `textarea`, `fieldset`, dan `.grid` saja. Pada `<div>` tidak ada efek.
- Pesan `<small>` hanya diwarnai jika **tepat setelah** elemen ber-`aria-invalid` (`+ small`).

Django 5 ke atas (diuji di 6.1.3) menambah `aria-invalid="true"` dan `aria-describedby="id_x_helptext id_x_error"` otomatis pada widget yang punya error. Template tinggal merender pesan error **sebelum** teks bantuan:

```html
{# templates/includes/form_fields.html #}
{% for field in form %}
  <label for="{{ field.id_for_label }}">{{ field.label }}</label>
  {{ field }}
  {% for error in field.errors %}
    <small id="{{ field.auto_id }}_error">{{ error }}</small>
  {% endfor %}
  {% if field.help_text %}
    <small id="{{ field.auto_id }}_helptext">{{ field.help_text }}</small>
  {% endif %}
{% endfor %}
{% for error in form.non_field_errors %}
  <p role="alert">{{ error }}</p>
{% endfor %}
```

Urutan itu penting: jika teks bantuan di depan, `<small>` bantuan yang diwarnai merah, bukan error. Id `_error` dan `_helptext` harus sama dengan yang dirujuk `aria-describedby`.

## 4. Grup Input dan Pencarian

```html
<form role="search">
  <input type="search" name="q" placeholder="Cari...">
  <button type="submit">Cari</button>
</form>

<div role="group">
  <input type="text" name="code" placeholder="Kode referral">
  <button type="button" class="secondary">Terapkan</button>
</div>
```
