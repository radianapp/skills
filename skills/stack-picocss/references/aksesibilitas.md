# PicoCSS: Aksesibilitas

## 11. Aksesibilitas

PicoCSS sudah handle banyak hal accessibility secara otomatis. Tugas AI/developer adalah **tidak merusaknya**:

```html
<!-- ✅ Jangan remove focus outline -->
<!-- PicoCSS sudah ada focus-visible yang baik -->

<!-- ✅ Wajib: label terasosiasi dengan input -->
<label for="input-id">Label</label>
<input id="input-id" type="text">

<!-- ✅ Wajib: aria-label untuk elemen tanpa teks -->
<button aria-label="Tutup dialog">&times;</button>

<!-- ✅ Wajib: scope di th tabel -->
<th scope="col">Kolom Header</th>
<th scope="row">Row Header</th>

<!-- ✅ Wajib: fieldset + legend untuk radio/checkbox group -->
<fieldset>
  <legend>Pilih metode pembayaran</legend>
  <label><input type="radio" name="pay" value="transfer"> Transfer</label>
  <label><input type="radio" name="pay" value="cod"> COD</label>
</fieldset>

<!-- ✅ Wajib: aria-live untuk konten dinamis HTMX -->
<div id="results" aria-live="polite"></div>

<!-- ✅ Wajib: aria-busy untuk loading state -->
<button aria-busy="true">Menyimpan...</button>

<!-- ✅ Wajib: alt untuk semua gambar -->
<img src="avatar.jpg" alt="Foto profil Ahmad">
<!-- Gambar dekoratif: alt="" -->
<img src="divider.svg" alt="">
```

---

## 12. Integrasi dengan HTMX

PicoCSS dan HTMX bekerja natural bersama — tidak ada konfigurasi khusus:

```html
<!-- Button Pico + HTMX: loading state otomatis -->
<button
  hx-post="/action"
  hx-disabled-elt="this"
  aria-busy="true"  <!-- set manual jika perlu, atau handle via JS -->
>
  Kirim
</button>

<!-- Cara yang lebih baik: lapisan brand button + HTMX -->
<button
  class="btn btn--primary"
  hx-post="/action"
  hx-disabled-elt="this"
>
  Kirim
</button>

<!-- Form + HTMX: styling Pico tetap jalan -->
<form hx-post="/submit" hx-target="#result">
  {% csrf_token %}
  <label>
    Email
    <input type="email" name="email" required>
  </label>
  <button type="submit">Daftar</button>
</form>
```

---

## 13. Integrasi dengan Django Templates

```html
<!-- Django form dengan Pico styling otomatis -->
<form method="post" hx-post="{% url 'app:create' %}">
  {% csrf_token %}

  {% for field in form %}
    <div{% if field.errors %} aria-invalid="true"{% endif %}>
      <label for="{{ field.id_for_label }}">
        {{ field.label }}
        {% if field.field.required %}
          <span aria-label="wajib diisi"> *</span>
        {% endif %}
      </label>
      {{ field }}
      {% if field.help_text %}
        <small>{{ field.help_text }}</small>
      {% endif %}
      {% for error in field.errors %}
        <small style="color: var(--pico-form-element-invalid-active-border-color);">
          {{ error }}
        </small>
      {% endfor %}
    </div>
  {% endfor %}

  <button type="submit">Simpan</button>
</form>
```

---

## 15. Tabel Tanggung Jawab Layer

| Kebutuhan | Gunakan |
|-----------|---------|
| Reset CSS | PicoCSS (otomatis) |
| Semantic HTML styling | PicoCSS (otomatis) |
| Form styling native | PicoCSS (otomatis) |
| Dark/light mode | PicoCSS (`data-theme`) |
| Layout container | PicoCSS (`.container`) |
| Grid sederhana | PicoCSS (`.grid`) |
| Grid kompleks | lapisan brand (`grid-*`) |
| Tombol dengan variant brand | lapisan brand (`btn--*`) |
| Tombol form standar | PicoCSS (`<button>`) |
| Design tokens warna | lapisan brand (`--brand-*`) |
| Komponen UI (card, badge, alert) | lapisan brand |
| Component composition | Django-Cotton |
| Interaktivitas async | HTMX |
| Kustomisasi CSS | `--pico-*` variables |

---

