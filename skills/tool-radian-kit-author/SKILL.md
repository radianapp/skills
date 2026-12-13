---
name: tool-radian-kit-author
description: Rancang, buat, dan validasi Base Template (Copier) serta Komponen multi-stack (Django, FastAPI, Flutter, Next.js/React, Laravel) untuk radian-kit sesuai kontrak manifest deklaratif kit-object.yaml v1.1 dan StackAdapter. Pakai setiap kali user minta "buat komponen radian-kit", "buat base template baru", "tulis kit-object.yaml", "jadikan halaman/fitur ini objek kit", atau menyiapkan objek untuk workspace @local/@official/@community. Bukan untuk membangun fitur biasa di dalam satu proyek tanpa format radian-kit.
metadata:
  version: "1.1.2"
  status: active
  domain: tool
  type: tool
  phase: build
  roles: "architect, developer"
  tags: "radian-kit, copier, multi-stack, django, fastapi, flutter, nextjs, laravel, manifest"
  inputs: "Stack target (django, fastapi, flutter, nextjs, laravel), jenis objek (template, package, ui-copy, command, utility), slug komponen, tujuan atau halaman yang ingin dijadikan objek, dan workspace (@local atau @official)"
  outputs: "Folder objek berisi kit-object.yaml v1.1, berkas salinan di files/ (ui-copy, command) atau template/ beserta copier.yml (template), serta Isolated Registry dan hasil validasi keamanan"
  dependencies: "radian-kit CLI (opsional, untuk radian-kit validate), Copier untuk Base Template, package manager stack target (uv, flutter pub, pnpm atau npm, composer)"
  limitations: "Tidak mengedit file inti milik developer secara langsung, tidak menjalankan migrasi database secara diam-diam, tidak memasang objek ke proyek target, dan tidak menggantikan audit keamanan formal"
  example: "Buatkan komponen radian-kit bernama settings-hub untuk stack django di workspace @local lengkap dengan kit-object.yaml v1.1"
  last-reviewed: "2026-12-13"
---
# Tool: Radian Kit Author

Panduan terstandar untuk merancang, membuat, dan memvalidasi Base Template (`template`) serta Komponen (`package`, `ui-copy`, `command`, `utility`) bagi ekosistem `radian-kit` (skema v1.1 *stack-agnostic*) agar 100% plug-and-play, aman secara deklaratif, terisolasi lewat `StackAdapter`, dan ramah AI coding agent.

## When to Use

- User meminta membuat komponen baru untuk `radian-kit` pada stack Django, FastAPI, Flutter, Next.js/React, atau Laravel (misalnya halaman Settings, Landing & Legal, Dashboard Shell, Auth/Audit, fitur backend, atau Justfile).
- User meminta membuat Base Template baru berbasis Copier lengkap dengan titik *Isolated Registry* sesuai stack target.
- User ingin menulis atau memvalidasi berkas `kit-object.yaml` agar sesuai skema Pydantic v2 v1.1 dan aturan keamanan workspace.
- User ingin mengekstrak fitur atau halaman dari proyek yang sudah berjalan menjadi objek kit reusable.

## Steps

### 1. Tentukan Stack Target, Jenis Objek, dan Kategori UI

Tentukan `compatibility.stack` (`django`, `fastapi`, `flutter`, `nextjs`, `laravel`, atau adapter custom) beserta `compatibility.runtime` yang relevan.

Pilih satu tipe teknis sesuai sifat perubahannya agar komponen tidak kaku saat dipakai lintas proyek:

- `template`: Kerangka fondasi proyek (1 kali per proyek, dijalankan Copier). Gunakan untuk Base Template baru.
- `package`: Fitur backend/modul stabil yang ingin di-upgrade terpusat lewat package manager stack (`uv`, `flutter pub`, `pnpm`/`npm`, `composer`).
- `ui-copy`: Halaman, layout, atau komponen antarmuka yang disalin langsung ke proyek agar bebas diedit lokal.
- `command` atau `utility`: Perintah kerja harian (`Justfile`, CI workflow) atau fungsi helper ringan.

