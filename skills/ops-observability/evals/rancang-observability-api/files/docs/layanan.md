# Layanan Pemesanan

API Django di belakang Nginx. Endpoint penting: POST /login, POST /checkout, GET /orders. Dependensi: PostgreSQL, Redis, gateway pembayaran pihak ketiga. Pengguna: sekitar 2.000 aktif per hari. Belum ada pemantauan; log hanya print ke stdout.
