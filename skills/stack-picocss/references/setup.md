# PicoCSS: Setup

## 3. Setup

### Load Order (WAJIB urut ini)

```html
<!-- 1. PicoCSS SELALU pertama -->
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@picocss/pico@2/css/pico.min.css">

<!-- 2. lapisan brand setelah Pico (override --pico-* variables) -->
<link rel="stylesheet" href="/static/css/brand.css">

<!-- 3. Custom app CSS terakhir (jika ada) -->
<link rel="stylesheet" href="/static/css/app.css">
```

> **Tidak boleh dibalik.** lapisan brand menggunakan `:root { --pico-primary: var(--brand-primary); }` untuk bridge. Jika urutan terbalik, bridge tidak jalan.

### Versi Tersedia

```html
<!-- Full version (semua komponen) -->
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@picocss/pico@2/css/pico.min.css">

<!-- Classless version (tanpa class sama sekali, semantic only) -->
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@picocss/pico@2/css/pico.classless.min.css">

<!-- Fluid version (fluid container, no breakpoints) -->
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@picocss/pico@2/css/pico.fluid.classless.min.css">
```

> Untuk stack server-rendered: gunakan **full version** (`pico.min.css`) agar semua komponen Pico tersedia sebagai fallback.

---

## 4. Color Scheme (Dark Mode)

PicoCSS mendukung tiga mode via `data-theme` attribute di `<html>`:

```html
<!-- Auto (default) — ikuti preferensi OS -->
<html lang="id">

<!-- Force Light -->
<html lang="id" data-theme="light">

<!-- Force Dark -->
<html lang="id" data-theme="dark">
```

### Toggle Dark Mode

```html
<!-- Toggle button sederhana -->
<button
  onclick="document.documentElement.setAttribute('data-theme',
    document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark'
  )"
  class="btn btn--ghost"
  aria-label="Toggle dark mode"
>
  🌙
</button>
```

### Override Warna per Mode (Cara yang Benar)

```css
/* app.css — Override primary color untuk light mode */
[data-theme="light"],
:root:not([data-theme="dark"]) {
  --pico-primary: var(--brand-primary-700);
  --pico-primary-background: var(--brand-primary-900);
}

/* Override untuk dark mode — WAJIB define dua kali */
@media only screen and (prefers-color-scheme: dark) {
  :root:not([data-theme]) {
    --pico-primary: var(--brand-primary-300);
  }
}
[data-theme="dark"] {
  --pico-primary: var(--brand-primary-300);
}
```

> **Penting:** lapisan brand sudah melakukan bridge `--pico-primary: var(--brand-primary)` secara otomatis. Kecuali ada kebutuhan spesifik, tidak perlu override lagi.

---

## 5. Layout

### Container

```html
<!-- Container standar (max-width responsif, center) -->
<main class="container">
  <h1>Konten</h1>
</main>

<!-- Container fluid (full width, tanpa max-width) -->
<main class="container-fluid">
  <h1>Full width</h1>
</main>
```

### Landmarks & Sections

PicoCSS men-style elemen ini **secara otomatis** — tidak butuh class apapun:

```html
<!DOCTYPE html>
<html lang="id" data-theme="light">
<head>...</head>
<body>

  <!-- Header dengan nav — styled otomatis -->
  <header class="container">
    <nav>
      <ul>
        <li><strong>Logo</strong></li>
      </ul>
      <ul>
        <li><a href="/dashboard">Dashboard</a></li>
        <li><a href="/settings">Pengaturan</a></li>
      </ul>
    </nav>
  </header>

  <!-- Main content -->
  <main class="container">

    <!-- Section dengan heading -->
    <section>
      <h2>Statistik</h2>
      <p>Deskripsi section.</p>
    </section>

    <!-- Article — konten mandiri -->
    <article>
      <header>
        <h3>Judul Artikel</h3>
        <p><small>Ditulis oleh Admin</small></p>
      </header>
      <p>Isi artikel.</p>
      <footer>
        <small>Terakhir diperbarui kemarin.</small>
      </footer>
    </article>

  </main>

  <!-- Sidebar (aside) -->
  <aside>
    <p>Konten sampingan.</p>
  </aside>

  <!-- Footer -->
  <footer class="container">
    <small>© 2026 Nama Organisasi</small>
  </footer>

</body>
</html>
```

### Grid

PicoCSS v2 menggunakan CSS Grid dengan class `.grid`:

```html
<!-- Grid 2 kolom otomatis -->
<div class="grid">
  <div>Kolom 1</div>
  <div>Kolom 2</div>
</div>

<!-- Grid 3 kolom -->
<div class="grid">
  <div>1</div>
  <div>2</div>
  <div>3</div>
</div>

<!-- Override gap via variable -->
<div class="grid" style="--pico-grid-column-gap: 2rem;">
  <div>Item 1</div>
  <div>Item 2</div>
</div>
```

> Grid Pico bersifat equal-width. Untuk layout lebih kompleks, gunakan utilitas grid dari lapisan brand (`grid-2`, `grid-3`, dll).

---

## 6. Typography

PicoCSS men-style semua heading dan body text **tanpa class**:

```html
<!-- Heading hierarchy — patuhi urutan ini -->
<h1>Judul Halaman (satu per halaman)</h1>
<h2>Section Utama</h2>
<h3>Sub-section</h3>
<h4>Sub-sub-section</h4>
<h5>Label kecil</h5>
<h6>Label terkecil</h6>

<!-- Text modifiers — pakai elemen semantik -->
<p>Paragraf biasa.</p>
<p><strong>Teks tebal/penting.</strong></p>
<p><em>Teks miring/penekanan.</em></p>
<p><small>Teks kecil, metadata.</small></p>
<p><mark>Teks highlighted.</mark></p>
<p><del>Teks dihapus.</del></p>
<p><ins>Teks ditambahkan.</ins></p>
<p><kbd>Ctrl</kbd> + <kbd>S</kbd></p>
<p><code>inline code</code></p>

<!-- Blockquote -->
<blockquote>
  "Kutipan penting dari seseorang."
  <footer><cite>— Nama Orang</cite></footer>
</blockquote>

<!-- Abbreviation -->
<p><abbr title="HyperText Markup Language">HTML</abbr> adalah bahasa markup.</p>
```

### Ukuran Typography (dari CSS Variables)

```
h1: 2rem      (line-height: 1.125)
h2: 1.75rem   (line-height: 1.15)
h3: 1.5rem    (line-height: 1.175)
h4: 1.25rem   (line-height: 1.2)
h5: 1.125rem  (line-height: 1.225)
h6: 1rem      (line-height: 1.25)
body: 100%    (fluid: 100% → 131.25% di 1536px+)
small: 0.875em
```

### Aturan Typography

- H1 **maksimal satu** per halaman — untuk screen reader dan SEO
- Jangan skip heading level (H1 → H3 tanpa H2)
- Jangan pakai heading hanya untuk membuat teks besar — gunakan untuk struktur konten
- `<strong>` untuk kepentingan semantic, bukan hanya visual bold
- `<em>` untuk penekanan semantic, bukan hanya visual italic

---

