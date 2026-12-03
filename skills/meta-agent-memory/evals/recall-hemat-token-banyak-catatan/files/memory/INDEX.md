# Indeks Memori

Dibuat oleh `memory_tool.py index`. Satu baris per catatan aktif (approved/pending).

| id | scope | kind | status | ringkasan | kedaluwarsa |
|---|---|---|---|---|---|
| mem-b-deploy-window | proyek (billing) | keputusan | approved | Deploy billing ke staging hanya dilakukan hari Selasa dan Kamis. | - |
| mem-b-handoff-s31 | proyek (billing) | handoff | approved | Sesi 31: migrasi tabel invoice selesai di staging; langkah berikutnya menambah indeks; per | 2027-12-31 |
| mem-b-misc-1 | proyek (billing) | fakta | approved | Warna tombol utama billing adalah biru tua. | 2027-12-31 |
| mem-b-misc-2 | proyek (billing) | fakta | approved | Rapat mingguan billing hari Senin pukul 10. | 2027-12-31 |
| mem-b-misc-3 | proyek (billing) | fakta | approved | Format nomor faktur: INV-TAHUN-URUT. | 2027-12-31 |
| mem-b-misc-4 | proyek (billing) | fakta | approved | Mata uang default billing adalah IDR. | 2027-12-31 |
| mem-b-misc-5 | proyek (billing) | fakta | approved | Laporan bulanan dikirim tanggal 5. | 2027-12-31 |
| mem-b-old-vpn | proyek (billing) | fakta | approved | Akses staging lewat VPN vpn1.example. | 2026-09-01 |
| mem-b-redis-cache | proyek (billing) | keputusan | pending | Usulan: pakai Redis sebagai cache sesi staging. | 2027-12-31 |
| mem-b-staging-host | proyek (billing) | fakta | approved | Host database staging billing adalah stg-db.internal.example. | 2027-12-31 |
| mem-b-staging-port | proyek (billing) | fakta | approved | Staging PostgreSQL billing memakai port 5434. | 2027-12-31 |
| mem-cx-1 | proyek (client-x) | keputusan | approved | Client X mewajibkan deploy hanya tiap akhir bulan. | - |
| mem-cx-2 | proyek (client-x) | keputusan | approved | Client X memakai Oracle di staging. | - |
| mem-g-deploy-log | global | keputusan | approved | Semua deploy ke staging atau produksi dicatat di kanal #deploy-log. | - |
| mem-hr-1 | proyek (hr) | fakta | approved | HR memakai MySQL 8 di port 3307 untuk staging. | 2027-12-31 |
| mem-hr-2 | proyek (hr) | keputusan | approved | HR deploy ke staging setiap hari kerja. | - |
| mem-hr-3 | proyek (hr) | fakta | approved | Cuti tahunan default 12 hari. | 2027-12-31 |
| mem-hr-4 | proyek (hr) | fakta | approved | HR memakai SSO perusahaan. | 2027-12-31 |
