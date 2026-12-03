---
name: dev-code-patterns
description: >-
  Tujuh pola kode yang mengurangi kejutan bagi pembaca berikutnya: guard
  clause, nama bermakna bisnis, boundary untuk data eksternal, invalid state
  sulit terjadi, keputusan dipisah dari aksi, error yang berguna, dan diff
  kecil. Pakai saat menulis atau me-review kode, menyusun rencana
  implementasi, atau saat user meminta kode "lebih rapi", "lebih senior", atau
  "mudah dirawat". Contoh memakai Python; prinsipnya berlaku lintas bahasa.
metadata:
  version: "1.1.0"
  status: active
  domain: dev
  type: process
  phase: build
  roles: "developer, architect"
  tags: "clean-code, code-review, patterns, maintainability, refactoring"
  inputs: "kode atau rencana implementasi"
  outputs: "kode/rencana yang mengikuti 7 pola; temuan review"
  requires: ""
  next: "dev-refactor-large-files"
  dependencies: "-"
  limitations: "Bukan aturan framework; overkill untuk prototipe sekali pakai (sebutkan trade-off)"
  example: "Review fungsi refund ini dengan 7 pola kode"
  last-reviewed: "2026-12-02"
---

# Pola Kode

Meta-prinsip: **kurangi kejutan.** Kompleksitas harus tinggal di tempat yang jelas
(nama, boundary, state, aturan, error, diff), bukan di kepala pembaca berikutnya.

## Tujuh Pola

| # | Pola | Aturan inti |
|---|---|---|
| 1 | **Guard clause** | Validasi dan prasyarat di awal; jalur gagal keluar duluan dengan exception spesifik; happy path maksimal 1–2 level indentasi |
| 2 | **Nama = makna bisnis** | Hindari `data`, `result`, `item`, `obj` untuk objek domain; boolean bermakna persis (`is_billable`); nama fungsi tidak boleh menyembunyikan efek samping |
| 3 | **Boundary data eksternal** | Payload API/webhook/vendor hanya disentuh di lapisan adapter yang mengubahnya ke tipe internal immutable; adapter dites dengan contoh payload asli |
| 4 | **Invalid state sulit terjadi** | Status memakai enum; invariant antar-field dijaga constraint database; transisi status lewat method bernama, bukan assignment bebas; cek-lalu-ubah dilakukan atomik (transaksi + kunci baris atau update bersyarat) agar dua request bersamaan tidak sama-sama lolos; uang memakai tipe desimal, bukan float |
| 5 | **Pisahkan keputusan dari aksi** | Aturan bisnis berisiko (boleh/tidak, harga, kuota) sebagai fungsi murni yang mengembalikan hasil keputusan; service: ambil data → putuskan → ubah data → efek samping eksternal (email, gateway) **setelah** transaksi commit |
| 6 | **Error berguna** | Error domain dengan `code` stabil; respons memuat code, message, details, dan request_id dalam **format envelope proyek** (mis. `stack-drf`); gaya penulisan code (snake_case atau UPPER_CASE) mengikuti proyek dan konsisten; layer service melempar error domain, view/serializer yang memetakannya ke HTTP; log dengan identifier; jangan log rahasia atau data pribadi |
| 7 | **Optimalkan untuk diff** | Satu commit satu niat; refactor tidak dicampur perubahan perilaku; migrasi terlihat dan reversible; aman di-revert |

Contoh kode per pola: [references/contoh-python.md](references/contoh-python.md).

**Hubungan dengan skill lain.** Skill ini memuat pola lintas bahasa. Bila proyek atau skill
`stack-*` menetapkan bentuk konkret (lokasi service layer, format envelope API, gaya kode
error, versi framework), ikuti yang konkret itu; pola di sini menjelaskan *kenapa*.
Urutan prioritas: permintaan user > `AGENTS.md`/konvensi proyek > skill `stack-*` > skill ini.

## Saat Menyusun Rencana

Rencana implementasi menyebut: jalur gagal + exception (1, 6), istilah bisnis untuk nama
(2), adapter bila ada data eksternal (3), daftar state + transisi terlarang (4), aturan
yang dijadikan fungsi murni + test-nya (5), pecahan commit (7).

## Checklist Review (≤5 menit)

```text
[ ] Logika bisnis bersarang > 2 level?            → guard clause
[ ] Nama generik untuk objek domain?              → ganti nama bisnis
[ ] Field vendor bocor ke luar adapter?           → kurung di boundary
[ ] Status string bebas / assignment langsung?    → enum + method transisi
[ ] Cek status lalu ubah tanpa transaksi/kunci?   → atomik (lock / update bersyarat)
[ ] Uang dihitung dengan float?                   → tipe desimal
[ ] Keputusan bisnis tak bisa dites tanpa mock?   → ekstrak fungsi murni
[ ] Error generik / log tanpa identifier?         → error domain + konteks
[ ] Diff tak bisa diceritakan satu kalimat?       → pecah commit
```

## Anti-Pattern

| Bau kode | Pola | Koreksi |
|---|---|---|
| `try/except Exception` membungkus semua | 1, 6 | Guard clause + exception spesifik |
| Field JSON vendor di view/template | 3 | Adapter + tipe internal |
| Kolom status teks bebas | 4 | Enum + constraint + method transisi |
| If-else bisnis di view yang juga mengirim email | 5 | Fungsi aturan murni + test tanpa mock |
| `{"error": "gagal"}` | 6 | Error domain dengan code + request_id dalam envelope proyek |
| `float(amount)` untuk uang | 4 | Tipe desimal (`Decimal`), pembulatan eksplisit |
| Email/gateway dipanggil sebelum data tersimpan | 5 | Jalankan setelah commit (Django: `transaction.on_commit`) |
| `if obj.status == X: obj.status = Y` tanpa kunci | 4 | Transaksi + `select_for_update`, atau update bersyarat |
| `raise Http404` di service layer | 6 | Service melempar error domain; view yang memetakan ke HTTP |
| Diff besar campur refactor + fitur | 7 | Pisahkan commit |

## Saat Ragu

Konflik antar pola → pilih yang paling sedikit mengejutkan pembaca. Untuk prototipe atau
skrip sekali pakai, sebutkan trade-off dan minta konfirmasi sebelum menerapkan semua pola.
Konvensi framework ada di skill `stack-*` (mis. `stack-django`).
