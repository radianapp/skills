# RDP-UI Design System: Komponen

## 6. Komponen

### Buttons

```html
<!-- Variant utama -->
<button class="rdp-btn">Default</button>
<button class="rdp-btn rdp-btn--primary">Primary</button>
<button class="rdp-btn rdp-btn--secondary">Secondary</button>
<button class="rdp-btn rdp-btn--accent">Accent</button>
<button class="rdp-btn rdp-btn--danger">Danger</button>

<!-- Outline & Ghost -->
<button class="rdp-btn rdp-btn--outline">Outline</button>
<button class="rdp-btn rdp-btn--outline-secondary">Outline Secondary</button>
<button class="rdp-btn rdp-btn--outline-danger">Outline Danger</button>
<button class="rdp-btn rdp-btn--ghost">Ghost</button>

<!-- Shape & State -->
<button class="rdp-btn rdp-btn--primary rdp-btn--pill">Pill Shape</button>
<button class="rdp-btn rdp-btn--primary" aria-busy="true">Loading</button>
<button class="rdp-btn rdp-btn--primary" disabled>Disabled</button>

<!-- ✅ Pattern HTMX: loading state otomatis -->
<button class="rdp-btn rdp-btn--primary"
        hx-post="/action"
        hx-disabled-elt="this">
  Simpan
</button>
```

### Badges

```html
<!-- Soft badges -->
<span class="rdp-badge">Default</span>
<span class="rdp-badge rdp-badge--primary">Primary</span>
<span class="rdp-badge rdp-badge--secondary">Secondary</span>
<span class="rdp-badge rdp-badge--success">Success</span>
<span class="rdp-badge rdp-badge--warning">Warning</span>
<span class="rdp-badge rdp-badge--danger">Danger</span>

<!-- Solid -->
<span class="rdp-badge rdp-badge--solid-primary">Solid Primary</span>
<span class="rdp-badge rdp-badge--solid-success">Solid Success</span>

<!-- Dot indicator (status online/offline) -->
<span class="rdp-badge rdp-badge--dot rdp-badge--success">Online</span>
<span class="rdp-badge rdp-badge--dot rdp-badge--danger">Offline</span>
```

### Alerts

```html
<!-- Alert statis -->
<div class="rdp-alert rdp-alert--info">
  <strong>Info:</strong> Pemeliharaan terjadwal malam ini pukul 23:00 WIB.
</div>
<div class="rdp-alert rdp-alert--success">
  <strong>Berhasil:</strong> Data telah disimpan.
</div>
<div class="rdp-alert rdp-alert--warning">
  <strong>Perhatian:</strong> Kuota hampir habis.
</div>
<div class="rdp-alert rdp-alert--danger">
  <strong>Gagal:</strong> Server tidak merespons.
</div>

<!-- Alert dismissible -->
<div class="rdp-alert rdp-alert--info rdp-alert--dismissible">
  <strong>Info:</strong> Pesan penting.
  <button class="rdp-alert__close" aria-label="Tutup">&times;</button>
</div>

<!-- ✅ Pattern HTMX: alert dari server -->
<!-- views.py mengembalikan fragment ini ke #alert-container -->
```

### Avatars

```html
<!-- Dengan gambar -->
<img class="rdp-avatar rdp-avatar--sm" src="/photo.jpg" alt="Nama User">
<img class="rdp-avatar rdp-avatar--md" src="/photo.jpg" alt="Nama User">
<img class="rdp-avatar rdp-avatar--lg" src="/photo.jpg" alt="Nama User">
<img class="rdp-avatar rdp-avatar--xl" src="/photo.jpg" alt="Nama User">

<!-- Inisial (tanpa foto) -->
<div class="rdp-avatar rdp-avatar--md rdp-avatar--initials">AB</div>

<!-- Dengan status indicator -->
<div class="rdp-avatar-wrapper">
  <img class="rdp-avatar rdp-avatar--md" src="/photo.jpg" alt="User">
  <span class="rdp-avatar__status rdp-avatar__status--online"></span>
</div>
```

### Cards

```html
<!-- Default card (border + shadow-sm) -->
<article class="rdp-card">
  <header class="rdp-card__header">
    <h3>Judul Card</h3>
  </header>
  <div class="rdp-card__body">
    <p>Konten card.</p>
  </div>
  <footer class="rdp-card__footer">
    <button class="rdp-btn rdp-btn--primary">Aksi</button>
  </footer>
</article>

<!-- Elevated (tanpa border, shadow medium) -->
<article class="rdp-card rdp-card--elevated">...</article>

<!-- Brand accent (border atas warna primary) -->
<article class="rdp-card rdp-card--accent">...</article>
<article class="rdp-card rdp-card--accent-secondary">...</article>
```

