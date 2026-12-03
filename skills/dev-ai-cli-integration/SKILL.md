---
name: dev-ai-cli-integration
description: >-
  Panduan menyambungkan aplikasi, UI, atau script ke AI CLI (Claude Code, Codex,
  Gemini CLI) yang dijalankan sebagai subprocess non-interaktif: memilih CLI vs
  SDK/API, menyusun perintah dengan hak minimum, mengirim prompt lewat stdin
  (bukan argumen), mematok model lewat config, menjalankan sebagai job latar
  belakang dengan timeout yang mematikan seluruh pohon proses, mem-parse output
  JSON dengan aman, memvalidasi hasil edit AI, dan mencatat model di setiap hasil.
  Pakai saat user bilang "panggil Claude CLI dari aplikasi saya", "tombol AI di
  UI lokal", "jalankan claude -p dari script", "model apa yang dipakai CLI",
  "samakan model antar mesin", "eval beda-beda hasilnya", atau menulis wrapper
  AI CLI. Bukan untuk fitur AI di server multi-user (pakai SDK/API dengan key
  server), bukan untuk memakai Claude Code secara interaktif, dan bukan untuk
  menulis prompt atau skill.
metadata:
  version: "1.1.0"
  status: active
  domain: dev
  type: process
  phase: build
  roles: "developer, architect"
  tags: "ai-cli, subprocess, headless, model-pinning, automation, least-privilege"
  inputs: "kebutuhan integrasi (apa yang AI kerjakan, siapa penggunanya, OS, CLI yang tersedia); kode atau repo sasaran bila ada"
  outputs: "wrapper pemanggil AI CLI (deteksi, perintah, job, parse), entri konfigurasi model, aturan hak minimum, rencana verifikasi, handoff"
  requires: ""
  next: "sec-baseline, qa-quality-gate"
  dependencies: "Salah satu AI CLI terpasang dan sudah login; Python 3.9+ untuk skrip contoh (scripts/ai_cli.py)"
  limitations: "Tidak menulis prompt domain; tidak mengelola kredensial atau biaya akun; flag diverifikasi dari --help claude 2.1.334, codex 0.173.0, gemini 0.72.0 di Linux tetapi belum dijalankan dengan login dan belum diuji di Windows; flag CLI berubah antar versi sehingga selalu cek --help; contoh kode berbahasa Python"
  example: "Tambahkan tombol Saran skenario di UI lokal saya yang memanggil Claude CLI, aman dan jalan di Windows"
  last-reviewed: "2026-12-03"
---

# Integrasi AI CLI ke Aplikasi

AI CLI mode non-interaktif (`<cli> -p "<prompt>"`) membuat aplikasi lokal bisa memakai AI
tanpa menyimpan API key sendiri: kredensialnya milik login CLI di mesin pengguna. Itu
praktis, tapi membawa tiga risiko yang sering terlewat: AI diberi hak lebih besar dari
perlu, model berbeda antar mesin sehingga hasil tidak bisa dibandingkan, dan keluaran
bebas teks diperlakukan seperti data yang sudah pasti benar. Skill ini menutup ketiganya.

## Prinsip

1. **Hak minimum per tugas.** Tugas membaca (saran, analisis) hanya diberi tool baca.
   Tool tulis hanya untuk tugas edit, dan selalu diikuti validasi serta rollback. Alasannya:
   prompt bisa memuat teks dari file yang tidak kita tulis (injeksi), dan CLI berjalan
   dengan hak pengguna.
2. **Model dipatok, bukan ditebak.** Tanpa flag model, CLI memakai default mesin itu, yang
   bisa berubah karena pengaturan atau pembaruan. Hasil eval dan saran jadi tidak
   konsisten. Patok lewat konfigurasi dan catat di setiap hasil.
3. **Keluaran AI adalah masukan tak tepercaya.** Minta format terstruktur, parse dengan
   toleran, validasi skema, batasi jumlah dan panjang, lalu tunjukkan ke manusia sebelum
   disimpan. Jangan menjalankan isi keluaran sebagai kode atau perintah.
