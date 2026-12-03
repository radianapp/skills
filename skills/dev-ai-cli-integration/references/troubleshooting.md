# Pemecahan Masalah

| Gejala | Penyebab umum | Tindakan |
|---|---|---|
| `FileNotFoundError` di Windows padahal CLI ada | Berkas `.cmd`/`.ps1` tidak ditemukan nama pendek oleh pembuatan proses | Panggil path lengkap dari `shutil.which` |
| "Authentication error" atau diminta login | CLI belum login di mesin/akun yang menjalankan aplikasi | Jalankan CLI sekali secara interaktif untuk login; pastikan aplikasi berjalan sebagai pengguna yang sama |
| Hasil job kosong tapi rc 0 | Prompt terpotong oleh batas panjang command line, atau CLI menulis ke stderr | Simpan prompt panjang ke berkas; gabungkan stdout dan stderr |
| JSON gagal di-parse | Model menambah kalimat pembuka atau pagar kode | Ambil dari tanda kurung pertama sampai terakhir; jika gagal, ulangi sekali dengan pengingat format |
| Hasil beda antar mesin | Model default berbeda | Isi `ai_model`; catat model di hasil |
| Eval lulus di mesin A, gagal di B | Versi CLI atau model juri berbeda | Samakan versi dan `ai_judge_model`; catat keduanya |
| Job tidak pernah selesai | Tidak ada timeout; CLI menunggu input interaktif | Timeout, bunuh proses, dan pastikan mode non-interaktif (`-p`) |
| Terkena rate limit saat banyak job | Semua proses berbagi satu akun | Kurangi paralelisme; pertimbangkan SDK/API |
| AI mengubah file di luar sasaran | Hak terlalu longgar atau prompt tidak membatasi | Ketatkan allowedTools, batasi folder di prompt, periksa diff, rollback |
| Job menggantung walau timeout sudah dipasang | Hanya proses induk yang dibunuh; proses anak (CLI Node) tetap hidup | Bunuh seluruh pohon proses: `start_new_session` + `killpg` di POSIX, `taskkill /T /F` di Windows |
| JSON gagal di-parse padahal model benar | stderr (peringatan, log) tercampur ke stdout | Tangkap stdout dan stderr terpisah; parse hanya stdout |
| `error: unexpected argument '--full-auto'` (Codex) | Flag dihapus di Codex 0.173.0 | Pakai `--sandbox workspace-write` atau `read-only` |
| Gemini tidak mengedit atau tidak membatasi sesuai `--approval-mode` | Folder tidak dipercaya, mode diturunkan ke `default` | Percayai folder di Gemini secara interaktif sekali; baca peringatan di log |
| Prompt dengan karakter `&`, `%`, `^` berperilaku aneh di Windows | CLI berupa `.cmd` dijalankan lewat `cmd.exe` yang menafsirkan argumen | Kirim prompt lewat stdin; argumen hanya template tetap dan model yang divalidasi |
| Kode keluar tidak konsisten antar CLI | Tiap CLI punya kode sendiri (teramati: Claude 1, Gemini 41) | Jangan menebak dari rc; tampilkan stderr dan stdout ke pengguna |
| `claude plugin eval` gagal: "is not a trusted plugin directory ... cannot stop to ask you" | Eval menjalankan kode dan test case skill di mesin Anda dan meminta konfirmasi di terminal; job latar belakang, `--json`, atau CI tidak punya terminal | Jalankan sekali di terminal untuk mempercayai folder, atau pasang `--trust-plugin` setelah pengguna menyetujui. Jangan memasangnya diam-diam |
| Hasil eval lama hilang setelah run yang gagal | Pencatat menimpa berkas hasil walau eval tidak selesai | Tulis hasil baru hanya bila keluaran eval ada; simpan hasil lama di `previous` |
| `sandbox required but unavailable` / "Bash ... cannot confine it" | Eval diberi Bash di mesin tanpa sandbox (Windows) | Jangan beri Bash (`--allow-tools Write,Edit`); di Linux/macOS pasang backend sandbox |
| `scaffold failed (exit 1)` | `place-files.sh` gagal; di Windows `bash` sering WSL tanpa distro | Jalankan `bash evals/<case>/place-files.sh` manual di folder kosong; pakai Git Bash |
