---
name: stack-pytest-django
description: >-
  Konvensi menulis test Django dengan pytest dan pytest-django: lokasi file,
  fixture di conftest, akses database, factory, test view biasa dan partial
  HTMX, status 422 untuk validasi form, test aturan bisnis tanpa DB, coverage,
  dan perintah menjalankan test. Pakai saat menambah fitur atau memperbaiki
  bug di proyek Django, saat user meminta unit test/test coverage, atau saat
  menyiapkan konfigurasi pytest. Perintah eksekusi mengikuti konvensi proyek
  (mis. uv run pytest).
metadata:
  version: "1.0.0"
  status: active
  domain: stack
  type: knowledge
  phase: build
  roles: "developer, qa-engineer"
  tags: "pytest, django, testing, htmx, coverage, fixtures"
  inputs: "kode Django"
  outputs: "test pytest yang lulus"
  requires: ""
  next: ""
  dependencies: "pytest, pytest-django; factory-boy dan pytest-cov (opsional)"
  limitations: "Tidak mencakup test E2E browser (lihat qa-uat-release)"
  example: "Buat test untuk view pengajuan cuti"
  last-reviewed: "2026-11-28"
---

# pytest-django

## Setup

```toml
# pyproject.toml
[tool.pytest.ini_options]
DJANGO_SETTINGS_MODULE = "config.settings.test"
python_files = ["test_*.py"]
addopts = "-ra --strict-markers"
```

## Konvensi

1. **Lokasi:** ikuti proyek. Default: `tests/` yang mencerminkan struktur app
   (`tests/apps/leave/test_views.py`) atau `apps/<app>/tests/`. Satu gaya saja per proyek.
2. **Database:** `@pytest.mark.django_db` hanya untuk test yang menyentuh DB; aturan bisnis
   murni dites tanpa DB (lihat `dev-code-patterns` pola 5).
3. **Fixture** yang dipakai ulang (`user`, `client_logged_in`, factory) di `conftest.py`.
   Pakai factory (`factory_boy`) daripada membuat objek manual berulang.
4. **Nama test** menjelaskan perilaku: `test_reject_when_end_date_before_start_date`.
5. **Satu perilaku per test**; susun Arrange → Act → Assert.

## Test View dan HTMX

```python
@pytest.mark.django_db
def test_list_returns_partial_for_htmx(client_logged_in):
    response = client_logged_in.get(reverse("leave:list"), HTTP_HX_REQUEST="true")
    assert response.status_code == 200
    assert "<html" not in response.content.decode()       # partial, bukan halaman penuh

@pytest.mark.django_db
def test_invalid_form_returns_422(client_logged_in):
    response = client_logged_in.post(reverse("leave:create"), {"start": "2026-12-10", "end": "2026-12-01"},
                                     HTTP_HX_REQUEST="true")
    assert response.status_code == 422
```

Bila proyek memakai konvensi 422 untuk error validasi HTMX, buktikan di test. Uji juga akses
tanpa login dan akses ke data milik pengguna lain (harus 403/404).

## Menjalankan

```bash
pytest                          # atau perintah proyek, mis. `uv run pytest`
pytest --cov=apps --cov-report=term-missing
pytest -k "leave and not slow"
```

Target coverage mengikuti konvensi proyek; fokus pada logika bisnis dan alur kritis, bukan
angka semata. Laporkan hasil test yang benar-benar dijalankan.
