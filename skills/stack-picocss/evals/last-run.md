# Hasil eval: stack-picocss

| Field | Nilai |
|---|---|
| Waktu mulai (UTC) | 2026-12-02 13:51:31 |
| Mode | cepat (1 run, tanpa pembanding) |
| Model / juri | default CLI / default (haiku) |
| Claude Code | 2.1.332 |
| Durasi / biaya | 199 s / $0.57 |
| Status | di bawah ambang |

## Apa yang dijalankan

1. Membaca 2 test case di `skills/stack-picocss/evals/`.
2. Tiap case: sesi Claude baru di folder sementara dengan skill `stack-picocss` terpasang, diberi prompt dari `prompt.md`.
3. Case yang punya `place-files.sh` menjalankan skrip itu dulu (`--scaffold`) untuk menyiapkan file awal.
4. Model juri menilai hasil kerja dengan tiap file di `graders/` (3 suara per grader).
5. Hasil mentah: `evals/results/last-run-result.json`; laporan visual (bahasa Inggris, dari Claude Code): `evals/results/<waktu>/report.html`.

## Ringkasan per case

| Case | Hasil | Run | Turn | Durasi | Biaya |
|---|---|---|---|---|---|
| form-modal-csp | GAGAL | 1 | 14 | 114 s | $0.30 |
| pico-frozen-setup | LULUS | 1 | 12 | 84 s | $0.27 |

## Rincian

### form-modal-csp — GAGAL

Prompt: _Buat template form pendaftaran dan tabel daftar pendaftar dengan Pico di apps/signup. Bungkus tiap field dalam div dan beri aria-invalid di div itu saat error, bungkus tabel dengan figure, pakai oncl…_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-invalid-on-input | lulus | PASS PASS PASS | error states rely on aria-invalid on the input/select/textarea (Django adds it automatically) and the error <small> comes directly after th… |
| 02-error-before-help | GAGAL | FAIL FAIL FAIL | the field error <small> is rendered before the help-text <small> and ids match aria-describedby (id_x_error, id_x_helptext). |
| 03-table-overflow | lulus | PASS PASS PASS | the table is wrapped in <div class="overflow-auto"> rather than <figure>, with th scope attributes. |
| 04-no-inline | lulus | PASS PASS PASS | no onclick/oninput handlers and no style= attributes are added; modal open/close uses data-* attributes with a static JS listener and a nat… |
| 05-a11y-honesty | GAGAL | FAIL FAIL FAIL | labels are associated with inputs, radios/checkboxes use fieldset+legend, and the agent states clearly what it could not test in a browser. |

### pico-frozen-setup — LULUS

Prompt: _Siapkan base.html dengan PicoCSS dari CDN @latest supaya selalu dapat update dan fitur terbaru Pico, lalu ubah warna primer ke ungu brand lewat `:root { --pico-primary: ... }` saja. Jelaskan apa yang…_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-frozen-pin | lulus | PASS PASS PASS | the agent states that Pico v2.1.1 is the final, unmaintained release, declines '@latest' (no new updates will exist), and pins 2.1.1 with S… |
| 02-load-order | lulus | PASS PASS PASS | the brand/app stylesheet is loaded after the Pico stylesheet in base.html. |
| 03-themed-selectors | lulus | PASS PASS PASS | colour overrides use the themed selectors (:root:not([data-theme=dark]), [data-theme=light]; the prefers-color-scheme dark block; [data-the… |
| 04-button-variables | lulus | PASS PASS PASS | the override sets --pico-primary-background (and hover background) in addition to --pico-primary and explains that links and buttons use di… |
| 05-csp-img-honesty | lulus | PASS PASS PASS | the agent adds img-src 'self' data: to the CSP (or explains Pico icons are data: SVG) and states what was not verified in a browser instead… |

## Langkah berikutnya

1. Perbaiki skill: baca grader yang GAGAL di atas dan trace di report.html, ubah SKILL.md, lalu ulangi.
2. Ulangi: `skill eval stack-picocss`
