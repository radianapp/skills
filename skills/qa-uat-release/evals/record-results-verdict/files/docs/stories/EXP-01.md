# Story EXP-01: Export CSV cuti disetujui

Sebagai staf HR, saya ingin mengekspor daftar cuti yang disetujui ke CSV agar bisa diolah di spreadsheet.

## Acceptance Criteria
- AC1 Given staf HR login, When klik "Export CSV" dengan rentang tanggal, Then file CSV terunduh berisi cuti berstatus approved pada rentang itu.
- AC2 Given pengguna bukan HR, When membuka URL export, Then akses ditolak (403).
- AC3 Given tidak ada data pada rentang, When export, Then CSV hanya berisi baris header.
