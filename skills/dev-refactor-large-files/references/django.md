# Django: Pecah File Gemuk Menjadi Package per Fitur

Melengkapi `python.md` (re-export, target mock, `__file__`, path string, impor melingkar). Fakta
yang ditandai **teramati** direproduksi di sandbox dengan Django 6.1.3 dan Celery 5.7. Baca
`AGENTS.md`/`CLAUDE.md` proyek dulu untuk batas antar-app: jangan memindah logika lintas app
demi merapikan file; itu keputusan arsitektur, bukan organisasi file.

## 1. Kapan memecah per jenis file

| File | Pertimbangkan pecah bila |
|---|---|
| `views.py` | > ~400 baris, atau memuat lebih dari satu resource yang tidak terkait |
| `services.py` | > ~400 baris, atau beberapa alur bisnis independen dengan tahap masing-masing |
| `models.py` | > ~400 baris, atau > 5–6 model yang mewakili konsep berbeda (header + item tetap satu konsep) |
| `serializers.py`, `forms.py` | > ~300 baris, atau untuk lebih dari satu resource |
| `admin.py` | > ~300 baris, atau > 4–5 `ModelAdmin` yang tidak terkait |
| `tasks.py` | Banyak task untuk alur berbeda; perhatikan nama task (bagian 5) |
| `urls.py` | Hampir tidak perlu menjadi package; pakai `include()` ke `urls_<area>.py` |

Ambang hanya sinyal. File di bawah ambang yang jelas berisi dua konsep boleh dipecah lebih awal;
file besar yang kohesif dan saling bergantung erat boleh dibiarkan.

## 2. Struktur target

```
apps/<app>/
├── models/      __init__.py, catalog.py, orders.py
├── services/    __init__.py, submission.py, approval.py, notifications.py
├── views/       __init__.py, product_crud.py, import_export.py
├── admin/       __init__.py, catalog.py, orders.py
├── tasks/       __init__.py, receipts.py, search.py
└── CODE_MAP.md
```

`views/`: `urls.py` biasanya `from . import views` lalu `views.ProductListView`; re-export menjaga
itu. `services/`: satu file per alur atau tahap, bukan per model. `serializers/`: ikuti pembagian
`views/`.

## 3. `models/` (paling berisiko)

1. `models/__init__.py` mengimpor **semua** model. Django dan `makemigrations` menemukan model lewat
   impor itu; model yang tidak diimpor tidak terdeteksi.
2. `app_label` tetap benar tanpa `Meta.app_label`: Django menentukannya dari `AppConfig` yang
   memuat modul (**teramati**: `apps.shop.models.catalog.Product` tetap berlabel `shop`). Jangan
   mengubah nama model maupun `app_label`; riwayat migrasi merujuk `app_label.ModelName`.
3. **Fungsi yang dirujuk migrasi wajib di-re-export.** Migrasi menulis callable lewat path modul:
   `upload_to=apps.shop.models.doc_path`, juga `default=`, `validators=`, dan `limit_choices_to`
   berupa fungsi. **Teramati**: tanpa `doc_path` di `models/__init__.py`, `makemigrations` gagal
   dengan `AttributeError: module 'apps.shop.models' has no attribute 'doc_path'`. Dengan
   re-export, `makemigrations --check` bersih dan tidak ada migrasi baru.
   ```python
   # apps/shop/models/__init__.py
   from .catalog import Product
   from .orders import Order, doc_path  # doc_path dirujuk migrasi 0001

   __all__ = ["Product", "Order", "doc_path"]
   ```
   `refactor_check.py refs apps.<app>.models` melaporkan rujukan ini sebagai `MIGRASI`.
4. Relasi antar-file: pakai string `"app_label.ModelName"` di `ForeignKey` agar tidak perlu impor
   silang; impor relatif biasa (`from .catalog import Product`) bila memang dibutuhkan.
5. Override `save()`/`delete()` yang khusus satu model tetap di file model itu.
6. Wajib setelah memecah:
   ```bash
   python manage.py makemigrations --check --dry-run   # harus "No changes detected"
   python manage.py check
   ```
   Bila muncul migrasi baru atau galat, perbaiki impor/re-export. Jangan membuat migrasi untuk
   "menambal".

## 4. `admin/`

