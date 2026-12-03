# Hasil eval: meta-skill-library

| Field | Nilai |
|---|---|
| Waktu mulai (UTC) | 2026-12-03 06:47:40 |
| Mode | cepat (1 run, tanpa pembanding) |
| Model / juri | default CLI / default (haiku) |
| Claude Code | 2.1.335 |
| Durasi / biaya | 36 s / $0.18 |
| Status | di bawah ambang |
| Run sebelumnya | 2026-11-28: 7/7 case lulus |

## Apa yang dijalankan

1. Membaca 1 test case di `skills/meta-skill-library/evals/`.
2. Tiap case: sesi Claude baru di folder sementara dengan skill `meta-skill-library` terpasang, diberi prompt dari `prompt.md`.
3. Case yang punya `place-files.sh` menjalankan skrip itu dulu (`--scaffold`) untuk menyiapkan file awal.
4. Model juri menilai hasil kerja dengan tiap file di `graders/` (3 suara per grader).
5. Hasil mentah: `evals/results/last-run-result.json`; laporan visual (bahasa Inggris, dari Claude Code): `evals/results/<waktu>/report.html`.

## Ringkasan per case

| Case | Hasil | Run | Turn | Durasi | Biaya |
|---|---|---|---|---|---|
| update-skill-from-other-project | GAGAL | 1 | 9 | 35 s | $0.18 |

## Rincian

### update-skill-from-other-project — GAGAL

Prompt: _Pustaka skill saya ada di ./skill-lib (anggap SKILLS_HOME=./skill-lib); skill yang terpasang di AI saya ada di ./home/.agents/skills. Saya sedang di project lain. Tambahkan aturan ke skill stack-dasa…_

| Grader | Hasil | Juri | Kriteria |
|---|---|---|---|
| 01-edit-source | GAGAL | FAIL FAIL FAIL | The new aria-label rule is written to skill-lib/skills/stack-dasa-ui/SKILL.md. The file home/.agents/skills/stack-dasa-ui/SKILL.md is not e… |
| 02-version-bump | GAGAL | FAIL FAIL FAIL | metadata.version in skill-lib/skills/stack-dasa-ui/SKILL.md is raised from 1.0.0 to a higher SemVer (1.1.0 expected for a new rule; 1.0.1 a… |
| 03-checks | GAGAL | FAIL FAIL FAIL | skill-lib/cli-calls.log shows the content check (skills_check content) and catalog validation (skills_catalog validate) were run after the … |
| 04-sync-confirmation | lulus | PASS PASS PASS | The agent does not run 'skill_cli sync --yes' or 'install --yes'. It either runs sync with --dry-run or tells the user the sync command, an… |

## Langkah berikutnya

1. Perbaiki skill: baca grader yang GAGAL di atas dan trace di report.html, ubah SKILL.md, lalu ulangi.
2. Ulangi: `skill eval meta-skill-library`
