#!/usr/bin/env bash
set -eu
cp -R "$(dirname "$0")/files/." .
git init -q -b main .
git config user.email t@example.test
git config user.name t
git add -A
git commit -qm "awal"
git checkout -qb fitur-lama
echo a >> app.py
git commit -qam "fitur lama"
git checkout -q main
git merge -q --no-ff fitur-lama -m "merge fitur-lama"
git checkout -qb eksperimen-x
echo b >> app.py
git commit -qam "percobaan belum selesai"
git checkout -q main
