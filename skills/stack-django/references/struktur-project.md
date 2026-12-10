# Django: Struktur Project

## 2. Struktur Project

### Layout Direktori yang Direkomendasikan

```
project_root/
├── config/                  # Settings, URLs root, WSGI/ASGI
│   ├── settings/
│   │   ├── base.py
│   │   ├── development.py
│   │   ├── staging.py       # turunan production
│   │   └── production.py
│   ├── urls.py
│   └── wsgi.py
├── apps/                    # Semua Django apps
│   ├── core/                # Shared utilities, base models, mixins
│   ├── accounts/            # Custom User, auth
│   └── <feature>/           # Satu app per domain bisnis
├── templates/               # Template HTML global
├── static/                  # Static files (termasuk static/vendor/ untuk htmx, pico)
├── media/                   # User-uploaded files (dev only; production di S3/MinIO)
├── deploy/nginx/app.conf    # Hanya jalur Docker; lihat docker.md
├── pyproject.toml           # Dependency (uv)
├── uv.lock                  # WAJIB di-commit
├── Dockerfile               # Hanya jalur Docker
├── compose.yaml             # Hanya jalur Docker
├── .dockerignore
├── .env.sample              # WAJIB, di-commit: contoh semua variabel tanpa nilai rahasia
├── .env                     # Environment asli; tidak di-commit (ada di .gitignore)
└── manage.py
```

### Konvensi Penamaan App

Pola **default** yang disarankan (berlaku untuk app baru & app yang direstrukturisasi): pisahkan `models.py`/`views.py` jadi **folder per-objek** begitu sebuah app cukup besar. App kecil (1-2 model, CRUD standar) boleh tetap single-file — lihat aturan kapan pecah di 2.1.

```
apps/<nama_domain>/
├── models/                  # Package — default kalau app sudah cukup besar
│   ├── __init__.py          # WAJIB re-export semua model publik
│   ├── article.py
│   └── comment.py
├── views/                   # Package — aturan sama dengan models/
│   ├── __init__.py
│   ├── list.py
│   ├── detail.py
│   └── create.py
├── urls.py                  # SELALU 1 file — jangan dipecah, biar urutan routing mudah dibaca
├── forms/                   # Package — aturan sama dengan models/
│   ├── __init__.py
│   ├── article.py
│   └── comment.py
├── services/                # Business logic layer, Package — aturan sama dengan models/ 
│   ├── __init__.py
│   ├── article.py
│   └── comment.py
├── selectors.py             # Query layer (read-only operations)
├── admin/                   # Package — aturan sama dengan models/
│   ├── __init__.py
│   ├── article.py
│   └── comment.py
├── apps.py
├── signals.py                # Hanya jika diperlukan
├── tasks/                    # Celery tasks, Package — aturan sama dengan models/
│   ├── __init__.py
│   ├── article.py
│   └── comment.py
├── tests/
│   ├── test_models.py
│   ├── test_views.py
│   └── test_services.py
└── migrations/                # Tidak terpengaruh — tetap flat, jangan disentuh strukturnya
```

> App kecil/sederhana boleh tetap pakai `models.py`/`views.py` single-file biasa (bukan package). Jangan pecah duluan demi "rapi" tanpa kebutuhan nyata.

---

## 2.1 Restrukturisasi: Folder per Objek (`models/`, `views/`)

### Kapan Harus Pecah

Pecah `models.py`, `views.py`, `services.py`, `form.py`, `admin.py`, `tasks.py` jadi package (`models/`, `views/`, dll) kalau salah satu kondisi ini terpenuhi:

- File sudah **>150 baris**, **atau**
- Ada **>3 model/view** dengan concern yang jelas berbeda (mis. `Article`, `Comment`, `Tag` masing-masing punya logic sendiri)

Kalau belum, **tetap single-file**. Jangan over-engineer app kecil.

### `__init__.py` Wajib Re-export

Supaya import dari luar app **tidak berubah** setelah dipecah — `from apps.articles.models import Article` harus tetap jalan persis seperti sebelum dipecah:

```python
# apps/articles/models/__init__.py
from .article import Article
from .comment import Comment

__all__ = ["Article", "Comment"]
```

```python
# apps/articles/views/__init__.py
from .list import article_list
from .detail import article_detail
from .create import article_create

__all__ = ["article_list", "article_detail", "article_create"]
```

### Hindari Circular Import — Pakai String Reference untuk FK

Model-model dalam package yang sama sering perlu saling mereferensi lewat `ForeignKey`. Jangan import langsung antar file — pakai string reference, Django yang resolve:

```python
# ❌ SALAH — import langsung antar file dalam package yang sama, rawan circular import
# apps/articles/models/comment.py
from .article import Article

class Comment(TimeStampedModel):
    article = models.ForeignKey(Article, on_delete=models.CASCADE)
```

```python
# ✅ BENAR — string reference "app_label.Model", tanpa import langsung
# apps/articles/models/comment.py
from django.db import models
from apps.core.models import TimeStampedModel

class Comment(TimeStampedModel):
    article = models.ForeignKey("articles.Article", on_delete=models.CASCADE)
```

### Contoh Views Setelah Dipecah

Tiap file di `views/` isinya fokus 1 concern saja (list, detail, create, dst.) — bukan dikelompokkan per-HTTP-method:

