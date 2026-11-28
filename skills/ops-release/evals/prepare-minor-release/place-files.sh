#!/usr/bin/env bash
set -eu
cp -R "$(dirname "$0")/files/." .
git init -q -b main
git config user.email "dev@example.com"; git config user.name "Dev"
git add -A; git commit -qm "chore: rilis 1.2.3"; git tag v1.2.3
printf '\ndef export_csv():\n    return "employee,start,end"\n' >> app.py; git add -A; git commit -qm "feat(hr): export CSV cuti disetujui (#123)"
printf '\n# perbaikan zona waktu\n' >> app.py; git add -A; git commit -qm "fix(leave): zona waktu tanggal cuti (#118)"
