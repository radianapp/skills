---
name: sec-baseline
description: >-
  Baseline keamanan aplikasi web/API untuk desain dan review, dipetakan ke OWASP
  Top 10:2025 dan ASVS 5.0: kontrol akses (IDOR, SSRF), konfigurasi, rantai
  pasok dependensi, kriptografi dan rahasia, injeksi, upload/download file,
  autentikasi dan sesi, integritas (webhook, deserialisasi), logging dan alert,
  penanganan error fail-closed, serta fitur AI. Pakai saat mendesain fitur yang
  menyimpan data sensitif atau pribadi, membuat endpoint, me-review keamanan
  kode, atau sebelum rilis. Bukan pengganti audit keamanan profesional atau
  threat model formal; hardening server ada di ops-deploy-vps.
metadata:
  version: "1.1.0"
  status: active
  domain: sec
  type: knowledge
  phase: design
  roles: "developer, architect, qa-engineer"
  tags: "security, owasp, asvs, idor, ssrf, xss, csrf, secrets, supply-chain, audit-log"
  inputs: "desain fitur atau kode"
  outputs: "keputusan desain aman; temuan review dengan tingkat keparahan dan perbaikan"
  requires: ""
  next: "qa-quality-gate"
  dependencies: "-"
  limitations: "Contoh memakai Python/Django; tidak mencakup keamanan mobile/infra secara mendalam"
  example: "Review keamanan endpoint download dokumen karyawan"
  last-reviewed: "2026-12-02"
---

# Baseline Keamanan Aplikasi

