#!/usr/bin/env bash
set -eu
# Cari folder files/ di samping skrip ini. $0 di Windows bisa berupa C:\path\place-files.sh.
src="${0//\\//}"
here="${src%/*}"
[ -d "$here/files" ] || here="$(pwd)/evals/prepare-minor-release"
if [ ! -d "$here/files" ]; then
  echo "place-files: folder files/ tidak ditemukan. \$0=$0 cwd=$(pwd) here=$here" >&2
  exit 2
fi
cp -R "$here/files/." .
git init -q -b main
git config user.email "dev@example.com"; git config user.name "Dev"
git add -A; git commit -qm "chore: rilis 1.2.3"; git tag v1.2.3
printf '\ndef export_csv():\n    return "employee,start,end"\n' >> app.py; git add -A; git commit -qm "feat(hr): export CSV cuti disetujui (#123)"
printf '\n# perbaikan zona waktu\n' >> app.py; git add -A; git commit -qm "fix(leave): zona waktu tanggal cuti (#118)"
