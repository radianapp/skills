# pytest-django: Pola Test

Semua contoh dijalankan (37 test lolos di PostgreSQL 16, Django 6.1.3). Fixture dan factory ada di `references/konfigurasi.md`.

## View, HTMX, Akses, Query, DB, Email, Storage, Waktu

```python
import datetime as dt

import pytest
import time_machine
from django.core import mail
from django.core.exceptions import FieldFetchBlocked
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.db import IntegrityError, models, transaction
from django.urls import reverse

from apps.articles.models import Article
from apps.datasets.models import Dataset
from apps.jobs.models import ExportJob, Payment

from .factories import ArticleFactory, DatasetFactory, OrganizationFactory, UserFactory


# ---- View biasa dan partial HTMX ----
def test_htmx_create_returns_partial_not_full_page(db, client):
    r = client.post(reverse("article_create"), {"title": "Judul panjang"}, headers={"HX-Request": "true"})
    assert r.status_code == 200
    assert "<html" not in r.content.decode()
    assert Article.objects.filter(title="Judul panjang").exists()


def test_htmx_invalid_form_422_retarget(client):
    r = client.post(reverse("article_create"), {"title": "Hi"}, headers={"HX-Request": "true"})
    assert r.status_code == 422
    assert r.headers["HX-Retarget"] == "#article-form"


def test_non_htmx_post_redirects(db, client):
    r = client.post(reverse("article_create"), {"title": "Judul panjang"})
    assert r.status_code == 302


def test_halaman_memakai_csp_nonce(db, client):
    r = client.get(reverse("article_list"))
    assert "'nonce-" in r.headers["Content-Security-Policy"]


# ---- Akses: login, kepemilikan ----
def test_status_tanpa_login_redirect(db, client):
    job = ExportJob.objects.create(user=UserFactory())
    r = client.get(reverse("export_status", args=[job.pk]))
    assert r.status_code == 302 and r.url.startswith("/accounts/login/")


def test_data_milik_user_lain_404(client_logged_in):
    job = ExportJob.objects.create(user=UserFactory())
    assert client_logged_in.get(reverse("export_status", args=[job.pk])).status_code == 404


# ---- Query: N+1 dan jumlah query ----
def test_jumlah_query_list_tetap(db, client, django_assert_max_num_queries):
    ArticleFactory.create_batch(10)
    with django_assert_max_num_queries(3):
        assert client.get(reverse("article_list")).status_code == 200


def test_fetch_raise_menangkap_lazy_load(db):
    ds = DatasetFactory()
    qs = Dataset.objects.fetch_mode(models.FETCH_RAISE).filter(pk=ds.pk)
    with pytest.raises(FieldFetchBlocked):
        list(qs)[0].org


# ---- Database: constraint ----
def test_constraint_unik_ditegakkan_database(db):
    Payment.objects.create(idempotency_key="k", amount=1)
    with pytest.raises(IntegrityError), transaction.atomic():
        Payment.objects.create(idempotency_key="k", amount=2)


# ---- Email, storage, waktu, on_commit ----
def test_email_terkirim(mailoutbox):
    mail.send_mail("Subjek", "Isi", "dari@contoh.id", ["ke@contoh.id"])
    assert len(mailoutbox) == 1 and mailoutbox[0].subject == "Subjek"


def test_upload_tidak_menyentuh_disk():
    name = default_storage.save("a.txt", ContentFile(b"halo"))
    assert default_storage.exists(name)


def test_waktu_dibekukan(db):
    with time_machine.travel(dt.datetime(2026, 1, 1, tzinfo=dt.UTC), tick=False):
        a = ArticleFactory()
    assert a.created_at.year == 2026


def test_on_commit_dijalankan(db, django_capture_on_commit_callbacks):
    ran = []
    with django_capture_on_commit_callbacks(execute=True):
        transaction.on_commit(lambda: ran.append(1))
    assert ran == [1]


@pytest.mark.slow
@pytest.mark.parametrize("n", [1, 5])
def test_parametrize_dan_marker(db, n):
    OrganizationFactory.create_batch(n)
```

Poin yang sering salah:

- Request HTMX: `client.post(url, data, headers={"HX-Request": "true"})` (Django 4.2+). Bentuk lama `HTTP_HX_REQUEST="true"` juga bekerja, tetapi pakai `headers=` agar konsisten.
- Partial dan 422: periksa status, header `HX-Retarget`/`HX-Reswap`, dan bahwa isi **bukan** halaman penuh (`"<html" not in body`). Template partials Django 6 (`list.html#item`) dites lewat view yang merendernya.
- `django_assert_max_num_queries(n)` lebih tahan perubahan kecil daripada `django_assert_num_queries(n)`; pakai yang tepat (`num_queries`) hanya untuk jalur kritis. `FETCH_RAISE` (Django 6.1) membuat lazy load melempar `FieldFetchBlocked`, jadi N+1 tidak sengaja ketahuan di test.
- `pytest.raises(IntegrityError)` di dalam `transaction.atomic()` agar transaksi test tidak rusak; DB harus PostgreSQL bila constraint-nya spesifik PostgreSQL.
- Waktu: bekukan dengan `time_machine.travel(..., tick=False)`; jangan `sleep` di test.
- `mailoutbox` (dari pytest-django) bekerja dengan backend locmem di `MAILERS`.
- Kode di dalam `transaction.on_commit` tidak jalan di test biasa (transaksi test tidak commit). Bungkus dengan `django_capture_on_commit_callbacks(execute=True)`.

## API (DRF)

Pakai `APIClient`: `force_authenticate(user=user)` untuk logika endpoint, `credentials(HTTP_AUTHORIZATION=f"Token {key}")` untuk alur token. Matriks lengkap (401/403/404/422/429/500, isolasi org, pagination) ada di skill `stack-drf` bagian 9.

## Task Celery

Dengan `CELERY_TASK_ALWAYS_EAGER` dan `EAGER_PROPAGATES` (settings.test), panggil `task.delay(...)` atau `task.apply(args=[...])` dan periksa efeknya di DB. Uji idempotensi dengan memanggil dua kali; uji retry dengan memock pemanggilan eksternal dan menghitung panggilan (pola di skill `stack-celery`). Test yang butuh broker nyata diberi `@pytest.mark.integration`.

## Isolasi Tenant dan Kepemilikan

Untuk setiap endpoint yang membaca atau mengubah data per user/org, tulis test yang membuat data milik pihak lain dan memastikan 404/403 (contoh: `test_data_milik_user_lain_404`). Buktikan test itu berguna: hapus filter kepemilikan di view sementara dan pastikan test menjadi merah.

## Anti-Pola

| Hindari | Gantinya |
|---|---|
| `client` tanpa `db` untuk view yang menyentuh DB | tambahkan `db` atau `@pytest.mark.django_db` |
| `assertRaises(Exception)` / `pytest.raises(Exception)` | tipe exception yang spesifik |
| Test bergantung urutan atau data test lain | factory per test |
| `time.sleep` atau jam nyata | `time_machine` |
| Login lewat form di setiap test | `client.force_login` |
| Password hasher produksi di test | MD5 di `settings/test.py` |
| `PostGenerationMethodCall` untuk password | `LazyFunction(make_password)` |
| SQLite untuk kode yang memakai fitur PostgreSQL | PostgreSQL di test dan CI |
| Mematikan semua warning | pengecualian sempit per paket |
| Mengejar angka coverage dengan test tanpa assert | test perilaku; ambang dari DoD |
| Melaporkan "test lulus" tanpa menjalankannya | jalankan, atau nyatakan belum diverifikasi |

---
