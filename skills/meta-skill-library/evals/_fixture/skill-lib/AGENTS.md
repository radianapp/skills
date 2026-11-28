# AGENTS.md: skill-lib

- Isi skill dalam Bahasa Indonesia; nama kebab-case `<domain>-<subjek>`.
- Setiap perubahan menaikkan `metadata.version` (SemVer) dan `last-reviewed`.
- Setelah mengubah skill jalankan:
  `python scripts/skills_check.py content skills/<nama>`,
  `python scripts/skills_catalog.py validate`, `python scripts/skill_cli.py build`.
- Jangan menghapus folder skill; pakai `python scripts/skill_cli.py retire`.
