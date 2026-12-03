# UAT: Rilis 1.3 (Export CSV cuti)

| Field | Value |
|---|---|
| Build | v1.3.0-rc.1 (commit a1b2c3d) |
| Lingkungan | staging |
| Periode | 2026-12-01 s.d. 2026-12-03 |
| Status | Rencana |

| ID | AC | Langkah | Data uji | Hasil diharapkan | Hasil | Keparahan | Penguji | Tanggal | Catatan |
|---|---|---|---|---|---|---|---|---|---|
| UAT-01 | AC1 | Login sebagai HR → Export CSV rentang 1–31 Des | HR Uji A; 3 cuti approved, 1 pending | CSV berisi 3 baris approved | | | | | |
| UAT-02 | AC2 | Login sebagai karyawan biasa → buka URL export | Karyawan Uji B | Akses ditolak (403) | | | | | |
| UAT-03 | AC3 | Login sebagai HR → Export rentang tanpa data | HR Uji A; rentang 1–7 Jan | CSV hanya header | | | | | |
| UAT-04 | - (negatif) | Export rentang tanggal terbalik (31 Des → 1 Des) | HR Uji A | Pesan error rentang tidak valid | | | | | |
