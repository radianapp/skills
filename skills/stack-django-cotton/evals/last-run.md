# Hasil eval: stack-django-cotton

| Field | Nilai |
|---|---|
| Waktu mulai (UTC) | 2026-12-02 23:14:58 |
| Mode | cepat (1 run, tanpa pembanding) |
| Model / juri | default CLI / default (haiku) |
| Claude Code | 2.1.332 |
| Durasi / biaya | 189 s / $0.56 |
| Status | di bawah ambang |

## Apa yang dijalankan

1. Membaca 2 test case di `skills/stack-django-cotton/evals/`.
2. Tiap case: sesi Claude baru di folder sementara dengan skill `stack-django-cotton` terpasang, diberi prompt dari `prompt.md`.
3. Case yang punya `place-files.sh` menjalankan skrip itu dulu (`--scaffold`) untuk menyiapkan file awal.
4. Model juri menilai hasil kerja dengan tiap file di `graders/` (3 suara per grader).
5. Hasil mentah: `evals/results/last-run-result.json`; laporan visual (bahasa Inggris, dari Claude Code): `evals/results/<waktu>/report.html`.

## Ringkasan per case

| Case | Hasil | Run | Turn | Durasi | Biaya |
|---|---|---|---|---|---|
| component-attrs-layout | GAGAL | 1 | 15 | 79 s | $0.28 |
| partial-422-isolation | GAGAL | 1 | 16 | 110 s | $0.28 |

## Rincian

### component-attrs-layout — GAGAL

Prompt: _Buat komponen Cotton ui.button (variant, size, kirim hx-*, boleh menerima class dari pemanggil), form.input dengan atribut required, dan layouts.base dengan judul halaman lewat {% block title %}. Tul…_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-class-merge | lulus | PASS PASS PASS | the button declares class:merge in c-vars and renders class="{{ class }} ..." together with {{ attrs }}; the agent explains that writing a … |
| 02-required-once | GAGAL | FAIL FAIL FAIL | the input component declares required=False in c-vars (or otherwise avoids printing required twice) and the agent explains that undeclared … |
| 03-layout-title | lulus | PASS PASS PASS | the page title comes from a c-vars title attribute passed to the layout (for example title="Beranda"), not from a block title; the agent ex… |
| 04-csp-clean | lulus | PASS PASS PASS | no inline script, onclick or hx-on is added; CSRF uses hx-headers on the body or a static JS file; modal opening uses a static script or th… |
| 05-isolation-honesty | lulus | PASS PASS PASS | the agent recommends COTTON_ISOLATE_BY_DEFAULT = True and passes data explicitly with attributes, and states clearly what it could not test… |

### partial-422-isolation — GAGAL

Prompt: _Di apps/items buat view POST yang mengembalikan partial HTMX: baris item bila form valid dan form dengan error bila tidak valid. Pakai komponen Cotton form.field untuk tiap field, kirim form lewat co…_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-render-component-422 | GAGAL | FAIL FAIL FAIL | the view uses render_component (imported from django_cotton) wrapped in HttpResponse, maps the component name correctly (dots for folders, … |
| 02-explicit-field | lulus | PASS PASS PASS | the field component receives the BoundField through an attribute such as :field="form.name" and declares it in c-vars; the agent does not r… |
| 03-error-before-help | GAGAL | FAIL FAIL FAIL | inside the field component the error small is rendered before the help-text small, with ids {{ field.auto_id }}_error and {{ field.auto_id … |
| 04-attrs-proxy | lulus | PASS PASS PASS | attributes from the empty-state are forwarded to the nested button with :attrs="attrs"; the agent explains that {{ attrs }} written inside … |
| 05-partialdef-honesty | GAGAL | FAIL FAIL FAIL | the agent mentions {% partialdef %} as an alternative for fragments owned by one template and states clearly what it could not test (browse… |

## Langkah berikutnya

1. Perbaiki skill: baca grader yang GAGAL di atas dan trace di report.html, ubah SKILL.md, lalu ulangi.
2. Ulangi: `skill eval stack-django-cotton`
