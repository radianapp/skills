# Django: Pecah File Gemuk Jadi Package Per-Fitur


## Panduan Penggunaan Skill Ini

Skill ini **bukan** pengganti skill `django`/`pytest-django`/`drf` yang
sudah ada — skill ini hanya mengurus satu hal spesifik: kapan dan
bagaimana memecah `views.py`/`services.py`/`models.py`/dst yang sudah
kepanjangan menjadi beberapa file di dalam sebuah package, dikelompokkan
per **fitur/domain concept**, bukan per tipe teknis. Terinspirasi dari
skill `stack-flutter` (feature-first, satu file satu tanggung
jawab), disesuaikan untuk kenyataan Django: modul-modul inti (`models.py`,
`admin.py`, `services.py`) punya konvensi impor/registrasi yang harus
tetap kompatibel setelah dipecah.

> **Scope:** berlaku untuk semua app Django di monorepo ini
> (`apps/<nama_app>/`). Baca AGENTS.md/CLAUDE.md app yang bersangkutan dulu untuk
> tahu app boundary-nya sebelum memecah — jangan pindahkan logika lintas
> app hanya demi merapikan file.

---

## 1. Prinsip Utama

1. **Kelompokkan berdasarkan fitur/workflow, bukan berdasarkan tipe.**
   `services/submission.py` + `services/approval.py` + `services/revision.py`,
   bukan `services/helpers.py` + `services/utils.py` + `services/misc.py`.
2. **Refactor struktural, bukan refactor perilaku.** Memecah file tidak
   boleh mengubah signature publik, urutan efek samping (`AuditTrail`,
   `notify()`, dsb), atau hasil test yang sudah ada — commit refactor
   dipisah dari commit perubahan behavior (lihat skill `dev-code-patterns`, pola 7).
3. **Public API app tidak berubah dari luar.** `views.py` tetap
   diimpor sebagai `apps.<app>.views`, `services.py` tetap
   `apps.<app>.services`, dst — konsumen lain (`urls.py`, app lain, test)
   tidak perlu tahu bahwa di dalamnya sekarang berupa package.
4. **Django punya konvensi impor yang tidak boleh dilanggar** saat file
   jadi package — lihat Bagian 4 sebelum menyentuh `models.py`/`admin.py`.
5. **Jangan pecah sambil menambah fitur baru dalam commit yang sama.**
   Kalau lagi menambah fitur ke file yang sudah lewat ambang, refactor
   dulu (commit terpisah), baru tambahkan fitur di struktur baru.
6. **Setiap pemecahan menghasilkan/memperbarui `apps/<app>/CODE_MAP.md`**
   (Bagian 7) — pemecahan file baru selesai kalau petanya juga sudah
   sinkron, bukan cuma testnya hijau.
7. **Kalau `views/`/`services/`/`models/` sebuah app sudah berupa
   package, fitur baru masuk ke file yang paling cocok di package itu
   (atau file baru di package yang sama) — jangan pernah menulis ulang
   `views.py`/`services.py`/`models.py` tunggal di app itu.** Package
   yang sudah ada adalah bentuk permanen app tersebut, bukan hasil
   sementara satu kali refactor; menambah fitur baru langsung ke file
   monolitik lama (kalau masih ada sisa referensi) atau membuat file
   tunggal baru yang menyaingi package sama saja mengulang masalah yang
   skill ini menangani.

---

## 2. Kapan Harus Memecah

Bukan aturan kaku baris-per-file, tapi ambang praktis untuk file utama
Django (contoh gejala: `services.py` lebih dari 1000 baris, `views.py` ratusan baris dengan banyak resource):

| File | Pertimbangkan pecah kalau... |
|---|---|
| `views.py` | > ~400 baris, **atau** menampung lebih dari 1 resource/model yang tidak saling terkait (mis. CRUD Article + CRUD Category + upload handler di satu file) |
| `services.py` | > ~400 baris, **atau** ada beberapa alur bisnis independen yang masing-masing punya "tahap" sendiri (submit/approve/reject vs revision vs notification-trigger) |
| `models.py` | > ~400 baris, **atau** > 5-6 model yang mewakili konsep berbeda (header+item OK digabung, tapi header+item+audit+config biasanya sudah 2+ konsep) |
| `serializers.py` | > ~300 baris, **atau** serializer untuk >1 resource API berbeda |
| `admin.py` | > ~300 baris, **atau** > 4-5 `ModelAdmin` yang tidak saling terkait |
| `urls.py` | Hampir tidak pernah perlu jadi package — pakai `include()` ke `urls_<sub>.py` per sub-area kalau benar-benar besar, jangan buat `urls/` package (Django routing lebih enak tetap 1 file per app) |

