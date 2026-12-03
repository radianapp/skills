# Django-Cotton: Setup

## Install dan settings

```bash
uv add "django-cotton>=2.9,<3"
```

```python
# settings/base.py
INSTALLED_APPS = [
    # ...
    "django_cotton",
]

COTTON_ISOLATE_BY_DEFAULT = True   # komponen tidak melihat konteks parent; request/user/csrf tetap ada
# COTTON_DIR = "cotton"            # default
# COTTON_SNAKE_CASED_NAMES = True  # default; False bila file memakai nama kebab-case
```

Cotton memproses tag `<c-*>` tanpa konfigurasi lain. Di Django 6.1.3 dengan django-cotton
2.9.0 semua contoh di skill ini dirender dengan benar.

**Isolasi.** Tanpa isolasi, komponen membaca variabel dari parent (terbukti: `item` dari
`{% for %}` dan `total_count` dari view terbaca tanpa dikirim). Dengan
`COTTON_ISOLATE_BY_DEFAULT = True`, keduanya kosong, sedangkan `request` dan `{% csrf_token %}`
tetap jalan. Konsekuensinya semua data dikirim eksplisit: `:item="item"`. Tambahkan flag `only`
pada tag bila ingin isolasi total.

## Struktur Direktori

```
templates/
├── cotton/
│   ├── layouts/        base.html, app.html, guest.html
│   ├── ui/             button.html, badge.html, alert.html, item_row.html
│   ├── card/           index.html, header.html, body.html, footer.html
│   ├── form/           field.html, input.html, select.html
│   ├── nav/            sidebar.html, breadcrumb.html
│   └── dashboard/      stat_card.html, empty_state.html
└── <app>/*.html        view template yang memakai <c-*>
```

## Penamaan

```
cotton/button.html              → <c-button>
cotton/ui/button.html           → <c-ui.button>
cotton/card/index.html          → <c-card>
cotton/card/header.html         → <c-card.header>
cotton/dashboard/stat_card.html → <c-dashboard.stat-card>
render_component(request, "ui.item-row")  → cotton/ui/item_row.html
```

File `snake_case.html` menjadi tag `kebab-case`; subfolder dipisah titik; folder dengan
`index.html` dipanggil tanpa `index`.
