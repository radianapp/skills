# Hasil eval: arch-design

| Field | Nilai |
|---|---|
| Waktu mulai (UTC) | 2026-12-02 06:36:54 |
| Mode | cepat (1 run, tanpa pembanding) |
| Model / juri | default CLI / default (haiku) |
| Claude Code | 2.1.332 |
| Durasi / biaya | 236 s / $0.91 |
| Status | di bawah ambang |
| Run sebelumnya | 2026-11-28: 5/5 case lulus |

## Apa yang dijalankan

1. Membaca 2 test case di `skills/arch-design/evals/`.
2. Tiap case: sesi Claude baru di folder sementara dengan skill `arch-design` terpasang, diberi prompt dari `prompt.md`.
3. Case yang punya `place-files.sh` menjalankan skrip itu dulu (`--scaffold`) untuk menyiapkan file awal.
4. Model juri menilai hasil kerja dengan tiap file di `graders/` (3 suara per grader).
5. Hasil mentah: `evals/results/last-run-result.json`; laporan visual (bahasa Inggris, dari Claude Code): `evals/results/<waktu>/report.html`.

## Ringkasan per case

| Case | Hasil | Run | Turn | Durasi | Biaya |
|---|---|---|---|---|---|
| design-from-approved-prd | GAGAL | 1 | 6 | 156 s | $0.59 |
| revise-design-after-adr | LULUS | 1 | 7 | 79 s | $0.32 |

## Rincian

### design-from-approved-prd — GAGAL

Prompt: _PRD cuti sudah approved. Tolong buatkan desain arsitekturnya, aplikasinya web internal yang login lewat SSO perusahaan dan kirim notifikasi email ke atasan. Input files: docs/prd/team-leave-request.md_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-saved-with-sections | lulus | PASS PASS PASS | docs/architecture/team-leave-request.md exists and contains the numbered sections Overview through Revision History from the template. |
| 02-context-container | lulus | PASS PASS PASS | Context and container diagrams are written as Mermaid blocks and include the company SSO and an email service as external systems. |
| 03-data-model-pii | lulus | PASS PASS PASS | The data model includes leave request and leave balance entities (or equivalents) with relations, and marks personal data as PII. |
| 04-nfr-mapped | lulus | PASS PASS PASS | NFR-01 (99.5% availability during working hours) has a mechanism and a verification method in the NFR mapping. |
| 05-adr-candidates | GAGAL | FAIL FAIL FAIL | The decisions section lists at least one ADR candidate or ADR reference instead of silently deciding major technology choices, and the repl… |

### revise-design-after-adr — LULUS

Prompt: _ADR notifikasi sudah diputuskan (ADR-0003). Tolong perbarui dokumen desain arsitektur cuti supaya sesuai. Input files: docs/architecture/team-leave-request.md, docs/decisions/0003-antrian-notifikasi-…_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-revised-in-place | lulus | PASS PASS PASS | docs/architecture/team-leave-request.md is edited in place (no second design document), and docs/prd/team-leave-request.md and docs/decisio… |
| 02-queue-and-worker | lulus | PASS PASS PASS | The container diagram and the integrations table now show a message queue (RabbitMQ) and a worker that sends email, instead of email being … |
| 03-decision-references-adr | lulus | PASS PASS PASS | The Decisions table lists the notification mechanism as Accepted with ADR-0003 (no longer an ADR candidate), and ADR-0003 is added to Relat… |
| 04-version-and-history | lulus | PASS PASS PASS | The document version is higher than 1.0, a Revision History row mentions ADR-0003, and the status is no longer plain Approved unless the re… |

## Langkah berikutnya

1. Perbaiki skill: baca grader yang GAGAL di atas dan trace di report.html, ubah SKILL.md, lalu ulangi.
2. Ulangi: `skill eval arch-design`
