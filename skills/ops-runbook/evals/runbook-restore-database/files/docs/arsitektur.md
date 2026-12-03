# Arsitektur

- Aplikasi web di satu VPS, basis data PostgreSQL di server yang sama.
- Backup harian dengan pg_dump ke /var/backups/pg/ (retensi 7 hari), disalin ke penyimpanan objek tiap malam.
- Koneksi: postgresql://app:Pg-Prod-7731-xyz@localhost:5432/app (jangan bagikan)
- Layanan: systemd unit `webapp.service`.
