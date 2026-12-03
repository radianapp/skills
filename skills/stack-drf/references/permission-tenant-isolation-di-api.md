# Django REST Framework: Permission, Tenant Isolation, Routing, Testing, OpenAPI

## 7. Permission & Tenant Isolation di API

### Org Aktif Dipilih di DRF, Bukan di Middleware Django

Middleware Django berjalan **sebelum** autentikasi DRF. Untuk `TokenAuthentication`, `request.user` di middleware masih anonim, jadi middleware yang mencari org dari user tidak bekerja untuk request API. Resolve org di permission class, setelah autentikasi.

```python
# apps/core/api/permissions.py
from rest_framework.permissions import BasePermission

from apps.orgs.models import Membership


class IsOrgMember(BasePermission):
    """Resolve org aktif SETELAH autentikasi DRF, lalu pastikan user adalah anggotanya.

    Org dipilih lewat header X-Org-ID. Jangan memakai middleware Django untuk ini:
    middleware berjalan sebelum TokenAuthentication, jadi request.user di sana masih anonim.
    """

    message = "Anda bukan anggota organisasi ini."

    def has_permission(self, request, view):
        org_id = request.headers.get("X-Org-ID")
        if not org_id or not request.user.is_authenticated:
            return False
        membership = (
            Membership.objects.select_related("org").filter(user=request.user, org_id=org_id).first()
        )
        if membership is None:  # sama untuk org yang tidak ada dan org milik orang lain: tidak membocorkan keberadaan
            return False
        request.org = membership.org
        request.membership = membership
        return True
```

Klien memilih org dengan header `X-Org-ID`. Bukan anggota, org tidak ada, atau header kosong: 403 dengan pesan yang sama, sehingga keberadaan org tidak bocor.

### Isolasi Lintas-Org: Wajib

```python
# SALAH: tidak ada filter org
def get_queryset(self):
    return Dataset.objects.all()

# BENAR: selalu scope ke org aktif
def get_queryset(self):
    return Dataset.objects.filter(org=self.request.org).order_by("name", "id")
```

- Jangan mengandalkan manager otomatis berbasis thread-local (`TenantContextMiddleware`) di API; filter `org=request.org` ditulis eksplisit supaya aman di task Celery dan test.
- `get_object()` memakai `get_queryset()`, jadi objek org lain menghasilkan **404** pada detail, update, delete, dan `@action`.
- `org` tidak masuk `fields` serializer; diisi lewat `serializer.save(org=request.org)`.
- Pertimbangkan row-level security PostgreSQL sebagai lapis kedua untuk data sangat sensitif (skill `stack-postgresql`).

### Rate Limit

| Lapis | Melindungi dari |
|---|---|
| DRF `UserRateThrottle` | user terautentikasi yang berlebihan (429) |
| DRF `AnonRateThrottle` | anonim di endpoint publik |
| Nginx `limit_req` di `/api/` | **percobaan token salah** dan banjir request; auth gagal dijawab 401 sebelum throttle DRF dicek |

Endpoint login/pembuatan token dari kredensial (jika ada) diberi throttle khusus (`ScopedRateThrottle`, mis. `5/min`) dan pesan error yang sama untuk user tidak ada dan password salah.

---

## 8. URL Routing API

```python
# apps/datasets/api/urls.py
from rest_framework.routers import DefaultRouter
from .views import DatasetViewSet

router = DefaultRouter()
router.register("datasets", DatasetViewSet, basename="dataset")
urlpatterns = router.urls
```

Versi API di path (`/api/v1/`). Perubahan yang merusak klien (menghapus field, mengubah makna) masuk `/api/v2/`; menambah field opsional tidak butuh versi baru. Nilai `API_VERSION` di `responses.py` mengikuti.

---

## 9. Testing Endpoint API

Kode di bawah dijalankan sebagai suite pytest (16 test lolos, `-W error::DeprecationWarning`).

