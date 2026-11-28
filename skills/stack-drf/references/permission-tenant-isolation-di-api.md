# Django REST Framework: Permission & Tenant Isolation di API

## 7. Permission & Tenant Isolation di API

### Permission Class Custom — Cek Tenant

```python
# apps/core/api/permissions.py
from rest_framework.permissions import BasePermission


class IsOrgMember(BasePermission):
    """
    TUJUAN: Pastikan request.user adalah member org aktif (request.org).
    Dipakai di endpoint yang mengakses data org.
    """

    def has_permission(self, request, view):
        org = getattr(request, "org", None)
        if org is None:
            return False
        from apps.orgs.models import Membership
        return Membership.objects.filter(user=request.user, org=org).exists()
```

Pakai di view:
```python
class DatasetListView(APIView):
    permission_classes = [IsAuthenticated, IsOrgMember]

    def get(self, request):
        # request.org sudah di-set oleh ActiveOrgMiddleware
        datasets = Dataset.objects.filter(org=request.org)
        ...
```

### Isolasi Lintas-Org — Wajib

```python
# ❌ SALAH — tidak ada filter org
def get_queryset(self):
    return Dataset.objects.all()

# ✅ BENAR — selalu scope ke org aktif
def get_queryset(self):
    return Dataset.objects.filter(org=self.request.org)
```

Untuk model yang extends `OrgOwnedModel`: `objects` manager sudah filter otomatis via `TenantContextMiddleware` — tapi di API view **tetap eksplisit** filter `org=request.org` agar tidak bergantung pada thread-local state yang mungkin tidak aktif di beberapa konteks (task, test).

---

## 8. URL Routing API

```python
# apps/tokens/api/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path("token/", views.TokenCreateView.as_view(), name="token-create"),
    path("token/revoke/", views.TokenRevokeView.as_view(), name="token-revoke"),
]

# config/urls.py
from django.urls import include, path

urlpatterns = [
    # ...
    path("api/v1/", include([
        path("", include("apps.tokens.api.urls")),
        # Fase 4+: path("datasets/", include("apps.datasource.api.urls")),
    ])),
]
```

---

## 9. Testing Endpoint API

```python
# tests/api/test_token.py
# Contoh: test token API personal

import pytest
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework.authtoken.models import Token

from apps.accounts.models import User

PASSWORD = "kuda-terbang-88-biru"


@pytest.fixture
def user(db):
    return User.objects.create_user(email="user@contoh.id", password=PASSWORD)


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def auth_client(api_client, user):
    api_client.force_authenticate(user=user)
    return api_client


@pytest.mark.django_db
def test_buat_token_berhasil(auth_client, user):
    resp = auth_client.post(reverse("token-create"))
    assert resp.status_code == 201
    body = resp.json()
    assert body["success"] is True
    assert "key" in body["data"]
    assert "meta" in body


@pytest.mark.django_db
def test_token_bisa_dipakai_auth(api_client, user):
    token = Token.objects.create(user=user)
    api_client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")
    resp = api_client.get(reverse("api-me"))  # endpoint test
    assert resp.status_code == 200
    assert resp.json()["success"] is True


@pytest.mark.django_db
def test_revoke_token(auth_client, user):
    Token.objects.create(user=user)
    resp = auth_client.delete(reverse("token-revoke"))
    assert resp.status_code == 204  # no body
    assert not Token.objects.filter(user=user).exists()


@pytest.mark.django_db
def test_token_revoked_ditolak(api_client, user):
    token = Token.objects.create(user=user)
    key = token.key
    token.delete()
    api_client.credentials(HTTP_AUTHORIZATION=f"Token {key}")
    resp = api_client.get(reverse("api-me"))
    assert resp.status_code == 401
    assert resp.json()["success"] is False
```

### Fixture APIClient vs force_authenticate

| Kebutuhan | Cara |
|---|---|
| Test logika endpoint (bukan auth) | `api_client.force_authenticate(user=user)` |
| Test flow token end-to-end | `api_client.credentials(HTTP_AUTHORIZATION=f"Token {key}")` |
| Test endpoint publik | `api_client` tanpa auth |

---

