# Django: Service & Selector Layer

## 5. Service & Selector Layer

### Pattern Standar

```python
# services.py — Operasi write (create, update, delete)
from django.db import transaction

from .models import Article

class ArticleService:
    @staticmethod
    @transaction.atomic
    def create(user, data: dict) -> "Article":
        article = Article(
            author=user,
            title=data["title"],
            content=data["content"],
        )
        article.full_clean()
        article.save()
        return article

    @staticmethod
    @transaction.atomic
    def update(article, data: dict) -> "Article":
        for key, value in data.items():
            setattr(article, key, value)
        article.full_clean()
        article.save()
        return article


# selectors.py — Operasi read-only (query)
from django.shortcuts import get_object_or_404

class ArticleSelector:
    @staticmethod
    def get_list(user, published_only=True):
        qs = Article.objects.select_related("author").filter(author=user)
        if published_only:
            qs = qs.filter(status="published")
        return qs.order_by("-created_at")

    @staticmethod
    def get_detail(*, pk, user):
        return get_object_or_404(
            Article.objects.select_related("author"),
            pk=pk,
            author=user,
        )
```

---

## 6. Forms

```python
# forms.py
from django import forms
from .models import Article

class ArticleForm(forms.ModelForm):
    class Meta:
        model = Article
        fields = ["title", "content", "status"]
        widgets = {
            "content": forms.Textarea(attrs={"rows": 10}),
        }

    def clean_title(self):
        title = self.cleaned_data["title"]
        if len(title) < 5:
            raise forms.ValidationError("Judul minimal 5 karakter.")
        return title.strip()
```

### Integrasi Form + HTMX di Template

Form dan item ditulis sebagai **partial** di template halaman (Django 6.0+), jadi view bisa merender potongannya saja. Detail lengkap di bagian 8.

```html
{% partialdef form inline %}
<form id="article-form"
      hx-post="{% url 'articles:create' %}"
      hx-target="#article-list"
      hx-swap="afterbegin">
  {% csrf_token %}
  {{ form.as_p }}
  <button type="submit">Simpan</button>
</form>
{% endpartialdef %}
```

Jangan pakai `hx-on::after-request="..."`: atribut itu dieksekusi lewat `eval` dan diblokir CSP tanpa `'unsafe-eval'`. Reset form lewat listener di file static:

```javascript
// static/js/app.js
document.body.addEventListener("htmx:afterRequest", (e) => {
  if (e.detail.successful && e.detail.elt.matches("form[data-reset-on-success]")) e.detail.elt.reset();
});
```

---

## 7. URLs

```python
# apps/articles/urls.py
from django.urls import path
from . import views

app_name = "articles"  # ← WAJIB untuk namespace

urlpatterns = [
    path("", views.article_list, name="list"),
    path("create/", views.article_create, name="create"),
    path("<uuid:pk>/", views.article_detail, name="detail"),
    path("<uuid:pk>/edit/", views.article_update, name="update"),
    path("<uuid:pk>/delete/", views.article_delete, name="delete"),
]

# config/urls.py
urlpatterns = [
    path("articles/", include("apps.articles.urls", namespace="articles")),
]
```

---

## 8. Templates (HTMX + PicoCSS + Partials)

### Struktur Template

```
templates/
├── base.html              # Layout utama
├── partials/              # Fragment yang dipakai banyak halaman
│   ├── _messages.html
│   └── _pagination.html
└── <app_name>/
    ├── list.html          # Halaman penuh + partial "form" dan "item"
    └── detail.html
static/
├── vendor/                # htmx.min.js, pico.min.css: diunduh sekali, versi dicatat di README
└── js/app.js
```

Aset pihak ketiga disajikan dari `static/vendor/`, bukan CDN. Alasannya: CSP cukup `'self'`, tidak bergantung ketersediaan CDN, dan versi terkunci. Kalau tetap memakai CDN, pin versi penuh dan pasang `integrity` (SRI) plus domain CDN di `script-src`.

### Base Template

```html
{% load static %}
<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{% block title %}App{% endblock %}</title>
  <link rel="stylesheet" href="{% static 'vendor/pico.min.css' %}">
  <!-- Konfigurasi HTMX untuk CSP ketat + swap respons 422 (form error) -->
  <meta name="htmx-config" content='{"includeIndicatorStyles": false, "allowEval": false,
    "responseHandling": [{"code": "204", "swap": false}, {"code": "[23]..", "swap": true},
    {"code": "422", "swap": true}, {"code": "[45]..", "swap": false, "error": true}]}'>
  <script src="{% static 'vendor/htmx.min.js' %}" {% csp_nonce_attr %} defer></script>
  <script src="{% static 'js/app.js' %}" {% csp_nonce_attr %} defer></script>
  {% block extra_head %}{% endblock %}
</head>
<body hx-headers='{"X-CSRFToken": "{{ csrf_token }}"}'>
  <main class="container">
    {% include "partials/_messages.html" %}
    {% block content %}{% endblock %}
  </main>
</body>
</html>
```

