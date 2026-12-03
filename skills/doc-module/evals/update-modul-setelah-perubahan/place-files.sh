#!/usr/bin/env bash
# Membuat repo git: commit kode lama, commit dokumen lama (dengan hash kode lama), lalu commit perubahan kode.
set -eu
d="$(cd "$(dirname "$0")" && pwd)"
git init -q
git config user.email eval@example.com
git config user.name eval
mkdir -p docs/modules
cp -R "$d/base/leave" .
git add -A && git commit -qm "kode awal"
h="$(git rev-parse --short HEAD)"
sed "s/__COMMIT__/$h/" "$d/base/docs/modules/leave.md" > docs/modules/leave.md
git add -A && git commit -qm "dokumen modul cuti"
cp -R "$d/files/leave/." leave/
git add -A && git commit -qm "feat: persetujuan cuti, cek tumpang tindih, tangani ValueError"
