#!/usr/bin/env bash
set -eu
cp -R "$(dirname "$0")/files/." .
git init -q -b main
git config user.email "eval@example.invalid"
git config user.name "Eval"
git add -A
git commit -q -m "chore: initial commit"
git checkout -q -b feature/pajak
printf "APP = 'toko'\nTAX_RATE = 0.11\n" > config.py
git commit -q -am "feat(pajak): tambah TAX_RATE"
git checkout -q main
printf "APP = 'toko'\nCURRENCY = 'IDR'\n" > config.py
git commit -q -am "feat(mata-uang): tambah CURRENCY"
