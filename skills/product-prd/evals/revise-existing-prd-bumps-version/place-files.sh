#!/usr/bin/env bash
set -eu
# Cari folder files/ di samping skrip ini. $0 di Windows bisa berupa C:\path\place-files.sh.
src="${0//\\//}"
here="${src%/*}"
[ -d "$here/files" ] || here="$(pwd)/evals/revise-existing-prd-bumps-version"
if [ ! -d "$here/files" ]; then
  echo "place-files: folder files/ tidak ditemukan. \$0=$0 cwd=$(pwd) here=$here" >&2
  exit 2
fi
cp -R "$here/files/." .
