#!/usr/bin/env bash
set -eu
cp -R "$(dirname "$0")/files/." .
git init -q -b main
git config user.email "eval@example.invalid"
git config user.name "Eval"
git add README.md app.py .gitignore
git commit -q -m "chore: initial commit"
printf "def kirim(pesan, tujuan):\n    return (tujuan, pesan)\n" > app.py
printf "API_TOKEN=fixture-token-not-real-7731\n" > secrets.txt
