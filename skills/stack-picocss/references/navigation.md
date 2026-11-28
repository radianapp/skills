# PicoCSS: Navigation

## 7. Navigation

```html
<!-- Nav horizontal (header) — dua ul = kiri & kanan -->
<nav>
  <ul>
    <li><strong>App Name</strong></li>
    <li><a href="/">Beranda</a></li>
  </ul>
  <ul>
    <li><a href="/notif">Notifikasi</a></li>
    <li><a href="/profile">Profil</a></li>
  </ul>
</nav>

<!-- Nav dengan breadcrumb -->
<nav aria-label="breadcrumb">
  <ul>
    <li><a href="/">Beranda</a></li>
    <li><a href="/items/">Item</a></li>
    <li>Detail Item</li>
  </ul>
</nav>
```

---

## 8. Forms

PicoCSS men-style form elements **secara otomatis**. Label **wajib** terasosiasi dengan input.

### Pattern Standar: Label Wrapping Input

```html
<form>
  <!-- Pattern 1: label wrapping input (tanpa for/id) -->
  <label>
    Nama Lengkap
    <input type="text" name="name" placeholder="Masukkan nama" required>
  </label>

  <!-- Pattern 2: label dengan for/id (lebih fleksibel) -->
  <label for="email">Email</label>
  <input type="email" id="email" name="email" placeholder="user@example.com" required>

  <!-- Textarea -->
  <label>
    Pesan
    <textarea name="message" rows="4" placeholder="Tulis pesan..."></textarea>
  </label>

  <!-- Select -->
  <label>
    Kategori
    <select name="category">
      <option value="" disabled selected>Pilih kategori</option>
      <option value="a">Kategori A</option>
      <option value="b">Kategori B</option>
    </select>
  </label>

  <!-- Checkbox -->
  <label>
    <input type="checkbox" name="agree" required>
    Saya setuju dengan syarat dan ketentuan
  </label>

  <!-- Radio group -->
  <fieldset>
    <legend>Status</legend>
    <label>
      <input type="radio" name="status" value="active">
      Aktif
    </label>
    <label>
      <input type="radio" name="status" value="inactive">
      Nonaktif
    </label>
  </fieldset>

  <!-- Switch (toggle) -->
  <label>
    <input type="checkbox" role="switch" name="notify">
    Aktifkan notifikasi
  </label>

  <!-- Range -->
  <label>
    Prioritas: <output id="range-output">5</output>
    <input type="range" name="priority" min="1" max="10" value="5"
           oninput="document.getElementById('range-output').value = this.value">
  </label>

  <!-- Submit -->
  <button type="submit">Simpan</button>
</form>
```

### Validation States

```html
<!-- Valid state (aria-invalid="false") -->
<input type="email" value="user@valid.com" aria-invalid="false">

<!-- Invalid state (aria-invalid="true") -->
<input type="email" value="bukan-email" aria-invalid="true">
<small>Format email tidak valid.</small>

<!-- Django form error integration -->
{% for field in form %}
  <label for="{{ field.id_for_label }}">{{ field.label }}</label>
  {{ field }}
  {% if field.errors %}
    <small>{{ field.errors|join:", " }}</small>
  {% endif %}
{% endfor %}
```

### Form Groups (input + button sejajar)

```html
<!-- Search form dengan tombol -->
<form role="search">
  <input type="search" name="q" placeholder="Cari...">
  <button type="submit">Cari</button>
</form>

<!-- Input + button group -->
<div role="group">
  <input type="text" name="code" placeholder="Kode referral">
  <button type="button" class="secondary">Terapkan</button>
</div>
```

---

