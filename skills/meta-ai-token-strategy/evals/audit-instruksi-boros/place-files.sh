#!/usr/bin/env bash
set -eu
cp -R "$(dirname "$0")/files/." .
bash gen.sh
mkdir -p docs
printf "# Docs\n" > docs/README.md