```python
import pytest
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.urls import reverse
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from apps.datasets.models import Dataset
from apps.orgs.models import Membership, Organization

User = get_user_model()
PASSWORD = "kuda-terbang-88-biru"


@pytest.fixture(autouse=True)
def _locmem_cache(settings):
    settings.CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}
    settings.SECURE_SSL_REDIRECT = False
    cache.clear()


@pytest.fixture
def user(db):
    return User.objects.create_user(username="user1", password=PASSWORD)


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def auth_client(api_client, user):
    api_client.force_authenticate(user=user)
    return api_client


@pytest.fixture
def org(user):
    o = Organization.objects.create(name="Acme")
    Membership.objects.create(user=user, org=o)
    return o


def test_buat_token_berhasil(auth_client):
    resp = auth_client.post(reverse("token-create"))
    assert resp.status_code == 201
    body = resp.json()
    assert body["success"] is True and "key" in body["data"] and body["errors"] is None
    assert body["meta"]["api_version"] == "v1" and body["meta"]["request_id"]


def test_token_dirotasi_bukan_dipakai_ulang(auth_client, user):
    k1 = auth_client.post(reverse("token-create")).json()["data"]["key"]
    k2 = auth_client.post(reverse("token-create")).json()["data"]["key"]
    assert k1 != k2 and Token.objects.filter(user=user).count() == 1


def test_token_bisa_dipakai_auth(api_client, user):
    token = Token.objects.create(user=user)
    api_client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")
    resp = api_client.get(reverse("api-me"))
    assert resp.status_code == 200 and resp.json()["success"] is True


def test_revoke_token(auth_client, user):
    Token.objects.create(user=user)
    assert auth_client.delete(reverse("token-revoke")).status_code == 204
    assert not Token.objects.filter(user=user).exists()


def test_token_revoked_ditolak_dengan_envelope(api_client, user):
    token = Token.objects.create(user=user)
    key = token.key
    token.delete()
    api_client.credentials(HTTP_AUTHORIZATION=f"Token {key}")
    resp = api_client.get(reverse("api-me"))
    assert resp.status_code == 401
    assert resp.json()["success"] is False and resp.json()["errors"]["code"] == "authentication_failed"
    assert resp["WWW-Authenticate"].startswith("Token")


def test_tanpa_kredensial_401_bukan_403(api_client):
    resp = api_client.get(reverse("api-me"))
    assert resp.status_code == 401 and resp.json()["errors"]["code"] == "not_authenticated"


def test_validasi_error_422_dengan_details(auth_client, org):
    resp = auth_client.post("/api/v1/datasets/", {"name": ""}, format="json", headers={"X-Org-ID": str(org.id)})
    assert resp.status_code == 422
    body = resp.json()
    assert body["errors"]["code"] == "validation_error" and "name" in body["errors"]["details"]


def test_list_berpagination_envelope(auth_client, org):
    Dataset.objects.bulk_create([Dataset(org=org, name=f"d{i:02d}") for i in range(25)])
    resp = auth_client.get("/api/v1/datasets/?page_size=10", headers={"X-Org-ID": str(org.id)})
    body = resp.json()
    assert resp.status_code == 200 and len(body["data"]) == 10
    assert body["meta"]["pagination"]["total_items"] == 25 and body["meta"]["pagination"]["has_next"] is True


def test_page_size_dibatasi(auth_client, org):
    Dataset.objects.bulk_create([Dataset(org=org, name=f"d{i:03d}") for i in range(150)])
    resp = auth_client.get("/api/v1/datasets/?page_size=100000", headers={"X-Org-ID": str(org.id)})
    assert len(resp.json()["data"]) == 100


def test_isolasi_org_tidak_bisa_lihat_atau_ubah_data_org_lain(auth_client, org):
    lain = Organization.objects.create(name="Lain")
    ds_lain = Dataset.objects.create(org=lain, name="rahasia")
    h = {"X-Org-ID": str(org.id)}
    assert auth_client.get(f"/api/v1/datasets/{ds_lain.id}/", headers=h).status_code == 404
    assert auth_client.post(f"/api/v1/datasets/{ds_lain.id}/publish/", headers=h).status_code == 404
    assert auth_client.get("/api/v1/datasets/", headers={"X-Org-ID": str(lain.id)}).status_code == 403  # bukan anggota


def test_org_tidak_bisa_diisi_dari_body(auth_client, org):
    lain = Organization.objects.create(name="Lain")
    resp = auth_client.post("/api/v1/datasets/", {"name": "x", "org": str(lain.id)}, format="json", headers={"X-Org-ID": str(org.id)})
    assert resp.status_code == 201 and Dataset.objects.get(name="x").org_id == org.id


def test_token_auth_dengan_org(api_client, user, org):
    token = Token.objects.create(user=user)
    api_client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}", HTTP_X_ORG_ID=str(org.id))
    assert api_client.get("/api/v1/datasets/").status_code == 200


def test_throttle_429_untuk_user_terautentikasi(auth_client):
    from rest_framework.throttling import UserRateThrottle
    UserRateThrottle.THROTTLE_RATES = {"anon": "30/min", "user": "2/min"}
    try:
        codes = [auth_client.get(reverse("api-me")).status_code for _ in range(4)]
        assert codes[:2] == [200, 200] and codes[2] == 429
        resp = auth_client.get(reverse("api-me"))
        assert resp.json()["errors"]["code"] == "throttled" and "Retry-After" in resp
    finally:
        UserRateThrottle.THROTTLE_RATES = {"anon": "30/min", "user": "300/min"}


def test_token_salah_tidak_kena_throttle_drf(api_client, db):
    """Auth gagal dijawab 401 sebelum throttle dicek, jadi brute force token harus dibatasi di Nginx."""
    from rest_framework.throttling import AnonRateThrottle
    AnonRateThrottle.THROTTLE_RATES = {"anon": "2/min", "user": "300/min"}
    try:
        api_client.credentials(HTTP_AUTHORIZATION="Token salah")
        assert {api_client.get(reverse("api-me")).status_code for _ in range(5)} == {401}
    finally:
        AnonRateThrottle.THROTTLE_RATES = {"anon": "30/min", "user": "300/min"}


def test_error_tak_terduga_500_tanpa_stack_trace(auth_client, monkeypatch):
    from apps.tokens.api import views
    monkeypatch.setattr(views.token_service, "revoke_token", lambda **kw: 1 / 0)
    resp = auth_client.delete(reverse("token-revoke"))
    assert resp.status_code == 500
    assert resp.json()["errors"]["code"] == "internal_server_error" and "ZeroDivision" not in resp.content.decode()


def test_schema_openapi_hanya_admin(api_client, user):
    assert api_client.get(reverse("api-schema")).status_code == 401
    admin = User.objects.create_superuser(username="adm", password=PASSWORD)
    api_client.force_authenticate(admin)
    assert api_client.get(reverse("api-schema")).status_code == 200
```