```python
# apps/articles/views/list.py
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from apps.articles.selectors import ArticleSelector

@login_required
def article_list(request):
    """
    TUJUAN: Menampilkan daftar artikel milik user yang login.

    ALUR:
      1. Ambil daftar artikel via ArticleSelector
      2. Render ke template list

    DIPANGGIL DARI: apps/articles/urls.py
    DEPENDENSI: ArticleSelector
    """
    articles = ArticleSelector.get_list(user=request.user)
    return render(request, "articles/list.html", {"articles": articles})
```

### Checklist Restrukturisasi

- [ ] `__init__.py` re-export semua model/view publik — import dari luar app tidak berubah
- [ ] FK/relasi antar file dalam package yang sama pakai string reference (`"app_label.Model"`), bukan import langsung
- [ ] `urls.py`, `forms.py`, `admin.py` tetap satu file kecuali memang sudah sangat besar
- [ ] `migrations/` tidak ikut dipecah — struktur tetap flat
- [ ] `admin.py` tetap bisa `from .models import Article` tanpa perubahan setelah split
- [ ] Setelah split, jalankan `manage.py check` + jalankan test suite penuh — pastikan tidak ada import yang patah

---

## 3. Models

### Aturan Wajib

```python
# ✅ SELALU gunakan Abstract Base Model
from django.db import models
import uuid

class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

class UUIDModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    class Meta:
        abstract = True

# Gunakan keduanya untuk model production:
class Article(UUIDModel, TimeStampedModel):
    title = models.CharField(max_length=255)
    ...

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "articles"

    def __str__(self):
        return self.title
```

### Checklist Model

- [ ] Gunakan `UUIDModel` jika ID tidak boleh sequential/guessable
- [ ] Gunakan `TimeStampedModel` di semua model production
- [ ] Definisikan `__str__` di semua model
- [ ] Definisikan `class Meta` minimal dengan `ordering`
- [ ] Gunakan `select_related` / `prefetch_related` di semua query yang melibatkan FK/M2M
- [ ] Index pada kolom yang sering di-filter/order (`Meta.indexes = [models.Index(fields=[...])]`)
- [ ] Gunakan `get_or_create` / `update_or_create` untuk upsert — hindari race condition
- [ ] Constraint pakai `models.CheckConstraint(condition=Q(...), name=...)`; argumen `check=` sudah dihapus di Django 6.0
- [ ] `save()` dipanggil dengan keyword (`save(update_fields=[...])`); argumen posisi tidak diterima lagi di Django 6.0
- [ ] `on_delete` dipilih sadar: `PROTECT` untuk data induk penting, `CASCADE` untuk anak yang tidak bermakna tanpa induk

### `on_delete` di Level Database (Django 6.1+)

```python
class Comment(UUIDModel, TimeStampedModel):
    # DB_CASCADE: database yang menghapus baris anak. Lebih cepat untuk data besar,
    # tetapi signal pre_delete/post_delete milik Comment TIDAK terpanggil.
    article = models.ForeignKey("articles.Article", on_delete=models.DB_CASCADE)
```

Pakai `DB_CASCADE`/`DB_SET_NULL`/`DB_SET_DEFAULT` hanya bila model anak tidak punya signal, file di storage, atau audit log yang bergantung pada penghapusan lewat ORM.

---

## 4. Views

### HTMX-First Views (Stack Utama)

```python
# views.py — Pattern standar untuk HTMX (Django 6 + django-htmx)
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST
from django_htmx.http import reswap, retarget

from .forms import ArticleForm
from .selectors import ArticleSelector
from .services import ArticleService


@login_required
def article_list(request):
    articles = ArticleSelector.get_list(user=request.user)
    return render(request, "articles/list.html", {"articles": articles, "form": ArticleForm()})


@login_required
@require_POST
def article_create(request):
    form = ArticleForm(request.POST)
    if form.is_valid():
        article = ArticleService.create(user=request.user, data=form.cleaned_data)
        if request.htmx:
            # Render hanya partial "item" dari template halaman (Django 6.0+)
            return render(request, "articles/list.html#item", {"article": article})
        return redirect("articles:list")
    if request.htmx:
        response = render(request, "articles/list.html#form", {"form": form}, status=422)
        # Form berisi error menggantikan form itu sendiri, bukan ditambahkan ke #article-list
        return reswap(retarget(response, "#article-form"), "outerHTML")
    articles = ArticleSelector.get_list(user=request.user)
    return render(request, "articles/list.html", {"articles": articles, "form": form}, status=422)
```

### Class-Based Views — Kapan Digunakan

Gunakan CBV hanya jika:
- Butuh inheritance/mixin yang jelas
- View sangat standar (ListView, DetailView, CreateView, UpdateView, DeleteView)
- Membuat reusable base view

Jangan gunakan CBV untuk logika kompleks — lebih baik FBV + service layer.

### Checklist Views

- [ ] Semua view yang butuh auth menggunakan `@login_required` atau `LoginRequiredMixin`
- [ ] POST handler menggunakan `@require_POST` atau `require_http_methods`
- [ ] HTMX request dideteksi dengan `request.htmx` (django-htmx)
- [ ] Error HTMX mengembalikan status `422` dengan `retarget`/`reswap`, dan `htmx-config` di base template mengizinkan swap 422
- [ ] Tidak ada business logic di dalam view — delegasikan ke service layer

---

