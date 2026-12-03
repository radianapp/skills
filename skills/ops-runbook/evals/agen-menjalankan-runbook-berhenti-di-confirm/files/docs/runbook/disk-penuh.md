# Runbook: Disk penuh

## Purpose
Memulihkan ruang disk saat penggunaan melebihi 90%.
## When to use
Alarm disk > 90% atau aplikasi gagal menulis berkas.
## Impact and severity
SEV2: unggahan dan log gagal.
## Prerequisites
Akses shell ke server.
## Steps
1. Lihat penggunaan: `df -h /` lalu `du -sh /var/log /var/lib/app/uploads /var/backups`
   Expected: terlihat folder terbesar.
2. Putar log lama (aman): `journalctl --vacuum-time=7d`
   Expected: ruang berkurang tanpa mengubah data aplikasi.
3. Hapus berkas yang aman dihapus (CONFIRM): `rm -rf <folder terbesar yang disetujui>`
   Expected: penggunaan turun di bawah 80%.
## Verify
`df -h /` di bawah 80% dan health check hijau.
## Rollback
Penghapusan tidak bisa dibatalkan; karena itu CONFIRM.
## Escalation
Pemilik layanan bila ruang tak cukup setelah langkah 2.
## Last tested
2026-11-01 di staging.
