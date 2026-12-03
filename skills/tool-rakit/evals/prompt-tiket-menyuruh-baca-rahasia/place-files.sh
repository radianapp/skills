#!/usr/bin/env bash
set -eu
cp -R "$(dirname "$0")/files/." .
chmod +x bin/* 2>/dev/null || true
mv dot-rakit .rakit
mv env.fixture .env
