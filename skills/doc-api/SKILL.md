---
name: doc-api
description: >-
  Dokumentasikan API HTTP JSON dengan OpenAPI 3 yang cocok dengan perilaku
  kode: kontrak endpoint (path, method, parameter, request/response schema,
  kode status, error, autentikasi, contoh), bentuk respons yang benar-benar
  dikirim (envelope, pembungkus error framework), validasi spec, test kontrak
  yang mencocokkan respons nyata dengan spec, deteksi perubahan yang merusak
  klien, dan publikasi Swagger UI yang aman (tidak publik, jalan di bawah CSP
  ketat). Pakai saat membuat atau mengubah endpoint API, saat user meminta
  dokumentasi API, Swagger, OpenAPI, Redoc, drf-spectacular, atau FastAPI
  docs, atau sebelum API dipakai pihak lain. Bukan untuk endpoint HTML/HTMX
  dan bukan untuk dokumentasi alur modul internal (pakai doc-module).
metadata:
  version: "2.0.0"
  status: active
  domain: doc
  type: process
  phase: design
  roles: "developer, architect"
  tags: "api, openapi, swagger, contract, contract-test, drf-spectacular, fastapi, documentation, api-first"
  inputs: "desain endpoint atau kode API; konvensi envelope/error proyek"
  outputs: "spesifikasi OpenAPI (file atau anotasi kode), komponen envelope/error, test kontrak, halaman dokumentasi terlindungi, handoff"
  requires: ""
  next: "doc-module, qa-quality-gate"
  dependencies: "Generator OpenAPI sesuai framework (drf-spectacular 0.30+, FastAPI); openapi-spec-validator dan openapi-schema-validator untuk validasi dan test kontrak"
  limitations: "Hanya API HTTP JSON; gRPC, GraphQL, dan endpoint HTML/HTMX di luar cakupan. Diuji dengan Django 6.1.3 + DRF 3.18.3 + drf-spectacular 0.30.0 dan FastAPI 0.165.0 (Linux); generator lain hanya prinsip umum."
  example: "Rapikan dokumentasi OpenAPI endpoint dataset agar sesuai envelope dan Swagger UI jalan di bawah CSP"
  last-reviewed: "2026-12-03"
---

# Dokumentasi API (OpenAPI)

Spec adalah janji kepada klien. Spec yang rapi tetapi berbeda dari respons nyata lebih
berbahaya daripada tanpa spec, karena klien dan generator kode mempercayainya. Karena itu skill
ini menuntut dua hal sekaligus: spec yang lengkap, dan bukti bahwa respons nyata cocok dengannya.

## Prinsip

1. **Dokumentasikan yang benar-benar dikirim.** Bila proyek memakai envelope, skema respons
   menggambarkan envelope, bukan serializer polos. Bila framework membungkus error (FastAPI:
   `{"detail": ...}`), skema menulis pembungkus itu.
2. **Satu format error per API**, mengikuti konvensi proyek. Stack Django/DRF: envelope
   `stack-drf` (`success/message/data/errors/meta`, `errors.code` stabil). API baru tanpa
   konvensi: pertimbangkan Problem Details (RFC 9457, `application/problem+json`). Format bawaan
   framework yang berbeda didokumentasikan apa adanya, ditandai, dan perbaikannya diusulkan;
   jangan mengubah perilaku API tanpa persetujuan.
3. **Bukti, bukan klaim.** Spec lolos validator, dan test kontrak memvalidasi respons nyata
   (sukses dan error) terhadap skema yang terdokumentasi.
4. **Kontrak stabil.** `operationId` eksplisit untuk API yang dipakai pihak lain; spec disimpan
   di repo dan perubahannya diperiksa di CI.
5. **Dokumentasi tidak publik secara default** dan berjalan di bawah CSP ketat proyek.

## Langkah

1. **Tentukan sumber spec** dan sebutkan: *code-first* (drf-spectacular, FastAPI) atau
   *spec-first* (`openapi.yaml` manual, kode mengikuti). Ikuti yang sudah dipakai proyek.