4. **Tidak memblokir pengguna.** Panggilan memakan 30 detik sampai beberapa menit. Jalankan
   sebagai job latar belakang dengan timeout dan tampilkan log.
5. **Manusia memutuskan hal yang berdampak.** Aksi berat selalu dry-run dulu, lalu konfirmasi.

## Langkah

### 1. Pilih jalur: CLI atau SDK/API

| Situasi | Pilih | Alasan |
|---|---|---|
| Alat lokal, satu pengguna, pengguna sudah login CLI | AI CLI | Tidak perlu mengelola key; memakai kuota akun pengguna |
| Server, SaaS, banyak pengguna, job terjadwal tanpa orang | SDK/API dengan key milik server | CLI terikat login satu orang, berbagi satu rate limit, sulit diisolasi |
| Perlu streaming token ke UI, tool call kustom, kontrol penuh | SDK/API | CLI menyerahkan alur ke agennya |
| Prototipe cepat untuk menguji prompt | AI CLI | Paling sedikit kode |

Jika jawabannya SDK/API, hentikan skill ini dan jelaskan alasannya ke user; jangan
memaksakan subprocess di server. Detail pertimbangan ada di `references/cli-vs-sdk.md`.

### 2. Deteksi CLI dan login

- Cari CLI dengan `shutil.which` (urutan preferensi dari config; default claude, codex, gemini).
- Di Windows, CLI sering berupa berkas `.cmd`. Panggil lewat **path lengkap** hasil
  `which`; nama pendek gagal dengan FileNotFoundError.
