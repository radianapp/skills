---
name: stack-drf
description: >-
  Panduan Django REST Framework untuk Django 6: konfigurasi, struktur API per app, serializer, APIView dan ViewSet, envelope response standar dengan exception handler dan pagination, token auth, throttling, permission dan isolasi tenant (org dari header, bukan middleware), routing, testing endpoint, dan OpenAPI dengan drf-spectacular. Pakai saat membuat atau meninjau endpoint API Django, autentikasi token, atau format response/error API. Bukan untuk view HTML/HTMX (pakai stack-django).
metadata:
  version: "3.0.0"
  status: active
  domain: stack
  type: knowledge
  phase: build
  roles: "developer, architect"
  tags: "drf, rest-api, serializer, token-auth, response-envelope, exception-handler, pagination, throttling, openapi, multi-tenant"
  inputs: "kebutuhan endpoint API dan model terkait"
  outputs: "serializer, view, URL, permission, dan test API dengan envelope konsisten"
  dependencies: "Django 6.x, djangorestframework 3.18+, drf-spectacular 0.30+, skill stack-django"
  limitations: "Asumsi UI First; proyek API First perlu penyesuaian lewat ADR. Token bawaan DRF disimpan plaintext dan tanpa kedaluwarsa"
  example: "Buat endpoint dataset per organisasi dengan envelope response, 422 untuk validasi, dan pagination"
  last-reviewed: "2026-12-02"
---

# Django REST Framework

> **Cara memakai**: prinsip dan checklist di file ini selalu berlaku. Detail per topik ada di `references/`; baca hanya bagian yang sedang dikerjakan. Konvensi proyek (`AGENTS.md`, `CLAUDE.md`, ADR) menang jika berbeda dengan skill ini.

Skill ini memakai **satu** envelope untuk semua respons API (sukses, error, list). Bentuknya didefinisikan sekali di `references/format-response-standar-envelope.md`; jangan menulis variasi lain (`{"data": ...}` atau `{"error": ...}` tanpa field lain adalah bentuk lama yang sudah tidak dipakai).

> **Konteks arsitektur**: proyek **UI First** (Django + HTMX) dengan API untuk akses programatik (token personal, integrasi). Untuk proyek **API First**, pertahankan serializer, envelope, dan permission di sini, lalu catat perbedaannya di ADR.

## Versi

| Paket | Versi | Catatan |
|---|---|---|
| Django | 6.1+ (target 6.2 LTS, rilis April 2027) | lihat skill `stack-django` |
| djangorestframework | 3.18+ | 3.18.3 mendukung Django 5.2, 6.0, 6.1 |
| drf-spectacular | 0.30+ | classifier Django sampai 6.0; diuji berjalan di 6.1.3. Cek lagi sebelum naik ke 6.2 |

## 1. Prinsip Utama (Selalu Aktif)

1. **Service layer tetap**: view API hanya routing + serializer + envelope. Logika bisnis di `services/`.
2. **Tenant-aware**: endpoint data org memakai `IsOrgMember`, queryset di-scope ke `request.org`, `org` tidak pernah dibaca dari body.
3. **Token auth untuk API**, session untuk UI. Token bawaan DRF punya batasan keamanan (bagian 11).
4. **Fail fast di serializer**: validasi input di serializer, bukan di view.
5. **Satu envelope, satu exception handler**: error 401/403/404/422/429/500 otomatis ber-envelope; view tidak menulis error manual.
6. **Status HTTP tetap bermakna**: jangan 200 dengan error di body.
7. **uv**: `uv add djangorestframework drf-spectacular`.

## Panduan Detail

| File | Bagian | Baca saat |
|---|---|---|
| `references/instalasi-konfigurasi.md` | 2. Instalasi & settings; 3. Struktur folder; 4. Serializer; 5. APIView & ViewSet | membuat endpoint baru |
| `references/format-response-standar-envelope.md` | 6. Envelope, helper, exception handler, pagination | menulis response atau error |
| `references/permission-tenant-isolation-di-api.md` | 7. Permission & tenant; 8. Routing; 9. Testing; 10. OpenAPI | permission, isolasi org, test, dokumentasi |

## 10. Checklist Sebelum Selesai

- [ ] `rest_framework`, `rest_framework.authtoken`, `drf_spectacular` di `INSTALLED_APPS`; `migrate` dijalankan
- [ ] `EXCEPTION_HANDLER` dan `DEFAULT_PAGINATION_CLASS` menunjuk ke handler/pagination envelope proyek
- [ ] Endpoint API di `apps/<nama>/api/`, bukan di `views/` Django
- [ ] View tipis; logika bisnis di `services/`
- [ ] Endpoint data org: `permission_classes = [IsOrgMember]`, `get_queryset` memfilter `org=request.org`, `org` bukan field serializer yang bisa ditulis
- [ ] Respons sukses lewat `success_response(request, ...)`; list lewat `EnvelopePagination`; error cukup `raise` exception DRF
- [ ] Validasi gagal = 422 dengan `errors.details`; tanpa kredensial = 401 dengan `WWW-Authenticate`
- [ ] Queryset list punya `order_by` yang deterministik; `max_page_size` diset
- [ ] Throttle aktif untuk user; rate limit Nginx untuk `/api/` (percobaan token salah tidak kena throttle DRF)
- [ ] Test memakai `APIClient`: sukses, 401, 403, 404, 422, isolasi lintas org, dan 500 tanpa stack trace
- [ ] Skema OpenAPI hanya untuk admin atau jaringan internal; `swagger_fake_view` ditangani di `get_queryset`
- [ ] Token tidak pernah di-log; kunci hanya dikembalikan saat dibuat

## 11. Batasan Token Bawaan DRF

`rest_framework.authtoken.Token` menyimpan kunci **plaintext**, satu token per user, tanpa kedaluwarsa dan tanpa scope. Konsekuensi: siapa pun yang membaca tabel (backup, admin) bisa memakai token. Untuk integrasi sensitif atau banyak klien, catat di ADR dan pakai model token sendiri (hash SHA-256 di database, prefix tampil, `expires_at`, `last_used_at`, banyak token per user). Selama memakai token bawaan: rotasi saat dibuat (`rotate_token`), cabut saat user dinonaktifkan, dan jangan menampilkan kunci lagi setelah pembuatan.

## Referensi Cepat

| Kebutuhan | Solusi |
|---|---|
| Autentikasi API | `TokenAuthentication` dulu (401 + `WWW-Authenticate`), lalu `SessionAuthentication` |
| Response sukses | `success_response(request, data, message, status_code)` |
| Response error | `raise ValidationError / NotFound / PermissionDenied`; handler membungkus |
| List | `pagination_class = EnvelopePagination` (`page`, `page_size`, maks 100) |
| Scope ke org | `IsOrgMember` + `filter(org=request.org)` |
| Rate limit | `DEFAULT_THROTTLE_RATES` (user) + Nginx `limit_req` (anon dan auth gagal) |
| Test | `rest_framework.test.APIClient` |
| Dokumentasi | `drf-spectacular` (`SERVE_PERMISSIONS` admin) |

---

*Stack: Django 6 + DRF 3.18 + authtoken + drf-spectacular (UI First).*
