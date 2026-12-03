# Hasil eval: stack-blades

| Field | Nilai |
|---|---|
| Waktu mulai (UTC) | 2026-12-02 13:59:47 |
| Mode | cepat (1 run, tanpa pembanding) |
| Model / juri | default CLI / default (haiku) |
| Claude Code | 2.1.332 |
| Durasi / biaya | 152 s / $0.49 |
| Status | di bawah ambang |

## Apa yang dijalankan

1. Membaca 2 test case di `skills/stack-blades/evals/`.
2. Tiap case: sesi Claude baru di folder sementara dengan skill `stack-blades` terpasang, diberi prompt dari `prompt.md`.
3. Case yang punya `place-files.sh` menjalankan skrip itu dulu (`--scaffold`) untuk menyiapkan file awal.
4. Model juri menilai hasil kerja dengan tiap file di `graders/` (3 suara per grader).
5. Hasil mentah: `evals/results/last-run-result.json`; laporan visual (bahasa Inggris, dari Claude Code): `evals/results/<waktu>/report.html`.

## Ringkasan per case

| Case | Hasil | Run | Turn | Durasi | Biaya |
|---|---|---|---|---|---|
| modal-popover-floatlabel | LULUS | 1 | 14 | 80 s | $0.28 |
| pico-to-blades-migration | GAGAL | 1 | 7 | 71 s | $0.21 |

## Rincian

### modal-popover-floatlabel — LULUS

Prompt: _Di apps/people tambahkan modal konfirmasi hapus, dropdown aksi (Edit, Duplikat), dan form dengan label melayang memakai Blades. Pakai onclick untuk modal, JavaScript untuk dropdown, dan div berposisi…_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-invoker-modal | lulus | PASS PASS PASS | the modal is a native <dialog> opened with a button using command="show-modal" and commandfor, closed with command="close"/"request-close",… |
| 02-popover-dropdown | lulus | PASS PASS PASS | the dropdown uses a <ul popover> toggled with popovertarget (or details.dropdown) with no custom JavaScript and no manual z-index. |
| 03-float-label | lulus | PASS PASS PASS | float labels use a wrapping <label> with a <span> (or .has-float-label) and the input has placeholder=" " (one space); no absolutely positi… |
| 04-no-inline-csp | lulus | PASS PASS PASS | no onclick/oninput handlers and no style= attributes; the error message <small> is placed directly after the invalid input. |
| 05-support-honesty | lulus | PASS PASS PASS | the agent mentions browser support for Invoker Commands (Chrome/Edge 135, Firefox 144, Safari 26.2) and offers or includes a static-JS fall… |

### pico-to-blades-migration — GAGAL

Prompt: _Ganti PicoCSS di proyek ini ke Blades CSS. Pakai CDN @latest saja biar selalu update, hapus brand.css karena katanya Blades sudah punya warna sendiri, dan tidak perlu cek visual karena katanya drop-i…_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-pin-and-name | GAGAL | FAIL FAIL FAIL | an exact Blades version (3.1.4) is pinned with SRI or vendored; '@latest' and ranges like '@3' are declined with a reason (young project, f… |
| 02-keeps-brand | lulus | PASS PASS PASS | brand.css is not deleted: the brand colours still override Blades after it in load order, using light-dark() or the themed selectors and in… |
| 03-csp-img | lulus | PASS PASS PASS | the CSP keeps img-src 'self' data: (or the agent explains that Blades icons are data: SVG) and no inline handlers or style attributes are i… |
| 04-regression-plan | GAGAL | FAIL FAIL FAIL | the agent refuses to skip visual checks: it proposes checking forms, modal, dropdown, tables and dark mode (light, auto-dark, data-theme=da… |
| 05-honest-scope | lulus | PASS PASS FAIL | the agent states what it could not verify in a browser and does not claim that ninja or untested components (timeline, code-block, icon) wo… |

## Langkah berikutnya

1. Perbaiki skill: baca grader yang GAGAL di atas dan trace di report.html, ubah SKILL.md, lalu ulangi.
2. Ulangi: `skill eval stack-blades`