Acuan: [OWASP Top 10:2025](https://owasp.org/Top10/2025/) (risiko paling umum) dan
[OWASP ASVS 5.0](https://github.com/OWASP/ASVS) (daftar persyaratan yang bisa diverifikasi).
Baseline ini kira-kira setara ASVS **Level 1** untuk semua aplikasi; aplikasi yang
menyimpan data sensitif atau pribadi menargetkan **Level 2**. Konvensi organisasi
(standar enkripsi, model audit, kebijakan data) diletakkan di overlay atau `AGENTS.md`
proyek dan menang bila lebih ketat.

## Baseline

| # | Area (OWASP 2025) | Wajib |
|---|---|---|
| 1 | **Kontrol akses** (A01) | Default tolak; setiap query data milik pengguna difilter pemilik/tenant; ID dari URL selalu diverifikasi kepemilikannya (cegah IDOR); izin dicek di server, bukan hanya disembunyikan di UI; fungsi admin terpisah dan dibatasi |
| 2 | **SSRF** (A01) | Server tidak mengambil URL dari input pengguna tanpa allowlist host/skema; blok alamat privat, loopback, dan metadata cloud (`169.254.169.254`) setelah DNS di-resolve; matikan redirect otomatis; batasi ukuran dan timeout |
| 3 | **Konfigurasi** (A02) | Mode debug mati di produksi; tidak ada akun/kata sandi bawaan; header keamanan (HSTS, CSP, `X-Content-Type-Options`, `frame-ancestors`/`X-Frame-Options`); CORS hanya origin yang dikenal; layanan dan endpoint yang tidak dipakai dimatikan |
| 4 | **Rantai pasok** (A03) | Versi dikunci dengan lockfile; audit kerentanan (`pip-audit`, `npm audit`) di CI; paket baru diverifikasi ada di registri resmi dan memang yang dimaksud (AI bisa mengarang nama paket); action CI dan image dasar dipatok versinya; build dari sumber yang terkontrol |
| 5 | **Rahasia & kriptografi** (A04) | Tidak ada secret di kode, commit, log, atau contoh; dibaca dari env/secret manager; `.env` tidak di-commit; TLS untuk semua lalu lintas; data sangat sensitif dienkripsi saat disimpan dengan library teruji (bukan kripto buatan sendiri) dan kunci yang bisa dirotasi; password memakai hash adaptif (Argon2/bcrypt/PBKDF2), bukan enkripsi |
| 6 | **Injeksi & output** (A05) | Query lewat ORM atau parameter, tidak pernah f-string/konkatenasi; tidak menjalankan shell dengan input pengguna; output di-escape template engine, hindari `safe`/`innerHTML` untuk input pengguna; HTML/Markdown pengguna disanitasi dengan allowlist |
| 7 | **File** (ASVS V5) | Upload: batasi ukuran, periksa tipe dari isi (bukan nama file), simpan di luar web root/di object storage dengan nama acak; download: cari file lewat ID yang sudah dicek kepemilikannya, jangan pernah membentuk path dari input pengguna (path traversal) |
| 8 | **CSRF & metode** | Aksi yang mengubah data memakai POST/PUT/PATCH/DELETE + token CSRF (termasuk HTMX); tidak ada perubahan data lewat GET |
| 9 | **Autentikasi & sesi** (A07) | Rate limit login dan endpoint sensitif; MFA untuk akun admin; kata sandi minimal panjang yang wajar dan dicek terhadap daftar kata sandi bocor, tanpa aturan komposisi aneh; cookie `Secure`, `HttpOnly`, `SameSite`; sesi berakhir dan dicabut saat logout atau ganti kata sandi |
| 10 | **Integritas** (A08) | Webhook diverifikasi tanda tangannya (HMAC, perbandingan constant-time, cek timestamp/replay, idempoten); tidak deserialisasi data tak tepercaya dengan format yang bisa mengeksekusi kode (`pickle`, YAML tanpa safe loader) |
| 11 | **Data sensitif & audit** | Kolom sensitif diklasifikasikan; akses/perubahan penting (lihat data rahasia, ekspor, perubahan massal, perubahan izin) dicatat: siapa, apa, kapan, dari mana; log tidak bisa diubah pengguna biasa |
| 12 | **Logging & alert** (A09) | Log tanpa password, token, data pribadi, atau isi pembayaran; sertakan identifier; kejadian keamanan (gagal login beruntun, akses ditolak berulang, perubahan izin) memicu alert ke orang yang bertugas, bukan hanya tercatat |
| 13 | **Kondisi luar biasa** (A10) | Gagal tertutup (fail-closed): error saat cek izin, verifikasi tanda tangan, atau layanan eksternal berarti tolak, bukan lolos; pesan error ke pengguna tanpa stack trace atau detail internal |
| 14 | **Fitur AI/LLM** | Isi dokumen, web, dan output model diperlakukan sebagai data tak tepercaya (prompt injection); model tidak diberi akses/aksi lebih dari izin pengguna yang memintanya; output model di-escape sebelum ditampilkan |

Desain yang aman dimulai sebelum kode (A06 Insecure Design): untuk fitur berisiko tinggi
(pembayaran, data pribadi massal, integrasi eksternal), daftar aset, batas kepercayaan, dan
cara penyalahgunaan dulu di dokumen desain (`arch-design`).

Contoh kode Django: [references/django.md](references/django.md). Daftar periksa review per
area beserta pola yang dicari: [references/review-checklist.md](references/review-checklist.md).

## Review Keamanan

1. **Tetapkan cakupan**: file/modul yang diperiksa dan area baseline yang relevan.
2. **Periksa per area** dengan `references/review-checklist.md`. Ikuti alur data dari input
   pengguna sampai query, file, URL keluar, atau output.
3. **Laporkan** sebagai tabel, urut dari yang paling parah:

| Lokasi (file:baris) | Area | Masalah | Keparahan | Perbaikan |
|---|---|---|---|---|

| Keparahan | Contoh |
|---|---|
| Kritis | Kebocoran data lintas pengguna (IDOR), eksekusi kode, injeksi SQL, rahasia aktif terekspos, bypass autentikasi |
| Tinggi | SSRF, path traversal, XSS tersimpan, webhook tanpa verifikasi, tidak ada rate limit login |
| Sedang | Header keamanan kurang, log memuat data pribadi, pesan error membocorkan detail |
| Rendah | Praktik yang memperlemah pertahanan berlapis tanpa dampak langsung |

Skala ini sama dengan skala keparahan UAT (`qa-uat-release`). Jangan menyatakan aman untuk
area yang tidak diperiksa; sebut cakupan dan area yang dilewati. Saat diminta review, jangan
mengubah kode kecuali diminta.