- Jika tidak ada atau belum login, hentikan dengan pesan yang bisa ditindaklanjuti ("pasang
  X", "jalankan X sekali secara interaktif untuk login"). Jangan mencoba mencari kredensial.
- Tampilkan CLI dan model aktif di UI/log supaya pengguna tahu apa yang bekerja.
- `claude -p` melewati dialog kepercayaan folder (dinyatakan di `--help`): jalankan hanya di folder yang dipercaya, dan jangan arahkan ke folder berisi file dari sumber tak dikenal.

### 3. Susun perintah dari template

Simpan perintah sebagai **daftar argumen** (bukan string untuk shell) dan kirim **prompt lewat
stdin**, bukan sebagai argumen. Alasannya: prompt sering memuat teks dari file yang tidak kita
tulis; di Windows, CLI berupa berkas `.cmd` dijalankan lewat `cmd.exe`, yang menafsirkan `& | % ^`
di dalam argumen; dan stdin tidak terkena batas panjang command line. Argumen hanya boleh berisi
template tetap dan nama model yang divalidasi (`^[A-Za-z0-9][A-Za-z0-9._:/-]*$`).

| CLI | Tugas baca (hak minimum) | Tugas edit |
|---|---|---|
| claude | `claude -p --allowedTools Read,Glob,Grep --permission-prompts none --no-session-persistence` | tambah `--permission-mode acceptEdits` dan `--allowedTools Read,Edit,Write,Glob,Grep` |
| codex | `codex exec --sandbox read-only --ephemeral -` | `--sandbox workspace-write` |
| gemini | `gemini -p "Ikuti instruksi pada masukan." --approval-mode plan` | `--approval-mode auto_edit` |

- Satu template per tingkat hak (baca, edit), bukan satu template untuk semua.
- Jangan memakai `--dangerously-bypass-approvals-and-sandbox`, `--yolo`, atau `bypassPermissions`.
- Model dari config ditambahkan hanya bila diisi (langkah 5). Di Codex, taruh `-m` sebelum `-`.
- Beri jalan keluar: `ai_command` di config menimpa template bila flag CLI berubah.
- `--full-auto` pada `codex exec` ditolak di Codex 0.173.0 (`unexpected argument`); gunakan
  `--sandbox`.
- Gemini hanya menerapkan `plan`/`auto_edit` di **folder yang dipercaya**; di folder tak
  dipercaya ia menurunkannya ke `default` dan memberi peringatan. Tugas edit gagal diam-diam
  di sana, jadi periksa peringatan itu di log.
- Flag tiap CLI dan cara mengeceknya ada di `references/cli-flags.md`. Selalu verifikasi
  dengan `<cli> --help` di versi yang dipakai; jangan menyalin flag dari ingatan.

### 4. Jalankan sebagai job

Pola minimum (implementasi siap pakai: `scripts/ai_cli.py`, selftest 28 pemeriksaan):

1. Buat job dengan id, status `running`, dan log kosong; kembalikan id ke UI segera.
2. Di thread terpisah, jalankan subprocess dengan `cwd` ke folder kerja, tulis prompt ke
   stdin, dan tangkap **stdout dan stderr terpisah**. Dengan digabung, peringatan di stderr
   merusak parse JSON; di log tampilan keduanya boleh digabung, diberi penanda.
3. Terapkan **timeout** (mis. 600 detik) dan bunuh **seluruh pohon proses**, bukan hanya
   proses induk: CLI Node memanggil proses anak yang tetap hidup dan terus menulis bila hanya
   induknya yang dibunuh (terbukti di skrip lama). POSIX: `start_new_session` + `killpg`;
   Windows: `taskkill /T /F`. Codex terobservasi menggantung saat API tak terjangkau, jadi
   timeout bukan formalitas. Untuk Claude, batas biaya per panggilan: `--max-budget-usd`.
4. UI memantau `GET /job/<id>` tiap 1 detik; tombol dinonaktifkan selama job berjalan. Batasi
   ukuran log (mis. 200 ribu karakter terakhir) agar job panjang tidak menghabiskan memori.
5. Catat `rc`, durasi, CLI, dan model di hasil job. Timeout berstatus `failed` dengan pesan
   yang jelas (rc 124). Tulis hasil baru hanya bila proses benar-benar selesai; kegagalan
   sebelum jalan (belum login, folder belum dipercaya) tidak boleh menimpa hasil lama.

Kode keluar saat belum login berbeda per CLI (teramati: Claude 1 dengan pesan "Authentication
error", Gemini 41 dengan JSON galat di stderr). Jangan menebak dari rc saja; tampilkan stderr.

Aplikasi lokal hanya mendengarkan `127.0.0.1` dan menolak aksi tanpa token sesi: endpoint
yang menjalankan AI adalah endpoint yang menjalankan perintah di mesin pengguna.

### 5. Patok dan catat model

```yaml
# skill.config.yaml (contoh)
ai_agent: auto        # auto | claude | codex | gemini
ai_model: ""          # kosong = default CLI; isi ID model lengkap untuk hasil konsisten
ai_judge_model: ""    # model juri untuk eval, terpisah dari model pekerja
```

- Alias ("sonnet", "opus") ikut berpindah ke model terbaru; ID lengkap tidak. Pakai ID
  lengkap untuk eval dan hasil yang akan dibandingkan.
- Tulis model yang dipakai ke setiap hasil (`last-run.json`, log job, footer UI). Jika
  kosong, tulis "default CLI", jangan dikosongkan; itu yang membuat hasil tak bisa diaudit.
- Pisahkan model pekerja dan model juri: juri yang lebih lemah dari pekerja meloloskan
  jawaban yang salah.

### 6. Minta keluaran terstruktur dan parse dengan toleran

1. Di prompt: "Balas HANYA dengan JSON array, tanpa teks lain, tanpa code fence", sebutkan
   bentuk tiap elemen, dan batasi jumlah elemen. Bila CLI menyediakan, pakai juga fitur
   skemanya (`claude --json-schema`, `codex exec --output-schema <berkas>`, `gemini -o json`);
   itu mengurangi, bukan menghilangkan, kebutuhan validasi. Amplop JSON tiap CLI (field `result`,
   `response`) dicek di mesinmu; jangan `--raw-output` di Gemini (lolos ANSI dari keluaran model).
2. Ambil teks dari `[` pertama sampai `]` terakhir (atau `{`…`}`), lalu `json.loads`. Model
   kadang menambah kalimat pembuka atau pagar kode walau dilarang.
3. Validasi dan bersihkan: nama file ke pola aman, panjang dibatasi, field wajib ada,
   elemen tidak valid dibuang. Jika hasil kosong, kembalikan galat jelas.
4. Tampilkan ke pengguna untuk dicentang sebelum disimpan. AI bisa keliru, dan simpan
   otomatis menghilangkan satu-satunya titik koreksi.

### 7. Verifikasi hasil edit AI

Untuk tugas yang mengubah file: ambil salinan sebelum, jalankan AI, jalankan validator
proyek, lalu **kembalikan otomatis** bila validasi gagal dan tampilkan diff. Batasi AI ke
folder sasaran lewat prompt dan periksa `git status`/diff bahwa hanya folder itu yang
berubah. Jangan memberi AI izin `--yes` atas aksi destruktif.

## Checklist sebelum selesai

- [ ] Jalur CLI vs SDK dipilih dengan alasan; bukan CLI untuk server multi-user
- [ ] Perintah berupa daftar argumen; path lengkap hasil `which`; tidak lewat shell; prompt lewat stdin; nama model divalidasi
- [ ] Tugas baca memakai template hak minimum; tugas edit punya validasi dan rollback
- [ ] Timeout mematikan seluruh pohon proses; job latar belakang, log berbatas, dan stdout/stderr terpisah; UI tidak membeku
- [ ] `ai_model` (dan `ai_judge_model` bila ada eval) di config; model tercatat di hasil
- [ ] Keluaran diparse toleran, divalidasi, dibatasi, dan ditinjau manusia sebelum disimpan
- [ ] Pesan galat bisa ditindaklanjuti (CLI tidak ada, belum login, timeout, JSON rusak)
- [ ] Flag CLI diverifikasi dengan `--help` pada versi yang dipakai

## Risiko

| Risiko | Mitigasi |
|---|---|
| Injeksi lewat isi file yang masuk prompt | Hak minimum, tidak ada tool jaringan atau shell untuk tugas baca, hasil ditinjau manusia |
| Model default berubah tanpa disadari | `ai_model` dipatok dan dicatat di hasil |
| Biaya tak terduga dari job berulang | Timeout, batas biaya per panggilan, konfirmasi sebelum eval massal |
| Flag CLI berubah setelah pembaruan (contoh nyata: `--full-auto` hilang di Codex 0.173.0) | Template bisa ditimpa lewat config; cek `--help`; catat versi CLI di log |
| Karakter khusus di prompt ditafsirkan `cmd.exe` (CLI berupa `.cmd` di Windows) | Prompt lewat stdin, argumen hanya template tetap; belum diuji di Windows |
| Proses anak tetap hidup setelah timeout | Bunuh pohon proses (`killpg` / `taskkill /T`) |
| Kredensial pengguna dipakai pihak lain | Hanya `127.0.0.1`, token sesi; jangan dijadikan layanan bersama |

## Handoff

Akhiri dengan blok ini agar skill berikutnya (`sec-baseline`, `qa-quality-gate`) bisa melanjutkan:

```yaml
ai_cli_integration_handoff:
  path: <wrapper atau modul yang dibuat>
  route: cli | sdk
  agents: [<cli yang didukung>]
  permission_levels: {read: <flag per CLI>, edit: <flag per CLI>}
  prompt_channel: stdin
  model: <ai_model atau "default CLI">
  timeout_seconds: <angka>
  verified_with: <versi CLI dan perintah --help yang dicek>
  open_risks: [<hal yang belum ditutup>]
```
