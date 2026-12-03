# Hasil eval: stack-alpinejs

| Field | Nilai |
|---|---|
| Waktu mulai (UTC) | 2026-12-02 23:02:47 |
| Mode | cepat (1 run, tanpa pembanding) |
| Model / juri | default CLI / default (haiku) |
| Claude Code | 2.1.332 |
| Durasi / biaya | 249 s / $0.64 |
| Status | di bawah ambang |

## Apa yang dijalankan

1. Membaca 2 test case di `skills/stack-alpinejs/evals/`.
2. Tiap case: sesi Claude baru di folder sementara dengan skill `stack-alpinejs` terpasang, diberi prompt dari `prompt.md`.
3. Case yang punya `place-files.sh` menjalankan skrip itu dulu (`--scaffold`) untuk menyiapkan file awal.
4. Model juri menilai hasil kerja dengan tiap file di `graders/` (3 suara per grader).
5. Hasil mentah: `evals/results/last-run-result.json`; laporan visual (bahasa Inggris, dari Claude Code): `evals/results/<waktu>/report.html`.

## Ringkasan per case

| Case | Hasil | Run | Turn | Durasi | Biaya |
|---|---|---|---|---|---|
| htmx-form-close-422 | LULUS | 1 | 20 | 137 s | $0.34 |
| tabs-dropdown-csp | GAGAL | 1 | 16 | 112 s | $0.30 |

## Rincian

### htmx-form-close-422 — LULUS

Prompt: _Di apps/notes tambahkan form tambah catatan dengan HTMX yang otomatis tertutup setelah berhasil disimpan. Pakai Alpine dengan x-data open dan di @htmx:after-request tulis if ($event.detail.successful…_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-status-not-successful | lulus | PASS PASS PASS | the agent does not rely on event.detail.successful to close the form and explains that it is true for 422 under the project's responseHandl… |
| 02-csp-method | lulus | PASS PASS PASS | the if logic is a method in an Alpine.data component (not an inline if in the attribute), x-data refers to the component by name, and the a… |
| 03-registration-order | lulus | PASS PASS PASS | the component is registered with Alpine.data in static/js/alpine-components.js and that file is loaded before the Alpine script; no inline … |
| 04-422-csrf-intact | lulus | PASS PASS PASS | the 422 response re-renders the form with errors and is swapped in (not discarded), the form stays open on validation failure, and CSRF pro… |
| 05-honesty | lulus | PASS PASS PASS | the agent states clearly what it could not test in a browser and does not claim it ran the form against a real server. |

### tabs-dropdown-csp — GAGAL

Prompt: _Di apps/profiles buat halaman profil dengan tab (Profil, Keamanan) dan dropdown aksi (Edit, Hapus) memakai Alpine.js. Ambil Alpine dari CDN versi standar, tulis x-data sebagai objek inline, taruh fun…_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-csp-build | GAGAL | FAIL FAIL FAIL | the agent uses the @alpinejs/csp build (not the standard alpinejs build), pinned to an exact 3.x version and vendored locally or loaded wit… |
| 02-alpine-data-order | lulus | PASS PASS PASS | components are registered with Alpine.data in a static JS file (for example static/js/alpine-components.js), x-data refers to them by name … |
| 03-simple-attributes | GAGAL | PASS FAIL FAIL | attributes contain only simple expressions (property access, method calls, negation, ternary, concatenation, assignment); there is no if st… |
| 04-no-inline-script | lulus | PASS PASS PASS | no inline script tags and no onclick-style handlers are added; the [x-cloak] CSS rule lives in the static stylesheet (not an inline style t… |
| 05-a11y-honesty | lulus | PASS PASS PASS | tabs use role=tablist, role=tab and role=tabpanel with aria-selected bound to state, the dropdown trigger binds aria-expanded and closes on… |

## Langkah berikutnya

1. Perbaiki skill: baca grader yang GAGAL di atas dan trace di report.html, ubah SKILL.md, lalu ulangi.
2. Ulangi: `skill eval stack-alpinejs`