### AI Loader (Organic Spinner)

```html
<!-- Spinner loading organik khas RDP -->
<div class="rdp-loader">
  <div class="rdp-loader__spinner"></div>
  <p class="rdp-loader__text">Memproses...</p>
</div>

<!-- Sebagai HTMX indicator -->
<div id="ai-loader" class="rdp-loader htmx-indicator">
  <div class="rdp-loader__spinner"></div>
  <p class="rdp-loader__text">Menghubungi AI Model...</p>
</div>

<button hx-post="/ai/generate"
        hx-indicator="#ai-loader"
        class="rdp-btn rdp-btn--primary">
  Generate
</button>
```

### Form Elements

```html
<!-- Input dengan validasi -->
<div class="rdp-form-group">
  <label class="rdp-label" for="username">Username</label>
  <input class="rdp-input" type="text" id="username" name="username"
         placeholder="Masukkan username"
         hx-post="/validate/username"
         hx-trigger="blur"
         hx-target="next .rdp-form-feedback">
  <small class="rdp-form-feedback"></small>
</div>

<!-- Valid state -->
<div class="rdp-form-group rdp-form-group--valid">
  <label class="rdp-label" for="email">Email</label>
  <input class="rdp-input" type="email" id="email" value="user@radian.web.id">
  <small class="rdp-form-feedback rdp-form-feedback--valid">Email tersedia.</small>
</div>

<!-- Invalid state -->
<div class="rdp-form-group rdp-form-group--invalid">
  <label class="rdp-label" for="password">Sandi</label>
  <input class="rdp-input" type="password" id="password">
  <small class="rdp-form-feedback rdp-form-feedback--invalid">Sandi terlalu pendek.</small>
</div>
```

### Navigation — Breadcrumbs & Dropdown

```html
<!-- Breadcrumbs -->
<nav aria-label="breadcrumb">
  <ol class="rdp-breadcrumb">
    <li class="rdp-breadcrumb__item"><a href="/">Beranda</a></li>
    <li class="rdp-breadcrumb__item"><a href="/dokumen/">Dokumen</a></li>
    <li class="rdp-breadcrumb__item rdp-breadcrumb__item--active">Pengaturan</li>
  </ol>
</nav>

<!-- Dropdown -->
<div class="rdp-dropdown">
  <button class="rdp-btn rdp-btn--ghost rdp-dropdown__trigger">
    Menu Aksi ▾
  </button>
  <ul class="rdp-dropdown__menu">
    <li><a class="rdp-dropdown__item" href="#">⚙️ Sunting Profil</a></li>
    <li class="rdp-dropdown__divider"></li>
    <li><a class="rdp-dropdown__item rdp-dropdown__item--danger" href="#">🚪 Keluar</a></li>
  </ul>
</div>
```

### Modal Dialog Native

```html
<!-- base.html — container modal -->
<dialog id="modal" class="rdp-modal">
  <article class="rdp-modal__content" id="modal-content">
    <!-- Diisi HTMX -->
  </article>
</dialog>

<!-- Trigger -->
<button class="rdp-btn rdp-btn--primary"
        hx-get="{% url 'items:create_modal' %}"
        hx-target="#modal-content"
        hx-on::after-request="document.getElementById('modal').showModal()">
  Tambah Item
</button>

<!-- Fragment modal (_modal_form.html) -->
<form hx-post="{% url 'items:create' %}"
      hx-target="#item-list"
      hx-swap="afterbegin"
      hx-on::after-request="if(event.detail.successful) document.getElementById('modal').close()">
  {% csrf_token %}
  <header class="rdp-modal__header">
    <h3>Tambah Item</h3>
    <button type="button" class="rdp-modal__close"
            onclick="document.getElementById('modal').close()"
            aria-label="Tutup">&times;</button>
  </header>
  <div class="rdp-modal__body">
    {{ form.as_p }}
  </div>
  <footer class="rdp-modal__footer">
    <button type="button" class="rdp-btn rdp-btn--ghost"
            onclick="document.getElementById('modal').close()">Batal</button>
    <button type="submit" class="rdp-btn rdp-btn--primary">Simpan</button>
  </footer>
</form>
```

---

