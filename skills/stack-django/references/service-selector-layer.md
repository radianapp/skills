# Django: Service & Selector Layer

## 5. Service & Selector Layer

### Pattern Standar

```python
# services.py — Operasi write (create, update, delete)
from django.db import transaction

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

```html
<!-- _create_form.html -->
<form hx-post="{% url 'article_create' %}"
      hx-target="#article-list"
      hx-swap="afterbegin"
      hx-on::after-request="if(event.detail.successful) this.reset()">
  {% csrf_token %}
  {{ form.as_p }}
  <button type="submit">Simpan</button>
</form>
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

## 8. Templates (HTMX + PicoCSS)

### Struktur Template

```
templates/
├── base.html              # Layout utama
├── partials/              # Shared HTMX fragments
│   ├── _messages.html
│   └── _pagination.html
└── <app_name>/
    ├── list.html          # Full page
    ├── detail.html
    ├── _list_item.html    # HTMX fragment (prefix _)
    └── _form.html         # HTMX fragment
```

### Base Template (PicoCSS)

```html
<!-- base.html -->
<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{% block title %}App{% endblock %}</title>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@picocss/pico@2/css/pico.min.css">
  <script src="https://unpkg.com/htmx.org@2"></script>
  {% block extra_head %}{% endblock %}
</head>
<body>
  <main class="container">
    {% include "partials/_messages.html" %}
    {% block content %}{% endblock %}
  </main>
  {% block extra_js %}{% endblock %}
</body>
</html>
```

### Konvensi HTMX

- Fragment file selalu diawali underscore: `_item.html`, `_form.html`
- Target HTMX menggunakan ID CSS yang deskriptif: `#article-list`, `#modal-container`
- Gunakan `hx-swap="outerHTML"` untuk replace item, `afterbegin`/`beforeend` untuk append

---

## 9. Celery Tasks

```python
# tasks.py
from celery import shared_task
from celery.utils.log import get_task_logger

logger = get_task_logger(__name__)

@shared_task(
    bind=True,
    max_retries=3,
    default_retry_delay=60,  # detik
    autoretry_for=(Exception,),
    retry_backoff=True,
)
def process_article_export(self, article_id: str):
    """Export artikel ke PDF. Dijalankan async."""
    try:
        article = Article.objects.get(pk=article_id)
        # ... proses
        logger.info(f"Export selesai untuk article {article_id}")
    except Article.DoesNotExist:
        logger.error(f"Article {article_id} tidak ditemukan")
        raise  # Jangan retry jika data tidak ada
    except Exception as exc:
        logger.warning(f"Export gagal, mencoba ulang: {exc}")
        raise self.retry(exc=exc)
```

### Konfigurasi Celery (config/celery.py)

```python
import os
from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.production")
app = Celery("config")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()
```

---

