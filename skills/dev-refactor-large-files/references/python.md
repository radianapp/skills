# Python: Pecah Modul Menjadi Package

Berlaku untuk kode Python apa pun; aturan tambahan Django ada di `django.md`. Semua jebakan di
bawah direproduksi di sandbox (Python 3.13, pytest 9) dengan fixture eval
`evals/split-execute-traps`.

## 1. Bentuk dasar

```
reports/services.py          →   reports/services/
                                  ├── __init__.py        # re-export; tidak berisi logika
                                  ├── exporting.py       # satu alur per file
                                  ├── summary.py
                                  └── notifications.py
```

```python
# reports/services/__init__.py
"""Layanan laporan: ekspor, ringkasan, dan notifikasi."""
from reports.mailer import send_mail  # terekspos di modul lama; test lama memakainya

from .exporting import export_csv, export_tsv
from .notifications import notify_finance
from .summary import TEMPLATE_DIR, render_summary, total_amount

__all__ = ["TEMPLATE_DIR", "export_csv", "export_tsv", "notify_finance",
           "render_summary", "send_mail", "total_amount"]
```

- `__init__.py` hanya impor dan `__all__`. Logika di sana membuat package sulit dipetakan.
- Re-export **semua** nama yang dipakai dari luar, termasuk nama yang "numpang" lewat import di
  modul lama (konstanta, exception, fungsi dari modul lain). Yang lupa terlihat sebagai
  `AttributeError`, bukan `ImportError`, jadi mudah terlewat. `refactor_check.py compare`
  menangkapnya; nama dari pustaka standar atau pihak ketiga dilaporkan `IMPOR` dan biasanya
  boleh diabaikan.
- Nama privat (`_helper`) yang diimpor test: putuskan apakah memang publik (masukkan ke
  `__all__`) atau test diarahkan ke submodul; sebutkan di laporan.
- Package mengalahkan modul bernama sama (`services/` vs `services.py`). Hapus file lama agar
  tidak menyesatkan pembaca dan alat lain.

## 2. Target mock dan monkeypatch

`mock.patch` dan `monkeypatch.setattr` mengganti nama **di namespace tempat nama itu dipakai**.
Setelah dipecah, `notify_finance` memanggil `send_mail` dari namespace
`reports.services.notifications`, sehingga patch ke `reports.services.send_mail` tidak lagi
mengenai panggilan itu. Teramati: test lama gagal dengan galat dari `send_mail` sungguhan.
Bila fungsi asli tidak melempar galat, test bisa **lulus tanpa menguji apa pun**.

```python
# sebelum: monkeypatch.setattr(services, "send_mail", fake_send)
monkeypatch.setattr(services.notifications, "send_mail", fake_send)  # tempat send_mail dipanggil
# atau dengan string:
mock.patch("reports.services.notifications.send_mail")
```

Ini penyesuaian mekanis akibat refactor, boleh masuk commit refactor, dan disebut di laporan
(`changed_tests` di handoff). `refactor_check.py refs` menemukan patch yang menunjuk modul lama;
`compare` menandai nama yang `PINDAH` asal modulnya.

## 3. Path relatif dari `__file__`

`Path(__file__).resolve().parent` menunjuk folder file itu sendiri. Pindah satu level lebih dalam
(`reports/services.py` → `reports/services/summary.py`) membuat path salah tanpa galat saat import;
galat baru muncul saat runtime (`FileNotFoundError`, teramati).

```python
# File ini satu level lebih dalam (reports/services/); templates ada di reports/templates.
TEMPLATE_DIR = Path(__file__).resolve().parent.parent / "templates"
```

Untuk berkas data di dalam package, `importlib.resources.files("reports") / "templates"` tidak
bergantung lokasi file pemanggil dan lebih tahan terhadap pemindahan.

## 4. Path bertitik dalam string

Path seperti `"reports.services.export_csv"` di registry, konfigurasi (`settings.py`, YAML, TOML),
`[project.scripts]`/`entry_points` di `pyproject.toml`, atau berkas deploy diimpor saat runtime.
Re-export menjaga path lama tetap bekerja; itu pilihan utama. Bila path diganti ke lokasi baru,
ganti di semua tempat dalam commit yang sama dan uji pemanggilnya. `refactor_check.py refs`
melaporkannya sebagai `STRING`.

Hal serupa: data yang di-pickle atau di-cache dengan nama kelas lengkap (`module.Class`). Objek
lama dibuka ulang lewat path modul asal; re-export menjaga ini tetap bisa dibaca.

## 5. Impor melingkar

- Submodul mengimpor sesamanya dengan impor relatif (`from .summary import render_summary`),
  bukan lewat `__init__` package (`from reports.services import ...` di dalam package sendiri
  memicu impor melingkar saat `__init__` belum selesai).
- Bila dua submodul saling butuh, itu tanda pembagian salah: gabungkan, atau pindahkan bagian
  bersama ke modul ketiga yang bernama konsep (bukan `utils.py`).
- Impor di dalam fungsi hanya sebagai jalan terakhir, dengan komentar alasannya.

## 6. Urutan efek samping

Kode tingkat modul (registrasi, `logging.getLogger`, konfigurasi, dekorator yang mendaftarkan
sesuatu) berjalan saat modul diimpor. Setelah dipecah, urutan impor di `__init__.py` menentukan
urutan efek itu. Pertahankan urutan semula, dan pastikan setiap submodul yang punya efek samping
benar-benar diimpor oleh `__init__.py`.

## 7. Verifikasi

```bash
python -m pytest -q                                            # sama dengan baseline
python scripts/refactor_check.py compare .refactor-before.json .refactor-after.json
python -m ruff check <package>   # atau linter proyek
```
