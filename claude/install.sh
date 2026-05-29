#!/usr/bin/env bash
# Restore shareable Claude Code configuration into ~/.claude on a new machine.
# Usage: ./install.sh
#
# Copies CLAUDE.md, settings.json and my-skills/ into ~/.claude, backing up any
# existing files first. Plugins/marketplaces re-resolve automatically from
# settings.json on next Claude Code launch.
#
# NOTE: settings.json and CLAUDE.md contain hardcoded absolute paths under
# /Users/aklingelschmidt. If your username differs on this machine, edit those
# paths after running.
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEST="${HOME}/.claude"
STAMP="$(date +%Y%m%d-%H%M%S)"

mkdir -p "$DEST"

backup() {
  local target="$1"
  if [ -e "$target" ]; then
    local bak="${target}.bak-${STAMP}"
    echo "  backing up existing $(basename "$target") -> $(basename "$bak")"
    mv "$target" "$bak"
  fi
}

echo "Restoring Claude config into $DEST"

backup "$DEST/CLAUDE.md"
cp "$SRC/CLAUDE.md" "$DEST/CLAUDE.md"
echo "  installed CLAUDE.md"

backup "$DEST/settings.json"
cp "$SRC/settings.json" "$DEST/settings.json"
echo "  installed settings.json"

backup "$DEST/my-skills"
cp -R "$SRC/my-skills" "$DEST/my-skills"
echo "  installed my-skills/"

echo "Done. Restart Claude Code; plugins re-resolve from settings.json."
