# RDP-UI Design System: App Color Coding

## 7. App Color Coding

Setiap aplikasi dalam satu ekosistem bisa memiliki warna aksen sendiri agar mudah dibedakan. Terapkan via CSS override per aplikasi:

```css
/* Aplikasi A (mis. HR) → Teal */
:root { --rdp-app-accent: var(--rdp-accent); }

/* Aplikasi B (mis. identitas/SSO) → Purple */
:root { --rdp-app-accent: var(--rdp-purple); }

/* Aplikasi C (mis. operasional) → Amber */
:root { --rdp-app-accent: var(--rdp-amber); }

/* Aplikasi D (mis. pembayaran) → Secondary (Gold) */
:root { --rdp-app-accent: var(--rdp-secondary); }

/* Aplikasi E (mis. monitoring) → Primary (Navy) */
:root { --rdp-app-accent: var(--rdp-primary); }
```

Catat pemetaan aplikasi → warna di konvensi proyek atau organisasi (`AGENTS.md`), bukan di skill ini.

Gunakan `--rdp-app-accent` di komponen yang butuh warna per-app (sidebar, header, badge aktif).

---

## 8. Dark Mode

RDP-UI mendukung dark mode via `data-theme` attribute:

```html
<!-- Light mode (default) -->
<html data-theme="light">

<!-- Dark mode -->
<html data-theme="dark">

<!-- Toggle dari JS -->
<button onclick="
  const html = document.documentElement;
  html.setAttribute('data-theme',
    html.getAttribute('data-theme') === 'dark' ? 'light' : 'dark'
  )
">Toggle Dark</button>
```

> Jangan override CSS variable warna secara manual untuk dark mode — biarkan RDP-UI handle lewat `data-theme`.

---

## 9. Accessibility Rules

```html
<!-- ✅ WAJIB: focus-visible sudah di-handle RDP-UI, jangan di-disable -->
<!-- ✅ WAJIB: aria-label untuk tombol ikon -->
<button class="rdp-btn rdp-btn--ghost" aria-label="Hapus item">🗑️</button>

<!-- ✅ WAJIB: aria-busy untuk loading state -->
<button class="rdp-btn rdp-btn--primary" aria-busy="true">Memproses...</button>

<!-- ✅ WAJIB: aria-live untuk konten dinamis HTMX -->
<div id="search-results" aria-live="polite">...</div>

<!-- ✅ WAJIB: skip nav untuk keyboard user -->
<a href="#main-content" class="rdp-skip-nav">Lewati navigasi</a>

<!-- ✅ WAJIB: label form selalu ada, jangan hanya placeholder -->
<label class="rdp-label" for="search">Cari</label>
<input id="search" type="search" placeholder="Ketik untuk mencari...">
```

---

## 10. Pattern Lengkap — Dashboard App Shell

```html
<!-- templates/base_app.html -->
<!DOCTYPE html>
<html lang="id" data-theme="light">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{% block title %}{% endblock %} — {{ app_name }}</title>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@picocss/pico@2.1.1/css/pico.min.css">
  <link rel="stylesheet" href="https://cdn.radian.web.id/assets/rdp.css">
  <script src="https://unpkg.com/htmx.org@2" defer></script>
  <script type="module" src="https://cdn.radian.web.id/assets/rdp.js" defer></script>

  <!-- CSRF untuk semua HTMX request -->
  <meta name="csrf-token" content="{{ csrf_token }}">
  <script>
    document.addEventListener("htmx:configRequest", (e) => {
      e.detail.headers["X-CSRFToken"] =
        document.querySelector("meta[name=csrf-token]").content;
    });
  </script>
</head>
<body>
  <a href="#main-content" class="rdp-skip-nav">Lewati navigasi</a>

  <!-- App Shell Layout -->
  <div class="rdp-flex" style="min-height: 100vh;">

    <!-- Sidebar -->
    <nav class="rdp-sidebar" style="width: 240px; flex-shrink: 0;">
      <div class="rdp-p-md">
        <a href="/" class="rdp-flex rdp-items-center rdp-gap-sm">
          <img src="{% static 'img/logo.svg' %}" alt="Logo" height="32">
          <span class="rdp-h3">{{ app_name }}</span>
        </a>
      </div>
      <ul class="rdp-list-none rdp-p-sm">
        {% block sidebar_nav %}{% endblock %}
      </ul>
    </nav>

    <!-- Main Area -->
    <div class="rdp-flex rdp-flex-col rdp-flex-1">

      <!-- Topbar -->
      <header class="rdp-flex rdp-items-center rdp-justify-between rdp-p-md"
              style="border-bottom: 1px solid var(--rdp-border);">
        <h1 class="rdp-h2 rdp-m-0">{% block page_title %}{% endblock %}</h1>
        <div class="rdp-cluster">
          {% block topbar_actions %}{% endblock %}
          <!-- Avatar user -->
          <div class="rdp-avatar-wrapper">
            <img class="rdp-avatar rdp-avatar--sm"
                 src="{{ request.user.avatar.url }}"
                 alt="{{ request.user.get_full_name }}">
          </div>
        </div>
      </header>

      <!-- Konten Utama -->
      <main id="main-content" class="rdp-flex-1 rdp-p-lg">
        <!-- Notifikasi Django messages -->
        {% if messages %}
          {% for message in messages %}
            <div class="rdp-alert rdp-alert--{{ message.tags }} rdp-mb-md">
              {{ message }}
            </div>
          {% endfor %}
        {% endif %}

        <!-- Toast container (HTMX triggered) -->
        <div id="toast-container" aria-live="polite"
             style="position: fixed; bottom: var(--rdp-space-lg); right: var(--rdp-space-lg); z-index: var(--rdp-z-toast);">
        </div>

        <!-- Modal container -->
        <dialog id="modal" class="rdp-modal">
          <article class="rdp-modal__content" id="modal-content"></article>
        </dialog>

        {% block content %}{% endblock %}
      </main>

    </div>
  </div>
</body>
</html>
```

---

