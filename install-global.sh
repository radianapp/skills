#!/usr/bin/env bash
# Install this skill repository globally on Linux/macOS with CLI command `skills`
# (avoids colliding with Linux built-in `/usr/bin/skill` from procps-ng).
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BIN_DIR="${HOME}/.local/bin"
CLI_LINK="${BIN_DIR}/skills"

TARGETS=("agents" "claude" "codex" "gemini" "antigravity" "antigravity-cli" "opencode" "copilot" "cursor")
INCLUDE_VENDOR=true
PRUNE=true
DRY_RUN=false

while [ $# -gt 0 ]; do
  case "$1" in
    --targets)
      shift
      IFS=',' read -r -a TARGETS <<< "$1"
      ;;
    --no-vendor) INCLUDE_VENDOR=false ;;
    --no-prune) PRUNE=false ;;
    --dry-run) DRY_RUN=true ;;
    -h|--help)
      echo "Pemakaian: ./install-global.sh [--targets agents,claude,codex] [--no-vendor] [--no-prune] [--dry-run]"
      exit 0
      ;;
    *)
      echo "Opsi tidak dikenal: $1" >&2
      exit 1
      ;;
  esac
  shift
done

PY="$(command -v python3 || command -v python || true)"
if [ -z "$PY" ]; then
  echo "Python 3 tidak ditemukan. Pasang Python 3 terlebih dahulu." >&2
  exit 1
fi

echo "Repository : $REPO"
echo "SKILLS_HOME: $REPO"
echo "CLI Command: skills -> $CLI_LINK"
echo "Targets    : ${TARGETS[*]}"

if [ "$DRY_RUN" = false ]; then
  chmod +x "$REPO/skills.sh"
  mkdir -p "$BIN_DIR"
  ln -sf "$REPO/skills.sh" "$CLI_LINK"

  # Tulis SKILLS_HOME & ~/.local/bin ke ~/.bashrc / ~/.zshrc bila belum ada
  for rc in "$HOME/.bashrc" "$HOME/.zshrc"; do
    if [ -f "$rc" ]; then
      if ! grep -q "SKILLS_HOME=" "$rc"; then
        printf '\nexport SKILLS_HOME="%s"\n' "$REPO" >> "$rc"
      fi
      if ! grep -q '\.local/bin' "$rc"; then
        printf 'export PATH="$HOME/.local/bin:$PATH"\n' >> "$rc"
      fi
    fi
  done
  export SKILLS_HOME="$REPO"
  export PATH="$BIN_DIR:$PATH"
fi

ARGS=("$REPO/scripts/install_skills.py" "--target" "${TARGETS[@]}" "--scope" "user" "--mode" "copy")
[ "$INCLUDE_VENDOR" = true ] && ARGS+=("--include-vendor")
[ "$PRUNE" = true ] && ARGS+=("--prune")
[ "$DRY_RUN" = true ] && ARGS+=("--dry-run")

echo ""
echo "Menjalankan installer skill..."
"$PY" "${ARGS[@]}"

echo ""
echo "Catatan:"
echo "- Gunakan perintah global: skills --help (bukan 'skill', agar tidak bentrok dengan /usr/bin/skill Linux)."
echo "- Jalankan 'source ~/.bashrc' (atau buka terminal baru) agar PATH dan SKILLS_HOME langsung aktif."