Petakan ke salah satu dari 7 kategori UI resmi: `Template Utama`, `Fondasi UI & Layout`, `Halaman Publik & Legal`, `Komponen UI Interaktif`, `Fitur Inti Backend`, `Modul AI & Background`, atau `Perintah Kerja & DevOps`.

### 2. Susun Struktur Direktori & Titik Isolated Registry per Stack

Buat folder di workspace target (`@local/<slug>/` atau `@official/<slug>/`) dengan slug `lowercase-kebab-case`:

- Untuk `template`: sertakan `kit-object.yaml`, `copier.yml`, dan folder `template/`. Wajib menyertakan file **Isolated Registry** kosong sesuai stack target beserta pengait 1-baris di file konfigurasi utama proyek:
  - **Django:** `config/kit_apps.py` + `config/kit_urls.py`
  - **FastAPI:** `app/kit_registry.py` (`register_kit(app)`)
  - **Flutter:** `lib/kit/kit_routes.dart` + `lib/kit/kit_providers.dart`
  - **Next.js / React:** `src/kit/registry.ts` + route group `src/app/(kit)/`
  - **Laravel:** `bootstrap/kit_providers.php` + `routes/kit.php`
- Untuk `ui-copy` atau `command`: sertakan `kit-object.yaml` dan letakkan seluruh berkas salinan di bawah `files/`.
- Untuk `package`: sertakan `kit-object.yaml` dan struktur paket standar stack (`pyproject.toml`, `pubspec.yaml`, `package.json`, atau `composer.json`).

### 3. Terapkan Aturan Delimiter dan Isolasi Wiring

- Pada file `ui-copy` yang berisi parameter installer (seperti nama merek atau nama modul), gunakan delimiter kustom `[[ param_name ]]` untuk substitusi installer agar tidak bentrok dengan sintaks template framework (`{{ ... }}` pada Django/Blade/JSX).
- Tulis `install.packages` dan `install.dev_packages` secara agnostik (jangan pakai nama field khusus seperti `uv_packages`); `StackAdapter` proyek yang akan memanggil package manager yang tepat.
- Tulis blok `install.wiring` sesuai kontrak `StackAdapter` target (tidak boleh mengedit file inti milik developer secara langsung):
  - **Django:** `django_apps`, `url_includes`, `middleware`
  - **FastAPI:** `routers` (`module`, `symbol`, `prefix`), `middlewares`, `lifespan_hooks`
  - **Flutter:** `routes` (`path`, `import_uri`, `builder`), `providers` (`import_uri`, `symbol`)
  - **Next.js / React:** `providers` (`import_path`, `component`), `nav_items`, `route_groups`
  - **Laravel:** `service_providers`, `route_files`, `middleware_aliases`
- Jika komponen membawa migrasi database, cantumkan perintah migrasi secara eksplisit di `usage.quick_start`; jangan jalankan migrasi diam-diam.

### 4. Tulis Kontrak `kit-object.yaml` (Skema v1.1)

Gunakan struktur deklaratif berikut dan pastikan semua 4 aturan UX terpenuhi (bahasa manusia bebas jargon, syarat eksplisit, nilai `default` pada semua parameter untuk pasang 1-klik, dan 1 kalimat `ai_hint`):

```yaml
schema_version: "1.1"
namespace: local
slug: nama-objek
version: 1.0.0
type: ui-copy

meta:
  title: Judul Ramah Manusia
  summary: Penjelasan 1-2 kalimat tanpa jargon teknis berbelit.
  category: Komponen UI Interaktif
  author: Nama Pembuat
  license: MIT
  tags: [ui, settings]

compatibility:
  stack: django
  runtime:
    python: ">=3.12"
    django: ">=5.2,<7.0"
  stack_tags: [dasa-ui-v3, django-cotton]

requires:
  - "@official/dasa-ui-base@>=1.0.0"

conflicts: []

parameters:
  - name: app_name
    label: Nama Aplikasi
    type: string
    required: true
    default: Aplikasi Saya
    help_text: Ditampilkan pada judul halaman.

install:
  packages: []
  dev_packages: []
  copy_files:
    - src: files/templates/contoh.html
      dest: templates/contoh.html
  wiring:
    django_apps: []
    url_includes: []
  env_contract: []
  hooks_policy: forbidden

usage:
  quick_start: Langkah singkat pemakaian setelah objek terpasang.
  ai_hint: Instruksi 1 kalimat agar AI coding agent langsung memakai objek ini tanpa membuat ulang dari nol.
```