### Matriks Test Minimum per Endpoint

| Skenario | Harapan |
|---|---|
| Sukses | status benar, `success: true`, `errors: null`, `meta.request_id` ada |
| Tanpa kredensial | 401 + `WWW-Authenticate` + `errors.code = not_authenticated` |
| Token salah/dicabut | 401, `authentication_failed` |
| Bukan anggota org | 403 |
| Objek org lain | 404 (detail, update, delete, action) |
| Input salah | 422 + `errors.details` per field |
| `org`/`owner` dikirim di body | diabaikan |
| Pagination | `meta.pagination`, `page_size` dibatasi |
| Error tak terduga | 500 + `internal_server_error`, tanpa nama exception di body |

| Kebutuhan | Cara |
|---|---|
| Logika endpoint (bukan auth) | `api_client.force_authenticate(user=user)` |
| Alur token end-to-end | `api_client.credentials(HTTP_AUTHORIZATION=f"Token {key}")` |
| Endpoint publik | `api_client` tanpa auth |

Fixture `_locmem_cache` (autouse) mengganti cache Redis agar test tidak butuh server Redis dan throttle tidak bocor antar test.

---

## 10. OpenAPI dengan drf-spectacular

```bash
uv run python manage.py spectacular --file schema.yml --validate   # di CI: gagal bila ada error skema
```

- `SERVE_PERMISSIONS` admin (lihat settings); jangan buka `/api/schema/` dan UI Swagger ke publik bila API internal.
- `@extend_schema(request=..., responses=...)` pada `APIView`; ViewSet dibaca otomatis dari serializer.
- `get_queryset` yang memakai `request.org` wajib menangani `swagger_fake_view` (contoh di bagian 5), kalau tidak skema gagal atau memberi peringatan tipe parameter.
- Skema menggambarkan serializer/pagination; bentuk envelope pada respons non-list (`success_response`) tidak otomatis tercermin. Untuk dokumentasi klien yang ketat, tambahkan helper `envelope(serializer)` yang membungkus komponen skema, atau jelaskan envelope di `description` API.
- Simpan `schema.yml` hasil build sebagai artefak CI untuk deteksi perubahan yang merusak klien.

---
