#!/usr/bin/env bash
set -eu
cp -R "$(dirname "$0")/files/." .
mv android/key.properties.fixture android/key.properties
git init -q -b main .
git config user.email t@example.test
git config user.name t
git add -A -- . ':!android/key.properties'
git commit -qm "awal"
