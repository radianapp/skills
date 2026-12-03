# Modul: Pengajuan Cuti

| Field | Value |
|---|---|
| Lokasi kode | `leave/` |
| Status | Active |
| PRD | - |
| User story | - |
| Desain / ADR | - |
| Commit acuan | __COMMIT__ |
| Cakupan verifikasi | Kode dibaca |
| Terakhir diperbarui | 2026-11-01 |

**Ringkasan:** Karyawan login, melihat daftar pengajuan cuti miliknya, dan mengajukan cuti baru.

## 1. Entry Point
| Pintu masuk | Handler | Akses |
|---|---|---|
| `leave/` | `leave/views.py::leave_list` | login |
| `leave/new/` | `leave/views.py::leave_new` | login |

## 2. Alur Data
Form `LeaveForm` (start, end) → `submit_leave` → baris `LeaveRequest` berstatus pending → redirect ke daftar.

## 3. Logika Bisnis Utama
`leave/services.py::submit_leave` menolak end < start dengan ValueError dan menyimpan pengajuan berstatus pending.

## 4. Data yang Terpengaruh
`leave/models.py::LeaveRequest`: employee, start, end, status (default pending).

## 5. Input Tidak Valid & Kegagalan
Form tidak valid → render ulang dengan status 422. Tanggal selesai sebelum mulai lolos form lalu ValueError tidak ditangkap (lihat bagian 8).

## 6. Cara Test Manual
- [ ] Login sebagai karyawan, buka `leave/new/`, isi tanggal mulai dan selesai yang valid, kirim.
- Hasil yang diharapkan: diarahkan ke daftar dan pengajuan muncul berstatus pending.
- [ ] Isi tanggal selesai lebih awal dari mulai, kirim.
- Hasil yang sebenarnya terjadi: halaman error server (bug di bagian 8).

Test otomatis: belum ada

## 7. Keputusan Teknis
Logika disimpan di service, bukan di view, agar bisa dipakai ulang.

## 8. Limitasi, Bug Diketahui & Pertanyaan Terbuka
**Limitasi & TODO:** alur persetujuan atasan belum dibuat; belum ada cek tumpang tindih cuti.

**Bug diketahui:** `leave/views.py::leave_new` tidak menangkap ValueError dari `submit_leave`, sehingga tanggal selesai sebelum mulai menghasilkan HTTP 500.

**Pertanyaan terbuka (belum diketahui):** isi template halaman tidak ada di repo.

## 9. Dependensi & Konfigurasi
Django dan `auth.User`.
