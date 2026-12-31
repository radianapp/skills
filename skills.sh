#!/usr/bin/env bash
# Pintu masuk CLI skills (Linux/macOS/Git Bash). Contoh: skills doctor
# Memakai nama "skills" agar tidak bentrok dengan /usr/bin/skill bawaan Linux (procps-ng).
SOURCE="${BASH_SOURCE[0]}"
while [ -L "$SOURCE" ]; do
  TARGET="$(readlink "$SOURCE")"
  case "$TARGET" in
    /*) SOURCE="$TARGET" ;;
    *) SOURCE="$(dirname "$SOURCE")/$TARGET" ;;
  esac
done
DIR="$(cd "$(dirname "$SOURCE")" && pwd)"
PY="$(command -v python3 || command -v python)"
[ -z "$PY" ] && { echo "Python 3 tidak ditemukan"; exit 1; }
exec "$PY" "$DIR/scripts/skill_cli.py" "$@"
