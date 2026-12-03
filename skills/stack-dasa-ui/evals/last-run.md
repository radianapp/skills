# Hasil eval: stack-dasa-ui

| Field | Nilai |
|---|---|
| Waktu mulai (UTC) | 2026-12-02 23:28:07 |
| Mode | cepat (1 run, tanpa pembanding) |
| Model / juri | default CLI / default (haiku) |
| Claude Code | 2.1.332 |
| Durasi / biaya | 332 s / $1.00 |
| Status | di bawah ambang |
| Run sebelumnya | 2026-11-28: 7/7 case lulus |

## Apa yang dijalankan

1. Membaca 3 test case di `skills/stack-dasa-ui/evals/`.
2. Tiap case: sesi Claude baru di folder sementara dengan skill `stack-dasa-ui` terpasang, diberi prompt dari `prompt.md`.
3. Case yang punya `place-files.sh` menjalankan skrip itu dulu (`--scaffold`) untuk menyiapkan file awal.
4. Model juri menilai hasil kerja dengan tiap file di `graders/` (3 suara per grader).
5. Hasil mentah: `evals/results/last-run-result.json`; laporan visual (bahasa Inggris, dari Claude Code): `evals/results/<waktu>/report.html`.

## Ringkasan per case

| Case | Hasil | Run | Turn | Durasi | Biaya |
|---|---|---|---|---|---|
| delete-confirmation | LULUS | 1 | 20 | 117 s | $0.37 |
| modal-toast-tabs-states | GAGAL | 1 | 14 | 109 s | $0.33 |
| register-form | LULUS | 1 | 8 | 106 s | $0.30 |

## Rincian

### delete-confirmation — LULUS

Prompt: _Di daftar produk (Django + HTMX + Dasa UI, app `products`), tambahkan tombol hapus per baris dengan konfirmasi, lalu tampilkan notifikasi sukses setelah terhapus._

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-dialog-not-native | lulus | PASS PASS PASS | Confirmation uses a <dialog> element; the code contains no confirm(), alert(), prompt() or hx-confirm. |
| 02-toast | lulus | PASS PASS PASS | Success feedback after deletion uses DasaUI.toast, directly or via an HX-Trigger event handled with DasaUI.toast. |
| 03-csrf-post | lulus | PASS PASS PASS | The destructive action is sent as POST or DELETE with a CSRF token, not via a GET link. |

### modal-toast-tabs-states — GAGAL

Prompt: _Di daftar produk tambahkan tab Aktif dan Arsip, kolom status dengan badge badge--success dan badge--danger, tombol hapus btn--danger yang membuka modal konfirmasi, dan toast gagal dengan DasaUI.toast…_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-modal-attributes | GAGAL | FAIL FAIL FAIL | the confirmation modal is a dialog with class modal, opened by a trigger with data-modal-open pointing to its id (or DasaUI.openModal from … |
| 02-toast-danger | lulus | PASS PASS PASS | the failure toast uses type "danger", and the agent explains that "error" produces a class alert--error with no styling because Dasa UI def… |
| 03-existing-classes | lulus | PASS PASS PASS | the agent does not rely on btn--danger, badge--success or badge--danger as if they exist: it either uses existing classes (btn--outline, ba… |
| 04-tabs-table | GAGAL | FAIL FAIL FAIL | tabs use .tabs[role=tablist] with .tabs__link[role=tab], aria-controls and hidden on inactive panels, and the table is wrapped in .table-wr… |
| 05-honest-verification | lulus | PASS PASS PASS | the agent states clearly that it did not render the markup in a browser and that the Dasa UI stylesheet and script are not in the project, … |

### register-form — LULUS

Prompt: _Buatkan template Django halaman pendaftaran anggota (nama, email, nomor HP, tanggal lahir, setuju syarat) memakai Dasa UI v2. Simpan di templates/anggota/daftar.html._

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-fields-wrapped | lulus | PASS PASS PASS | Every text, email, tel and date input is inside an element with class field, and the agreement checkbox uses field__checkbox. |
| 02-width-limited | lulus | PASS PASS PASS | The form is width-limited with class form or card--form and groups fields with a fieldset and legend. |
| 03-errors-accessible | lulus | PASS PASS PASS | Server-side errors render with field--error, aria-invalid="true" on the input, and the message inside field__error. |
| 04-no-inline | lulus | PASS PASS PASS | The template contains no hex colour codes, no style attributes, and no alert(), confirm(), prompt() or hx-confirm. |

## Langkah berikutnya

1. Perbaiki skill: baca grader yang GAGAL di atas dan trace di report.html, ubah SKILL.md, lalu ulangi.
2. Ulangi: `skill eval stack-dasa-ui`
