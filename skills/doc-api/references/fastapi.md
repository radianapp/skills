# FastAPI

Diuji dengan FastAPI 0.165.0 (Starlette 1.10, Pydantic 2.14). FastAPI membangkitkan OpenAPI
**3.1.0** dari kode (`app.openapi()`); spec lolos `openapi-spec-validator`.

## 1. Jebakan yang teramati

| Kode | Akibat di spec dan perilaku |
|---|---|
| `authorization: str = Header(...)` | Spec hanya punya parameter header, **tanpa** `securitySchemes`; tanpa header klien mendapat **422** (bukan 401) |
| `HTTPException(404, detail={"code": ..., "message": ...})` | Body nyata `{"detail": {"code": ..., "message": ...}}`; skema error harus memuat pembungkus `detail` |
| Tanpa `responses=` | Spec hanya memuat status sukses dan 422 validasi; 401/404/409 tidak muncul |
| `responses={422: {"model": ErrorX}}` | Menimpa dokumentasi 422 validasi bawaan (`HTTPValidationError` hilang dari operasi itu) |
| Error validasi bawaan | `{"detail": [{"type", "loc", "msg", "input"}]}`, berbeda dari error buatan sendiri |
| `HTTPBearer()` | Tanpa header atau skema salah: 401 `{"detail": "Not authenticated"}` + `WWW-Authenticate: Bearer` di versi ini (versi lama memberi 403; cek versi Anda) |

## 2. Pola yang disarankan

```python
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

app = FastAPI(title="Orders API", version="1.0.0")
bearer = HTTPBearer(auto_error=False)  # securitySchemes masuk spec; bentuk 401 ditulis sendiri


class ErrorBody(BaseModel):
    code: str = Field(examples=["ORDER_NOT_FOUND"])
    message: str


class ErrorResponse(BaseModel):
    """Bentuk nyata HTTPException(detail={...}): dibungkus 'detail'."""
    detail: ErrorBody


def require_token(cred: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]) -> str:
    if cred is None:
        raise HTTPException(401, {"code": "UNAUTHORIZED", "message": "Token tidak ada atau tidak valid"},
                            headers={"WWW-Authenticate": "Bearer"})
    return cred.credentials


ERR = {401: {"model": ErrorResponse, "description": "Token tidak ada atau tidak valid"},
       404: {"model": ErrorResponse, "description": "Pesanan tidak ditemukan"}}

# 422 dipakai validasi bawaan DAN aturan bisnis: dokumentasikan keduanya, jangan menimpa.
UNPROCESSABLE = {422: {
    "description": "Validasi gagal (HTTPValidationError) atau aturan bisnis REFUND_NOT_ALLOWED (ErrorResponse)",
    "content": {"application/json": {"schema": {"anyOf": [
        {"$ref": "#/components/schemas/HTTPValidationError"},
        {"$ref": "#/components/schemas/ErrorResponse"},
    ]}}},
}}


@app.post("/orders/{order_id}/refund", status_code=201, response_model=RefundOut,
          summary="Ajukan refund", operation_id="request_refund", tags=["orders"],
          responses={**ERR, **UNPROCESSABLE})
def refund(order_id: int, body: RefundIn, token: Annotated[str, Depends(require_token)]):
    ...
```

- `response_model` untuk setiap respons sukses; `operation_id` eksplisit.
- Komponen yang dirujuk lewat `$ref` manual (`ErrorResponse`) harus dipakai di tempat lain lewat
  `model` agar ikut terdaftar; `HTTPValidationError` terdaftar otomatis bila ada body/parameter.
- Mengganti `Header(...)` ke `HTTPBearer` mengubah status tanpa header dari 422 ke 401. Itu
  perubahan perilaku: usulkan dan minta persetujuan, jangan diam-diam.
- Meratakan `{"detail": {...}}` menjadi format proyek lewat `@app.exception_handler(HTTPException)`
  juga perubahan perilaku dengan aturan yang sama.

## 3. Ekspor dan validasi

```python
# scripts/export_openapi.py
import json, sys
from openapi_spec_validator import validate
from app.main import app

spec = app.openapi()
validate(spec)
json.dump(spec, open(sys.argv[1] if len(sys.argv) > 1 else "openapi.json", "w"), indent=2, ensure_ascii=False)
```

Simpan hasilnya di repo dan cek perbedaannya di CI seperti pada DRF.

## 4. Test kontrak

```python
from fastapi.testclient import TestClient
from openapi_schema_validator import OAS31Validator, validate

from app.main import app

SPEC = app.openapi()
client = TestClient(app)


def assert_matches_schema(resp, path, method):
    doc = SPEC["paths"][path][method]["responses"].get(str(resp.status_code))
    assert doc, f"{method.upper()} {path} {resp.status_code} tidak didokumentasikan"
    schema = doc["content"]["application/json"]["schema"]
    validate(resp.json(), {"components": SPEC["components"], **schema}, cls=OAS31Validator)


def test_refund_contract():
    h = {"Authorization": "Bearer t"}
    assert_matches_schema(client.post("/orders/1/refund", headers=h, json={"reason": "rusak"}), "/orders/{order_id}/refund", "post")  # 201
    assert_matches_schema(client.post("/orders/1/refund", headers=h, json={}), "/orders/{order_id}/refund", "post")                 # 422 validasi
    assert_matches_schema(client.post("/orders/9/refund", headers=h, json={"reason": "x"}), "/orders/{order_id}/refund", "post")    # 404
    assert_matches_schema(client.post("/orders/1/refund", json={"reason": "x"}), "/orders/{order_id}/refund", "post")               # 401
```

**Teramati**: dengan pola di bagian 2, 200/201/401/404/422 validasi/422 bisnis semuanya cocok
dengan spec.
