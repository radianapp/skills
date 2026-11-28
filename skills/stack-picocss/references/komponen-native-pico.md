# PicoCSS: Komponen Native Pico

## 9. Komponen Native Pico

### Button Variants

```html
<!-- Primary (default) -->
<button>Simpan</button>
<button type="submit">Submit</button>

<!-- Secondary -->
<button class="secondary">Batal</button>

<!-- Contrast -->
<button class="contrast">Hapus</button>

<!-- Outline -->
<button class="outline">Outline Primary</button>
<button class="outline secondary">Outline Secondary</button>
<button class="outline contrast">Outline Contrast</button>

<!-- Loading state (HTMX compatible) -->
<button aria-busy="true">Memproses...</button>
<button aria-busy="true" aria-label="Memuat data"></button>
```

> **Catatan:** Untuk button dengan class `btn`, gunakan lapisan brand. Button native Pico (tanpa `btn`) masih digunakan untuk form submit standar atau fallback sederhana.

### Card

```html
<!-- Card native Pico -->
<article>
  <header>Judul Card</header>
  <p>Konten card.</p>
  <footer>
    <button>Aksi</button>
  </footer>
</article>
```

### Accordion

```html
<details>
  <summary>Pertanyaan Umum 1</summary>
  <p>Jawaban pertanyaan umum 1.</p>
</details>

<details open>
  <summary>Pertanyaan Umum 2 (terbuka default)</summary>
  <p>Jawaban pertanyaan umum 2.</p>
</details>
```

### Modal Native (dengan JS minimal)

```html
<!-- Trigger -->
<button onclick="document.getElementById('my-modal').showModal()">
  Buka Modal
</button>

<!-- Modal -->
<dialog id="my-modal">
  <article>
    <header>
      <button
        aria-label="Tutup"
        rel="prev"
        onclick="document.getElementById('my-modal').close()"
      ></button>
      <h3>Judul Modal</h3>
    </header>
    <p>Konten modal.</p>
    <footer>
      <button class="secondary" onclick="document.getElementById('my-modal').close()">Batal</button>
      <button>Konfirmasi</button>
    </footer>
  </article>
</dialog>
```

> Untuk modal dengan HTMX, gunakan pattern dari skill `stack-htmx` dan skill design system proyek (mis. `stack-dasa-ui`) yang memakai `<dialog>`.

### Dropdown

```html
<details class="dropdown">
  <summary>Menu</summary>
  <ul>
    <li><a href="/profile">Profil</a></li>
    <li><a href="/settings">Pengaturan</a></li>
    <li><a href="/logout">Keluar</a></li>
  </ul>
</details>

<!-- Dropdown di dalam nav -->
<nav>
  <ul>
    <li><a href="/">Beranda</a></li>
  </ul>
  <ul>
    <li>
      <details class="dropdown">
        <summary>Akun</summary>
        <ul dir="rtl">
          <li><a href="/profile">Profil</a></li>
          <li><a href="/logout">Keluar</a></li>
        </ul>
      </details>
    </li>
  </ul>
</nav>
```

### Table

```html
<!-- Table accessible dengan overflow wrapper -->
<figure>
  <table>
    <thead>
      <tr>
        <th scope="col">Nama</th>
        <th scope="col">Status</th>
        <th scope="col">Tanggal</th>
      </tr>
    </thead>
    <tbody>
      {% for item in items %}
      <tr>
        <td>{{ item.name }}</td>
        <td>{{ item.status }}</td>
        <td>{{ item.created_at|date:"d M Y" }}</td>
      </tr>
      {% endfor %}
    </tbody>
  </table>
</figure>

<!-- Striped rows -->
<table class="striped">...</table>
```

### Progress

```html
<!-- Determinate -->
<progress value="75" max="100">75%</progress>

<!-- Indeterminate (loading) -->
<progress></progress>
```

### Tooltip

```html
<button data-tooltip="Klik untuk menyimpan">Simpan</button>
<button data-tooltip="Tidak dapat diedit" data-placement="bottom" disabled>Edit</button>

<!-- Tooltip di teks -->
<p>
  Gunakan <abbr data-tooltip="Hyper Text Markup Language">HTML</abbr> semantik.
</p>
```

### Loading Spinner

```html
<!-- Inline loading indicator -->
<span aria-busy="true"></span>

<!-- Button loading -->
<button aria-busy="true">Memuat...</button>

<!-- Elemen apa saja bisa loading -->
<article aria-busy="true">
  Konten sedang dimuat...
</article>
```

---

## 10. CSS Variables — Kustomisasi

### Variables yang Paling Sering Di-override

```css
/* app.css — letakkan setelah PicoCSS dan lapisan brand */
:root {
  /* Typography */
  --pico-font-family: var(--brand-sans);           /* sudah di-set lapisan brand */
  --pico-font-size: 100%;
  --pico-line-height: 1.6;
  --pico-border-radius: var(--brand-radius-md);    /* sudah di-set lapisan brand */

  /* Spacing */
  --pico-spacing: 1rem;
  --pico-typography-spacing-vertical: 1rem;
  --pico-form-element-spacing-vertical: 0.75rem;
  --pico-form-element-spacing-horizontal: 1rem;

  /* Transition */
  --pico-transition: 0.2s ease-in-out;

  /* Nav */
  --pico-nav-element-spacing-vertical: 1rem;
  --pico-nav-element-spacing-horizontal: 0.5rem;
  --pico-nav-link-spacing-vertical: 0.5rem;
  --pico-nav-link-spacing-horizontal: 0.5rem;
}
```

### Variables yang TIDAK perlu di-override (sudah dilakukan lapisan brand)

```css
/* lapisan brand sudah bridge semua ini: */
--pico-primary          → var(--brand-primary)
--pico-secondary        → var(--brand-secondary)
--pico-font-family      → var(--brand-sans)
--pico-border-radius    → var(--brand-radius-md)
--pico-spacing          → var(--brand-space-md)
--pico-transition       → var(--brand-transition)
/* Jangan override ulang tanpa alasan kuat */
```

---

