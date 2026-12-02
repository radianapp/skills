---
name: dev-ai-cli-integration
description: >-
  Panduan menyambungkan aplikasi, UI, atau script ke AI CLI (Claude Code, Codex,
  Gemini CLI) yang dijalankan sebagai subprocess non-interaktif: memilih CLI vs
  SDK/API, menyusun perintah dengan hak minimum, mematok model lewat config,
  menjalankan sebagai job latar belakang dengan timeout, mem-parse output JSON
  dengan aman, memvalidasi hasil edit AI, dan mencatat model di setiap hasil.
  Pakai saat user bilang "panggil Claude CLI dari aplikasi saya", "tombol AI di
  UI lokal", "jalankan claude -p dari script", "model apa yang dipakai CLI",
  "samakan model antar mesin", "eval beda-beda hasilnya", atau menulis wrapper
  AI CLI. Bukan untuk fitur AI di server multi-user (pakai SDK/API dengan key
  server), bukan untuk memakai Claude Code secara interaktif, dan bukan untuk
  menulis prompt atau skill.
metadata:
  version: "1.0.1"
  status: draft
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
  limitations: "Tidak menulis prompt domain; tidak mengelola kredensial atau biaya akun; flag CLI berubah antar versi sehingga selalu cek --help; contoh kode berbahasa Python"
  example: "Tambahkan tombol Saran skenario di UI lokal saya yang memanggil Claude CLI, aman dan jalan di Windows"
  last-reviewed: "2026-11-29"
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

### 3. Susun perintah dari template

Simpan perintah sebagai **daftar argumen** (bukan string untuk shell), dengan placeholder
`{prompt}` dan `{model}`:

```python
AI_COMMANDS = {                      # tugas edit
    "claude": ["claude", "-p", "{prompt}", "--permission-mode", "acceptEdits",
               "--allowedTools", "Read,Edit,Write,Glob,Grep"],
}
AI_READONLY = {                      # tugas baca saja: hak minimum
    "claude": ["claude", "-p", "{prompt}", "--allowedTools", "Read,Glob,Grep"],
}
```

- Satu template per tingkat hak (baca, edit), bukan satu template untuk semua.
- Tambahkan flag model dari config, hanya bila diisi (langkah 5).
- Beri jalan keluar: `ai_command` di config menimpa template bila flag CLI berubah.
- Prompt panjang: batas panjang command line (Windows beberapa ribu karakter lewat `cmd`).
  Simpan prompt panjang ke berkas sementara dan suruh agen membacanya.
- Flag tiap CLI dan cara mengeceknya ada di `references/cli-flags.md`. Selalu verifikasi
  dengan `<cli> --help` di versi yang dipakai; jangan menyalin flag dari ingatan.

### 4. Jalankan sebagai job

Pola minimum (implementasi siap pakai: `scripts/ai_cli.py`):

1. Buat job dengan id, status `running`, dan log kosong; kembalikan id ke UI segera.
2. Di thread terpisah, jalankan subprocess dengan `cwd` ke folder kerja, tangkap stdout dan
   stderr bersama, tambahkan ke log baris demi baris.
3. Terapkan **timeout** (mis. 600 detik) dan bunuh proses saat habis. Untuk Claude, batas
   biaya per panggilan bisa dipasang dengan `--max-budget-usd`.
4. UI memantau `GET /job/<id>` tiap 1 detik; tombol dinonaktifkan selama job berjalan.
5. Catat `rc`, durasi, CLI, dan model di hasil job. Tulis hasil baru hanya bila proses benar-benar selesai; kegagalan sebelum jalan (belum login, folder belum dipercaya) tidak boleh menimpa hasil lama.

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
   bentuk tiap elemen, dan batasi jumlah elemen.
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
- [ ] Perintah berupa daftar argumen; path lengkap hasil `which`; tidak lewat shell
- [ ] Tugas baca memakai template hak minimum; tugas edit punya validasi dan rollback
- [ ] Timeout, job latar belakang, dan log ada; UI tidak membeku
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
| Flag CLI berubah setelah pembaruan | Template bisa ditimpa lewat config; cek `--help`; catat versi CLI di log |
| Kredensial pengguna dipakai pihak lain | Hanya `127.0.0.1`, token sesi; jangan dijadikan layanan bersama |

## Handoff

Akhiri dengan blok ini agar skill berikutnya (`sec-baseline`, `qa-quality-gate`) bisa melanjutkan:

```yaml
ai_cli_integration_handoff:
  path: <wrapper atau modul yang dibuat>
  route: cli | sdk
  agents: [<cli yang didukung>]
  permission_levels: {read: <allowedTools>, edit: <permission-mode + allowedTools>}
  model: <ai_model atau "default CLI">
  timeout_seconds: <angka>
  verified_with: <versi CLI dan perintah --help yang dicek>
  open_risks: [<hal yang belum ditutup>]
```
