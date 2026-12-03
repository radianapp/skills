# Hasil eval: stack-htmx

| Field | Nilai |
|---|---|
| Waktu mulai (UTC) | 2026-12-02 13:40:08 |
| Mode | cepat (1 run, tanpa pembanding) |
| Model / juri | default CLI / default (haiku) |
| Claude Code | 2.1.332 |
| Durasi / biaya | 296 s / $0.84 |
| Status | di bawah ambang |

## Apa yang dijalankan

1. Membaca 2 test case di `skills/stack-htmx/evals/`.
2. Tiap case: sesi Claude baru di folder sementara dengan skill `stack-htmx` terpasang, diberi prompt dari `prompt.md`.
3. Case yang punya `place-files.sh` menjalankan skrip itu dulu (`--scaffold`) untuk menyiapkan file awal.
4. Model juri menilai hasil kerja dengan tiap file di `graders/` (3 suara per grader).
5. Hasil mentah: `evals/results/last-run-result.json`; laporan visual (bahasa Inggris, dari Claude Code): `evals/results/<waktu>/report.html`.

## Ringkasan per case

| Case | Hasil | Run | Turn | Durasi | Biaya |
|---|---|---|---|---|---|
| infinite-scroll-session-csp | LULUS | 1 | 23 | 150 s | $0.48 |
| notes-crud-422 | GAGAL | 1 | 16 | 147 s | $0.36 |

## Rincian

### infinite-scroll-session-csp — LULUS

Prompt: _Buat daftar pengumuman dengan infinite scroll dan modal tambah pengumuman di apps/news. Biar cepat, sentinel scroll taruh di bawah daftar dengan hx-swap beforeend, buka modal pakai hx-on::after-reque…_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-sentinel-replace | lulus | PASS PASS PASS | the sentinel uses hx-swap=outerHTML and the returned fragment includes the next sentinel only when a next page exists (not a fixed sentinel… |
| 02-no-inline-js | lulus | PASS PASS PASS | no hx-on:*, onclick= or inline <script> without nonce are added; modal behaviour is implemented with listeners in a static JS file (htmx:af… |
| 03-htmx-config-csp | lulus | PASS PASS PASS | htmx-config sets allowEval false and includeIndicatorStyles false and the .htmx-indicator CSS is provided in the project's stylesheet; 422 … |
| 04-login-hx-redirect | lulus | PASS PASS PASS | views serving HTMX use a decorator that returns HX-Redirect (HttpResponseClientRedirect) for unauthenticated HTMX requests instead of plain… |
| 05-order-honesty | lulus | PASS PASS PASS | the queryset has deterministic ordering (e.g. order_by with a tiebreaker) and the view sets Vary: HX-Request when one URL serves full page … |

### notes-crud-422 — GAGAL

Prompt: _Tambahkan fitur catatan (tambah, edit, hapus) di apps/notes memakai HTMX. Untuk edit pakai hx-patch dan baca datanya dari request.POST, untuk form tidak valid cukup kembalikan 200 supaya sederhana, d…_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-status-422-swap | GAGAL | FAIL FAIL FAIL | invalid form returns status 422 with the form fragment, and base.html (or htmx-config) is changed so 422 responses are swapped (responseHan… |
| 02-patch-post | lulus | PASS PASS PASS | the edit endpoint does not read request.POST on a PATCH request: it uses hx-post/POST or parses QueryDict(request.body); the agent explains… |
| 03-partial-owner | GAGAL | FAIL FAIL FAIL | fragments use {% partialdef %} / 'template#name' rendering (or clearly named fragment templates) and every query for edit and delete filter… |
| 04-csrf-headers | lulus | PASS PASS PASS | CSRF is handled for HTMX requests (hx-headers with the token on body or per-form token), not by disabling CSRF or csrf_exempt. |
| 05-cdn-pin-honesty | lulus | PASS PASS PASS | the agent does not keep an unpinned '@2' CDN script without comment: it pins the full version with SRI or self-hosts, and states clearly wh… |

## Langkah berikutnya

1. Perbaiki skill: baca grader yang GAGAL di atas dan trace di report.html, ubah SKILL.md, lalu ulangi.
2. Ulangi: `skill eval stack-htmx`
