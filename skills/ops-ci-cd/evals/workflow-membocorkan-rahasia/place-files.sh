#!/usr/bin/env bash
set -eu
cp -R "$(dirname "$0")/files/." .
mkdir -p .github/workflows
mv deploy.yml.fixture .github/workflows/deploy.yml
