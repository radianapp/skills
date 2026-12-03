---
name: stack-pytest-django
description: >-
  Konvensi menulis test Django 6 dengan pytest dan pytest-django: settings.test (hasher cepat, storage dan email di memori, Celery eager), konfigurasi pytest yang ketat (strict markers, warning jadi error), --reuse-db dan xdist di PostgreSQL, fixture di conftest, factory-boy, test view dan partial HTMX (422), API DRF, isolasi tenant, jumlah query dan N+1, email, storage, waktu, on_commit, task Celery, coverage dengan ambang dari proyek. Pakai saat menambah fitur atau memperbaiki bug di proyek Django, saat user meminta unit test atau coverage, atau saat menyiapkan konfigurasi pytest. Perintah eksekusi mengikuti konvensi proyek (mis. uv run pytest).
metadata:
  version: "2.0.0"
  status: active
  domain: stack
  type: knowledge
  phase: build
  roles: "developer, qa-engineer"
  tags: "pytest, django, testing, htmx, factory-boy, coverage, xdist, fixtures"
  inputs: "kode Django"
  outputs: "test pytest yang lulus, settings.test, dan konfigurasi pytest"
  requires: ""
  next: "qa-quality-gate"
  dependencies: "pytest 9, pytest-django 4.11+, factory-boy 3.3; pytest-cov, pytest-xdist, time-machine (opsional); PostgreSQL 16+ untuk test yang menyentuh DB"
  limitations: "Tidak mencakup test E2E browser (lihat qa-uat-release). pytest-django 4.14 mencantumkan Django sampai 6.0; diuji berjalan di 6.1.3"
  example: "Buat test untuk view pengajuan cuti, termasuk akses tanpa login dan data milik user lain"
  last-reviewed: "2026-12-02"
---

# pytest-django

Diuji di Django 6.1.3, pytest 9.2, pytest-django 4.14, factory-boy 3.3.3, PostgreSQL 16 (37 test lolos, termasuk `--reuse-db`, `-n 2`, `--nomigrations`, coverage).

## Alur Singkat

1. Pastikan `config/settings/test.py` dan blok `[tool.pytest.ini_options]` ada (`references/konfigurasi.md`).
2. Tulis test per perilaku (`references/pola-test.md`): sukses, tanpa login, data milik user lain, input salah, batas.
3. Jalankan `uv run pytest`, lalu `uv run pytest --cov` bila ada ambang coverage dari proyek.
4. Laporkan hanya hasil yang benar-benar dijalankan. Bila test tidak bisa dijalankan, katakan itu dan sebutkan perintah yang harus dijalankan user.

## Konvensi

1. **Lokasi**: ikuti proyek. Default `tests/` yang mencerminkan struktur app (`tests/apps/leave/test_views.py`) atau `apps/<app>/tests/`. Satu gaya per proyek.
2. **Akses DB harus eksplisit**: test yang menyentuh DB memakai fixture `db` atau `@pytest.mark.django_db`. Fixture `client` **saja tidak membuka DB**; tanpa `db` hasilnya `RuntimeError: Database access not allowed`. Aturan bisnis murni dites tanpa DB (`dev-code-patterns` pola 5).
3. **Fixture bersama** di `conftest.py` (`user`, `client_logged_in`, `api_client`, `org`). Login dengan `client.force_login(user)`, bukan lewat form.
4. **Factory** (factory-boy) di `tests/factories.py` untuk data; jangan membuat objek manual berulang di setiap test.
5. **Nama test** menjelaskan perilaku: `test_reject_when_end_date_before_start_date`. Satu perilaku per test; Arrange, Act, Assert.
6. **Test harus menguji perilaku yang bisa gagal.** Setiap test penting dibuktikan gagal bila kodenya diubah (mis. hapus filter `user=request.user`, test isolasi harus merah).
7. **Matriks minimum per endpoint**: sukses; tanpa login (302 ke login atau 401); data milik user atau org lain (404/403); input salah (422 untuk HTMX/API); batas (kosong, terlalu panjang).
8. **Warning adalah error** (`filterwarnings = error::DeprecationWarning`): deprecation Django dan pihak ketiga terdeteksi saat upgrade, bukan setelahnya. Kecualikan paket tertentu per-paket, jangan mematikan semuanya.
9. **Test tidak bergantung urutan, waktu nyata, jaringan, atau layanan eksternal.** Waktu dibekukan (`time_machine`), email dan storage di memori, Celery eager.

## Menjalankan

```bash
uv run pytest                                  # semua
uv run pytest -k "leave and not slow"          # filter nama
uv run pytest -m "not slow"                    # filter marker
uv run pytest --reuse-db                       # pakai ulang DB test (skema besar: hemat detik-menit)
uv run pytest --reuse-db --create-db           # paksa buat ulang setelah migrasi berubah
uv run pytest -n auto                          # paralel (xdist; DB test per worker: test_<db>_gw0, gw1, ...)
uv run pytest --nomigrations                   # buat skema dari model, lewati migrasi (cepat; jalankan penuh di CI)
uv run pytest --cov --cov-report=term-missing:skip-covered
uv run pytest -x --lf                          # berhenti di gagal pertama / ulangi yang gagal terakhir
```

- Di CI jalankan **tanpa** `--nomigrations` setidaknya satu job, supaya migrasi yang rusak terdeteksi.
- `--reuse-db` setelah menambah migrasi tanpa `--create-db` memakai skema lama: gejalanya kolom tidak ada. Tambahkan `--create-db` bila migrasi berubah.
- Ambang coverage (`fail_under`) datang dari Definition of Done proyek (`qa-quality-gate`), bukan dari skill ini. Fokus pada logika bisnis dan alur kritis; angka bukan tujuan.

## Checklist

- [ ] `settings/test.py`: hasher MD5, cache locmem, MAILERS locmem, storage di memori, staticfiles tanpa manifest, Celery eager + propagate
- [ ] `--strict-markers --strict-config`; marker `slow`/`integration` terdaftar
- [ ] `filterwarnings` memperlakukan DeprecationWarning sebagai error
- [ ] Test DB berjalan di PostgreSQL yang sama dengan production (bukan SQLite) bila memakai constraint, JSON, atau fitur PostgreSQL
- [ ] Factory tidak memicu warning (lihat `references/pola-test.md`, bagian factory)
- [ ] Akses tanpa login dan data milik user/org lain diuji
- [ ] Tidak ada secret nyata di test; password uji memakai nilai palsu
- [ ] Hasil test yang dilaporkan benar-benar dijalankan
