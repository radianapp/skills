---
name: doc-api
description: >-
  Dokumentasikan API HTTP secara API-first dengan OpenAPI 3: kontrak endpoint
  (path, method, parameter, request/response schema, kode status, error,
  autentikasi, contoh), konsistensi dengan kode, dan publikasi (Swagger
  UI/Redoc). Pakai saat membuat atau mengubah endpoint, saat user meminta
  dokumentasi API/Swagger/OpenAPI, atau sebelum API dipakai pihak lain.
  Generator per framework (drf-spectacular, FastAPI, dll.) ada di references.
  Bukan untuk dokumentasi alur modul internal (pakai doc-module).
metadata:
  version: "1.0.1"
  status: active
  domain: doc
  type: process
  phase: design
  roles: "developer, architect"
  tags: "api, openapi, swagger, contract, documentation, api-first"
  inputs: "desain endpoint atau kode API"
  outputs: "spesifikasi OpenAPI (YAML/JSON) dan/atau anotasi di kode; halaman dokumentasi"
  requires: ""
  next: "doc-module"
  dependencies: "Generator OpenAPI sesuai framework (opsional)"
  limitations: "Tidak mencakup API non-HTTP (gRPC, GraphQL) selain catatan singkat"
  example: "Buatkan dokumentasi OpenAPI untuk endpoint refund"
  last-reviewed: "2026-11-28"
---

# Dokumentasi API (OpenAPI)

Kontrak API ditulis **sebelum atau bersamaan** dengan kode dan menjadi sumber kebenaran
bagi klien. Ikuti konvensi proyek (lokasi spec, generator) bila sudah ada.

## Langkah

1. **Tentukan sumber spec.** Pilih satu dan sebutkan:
   - *Code-first*: anotasi di kode menghasilkan spec (mis. drf-spectacular, FastAPI).
   - *Spec-first*: `openapi.yaml` ditulis manual, kode mengikuti.
2. **Untuk setiap endpoint** isi: `summary` (satu kalimat), `description` (perilaku dan
   aturan bisnis penting), `operationId` stabil, `tags`, parameter (path/query/header)
   beserta tipe dan batas, request body schema, response per kode status (200/201/204,
   400/422 validasi, 401/403, 404, 409, 429, 5xx bila relevan), dan contoh.
3. **Error konsisten**: satu schema error untuk semua endpoint, mis.
   `{code, message, details, request_id}` dengan `code` stabil. Error validasi bawaan
   framework (mis. 422 FastAPI, 400 DRF) sering memakai format lain: dokumentasikan apa
   adanya, tandai sebagai ketidakkonsistenan, dan usulkan handler kustom
   (`RequestValidationError` di FastAPI, `EXCEPTION_HANDLER` di DRF). Jangan mengubah
   perilaku API tanpa persetujuan.
4. **Keamanan**: `securitySchemes` (bearer/cookie/API key) dan `security` per endpoint;
   tandai endpoint publik secara eksplisit.
5. **Versi dan perubahan**: versi API di `info.version`; perubahan yang memutus kompatibilitas
   dicatat dan butuh versi baru atau masa deprecasi (`deprecated: true`).
6. **Validasi**: spec lolos linter/validator (mis. `openapi-spec-validator`, Spectral) dan
   cocok dengan perilaku kode (test kontrak atau perbandingan respons nyata).
7. **Publikasi**: Swagger UI/Redoc di lingkungan non-produksi atau terautentikasi; jangan
   membuka dokumentasi internal ke publik tanpa keputusan.

## Aturan

- Jangan menulis contoh dengan token, password, atau data pribadi asli.
- Nama field konsisten (snake_case atau camelCase, satu saja) di seluruh API.
- Docstring kode tetap ditulis untuk developer; spec ditujukan untuk klien API.

## Referensi per Framework

| Framework | File |
|---|---|
| Django REST Framework (drf-spectacular) | [references/drf-spectacular.md](references/drf-spectacular.md) |
| Lainnya (FastAPI, NestJS, Spring) | Gunakan generator bawaan; prinsip di atas tetap berlaku |