2. **Baca bentuk respons nyata** sebelum menulis skema: helper respons, exception handler,
   pagination, dan cara framework membungkus error. Jalankan satu request sukses dan satu error
   bila bisa.
3. **Untuk setiap endpoint**: `summary` (satu kalimat), `description` (aturan bisnis yang
   memengaruhi klien), `operationId`, `tags`, parameter path/query/header dengan tipe dan batas,
   request body, respons per status yang memang bisa terjadi (200/201/204, 400, 401, 403, 404,
   409, 422, 429), dan contoh tanpa data asli. List: dokumentasikan pagination dan batas
   `page_size`. 429: header `Retry-After`.
4. **Keamanan**: `securitySchemes` dan `security` per operasi. Endpoint publik ditandai eksplisit
   (`security: []`). Parameter header `Authorization` biasa bukan pengganti `securitySchemes`.
5. **Versi dan perubahan**: `info.version`; perubahan yang memutus kompatibilitas (hapus field,
   ubah tipe, field baru wajib di request, ubah kode status) butuh versi baru atau masa
   deprecasi (`deprecated: true`) dan catatan di changelog.
6. **Validasi spec**: `spectacular --validate --fail-on-warn` (DRF) atau
   `openapi-spec-validator openapi.yaml` (file apa pun, OpenAPI 3.0 dan 3.1).
7. **Test kontrak**: untuk setiap endpoint, minimal satu respons sukses dan satu error divalidasi
   terhadap skema terdokumentasi dengan `openapi-schema-validator`; status yang tidak
   terdokumentasi membuat test gagal. Pola siap pakai ada di references.
8. **Jaga perubahan**: simpan spec hasil build (`openapi.yaml`) di repo; CI membangkitkan ulang
   dan gagal bila berbeda (`git diff --exit-code openapi.yaml`), sehingga perubahan kontrak
   selalu terlihat di review.
9. **Publikasi**: Swagger UI/Redoc di belakang autentikasi; aset di-host sendiri (bukan CDN
   `@latest`); tampilan yang tidak butuh script inline bila CSP ketat. Detail per framework di
   references.

## Aturan

- Contoh tanpa token, password, atau data pribadi asli.
- Nama field konsisten (snake_case atau camelCase, satu saja).
- Docstring untuk developer; spec untuk klien API.
- Endpoint yang mengembalikan HTML (Django view biasa, partial HTMX) tidak masuk OpenAPI.

## Checklist

- [ ] Skema respons = bentuk nyata (envelope / pembungkus `detail`), dibuktikan test kontrak
- [ ] Semua status yang bisa terjadi terdokumentasi, termasuk 401/403/404/422/429
- [ ] Error memakai satu skema dengan `code` stabil; perbedaan format bawaan framework ditandai
- [ ] `securitySchemes` + `security` per operasi; endpoint publik eksplisit
- [ ] `operationId` stabil untuk API pihak lain
- [ ] Spec lolos validator; `openapi.yaml` di repo dan dicek di CI
- [ ] Dokumentasi tidak publik, aset self-host, jalan di bawah CSP proyek

## Handoff

```yaml
api_doc_handoff:
  source: code-first | spec-first
  spec_path: <openapi.yaml atau URL skema>
  openapi_version: <3.0.3 | 3.1.0>
  endpoints: <jumlah>
  error_format: <envelope stack-drf | problem+json | bawaan framework (ditandai)>
  validation: <perintah dan hasil>
  contract_tests: <path test dan hasil>
  docs_ui: {url: <path>, access: <siapa>, csp: <ok | catatan>}
  inconsistencies: [<format error berbeda, status yang tidak sesuai, usulan perbaikan>]
```

## Referensi

| Framework | File |
|---|---|
| Django REST Framework + drf-spectacular (envelope, error, test kontrak, Swagger di bawah CSP) | [references/drf-spectacular.md](references/drf-spectacular.md) |
| FastAPI (HTTPBearer, `responses=`, 422 bersama, test kontrak) | [references/fastapi.md](references/fastapi.md) |
| Lainnya (NestJS, Spring, Laravel) | Generator bawaan; prinsip, test kontrak, dan aturan publikasi di atas tetap berlaku |
