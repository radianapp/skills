# Django-Cotton: Setup

## 2. Setup

```bash
uv add django-cotton
```

```python
# settings/base.py
INSTALLED_APPS = [
    ...
    "django_cotton",
]

# Opsional — konfigurasi direktori cotton (default: templates/cotton/)
# COTTON_DIR = "cotton"  # relatif dari templates/
```

> **Tidak butuh** konfigurasi tambahan. Django-Cotton otomatis memproses `<c-*>` tags di semua template Django.

---

## 3. Struktur Direktori

```
templates/
├── cotton/                    # Semua komponen Cotton di sini
│   ├── layouts/               # Layout komponen (base, app shell, auth)
│   │   ├── base.html
│   │   ├── app.html           # App shell dengan sidebar
│   │   └── guest.html         # Layout tanpa auth
│   │
│   ├── ui/                    # Komponen UI atomik (pembungkus komponen design system)
│   │   ├── button.html
│   │   ├── badge.html
│   │   ├── alert.html
│   │   └── avatar.html
│   │
│   ├── card/                  # Compound component
│   │   ├── index.html         # <c-card> → card/index.html
│   │   ├── header.html        # <c-card.header>
│   │   ├── body.html          # <c-card.body>
│   │   └── footer.html        # <c-card.footer>
│   │
│   ├── form/                  # Komponen form
│   │   ├── field.html         # Field wrapper (label + input + feedback)
│   │   ├── input.html
│   │   ├── select.html
│   │   ├── textarea.html
│   │   └── checkbox.html
│   │
│   ├── nav/                   # Navigasi
│   │   ├── sidebar.html
│   │   ├── topbar.html
│   │   ├── breadcrumb.html
│   │   └── dropdown.html
│   │
│   └── dashboard/             # Komponen spesifik dashboard
│       ├── stat_card.html
│       ├── activity_feed.html
│       └── empty_state.html
│
├── base.html                  # Template Django biasa (non-Cotton)
└── <app>/
    └── *.html                 # View templates yang menggunakan <c-*>
```

---

## 4. Naming Convention

```
File (snake_case)          → Tag (kebab-case via dot notation)
─────────────────────────────────────────────────────────────
cotton/button.html         → <c-button>
cotton/ui/button.html      → <c-ui.button>
cotton/card/index.html     → <c-card>
cotton/card/header.html    → <c-card.header>
cotton/form/field.html     → <c-form.field>
cotton/nav/sidebar.html    → <c-nav.sidebar>
cotton/dashboard/stat_card.html → <c-dashboard.stat-card>
```

> **Aturan:** File `snake_case.html` → tag `kebab-case`. Subfolder dipisah titik `.`. Folder dengan `index.html` dipanggil tanpa index.

---

