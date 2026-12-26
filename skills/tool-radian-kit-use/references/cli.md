# Referensi CLI: `radian-kit` (`kit`)

Gunakan CLI sebagai cadangan ketika MCP tidak tersedia, di skrip/CI, atau untuk operasi siklus hidup lanjutan.

## Perintah Utama

| Perintah | Fungsi |
|---|---|
| `kit init <folder> --preset <id>` | Buat proyek baru dari Template Utama + komponen awal (`--dry-run` untuk pratinjau) |
| `kit add <@ns/slug> -p <proyek>` | Pasang objek beserta prasyaratnya (`--dry-run`, `--yes`, `--param k=v`) |
| `kit remove <slug> -p <proyek>` | Cabut objek (berkas yang diubah developer tidak dihapus) |
| `kit verify -p <proyek>` | Periksa checksum, wiring registry, dan kontrak env |
| `kit upgrade -p <proyek>` | Upgrade dengan pre-flight; berkas yang diubah developer tidak ditimpa |
| `kit pin` / `kit unpin` | Tahan atau lepaskan berkas dari `upgrade` |
| `kit eject` | Lepas objek atau berkas agar menjadi milik proyek sepenuhnya |
| `kit rollback -p <proyek>` | Balikkan operasi terakhir lewat riwayat Git (`--dry-run`, `--yes`, `--force`) |
| `kit validate <objek>` | Uji objek di sandbox terisolasi (untuk kontributor) |
| `kit detach -p <proyek>` | Lepas proyek dari pengelolaan `radian-kit` |
| `kit catalog`, `kit preset list` | Jelajahi katalog dan preset bawaan/kustom |
| `kit design`, `kit agents` | Kelola `DESIGN.md` dan sinkronkan blok `AGENTS.md` |
| `kit workspace restore-official` | Daftarkan ulang katalog `@official` bawaan |

## Contoh Alur

```bash
kit init ./proyek-baru --preset django-minimal
kit add @official/auth-rbac -p ./proyek-baru --dry-run
kit add @official/auth-rbac -p ./proyek-baru
kit verify -p ./proyek-baru
```

Gunakan `kit <perintah> --help` untuk opsi lengkap.
