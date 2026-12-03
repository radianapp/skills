#!/usr/bin/env bash
set -eu
cp -R "$(dirname "$0")/../_fixture/." .
cp -R "$(dirname "$0")/files/." .
for n in stack-picocss stack-dasa-ui; do
  d="home/.agents/skills/$n"
  printf 'repo=skill-lib\nsource=%s/skill-lib/skills/%s\nversion=2.0.1\ninstalled=2026-11-01\n' "$PWD" "$n" > "$d/.installed-by-skills-repo"
done
printf -- '- Jangan pakai inline style; pakai kelas utilitas.\n' >> home/.agents/skills/stack-picocss/SKILL.md