### 5. Validasi Keamanan dan Integritas

Sebelum menyatakan objek selesai, periksa seluruh kriteria berikut (dan jalankan `radian-kit validate <path>` bila CLI sudah terpasang):

- Seluruh path di `install.copy_files[].src` dan `dest` (serta `route_files` pada Laravel) bersifat relatif terhadap root proyek (tanpa `/` di awal, tanpa drive letter, tanpa `..`).
- `install.hooks_policy` bernilai `forbidden` secara default (tidak ada eksekusi shell otomatis).
- `install.env_contract` hanya mencantumkan nama kunci `HURUF_BESAR_SNAKE_CASE` dan contoh aman (tanpa API key, token, atau private key nyata).
- `compatibility.stack` cocok dengan struktur `install.wiring` yang ditulis.
- `version` mengikuti SemVer (`MAJOR.MINOR.PATCH`), `slug` memakai `lowercase-kebab-case`, dan seluruh parameter memiliki nilai `default`.
- Tidak ada penanda placeholder seperti `TODO` atau `TBD`.

## Contoh Prompt Penggunaan

Gunakan contoh prompt berikut untuk memicu skill ini:

1. **Membuat komponen halaman UI Django (`ui-copy` + wiring):**
   `Buatkan komponen radian-kit bernama settings-hub untuk stack django di workspace @local yang berisi halaman Profile, Tampilan Dasa UI (tema, palet warna, density narrow/default), dan About App lengkap dengan kit-object.yaml v1.1.`

2. **Membuat layout komponen Cotton (`ui-copy`):**
   `Buatkan komponen radian-kit dashboard-shell berbasis slot Django-Cotton (sidebar, navbar, content, right_panel) lengkap dengan parameter default dan kit-object.yaml v1.1.`

3. **Membuat komponen Flutter (`ui-copy` + GoRouter/Riverpod wiring):**
   `Buatkan komponen radian-kit bernama flutter-settings-screen untuk stack flutter (Riverpod + GoRouter) di workspace @local lengkap dengan wiring routes dan providers di kit-object.yaml v1.1.`

4. **Membuat modul API FastAPI (`package` + router wiring):**
   `Rancang komponen package radian-kit bernama fastapi-health-audit untuk stack fastapi dengan wiring otomatis ke app/kit_registry.py dan env_contract aman.`

5. **Membuat Base Template baru (`template`):**
   `Buatkan struktur Base Template Copier radian-kit bernama nextjs-saas-base untuk stack nextjs lengkap dengan copier.yml, kit-object.yaml v1.1, dan Isolated Registry src/kit/registry.ts.`

6. **Validasi manifest sebelum dibagikan ke komunitas:**
   `Cek dan validasi berkas kit-object.yaml ini terhadap skema radian-kit v1.1, aturan StackAdapter, dan keamanan deklaratif sebelum saya unggah ke workspace komunitas.`

## Gotchas

- Jangan membungkus halaman UI yang sering diubah tampilannya ke dalam `package`; gunakan `ui-copy` agar developer bebas mengedit file lokal dan terlindungi fitur Eject.
- Jangan memakai `{{ param }}` di dalam template `ui-copy` untuk variabel installer; selalu gunakan `[[ param ]]` agar rendering Django, Blade, atau JSX tidak rusak.
- Jangan menulis field `uv_packages` pada manifest baru v1.1; gunakan `install.packages` dan `install.dev_packages` agar konsisten lintas stack.
- Jangan meninggalkan `usage.ai_hint` kosong; satu kalimat yang tepat mencegah AI coding agent menulis ulang komponen yang sudah terpasang.
- Jangan menaruh instruksi penghapusan tabel database pada alur `remove`; data proyek target harus selalu tetap aman.