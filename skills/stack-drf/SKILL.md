---
name: stack-drf
description: >-
  Panduan Django REST Framework: konfigurasi, struktur API per app, serializer, APIView dan ViewSet, envelope response standar, permission dan isolasi tenant, routing, testing endpoint, dan dokumentasi OpenAPI. Pakai saat membuat atau meninjau endpoint API Django, autentikasi token, atau format response API. Bukan untuk view HTML/HTMX (pakai stack-django).
metadata:
  version: "2.0.0"
  status: active
  domain: stack
  type: knowledge
  phase: build
  roles: "developer, architect"
  tags: "drf, rest-api, serializer, token-auth, response-envelope, multi-tenant"
  inputs: "kebutuhan endpoint API dan model terkait"
  outputs: "serializer, view, URL, permission, dan test API"
  dependencies: "Django + djangorestframework"
  limitations: "Asumsi UI First; proyek API First perlu penyesuaian lewat ADR"
  example: "Buat endpoint API token personal dengan envelope response standar"
  last-reviewed: "2026-11-28"
---

# Django REST Framework

> **Cara memakai**: prinsip dan checklist di file ini selalu berlaku. Detail per topik ada di `references/` (lihat tabel Panduan Detail); baca hanya bagian yang sedang dikerjakan. Konvensi proyek (`AGENTS.md`, `CLAUDE.md`, ADR) menang jika berbeda dengan skill ini.

## Panduan Penggunaan Skill Ini

Skill ini berisi **instruksi operasional** untuk AI/LLM saat mengerjakan endpoint API di proyek Django. Baca seluruh bagian yang relevan sebelum menulis kode. Gunakan checklist di tiap section untuk verifikasi sebelum mengirim jawaban.

> **Konteks arsitektur**: skill ini mengasumsikan proyek **UI First** (Django + HTMX) dengan API untuk akses programatik (token personal, integrasi eksternal), ditambahkan selektif per modul. Untuk proyek **API First**, pertahankan pola serializer, envelope, dan permission di sini, lalu catat perbedaannya di ADR.

---

## 1. Prinsip Utama (Selalu Aktif)

1. **Service layer tetap** — APIView hanya routing + serializer. Logika bisnis tetap di `services/`.
2. **Tenant-aware** — setiap endpoint yang menyentuh data org wajib cek `request.org` dan izin via `libs.permissions`.
3. **Token auth only** — autentikasi API via `TokenAuthentication` (bukan session). Session tetap untuk UI.
4. **Fail fast di serializer** — validasi input di serializer, bukan di view.
5. **Konsistensi response** — format envelope standar (lihat §6).
6. **uv add** — selalu `uv add djangorestframework`, bukan `pip install`.

---

## Panduan Detail

Isi lengkap dipecah per topik agar hanya bagian yang relevan dibaca. Buka file sesuai kebutuhan:

| File | Bagian | Baca saat |
|---|---|---|
| `references/instalasi-konfigurasi.md` | 2. Instalasi & Konfigurasi; 3. Struktur Folder — API di dalam App; 4. Serializer; 5. APIView | mengerjakan topik tersebut |
| `references/format-response-standar-envelope.md` | 6. Format Response Standar (Envelope) | mengerjakan topik tersebut |
| `references/permission-tenant-isolation-di-api.md` | 7. Permission & Tenant Isolation di API; 8. URL Routing API; 9. Testing Endpoint API | mengerjakan topik tersebut |

## 10. Checklist Sebelum Selesai

- [ ] `rest_framework` dan `rest_framework.authtoken` ada di `INSTALLED_APPS`
- [ ] `migrate` sudah dijalankan setelah tambah `authtoken`
- [ ] Endpoint API berada di `apps/<nama>/api/` — bukan di `views/` yang sama dengan Django views
- [ ] APIView tipis — logika bisnis di `services/`
- [ ] Setiap endpoint data org punya filter `org=request.org` atau permission `IsOrgMember`
- [ ] Response memakai envelope `{"data": ...}` atau `{"error": ...}`
- [ ] Test memakai `APIClient`, bukan Django `Client`
- [ ] Token tidak pernah di-log atau tampil di UI lebih dari sekali
- [ ] `uv add djangorestframework` — bukan pip

---

## Referensi Cepat

| Kebutuhan | Solusi |
|---|---|
| Autentikasi API | `TokenAuthentication` (built-in DRF) |
| Autentikasi UI | Session (Django default, tidak berubah) |
| Buat/revoke token | `rest_framework.authtoken.models.Token` |
| Cek izin per-resource | `libs.permissions.has_permission` di service |
| Scope queryset ke org | `filter(org=request.org)` eksplisit |
| Format response | `{"data": ...}` / `{"error": {"code": ..., "message": ...}}` |
| Test client | `rest_framework.test.APIClient` |
| Dokumentasi otomatis | `drf-spectacular` |

---

*Skill ini untuk stack: Django 5 + DRF 3.x + rest_framework.authtoken (UI First). Untuk API First atau frontend SPA, catat penyesuaiannya di ADR.*
