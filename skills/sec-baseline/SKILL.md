---
name: sec-baseline
description: >-
  Baseline keamanan aplikasi web/API untuk desain dan review: manajemen
  rahasia, kontrol akses per data (tenancy, cegah IDOR), validasi dan escaping
  output (XSS), CSRF, enkripsi data sensitif saat disimpan, audit log untuk
  akses penting, logging aman, dan dependensi. Pakai saat mendesain fitur yang
  menyimpan data sensitif atau pribadi, membuat endpoint, me-review keamanan
  kode, atau sebelum rilis. Bukan pengganti audit keamanan profesional atau
  threat model formal; hardening server ada di ops-deploy-vps.
metadata:
  version: "1.0.0"
  status: active
  domain: sec
  type: knowledge
  phase: design
  roles: "developer, architect, qa-engineer"
  tags: "security, owasp, idor, xss, csrf, secrets, encryption, audit-log"
  inputs: "desain fitur atau kode"
  outputs: "keputusan desain aman; temuan review dengan tingkat keparahan dan perbaikan"
  requires: ""
  next: "qa-quality-gate"
  dependencies: "-"
  limitations: "Contoh memakai Python/Django; tidak mencakup keamanan mobile/infra secara mendalam"
  example: "Review keamanan endpoint download dokumen karyawan"
  last-reviewed: "2026-11-28"
---

# Baseline Keamanan Aplikasi

Konvensi organisasi (standar enkripsi, model audit, kebijakan data) diletakkan di overlay
atau `AGENTS.md` proyek dan menang bila lebih ketat.

## Baseline

| # | Area | Wajib |
|---|---|---|
| 1 | **Rahasia** | Tidak ada secret/key di kode, commit, log, atau contoh; dibaca dari env/secret manager; `.env` tidak di-commit; `.env.example` hanya nama variabel |
| 2 | **Kontrol akses per data** | Setiap query data milik pengguna difilter pemilik/tenant (`filter(owner=request.user)`); ID dari URL selalu diverifikasi kepemilikannya (cegah IDOR); default tolak |
| 3 | **Input & output** | Validasi di server (tipe, batas, format); output di-escape oleh template engine, hindari `safe`/`innerHTML` untuk input pengguna; Markdown/HTML dari pengguna disanitasi dengan allowlist |
| 4 | **CSRF & metode** | Aksi yang mengubah data memakai POST/PUT/PATCH/DELETE + token CSRF (termasuk HTMX); tidak ada perubahan data lewat GET |
| 5 | **Data sensitif** | Klasifikasikan kolom sensitif; enkripsi saat disimpan untuk data sangat sensitif (mis. nomor identitas) dengan kunci dari konfigurasi; password memakai hash adaptif (bukan enkripsi) |
| 6 | **Audit log** | Akses/perubahan penting (lihat data rahasia, ekspor/impor, perubahan massal, perubahan izin) dicatat: siapa, apa, kapan, dari mana; log tidak bisa diubah pengguna biasa |
| 7 | **Logging aman** | Log tanpa password, token, data pribadi, atau isi pembayaran; sertakan identifier untuk penelusuran |
| 8 | **Autentikasi & sesi** | Rate limit login dan endpoint sensitif; cookie `Secure`, `HttpOnly`, `SameSite`; sesi berakhir |
| 9 | **Dependensi** | Pin versi; jalankan audit dependensi (mis. `pip-audit`, `npm audit`) sebelum rilis |
| 10 | **Error** | Pesan error ke pengguna tanpa stack trace atau detail internal |

Contoh kode Django: [references/django.md](references/django.md).

## Review Keamanan

Laporkan temuan sebagai tabel: lokasi (file:baris), masalah, tingkat (Tinggi/Sedang/
Rendah), perbaikan. Tingkat Tinggi: kebocoran data lintas pengguna, rahasia terekspos,
eksekusi kode, bypass autentikasi. Jangan menyatakan aman untuk area yang tidak diperiksa;
sebutkan cakupan review.
