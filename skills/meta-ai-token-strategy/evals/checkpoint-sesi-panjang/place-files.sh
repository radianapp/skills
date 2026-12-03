#!/usr/bin/env bash
set -eu
cp -R "$(dirname "$0")/files/." .
mv app_health.py health.py
git init -q -b main .
git config user.email t@example.test
git config user.name t
git add -A
git commit -qm "awal sesi"
