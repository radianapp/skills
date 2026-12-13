---
name: stack-llm-integration
description: 'Panduan integrasi AI/LLM di aplikasi web dan backend produksi (LiteLLM, Ollama lokal, dan Cloud API fallback): alias model lewat konfigurasi, routing lokal-ke-cloud dengan budget cap, validasi structured output (JSON/Pydantic), eksekusi async di background worker (Celery/SSE), pencatatan usage ledger, manajemen versi prompt, evaluasi golden cases, dan mitigasi prompt injection serta PII. Pakai saat membangun atau meninjau fitur AI di aplikasi (ringkasan, klasifikasi, ekstraksi, Q&A, chat, agen), mengatur LiteLLM/Ollama, menangani timeout/biaya LLM, atau mencegah output AI merusak data. Bukan untuk memanggil AI CLI seperti Claude Code/Codex sebagai subprocess (pakai dev-ai-cli-integration) dan bukan untuk menulis artikel (pakai media-penulis).'
metadata:
    dependencies: Python 3.10+, LiteLLM (atau SDK klien HTTP), Pydantic untuk validasi skema; opsional Ollama lokal dan Celery/Redis untuk job async
    domain: stack
    example: Integrasikan LiteLLM dengan Ollama lokal dan fallback cloud API di Django untuk fitur ringkasan otomatis lengkap dengan budget cap dan validasi JSON
    inputs: kebutuhan fitur AI; daftar model/provider dari konfigurasi proyek; batas latensi, VRAM, dan anggaran bulanan
    last-reviewed: "2026-12-12"
    limitations: Tidak menetapkan harga atau nama model vendor tertentu (semua dibaca dari konfigurasi proyek); kualitas prompt tetap perlu diuji terhadap data nyata milik proyek
    outputs: arsitektur dan kode wrapper LLM yang terisolasi, skema output tervalidasi, usage ledger, serta checklist evaluasi dan keamanan
    phase: build
    roles: developer, architect
    status: active
    tags: llm, litellm, ollama, ai-integration, structured-output, budget-cap, prompt-engineering, security
    type: knowledge
    version: 1.0.0
---
# Stack LLM Integration

Standar arsitektur dan implementasi integrasi LLM di dalam aplikasi web/backend produksi agar biaya terkendali, latensi aman, output dapat diuji, dan aplikasi tetap berjalan saat model lokal penuh atau API cloud terganggu.

## Prinsip Utama

- **Deterministik dulu, LLM belakangan.** Validasi format, parsing teks terstruktur, filter aturan tetap, dan kalkulasi angka dikerjakan kode biasa. Pakai LLM hanya untuk bagian yang memang butuh penilaian semantik.
- **Konfigurasi, bukan hardcode.** Kode bisnis memanggil alias logis (mis. `fast-local`, `balanced`, `reasoning`), bukan nama model mentah. Nama model, endpoint, dan urutan fallback hidup di file konfigurasi atau environment variable.
- **Anggap output LLM tidak tepercaya.** Setiap respons yang masuk ke database atau memicu aksi sistem wajib melewati validasi skema ketat sebelum disimpan.
- **Setiap panggilan punya batas keras.** Wajib ada timeout, batas token keluaran (`max_tokens`), batas retry, dan budget cap per tenant atau per hari agar loop error tidak menguras kuota.
- **Jangan panggil LLM di dalam transaksi database.** Panggilan jaringan/inferensi berlangsung detik hingga puluhan detik; memanggilnya di dalam `transaction.atomic()` mengunci koneksi DB dan melumpuhkan aplikasi.

## Kapan Digunakan

- Menambahkan fitur berbasis AI ke aplikasi web/API (ringkasan, klasifikasi, ekstraksi terstruktur, pencarian/Q&A, atau chat).
- Menghubungkan aplikasi ke LiteLLM, Ollama lokal, atau multi-provider Cloud API dengan strategi fallback.
- Meninjau kode integrasi LLM yang lambat, sering gagal parsing JSON, boros token, atau rawan prompt injection.

## Alur Kerja & Pola Implementasi

### 1. Gateway & Routing Model (LiteLLM + Ollama / Cloud Fallback)

Pusatkan seluruh panggilan LLM melalui satu modul adapter/service (jangan memanggil SDK provider langsung dari view atau model):

- Definisikan alias peran di konfigurasi (contoh: `local_fast` untuk tugas ringan di Ollama lokal, `cloud_fallback` saat lokal sibuk/timeout atau butuh penalaran berat).
- Batasi konkurensi model lokal sesuai kapasitas VRAM (mis. 1-2 permintaan paralel pada GPU 8 GB VRAM) menggunakan semaphore atau antrean khusus agar Ollama tidak mengalami antrean panjang atau OOM.
- Pisahkan timeout koneksi (pendek, mis. 5 detik) dan timeout baca (terukur sesuai tugas, mis. 30-60 detik).

### 2. Structured Output & Retry Terkendali

Untuk data yang dikonsumsi kode (klasifikasi, ekstraksi field, keputusan):

