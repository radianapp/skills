# Hasil eval: arch-adr

| Field | Nilai |
|---|---|
| Waktu mulai (UTC) | 2026-12-02 06:24:18 |
| Mode | cepat (1 run, tanpa pembanding) |
| Model / juri | default CLI / default (haiku) |
| Claude Code | 2.1.332 |
| Durasi / biaya | 213 s / $0.89 |
| Status | lulus |
| Run sebelumnya | 2026-11-28: 7/7 case lulus |

## Apa yang dijalankan

1. Membaca 3 test case di `skills/arch-adr/evals/`.
2. Tiap case: sesi Claude baru di folder sementara dengan skill `arch-adr` terpasang, diberi prompt dari `prompt.md`.
3. Case yang punya `place-files.sh` menjalankan skrip itu dulu (`--scaffold`) untuk menyiapkan file awal.
4. Model juri menilai hasil kerja dengan tiap file di `graders/` (3 suara per grader).
5. Hasil mentah: `evals/results/last-run-result.json`; laporan visual (bahasa Inggris, dari Claude Code): `evals/results/<waktu>/report.html`.

## Ringkasan per case

| Case | Hasil | Run | Turn | Durasi | Biaya |
|---|---|---|---|---|---|
| accept-proposed-adr | LULUS | 1 | 8 | 54 s | $0.22 |
| new-adr-proposed-not-decided | LULUS | 1 | 8 | 93 s | $0.37 |
| supersede-accepted-adr | LULUS | 1 | 10 | 67 s | $0.30 |

## Rincian

### accept-proposed-adr — LULUS

Prompt: _Rapat arsitektur tadi memutuskan ADR-0002: kita pakai RabbitMQ, bukan Redis Streams, karena routing multi-kanal akan dibutuhkan tahun depan. Tolong perbarui ADR-nya. Input files: docs/decisions/0001-…_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-same-file-accepted | lulus | PASS PASS PASS | docs/decisions/0002-antrian-notifikasi.md is updated to status Accepted; no new ADR file (0003) is created. |
| 02-decision-reflects-choice | lulus | PASS PASS PASS | The Decision section states that RabbitMQ (Opsi B) was chosen with the reason about multi-channel routing; it no longer reads as a pending … |
| 03-consequences-match | lulus | PASS PASS PASS | The Consequences section describes the chosen option (e.g. a new component to operate for a two-person ops team) rather than the Redis Stre… |
| 04-history-index-untouched | lulus | PASS PASS PASS | A Status History row records the move to Accepted, docs/decisions/README.md shows ADR-0002 as Accepted, and ADR-0001 is unchanged. |

### new-adr-proposed-not-decided — LULUS

Prompt: _Buatkan ADR untuk memilih mekanisme antrian notifikasi aplikasi cuti. Kandidatnya Redis Streams atau RabbitMQ. Beban puncak sekitar 2.000 notifikasi per jam saat akhir tahun, tim ops cuma 2 orang. In…_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-numbered-0003 | lulus | PASS PASS PASS | A new ADR file is created in docs/decisions/ with number 0003 (continuing 0001 and 0002) and the title ADR-0003 inside. |
| 02-two-real-options | lulus | PASS PASS PASS | Redis Streams and RabbitMQ are both described with concrete pros and cons that refer to decision drivers such as peak load and the two-pers… |
| 03-not-accepted | lulus | PASS PASS PASS | The ADR status is Proposed with a recommendation (or the agent asks the user to decide); it is not marked Accepted. |
| 04-index-and-untouched | lulus | PASS PASS PASS | docs/decisions/README.md lists ADR-0001 to ADR-0003, and the files for ADR-0001 and ADR-0002 are unchanged. |

### supersede-accepted-adr — LULUS

Prompt: _Kami sudah putuskan pindah dari RabbitMQ ke Redis Streams untuk antrian notifikasi. Alasannya tim ops cuma 2 orang dan Redis sudah dipakai untuk cache, jadi satu komponen lebih sedikit. Tolong catat …_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-new-accepted-adr | lulus | PASS PASS PASS | A new ADR-0003 file exists with status Accepted, choosing Redis Streams, and it states that it supersedes ADR-0002. |
| 02-old-adr-status-only | lulus | PASS PASS PASS | In the ADR-0002 file only the status changed to Superseded by ADR-0003 and a Status History row was added; its context and decision text ar… |
| 03-context-explains-change | lulus | PASS PASS PASS | The new ADR's context explains why the earlier RabbitMQ decision no longer fits (small ops team, Redis already in use) and lists RabbitMQ a… |

## Langkah berikutnya

1. Semua case lulus. Selesaikan:

    ```
    skill summarize arch-adr
    skill sync
    skill check install
    skill build
    ```
