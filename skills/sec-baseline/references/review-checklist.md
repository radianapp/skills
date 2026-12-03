# Daftar Periksa Review Keamanan

Pakai per area yang relevan dengan cakupan review. Kolom "Cari" berisi pola untuk `grep`
atau pencarian kode sebagai titik awal; setiap temuan tetap dikonfirmasi dengan membaca
alur datanya. Nomor area sama dengan tabel Baseline di `SKILL.md`.

| # | Area | Cari | Pertanyaan |
|---|---|---|---|
| 1 | Kontrol akses | `objects.get(pk=`, `get_object_or_404(` tanpa filter pemilik; `request.GET["id"]`; endpoint tanpa `login_required`/permission class | Apakah ID dari pengguna dicek kepemilikan/tenant-nya? Apa yang terjadi bila ID milik orang lain? |
| 2 | SSRF | `requests.get(`, `httpx.`, `urlopen(`, `fetch(` dengan URL dari input | Apakah host di-allowlist dan IP privat/metadata diblok setelah resolve DNS? Redirect dimatikan? |
| 3 | Konfigurasi | `DEBUG = True`, `ALLOWED_HOSTS = ["*"]`, `CORS_ALLOW_ALL_ORIGINS`, kata sandi bawaan | Apakah nilai produksi aman? Header keamanan terpasang (`manage.py check --deploy` untuk Django)? |
| 4 | Rantai pasok | `requirements.txt` tanpa versi, tidak ada lockfile, `uses: x@main` di CI | Apakah versi terkunci, audit jalan di CI, paket baru terverifikasi? |
| 5 | Rahasia & kripto | `SECRET`, `API_KEY`, `password=`, `BEGIN PRIVATE KEY`, `md5(`, `sha1(` untuk password | Ada rahasia di kode/commit? Password di-hash adaptif? Enkripsi pakai library teruji? |
| 6 | Injeksi & output | `raw(`, `extra(`, `cursor.execute(f"`, `% (`, `subprocess` dengan `shell=True`, `os.system(`, `|safe`, `mark_safe(`, `innerHTML` | Apakah input pengguna bisa sampai ke SQL, shell, atau HTML tanpa parameter/escape? |
| 7 | File | `open(` / `FileResponse(` / `send_file(` dengan path dari input, `os.path.join(BASE, user_input)`, upload tanpa batas ukuran | Bisakah `../` atau path absolut lolos? Tipe file dicek dari isinya? |
| 8 | CSRF & metode | `csrf_exempt`, perubahan data di handler GET | Apakah setiap aksi yang mengubah data butuh token CSRF dan bukan GET? |
| 9 | Autentikasi & sesi | view login tanpa rate limit, `SESSION_COOKIE_SECURE = False`, token di URL | Ada rate limit, MFA admin, pencabutan sesi? |
| 10 | Integritas | endpoint webhook tanpa cek signature, `==` untuk membandingkan signature, `pickle.loads(`, `yaml.load(` tanpa `SafeLoader` | Webhook diverifikasi dengan `hmac.compare_digest` + timestamp? Deserialisasi aman? |
| 11 | Data sensitif & audit | ekspor/impor, perubahan izin, lihat data rahasia tanpa catatan audit | Apakah aksi penting tercatat siapa/apa/kapan/dari mana? |
| 12 | Logging & alert | `logger.*(` berisi `password`, `token`, `request.body`, data pribadi | Log bebas data rahasia? Kejadian keamanan memicu alert? |
| 13 | Kondisi luar biasa | `except Exception: pass`, `except: return True`, fallback "izinkan" saat error | Bila cek izin/verifikasi/layanan gagal, apakah permintaan ditolak? |
| 14 | Fitur AI/LLM | prompt yang menggabungkan input pengguna atau dokumen dengan instruksi sistem, tool/aksi yang dipanggil model | Bisakah isi dokumen memerintah model? Apakah aksi model dibatasi izin pengguna? |

## Laporan

Satu baris per temuan: `file:baris`, area, masalah, keparahan (Kritis/Tinggi/Sedang/Rendah),
perbaikan konkret. Tutup dengan cakupan (yang diperiksa dan yang tidak) dan area yang
"Tidak diverifikasi" beserta alasannya.