- Gunakan mode structured output / JSON Schema dari provider dan validasi ulang hasilnya dengan Pydantic (atau validator skema setara) di sisi aplikasi.
- Tangani pembungkus markdown (seperti blok kode JSON) secara aman sebelum parsing bila provider tidak mendukung strict JSON mode.
- Terapkan retry dengan exponential backoff **hanya** untuk error sementara (`Timeout`, `429`, `502/503/504`, atau maksimal 1 kali repair untuk JSON cacat). Jangan me-retry error permanen (`400`, `401`, `403`, atau pelanggaran konten).
- Siapkan perilaku jatuh yang rapi (*graceful degradation*): tampilkan status tertunda atau hasil parsial tanpa menjatuhkan halaman utama.

### 3. Budget Cap, Rate Limit & Usage Ledger

Setiap panggilan LLM wajib mencatat metrik ke tabel/log pemakaian (*Usage Ledger*):

- Kolom minimum: `tenant_id` (bila multi-tenant), `feature_name`, `model_alias`, `model_actual`, `prompt_version`, `prompt_tokens`, `completion_tokens`, `latency_ms`, `status`, `error_code`, dan `created_at`.
- Pasang gerbang pengecekan kuota (*hard cap*) sebelum panggilan dikirim (per tenant, per fitur, dan batas harian global untuk cloud API).
- Terapkan caching deterministik (hash input + `prompt_version` + `model_alias`) untuk input berulang agar tidak membayar inferensi dua kali.

### 4. Sinkron vs. Asinkron (Web Request vs. Background Worker)

- **Request HTTP sinkron:** Hanya untuk panggilan cepat (< 3 detik) atau streaming respons interaktif (SSE) dengan batas waktu jelas.
- **Background Worker (Celery/Queue):** Wajib untuk proses batch, dokumen panjang, atau pipeline multi-langkah agar worker web (Gunicorn) tidak kehabisan thread.
- Terapkan idempotensi di task worker (cek apakah hasil untuk `entity_id` + `input_hash` sudah ada) supaya retry worker tidak memicu pemanggilan LLM ganda.

### 5. Manajemen Versi Prompt & Evaluasi Ringan

- Simpan template prompt di direktori khusus (mis. `prompts/<fitur>_v1.txt` atau modul terversi), bukan string acak yang tersebar di banyak file.
- Catat `prompt_version` pada setiap hasil yang disimpan agar mudah melacak kualitas saat prompt berubah.
- Siapkan minimal 5-10 kasus uji tetap (*golden cases*, mencakup input normal dan edge case) untuk dijalankan setiap kali mengganti model atau merevisi prompt.

### 6. Keamanan, Prompt Injection & Privasi

- Pisahkan instruksi sistem (`system`) dari data eksternal/input pengguna (`user`), dan bungkus teks tak tepercaya (seperti hasil scraping web atau dokumen upload) dengan penanda batas data yang jelas.
- Jangan izinkan output LLM langsung menjalankan aksi destruktif, mengubah hak akses, atau mengirim data ke luar tanpa validasi deterministik dan konfirmasi manusia (*human-in-the-loop*).
- Minimalkan atau samarkan data pribadi sensitif (PII, kredensial, token) sebelum dikirim ke API cloud eksternal; prioritaskan model lokal untuk dokumen sensitif.
- Jangan pernah menulis API key provider atau isi prompt yang mengandung data sensitif ke log aplikasi biasa.

## Gotchas

- **Memanggil LLM di dalam `transaction.atomic()`:** Menahan koneksi PostgreSQL terlalu lama hingga pool koneksi habis. Ambil data dulu, tutup transaksi, panggil LLM, lalu buka transaksi baru untuk menyimpan hasil.
- **Konkurensi tanpa batas ke Ollama lokal:** Mengirim 10 request bersamaan ke GPU 8 GB VRAM membuat semua request timeout berantai. Paksa lewat antrean berbatas konkurensi.
- **Retry pada error validasi tanpa batas:** Mengulang prompt yang sama terus-menerus pada input rusak hanya membakar kuota cloud. Batasi maksimal 1-2 kali percobaan.
- **Mengganti model tanpa cek golden cases:** Model lebih murah atau versi baru sering mengubah format JSON atau gaya bahasa secara diam-diam.
- **Prompt injection dari konten web/dokumen:** Teks dari internet bisa menyisipkan instruksi palsu untuk membajak alur prompt. Pastikan lapisan aplikasi membatasi aksi apa pun yang boleh dipicu oleh output model.

## Checklist Sebelum Rilis

- [ ] Seluruh panggilan LLM melewati satu service/adapter terpusat (tidak tersebar di view/model)
- [ ] Nama model dan urutan fallback dibaca dari konfigurasi, bukan di-hardcode
- [ ] Timeout, `max_tokens`, batas konkurensi lokal, dan kebijakan retry terbatas sudah terpasang
- [ ] Output terstruktur divalidasi skema (Pydantic/JSON Schema) dengan fallback aman jika gagal
- [ ] Usage ledger dan hard budget cap aktif untuk mencegah kebocoran biaya cloud
- [ ] Panggilan lambat/batch berjalan di background worker di luar transaksi database
- [ ] Prompt terversi dan telah diuji minimal pada 5-10 golden cases
- [ ] Input tak tepercaya dipisahkan dari instruksi sistem dan PII/rahasia tidak bocor ke cloud atau log
