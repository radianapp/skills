# RDP-UI Design System: Setup Wajib

## 2. Setup Wajib

### HTML Boilerplate

```html
<!DOCTYPE html>
<html lang="id" data-theme="light">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{% block title %}App{% endblock %} — Nama Aplikasi</title>

  <!-- 1. PicoCSS (WAJIB load duluan) -->
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@picocss/pico@2.1.1/css/pico.min.css">

  <!-- 2. RDP-UI (SELALU setelah PicoCSS) -->
  <link rel="stylesheet" href="https://cdn.radian.web.id/assets/rdp.css">

  <!-- 3. HTMX -->
  <script src="https://unpkg.com/htmx.org@2" defer></script>

  <!-- 4. RDP-UI JS (interaksi komponen) -->
  <script type="module" src="https://cdn.radian.web.id/assets/rdp.js" defer></script>

  {% block extra_head %}{% endblock %}
</head>
<body>
  {% block content %}{% endblock %}
  {% block extra_js %}{% endblock %}
</body>
</html>
```

### Django Static (Self-hosted, Production)

```python
# settings/base.py
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

# Struktur:
# static/
# ├── css/
# │   ├── pico.min.css
# │   └── rdp.css
# ├── js/
# │   └── rdp.js
# └── fonts/
#     ├── RDPSerif-Regular.woff2
#     ├── RDPSans-Regular.woff2
#     └── ... (semua variant)
```

---

## 3. Design Tokens — CSS Variables

### Warna Utama (WAJIB digunakan, jangan hardcode)

```css
/* Primary — Navy */
--rdp-primary-50: #E8EDF3
--rdp-primary-100: #C5D0E0
--rdp-primary-300: #7793B7
--rdp-primary-500: #3B6797
--rdp-primary-700: #295484
--rdp-primary-900: #091A30      /* --rdp-primary (default) */

/* Secondary — Gold */
--rdp-secondary-300: #E5BF89
--rdp-secondary-500: #D9A257
--rdp-secondary-700: #CF9046
--rdp-secondary-900: #B87D2E    /* --rdp-secondary (default) */

/* Accent — Teal */
--rdp-accent-300: #57AE97
--rdp-accent-500: #0F8C6B
--rdp-accent-700: #0B7958
--rdp-accent-900: #0F6E56       /* --rdp-accent (default) */

/* App-specific (sesuai RDP Color Coding) */
--rdp-amber: #FFC107            /* aksen aplikasi operasional */
--rdp-purple: #9C27B0           /* aksen aplikasi identitas */
--rdp-coral: #E05A47            /* aksen aplikasi lain */

/* Semantic */
--rdp-success: #43A047
--rdp-warning: #FFB300
--rdp-danger: #E53935
--rdp-info: #1E88E5
```

### Warna Surface & Teks

```css
--rdp-bg: #FFFFFF
--rdp-bg-secondary: #F8F9FA
--rdp-bg-tertiary: #F1F3F5
--rdp-surface: #FFFFFF
--rdp-border: #DEE2E6
--rdp-border-light: #E9ECEF
--rdp-border-strong: #ADB5BD
--rdp-text: #212529
--rdp-text-secondary: #495057
--rdp-text-muted: #868E96
--rdp-text-inverse: #FFFFFF
--rdp-text-link: var(--rdp-primary-700)
```

### Spacing

```css
--rdp-space-xs: .25rem     /* 4px */
--rdp-space-sm: .5rem      /* 8px */
--rdp-space-md: 1rem       /* 16px */
--rdp-space-lg: 1.5rem     /* 24px */
--rdp-space-xl: 2rem       /* 32px */
--rdp-space-2xl: 3rem      /* 48px */
--rdp-space-3xl: 4rem      /* 64px */
--rdp-space-4xl: 6rem      /* 96px */
```

### Border Radius

```css
--rdp-radius-xs: .125rem
--rdp-radius-sm: .25rem
--rdp-radius-md: .5rem      /* default untuk komponen */
--rdp-radius-lg: .75rem
--rdp-radius-xl: 1rem
--rdp-radius-pill: 9999px   /* tombol pill, badge */
--rdp-radius-circle: 50%    /* avatar */
```

### Shadows

```css
--rdp-shadow-xs    /* sangat halus */
--rdp-shadow-sm    /* default card */
--rdp-shadow-md    /* hover card */
--rdp-shadow-lg    /* dropdown */
--rdp-shadow-xl    /* modal */
--rdp-shadow-floating
--rdp-shadow-modal
```

### Z-Index

```css
--rdp-z-dropdown: 1000
--rdp-z-sticky: 1020
--rdp-z-fixed: 1030
--rdp-z-backdrop: 1040
--rdp-z-modal: 1050
--rdp-z-popover: 1060
--rdp-z-tooltip: 1070
--rdp-z-toast: 1080
```

### Animasi

```css
--rdp-duration-fast: .1s
--rdp-duration-normal: .2s
--rdp-duration-slow: .3s
--rdp-easing-default: cubic-bezier(.4, 0, .2, 1)
--rdp-easing-spring: cubic-bezier(.34, 1.56, .64, 1)
--rdp-transition: var(--rdp-duration-normal) var(--rdp-easing-default)
```

---

## 4. Typography

### Font Families

```css
--rdp-serif: "RDP Serif", Georgia, serif          /* editorial, heading display */
--rdp-sans: "RDP Sans", system-ui, sans-serif     /* UI, body (default) */
--rdp-mono: "JetBrains Mono", monospace           /* kode */
```

### Type Scale Classes

```html
<!-- Display (hero section, halaman kosong) -->
<h1 class="rdp-display">Selamat Datang</h1>
<h1 class="rdp-display-sm">Sub-hero</h1>

<!-- Headings (gunakan elemen semantik + class opsional) -->
<h1>Heading 1</h1>          <!-- font-size: clamp(1.75rem, 3.5vw, 2.5rem), weight: 700 -->
<h2>Heading 2</h2>          <!-- clamp(1.375rem, 2.5vw, 1.875rem), weight: 600 -->
<h3>Heading 3</h3>          <!-- clamp(1.125rem, 2vw, 1.5rem), weight: 600 -->
<h4>Heading 4</h4>          <!-- clamp(1rem, 1.5vw, 1.25rem), weight: 500 -->

<!-- Body text -->
<p class="rdp-body-lg">Lead paragraph, penekanan.</p>
<p class="rdp-body">Teks utama standar.</p>
<p class="rdp-body-sm">Teks sekunder.</p>

<!-- Metadata -->
<span class="rdp-caption">Keterangan gambar, tanggal</span>
<span class="rdp-label">Label Form</span>        <!-- uppercase, tracking lebar -->
<span class="rdp-overline">Kategori</span>       <!-- sangat kecil, uppercase -->

<!-- Serif (editorial) -->
<blockquote class="rdp-quote">Kutipan penting.</blockquote>

<!-- Monospace -->
<code class="rdp-code">const x = 1;</code>

<!-- Utilitas font -->
<span class="rdp-serif">Teks serif</span>
<span class="rdp-numeric">1,234,567</span>       <!-- tabular-nums untuk angka -->
```

### Aturan Typography

- `rdp-display` hanya untuk hero/halaman kosong
- H1 maksimal **satu per halaman**
- Body text selalu `rdp-sans` — jangan campur serif ke body
- Angka dalam tabel/dashboard gunakan `rdp-numeric`
- Label form gunakan `rdp-label`, bukan heading

---

