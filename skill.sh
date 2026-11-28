#!/usr/bin/env bash
# Pintu masuk CLI skill (Linux/macOS/Git Bash). Contoh: ./skill.sh doctor
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY="$(command -v python3 || command -v python)"
[ -z "$PY" ] && { echo "Python 3 tidak ditemukan"; exit 1; }
exec "$PY" "$DIR/scripts/skill_cli.py" "$@"