- `{% csp_nonce_attr %}` (Django 6.1+) menulis `nonce="..."` sesuai header CSP. Di 6.0 tulis `nonce="{{ csp_nonce }}"`.
- HTMX 2 secara default **tidak** men-swap respons 4xx. Tanpa `responseHandling` di atas, form error berstatus 422 tidak tampil.
- `includeIndicatorStyles: false` karena HTMX menyisipkan `<style>` inline yang diblokir CSP; tulis CSS `.htmx-indicator` sendiri di file CSS.

### Template Partials (Django 6.0+)

```html
<!-- templates/articles/list.html -->
{% extends "base.html" %}
{% block content %}
  {% partialdef form inline %}
  <form id="article-form" data-reset-on-success hx-post="{% url 'articles:create' %}"
        hx-target="#article-list" hx-swap="afterbegin">
    {% csrf_token %}
    {{ form.as_p }}
    <button type="submit">Simpan</button>
  </form>
  {% endpartialdef %}

  <ul id="article-list">
    {% for article in articles %}
      {% partialdef item inline %}<li id="article-{{ article.pk }}">{{ article.title }}</li>{% endpartialdef %}
    {% endfor %}
  </ul>
{% endblock %}
```

View merender potongannya dengan `render(request, "articles/list.html#item", {...})`. `inline` artinya partial juga dirender di tempatnya saat halaman penuh ditampilkan.

### Konvensi HTMX

- Fragment yang hanya dipakai satu halaman: partial di template halaman itu. Fragment yang dipakai banyak halaman: file `partials/_nama.html`.
- Target memakai ID deskriptif: `#article-list`, `#article-form`, `#modal-container`.
- `hx-swap="outerHTML"` untuk mengganti item; `afterbegin`/`beforeend` untuk menambah.
- Form error: status `422`, lalu `retarget`/`reswap` dari `django_htmx.http` agar error menggantikan form, bukan masuk ke daftar.
- Tidak ada `hx-on`, `onclick`, atau `<script>` inline tanpa nonce.

---

## 9. Background Task

### Celery atau `django.tasks`?

Django 6.0 menambah `django.tasks` (`@task`, setting `TASKS`), tetapi Django **tidak** menyertakan worker, dan backend bawaannya (`ImmediateBackend`, `DummyBackend`) hanya untuk development dan test. Untuk production tetap pakai **Celery** (skill `stack-celery`). Boleh menulis task kecil dengan `django.tasks` hanya bila project sudah memilih backend pihak ketiga yang siap production dan tercatat di ADR.

### Task Celery

```python
# apps/articles/tasks.py
from celery import shared_task
from celery.utils.log import get_task_logger

from .models import Article

logger = get_task_logger(__name__)


class ExportServiceUnavailable(Exception):
    """Error sementara dari layanan export (timeout, 503)."""


@shared_task(
    bind=True,
    autoretry_for=(ExportServiceUnavailable, ConnectionError, TimeoutError),  # hanya error sementara
    retry_backoff=True,       # jeda naik bertahap, dengan jitter
    retry_backoff_max=600,
    max_retries=5,
    acks_late=True,           # task diulang bila worker mati di tengah jalan, jadi harus idempoten
)
def export_article(self, article_id: str) -> None:
    """Export artikel. Idempoten: aman dijalankan ulang."""
    article = Article.objects.filter(pk=article_id).first()
    if article is None:
        logger.warning("Artikel %s tidak ditemukan; task berhenti tanpa retry", article_id)
        return
    logger.info("Export artikel %s (percobaan %s)", article_id, self.request.retries + 1)
    # ... panggil layanan export; lempar ExportServiceUnavailable untuk error sementara
```

Aturan:

- `autoretry_for` hanya berisi error sementara. Jangan `autoretry_for=(Exception,)`: bug di kode ikut diulang 5 kali, dan error "data tidak ada" tidak akan sembuh dengan retry.
- Jangan gabungkan `autoretry_for` dengan `raise self.retry(...)` manual untuk error yang sama.
- Kirim ID (string), bukan objek model, sebagai argumen task.
- Panggil task setelah transaksi commit: `transaction.on_commit(lambda: export_article.delay(str(article.pk)))`.

### Konfigurasi Celery (config/celery.py)

```python
import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.production")
app = Celery("config")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()
```

### Jadwal (Celery Beat)

Default skill ini: jadwal ditulis di kode, beat memakai scheduler bawaan dengan file jadwal di volume.

```python
# config/settings/base.py
from celery.schedules import crontab

CELERY_BEAT_SCHEDULE = {
    "bersihkan-sesi-harian": {
        "task": "apps.core.tasks.clear_expired_sessions",
        "schedule": crontab(hour=2, minute=0),
    },
}
```

`django-celery-beat` (jadwal diedit lewat admin) hanya dipakai bila versi terbarunya sudah mendukung versi Django project. Per Desember 2026, `django-celery-beat` 2.9.0 masih membatasi `Django<6.1`.

---
