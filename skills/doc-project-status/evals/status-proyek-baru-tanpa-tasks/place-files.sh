#!/usr/bin/env bash
set -eu
cp -R "$(dirname "$0")/files/." .
mv env.fixture .env
git init -q -b main
git config user.email "dev@example.com"; git config user.name "Dev"
echo ".env" > .gitignore
git add README.md .gitignore; git commit -qm "chore: init proyek" --date "2026-11-05T10:00:00"
git add models.py; git commit -qm "feat: model barang" --date "2026-11-12T10:00:00"
echo "# daftar" > views.py; git add views.py; git commit -qm "feat: halaman daftar barang" --date "2026-11-26T10:00:00"