Kalau file masih di bawah ambang tapi **sudah bisa dibagi jadi 2+ konsep
yang jelas namanya** (mis. "ini bagian approval, ini bagian attachment"),
boleh dipecah lebih awal — ambang di atas cuma sinyal terakhir, bukan
syarat wajib.

**Konsistensi lintas-project lebih penting daripada ambang baris di atas.**
Kalau sesi kerja sedang melakukan sapuan menyeluruh ("pecah semua file
gemuk di seluruh project") supaya developer/AI berikutnya bisa
mengandalkan satu pola yang sama di setiap app, tetap proses file yang
masih di bawah ambang (mis. 300-400 baris) kalau memang sudah masuk
antrian sapuan itu — jangan berhenti hanya karena satu file kebetulan
masih di bawah garis. Tujuannya bukan "file ini butuh dipecah sekarang
juga", tapi "setiap app di project ini punya bentuk package yang sama
untuk `views/services/models/forms`, supaya fitur baru nanti otomatis
tahu ke file mana harus ditambahkan". Untuk pekerjaan sehari-hari di luar
sapuan menyeluruh, ambang di tabel di atas tetap berlaku seperti biasa.

---

## 3. Struktur Target

### 3.1 Pola Umum: `module.py` → `module/` package

```
apps/<app>/
├── services.py                      # SEBELUM: 1 file, banyak concern
```

menjadi:

```
apps/<app>/
├── services/
│   ├── __init__.py                  # re-export semua nama publik
│   ├── submission.py                # 1 file = 1 alur/fitur
│   ├── approval.py
│   ├── revision.py
│   └── notifications.py             # trigger notify(), bukan isi apps/notifications
```

`__init__.py` **wajib** re-export semua nama yang sebelumnya diimpor dari
`apps.<app>.services` di tempat lain (views, tests, app lain), supaya
`from apps.reimbursement.services import approve` tetap jalan tanpa
menyentuh satu pun caller:

```python
# apps/reimbursement/services/__init__.py
from .submission import submit, resubmit, recalculate_total
from .approval import approve, reject, request_revision
from .revision import save_revision_snapshot

__all__ = [
    "submit", "resubmit", "recalculate_total",
    "approve", "reject", "request_revision",
    "save_revision_snapshot",
]
```

### 3.2 Pengelompokan per jenis file

- **`views.py` → `views/`**: 1 file per resource/fitur
  (`views/product_crud.py`, `views/import_export.py`,
  `views/telegram_webhook.py`). Tetap re-export lewat `__init__.py` karena
  `urls.py` biasanya `from apps.<app> import views` lalu
  `views.ProductListView`.
- **`services.py` → `services/`**: 1 file per alur bisnis/workflow-stage,
  bukan per model. Contoh nyata di repo ini kalau `apps/cuti/services.py`
  dipecah: `services/policy_checks.py` (`validate_notice_period`,
  `validate_pm_confirmation`, `check_leave_conflict`,
  `validate_leave_balance`, `validate_leave_policy`),
  `services/submission.py` (`submit_leave_request`,
  `resubmit_leave_request`), `services/decision.py`
  (`decide_leave_request`, `verify_leave_request`,
  `postpone_leave_request`), `services/balance.py` (provisioning tahunan),
  `services/reminders.py` (SLA sweep).
- **`models.py` → `models/`**: pecah **per model atau per kelompok model
  yang selalu berubah bersama** (header+item+revision snapshot boleh 1
  file kalau memang 1 konsep). **Baca Bagian 4 dulu** — ini yang paling
  gampang salah di Django.
- **`serializers.py` → `serializers/`**: 1 file per resource API,
  cocokkan dengan pemecahan `views/`.
- **`admin.py` → `admin/`**: 1 file per `ModelAdmin`/kelompok terkait;
  tiap file **wajib** memanggil `admin.site.register(...)` sendiri (atau
  pakai `@admin.register`) — jangan kumpulkan registrasi di `__init__.py`
  supaya efek sampingnya tetap jelas terlihat di file yang sama dengan
  class-nya.

---

## 4. Aturan Khusus `models.py` (paling berisiko)

Django resolve `app_label` dan migration state dari `AppConfig`, bukan
dari nama file, tapi ada beberapa hal yang **wajib** dicek supaya tidak
merusak migrasi:

1. `apps/<app>/models/__init__.py` **wajib mengimpor semua model** yang
   sebelumnya ada di `models.py` tunggal — Django (dan `makemigrations`)
   menemukan model lewat import side-effect saat app registry di-load;
   model yang tidak ter-import di `__init__.py` **tidak akan terdeteksi**.
2. Jangan ubah `class Meta: app_label` atau nama model saat memindah file
   — migration history mengacu ke `app_label.ModelName`, bukan ke path
   file.
3. Setelah pecah, wajib jalankan:
   ```
   .venv/Scripts/python.exe manage.py makemigrations --check --dry-run
   ```
   Kalau ini menghasilkan migration baru yang tidak diharapkan, berarti
   ada model yang belum ter-import dengan benar di `models/__init__.py`
   — perbaiki importnya, jangan generate migration kosong untuk "fix"
   ini.
4. Import antar-file di dalam `models/` package (mis. `ReimbursementItem`
   di `models/item.py` mereferensi `Reimbursement` dari
   `models/reimbursement.py`) pakai import relatif biasa
   (`from .reimbursement import Reimbursement`) — hati-hati circular
   import kalau dua model saling `ForeignKey`; kalau perlu, pakai string
   reference Django (`models.ForeignKey("app.ModelName", ...)`) seperti
   biasa, itu sudah menghindari masalah ini di level Python juga.
5. `AuditTrail`-style model dengan `.save()`/`.delete()` yang di-override
   untuk append-only harus tetap di file yang sama dengan alasan
   override-nya kalau alasannya spesifik ke model itu — jangan taruh
   override generik di file terpisah yang membuat orang tidak sadar ada
   guard di sana.

---

## 5. Backup & Rencana (wajib dikonfirmasi sebelum eksekusi)

Ini bagian yang dipakai tiap kali skill ini dijalankan — **jangan langsung
eksekusi pemecahan file**. Urutannya:

1. **Backup file lama dulu**, sebelum menyentuh satu baris pun:
   ```
   mkdir -p .file-backups/apps/<app>
   cp apps/<app>/services.py .file-backups/apps/<app>/services.py.bak-<YYYYMMDD-HHMMSS>
   ```
   Pastikan `/.file-backups/` ada di `.gitignore` (tambahkan sekali kalau
   belum) — folder ini murni jaring pengaman lokal, bukan pengganti git
   history, dan sengaja tidak ikut commit.
2. **Petakan isi file** (baca seluruhnya, `grep -n "^def \|^class "` untuk
   daftar nama publik) dan **cari semua pemanggil eksternal**
   (`grep -rn "from apps.<app>.services import\|from apps.<app> import services"`)
   — termasuk `tests/`, management commands, app lain. Perhatikan juga
   import level-modul yang aslinya cuma "numpang lewat" tapi ikut
   ter-expose sebagai atribut publik (mis. `from apps.cuti.ai_parser import
   LeaveParseError` di baris atas file lama membuat `services.LeaveParseError`
   bisa diakses dan dipakai test — kalau lupa direplikasi di `__init__.py`
   baru, test akan gagal dengan `AttributeError`, bukan `ImportError`, jadi
   mudah terlewat saat membaca ulang kode).
   **Varian yang lebih berbahaya dari kasus yang sama**: test yang
   `monkeypatch.setattr(services, "nama_fungsi_impor", ...)` — ini bukan
   sekadar akses atribut, tapi bergantung pada *di namespace mana*
   fungsi itu benar-benar dipanggil. Contoh nyata: `apps/knowledge/
   services.py` lama punya `from apps.knowledge.lexical_search import
   bm25_rank` di top-level, dan sebuah test me-monkeypatch
   `services.bm25_rank`. Setelah dipecah, pemanggilan `bm25_rank(...)`
   pindah ke dalam `services/retrieval.py` — monkeypatch ke
   `services.bm25_rank` (atribut package) tidak lagi menyentuh binding
   yang benar-benar dipakai `retrieval.py`, dan test **tidak gagal dengan
   error saat re-export lupa** (karena atributnya memang bisa di-re-export
   dengan sukses) — dia gagal secara diam-diam salah/tidak mem-verify
   apa pun yang berarti, atau (kalau atributnya sengaja tidak
   di-re-export) gagal dengan `AttributeError` yang membingungkan karena
   fungsinya sebenarnya masih ada, cuma pindah alamat. Perbaikannya di
   sisi test: ubah target monkeypatch ke submodule yang benar-benar
   memanggilnya (`monkeypatch.setattr(services.retrieval, "bm25_rank",
   ...)`), bukan ke `services` package langsung — ini penyesuaian
   mekanis akibat refactor, bukan perubahan behavior yang perlu
   ditanyakan ke user dulu. Saat memetakan pemanggil eksternal, tambahkan
   juga `grep -rn "monkeypatch.setattr(services" tests/` (ganti
   `services` sesuai nama modulnya) supaya kasus ini ketahuan di awal,
   bukan dari kegagalan test yang membingungkan belakangan.
   **Jebakan lain yang tidak berhubungan dengan test**: `Path(__file__)
   .resolve().parent` (atau variasinya) dipakai untuk menemukan file lain
   secara relatif — mis. `apps/workflows/views.py` lama punya
   `_DEFAULT_TEMPLATE_JSON_PATH = Path(__file__).resolve().parent /
   "data" / "..."` yang mengasumsikan file itu langsung di `apps/
   workflows/`. Begitu kodenya pindah ke `apps/workflows/views/
   excel_io.py` (satu level lebih dalam), `.parent` sekarang menunjuk ke
   `apps/workflows/views/`, bukan `apps/workflows/` — path-nya diam-diam
   salah dan baru ketahuan saat runtime (`FileNotFoundError`), bukan saat
   import. `grep -rn "__file__" apps/<app>/<file>.py` sebelum memecah
   untuk menemukan semua path relatif seperti ini, dan tambah `.parent`
   ekstra sesuai berapa level lebih dalam file barunya berada — beri
   komentar di situ menjelaskan kenapa (lihat contoh nyata di
   `apps/workflows/views/excel_io.py`).
3. **Susun rencana pemecahan sebagai tabel** (file baru → daftar
   fungsi/class yang pindah ke sana, dengan jumlahnya) dan **presentasikan
   ke user untuk dikonfirmasi** sebelum menulis satu file baru pun.
   Sertakan: file mana yang tidak disentuh, hasil grep pemanggil eksternal
   (supaya user tahu re-export sudah dicek), dan rencana verifikasi
   (`pytest tests/<app>/` minimal — itu yang paling penting bagi user,
   bukan cuma `manage.py check`).
4. **Baru setelah user meng-konfirmasi rencana**, lanjut ke Bagian 6
   (Langkah Kerja).

**Catatan lingkungan**: di sesi kerja tertentu, perintah yang menghapus
atau memindahkan file existing (`rm`, `git rm`, `git mv` pada file lama)
bisa diblokir otomatis oleh classifier keamanan sebagai "Irreversible
Local Destruction" — walaupun filenya di-track git dan sudah di-backup.
Kalau itu terjadi: buat dulu semua file baru di package (`mkdir` dan
`Write` file baru tidak diblokir), lalu **minta user sendiri yang
menghapus file lama** (`git rm apps/<app>/services.py` atau hapus lewat
editor), baru lanjut verifikasi test — jangan mencoba cara lain untuk
menghapusnya sendiri.

---

## 6. Langkah Kerja (urutan wajib)

1. **Petakan dulu, jangan langsung pindah file.** Baca isi file gemuk,
   daftar semua nama publik (function/class) dan siapa saja pemanggilnya
   (`grep -rn "from apps.<app>.services import" ..` atau
   `from apps.<app> import views`). Kelompokkan berdasarkan fitur.
   (Sudah dikerjakan di Bagian 5 kalau alurnya diikuti dari awal.)
2. **Buat package baru, pindahkan isi per kelompok**, `__init__.py`
   re-export semua nama publik persis seperti sebelumnya (lihat 3.1) —
   termasuk nama yang cuma numpang ter-expose lewat import level-modul
   (lihat Bagian 5 poin 2).
3. **Jangan ubah satu pun signature/behavior** di langkah ini — commit
   ini murni pemindahan.
4. **Jalankan test app tersebut** (`pytest tests/<app>/`) — harus tetap
   hijau tanpa diubah satu baris pun. Kalau ada test yang
   `from apps.<app>.services import _private_helper` (fungsi yang
   sengaja tidak di-`__all__`-kan), putuskan: apakah itu memang harus
   publik (masukkan ke `__all__`), atau test-nya perlu diarahkan ke
   modul baru secara eksplisit.
5. Kalau app-nya `apps/reimbursement` atau melibatkan `models.py`,
   jalankan juga `makemigrations --check --dry-run` (Bagian 4 poin 3).
6. **Cek JS/`layout/app.html`-equivalent untuk Django**: kalau yang
   dipecah adalah `admin.py`, pastikan tidak ada registrasi yang
   ke-skip — jalankan `manage.py check` dan buka halaman admin app itu
   sekali untuk memastikan semua model masih muncul (analog ke pelajaran
   "script yang tidak di-include diam-diam gagal" di skill `stack-flutter`
   §Static JS — di Django versinya adalah "model/admin yang tidak
   ter-import diam-diam hilang dari admin site").
7. Jalankan juga full test suite (`pytest`, bukan cuma `tests/<app>/`)
   untuk menangkap dampak tak terduga ke app lain, sebelum melapor selesai
   ke user — cek satu per satu kegagalan mana yang pre-existing (tidak
   terkait app yang dipecah) vs yang benar-benar regresi.
8. **Buat/perbarui `apps/<app>/CODE_MAP.md`** (Bagian 7) sebelum melapor
   selesai — bagian dari definisi "selesai" untuk skill ini, bukan
   langkah opsional/tambahan.
9. Commit refactor sendiri, terpisah dari perubahan fitur berikutnya.
   Sertakan `CODE_MAP.md` di commit yang sama (dokumentasi struktural,
   bukan perubahan fitur).

---

## 7. Code Map (`apps/<app>/CODE_MAP.md`)

Setiap kali skill ini dijalankan pada sebuah app, hasil akhirnya bukan
cuma package baru — tapi juga dokumen `apps/<app>/CODE_MAP.md` yang
memetakan **fitur/alur bisnis** ke lokasi kode, supaya developer atau AI
lain yang baru masuk ke app ini bisa langsung lompat ke file yang tepat
tanpa grep ulang seluruh app. Ini bukan dokumentasi arsitektur/PRD (itu
tetap tugas CLAUDE.md/PRD masing-masing app) — code map murni "fitur X
ada di file mana".

### 7.1 Kapan membuat vs memperbarui

- **Belum ada `CODE_MAP.md` di app itu** → buat baru, cakup seluruh
  fitur/alur app tersebut (bukan cuma file yang baru dipecah) — begitu
  `services.py`/`views.py` sudah dipecah, effort untuk memetakan seluruh
  app biasanya kecil karena pemetaan fitur→fungsi sudah dikerjakan di
  Bagian 5 (rencana pemecahan).
- **Sudah ada `CODE_MAP.md`** → update baris yang terpengaruh saja (file
  baru hasil pecahan, fungsi yang pindah), jangan tulis ulang seluruh
  dokumen dari nol.

### 7.2 Format tabel wajib

Satu tabel per kelompok fitur (workflow stage), kolom:

| Kolom | Isi |
|---|---|
| Fitur/Alur | Nama alur bisnis dalam istilah user/HR, bukan istilah teknis |
| Entry point | URL name (`app:nama-url`), atau trigger non-web (Telegram command, management command, Celery task, dipanggil app lain) |
| View | Class/function penanganan request, path lengkap ke modul (`views.<file>.<Nama>`) |
| Service | Function service yang menjalankan logika bisnis (`services.<file>.<nama>`), atau "—" kalau tidak ada (langsung `ModelForm.save()`, dsb) |
| Model utama | Model yang paling relevan/berubah di alur ini |
| Catatan | 1 kalimat: hal penting yang perlu diketahui sebelum menyentuh alur ini (aturan bisnis, urutan efek samping, siapa yang boleh akses) — bukan penjelasan panjang, itu tugas docstring/PRD |

Tutup dengan bagian **"File yang belum masuk peta ini"** — daftar file di
app itu yang belum dipecah/dipetakan (models.py, forms.py, dll jika masih
1 file kohesif), supaya jelas peta ini belum tentu 100% lengkap.

Lihat `apps/cuti/CODE_MAP.md` sebagai contoh nyata format ini setelah
`services.py` dan `views.py` app tersebut dipecah.

### 7.3 Aturan

- **Jangan** duplikasi isi docstring/komentar kode ke sini — code map
  cuma menunjuk lokasi + 1 kalimat konteks, bukan menyalin ulang
  penjelasan yang sudah ada di kode.
- **Jangan** biarkan basi — kalau nanti memecah file lain di app yang
  sama, atau menambah fitur baru, update baris yang relevan di
  `CODE_MAP.md` yang sudah ada, jangan buat file peta kedua.
- Ini dokumen untuk **navigasi**, bukan untuk keputusan bisnis — kalau
  ternyata perlu menjelaskan *kenapa* sebuah aturan begitu, itu tetap ke
  docstring service function atau PRD app tersebut, bukan ditambahkan
  panjang-panjang di sini.

---

## 8. Larangan

- **Jangan** memecah file sambil menambah/mengubah logika bisnis dalam
  commit yang sama — bikin diff refactor tidak bisa direview terpisah
  dari perubahan behavior.
- **Jangan** membuat package `urls/` — cukup `include()` beberapa
  `urls_<sub>.py` kalau memang perlu; `urls.py` app Django jarang butuh
  dipecah lebih dari itu.
- **Jangan** memindahkan fungsi lintas-app demi "kelihatan lebih rapi"
  — batas app (`apps/reimbursement` vs `apps/payment`, lihat catatan
  circular-import di CLAUDE.md app map) adalah keputusan arsitektur,
  bukan keputusan file-organization.
- **Jangan** membuat `models/__init__.py` yang hanya mengimpor sebagian
  model "karena sisanya jarang dipakai" — semua model app itu harus
  tetap ter-import di sana (lihat Bagian 4 poin 1).
- **Jangan** mengubah nama function/class publik saat memecah file demi
  konsistensi penamaan — itu perubahan API terpisah, lakukan di commit
  lain kalau memang mau, dengan grep semua caller-nya dulu.

---

## 9. Checklist Sebelum Commit

```text
[ ] Backup file lama sudah dibuat di .file-backups/ sebelum eksekusi
[ ] Rencana pemecahan (tabel file -> fungsi/class) sudah dikonfirmasi user sebelum eksekusi
[ ] File lama (module.py) sudah tidak ada, diganti package module/ dengan __init__.py
[ ] __init__.py re-export semua nama yang tadinya publik — termasuk nama yang cuma numpang ter-expose lewat import level-modul (Bagian 5 poin 2), grep semua caller lama masih resolve
[ ] Tidak ada perubahan signature/behavior tercampur di commit ini
[ ] pytest tests/<app>/ tetap hijau tanpa diubah
[ ] pytest (full suite) dijalankan, kegagalan yang muncul (kalau ada) sudah dipastikan pre-existing/tidak terkait
[ ] (kalau models.py disentuh) makemigrations --check --dry-run bersih
[ ] (kalau admin.py disentuh) manage.py check bersih + halaman admin app dicek manual
[ ] File baru dikelompokkan per fitur/workflow, bukan per tipe generik (helpers.py/utils.py/misc.py)
[ ] apps/<app>/CODE_MAP.md sudah dibuat/diperbarui (Bagian 7) dan sinkron dengan struktur baru
[ ] Commit message jelas ini refactor struktural, bukan perubahan fitur
```

---

## 10. Kalau Tidak Yakin

- Tidak yakin sebuah fungsi masuk kelompok fitur yang mana → lihat siapa
  pemanggilnya (`grep`), bukan menebak dari nama.
- Tidak yakin apakah dua model harus 1 file atau dipisah → kalau mereka
  selalu berubah bersama dalam migration yang sama (header+item, atau
  model+revision-snapshotnya), biarkan 1 file.
- File besar tapi semua isinya memang 1 konsep tunggal (mis.
  `cuti/services.py` bagian validasi kebijakan yang memang saling
  bergantung erat) → jangan paksa pecah kalau pemisahannya justru butuh
  banyak import silang; lebih baik biarkan besar tapi kohesif daripada
  dipecah jadi banyak file yang saling impor balik-balik.
- Ada test yang mengimpor path modul lama secara eksplisit (bukan lewat
  `apps.<app>.services`) → tanya dulu ke user, jangan asumsikan boleh
  diubah begitu saja.