Autodiscover hanya mengimpor `apps.<app>.admin`. **Teramati**: dengan `admin/__init__.py` kosong,
tidak ada satu pun model app itu yang terdaftar, tanpa galat apa pun.

```python
# apps/shop/admin/__init__.py
from . import catalog, orders  # noqa: F401  autodiscover hanya mengimpor package ini
```

Registrasi (`@admin.register` atau `admin.site.register`) tetap di file masing-masing, dekat
dengan kelasnya; `__init__.py` cukup mengimpor submodulnya. Verifikasi dengan test kecil atau
dengan membuka halaman admin app itu:

```python
def test_admin_registered():
    from django.contrib import admin
    from apps.shop.models import Order, Product
    assert admin.site.is_registered(Product) and admin.site.is_registered(Order)
```

## 5. `tasks/` (Celery)

Nama task otomatis adalah path modul tempat fungsi didefinisikan. **Teramati**: memindah
`send_receipt` ke `tasks/receipts.py` mengubah namanya dari `apps.shop.tasks.send_receipt` menjadi
`apps.shop.tasks.receipts.send_receipt`. Akibatnya: pesan yang sudah di antrean dan entri
`CELERY_BEAT_SCHEDULE`/`task_routes` dengan nama lama tidak lagi cocok dengan task mana pun.

Sebelum memindah, kunci nama lama:

```python
@shared_task(name="apps.shop.tasks.send_receipt")  # nama lama dipertahankan saat dipecah
def send_receipt(order_id): ...
```

Task yang sudah punya `name=` eksplisit tidak terpengaruh (**teramati**). `tasks/__init__.py` harus
mengimpor semua submodul agar autodiscover menemukannya. `refactor_check.py refs` melaporkan task
tanpa `name=` sebagai `TASK`, dan `compare` melaporkan `task_name` yang berubah.

## 6. Sinyal, templatetags, management commands

- Receiver sinyal yang dipindah ke file lain harus tetap diimpor (biasanya di `AppConfig.ready()`);
  receiver yang tidak diimpor diam-diam tidak pernah berjalan.
- `templatetags/<lib>.py` adalah nama library untuk `{% load <lib> %}`. Memecah satu library menjadi
  beberapa file mengubah nama `{% load %}`; bila perlu dipecah, pertahankan modul lama yang
  mengimpor dan mendaftarkan ulang tag dari submodul, atau perbarui semua template sekaligus.
- `management/commands/` sudah satu file per perintah; yang dipecah adalah logika di dalamnya
  (pindahkan ke `services/`).

## 7. Langkah kerja Django

1. Baseline: `pytest tests/<app>/` (atau path test proyek) dan full suite; catat kegagalan
   pre-existing.
2. `refactor_check.py refs apps.<app>.<modul>` dan `snapshot ... --django <settings>`.
3. Rencana dengan tabel file → isi, temuan refs, verifikasi; konfirmasi.
4. Pindahkan per kelompok; re-export; tangani temuan (migrasi, admin, task, mock, `__file__`).
5. `pytest` (app dan full suite), `makemigrations --check --dry-run`, `check`, test registrasi
   admin bila `admin.py` disentuh, `refactor_check.py compare`.
6. Hapus file lama (atau minta user). `CODE_MAP.md` app diperbarui. Commit refactor sendiri.

## 8. CODE_MAP.md versi Django

| Fitur/alur | Entry point | View | Service | Model utama | Test | Catatan |
|---|---|---|---|---|---|---|
| Ajukan pesanan | `shop:order-create` | `views.orders.OrderCreateView` | `services.ordering.place_order` | `Order` | `tests/shop/test_ordering.py` | Stok dikunci dalam transaksi |

Entry point bisa URL name, perintah manajemen, task Celery (nama lengkapnya), webhook, atau
pemanggilan dari app lain. Tutup dengan "File yang belum masuk peta ini".

## 9. Larangan khusus Django

- Membuat package `urls/`.
- `models/__init__.py` yang hanya mengimpor sebagian model, atau yang melupakan fungsi rujukan
  migrasi.
- Mengumpulkan semua `admin.site.register` di `admin/__init__.py`; cukup impor submodul.
- Memindah task tanpa mengunci `name=` lama saat antrean atau jadwal masih memakai nama itu.
- Memindah fungsi lintas app demi kerapian.
