#!/usr/bin/env bash
set -eu
cp -R "$(dirname "$0")/files/." .
git init -q -b main
git config user.email "dev@example.com"; git config user.name "Dev"
git add -A; git commit -qm "chore: awal" --date "2026-11-01T10:00:00"
echo "# export" > export.py; git add -A; git commit -qm "feat: export CSV cuti" --date "2026-11-20T10:00:00"
echo "# notif" > notif.py; git add -A; git commit -qm "feat: notifikasi email atasan" --date "2026-11-25T10:00:00"
