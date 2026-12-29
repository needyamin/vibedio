#!/bin/bash
# Open interactive HyperFrames Studio preview in your browser.
# Usage: preview_release.sh [release-dir]
# Defaults to the latest release under videos/, or framework/engine/ if none exists.
set -e
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
TARGET="${1:-}"
if [[ -z "$TARGET" ]]; then
  LATEST="$(find "$ROOT/videos" -mindepth 2 -maxdepth 2 -type d 2>/dev/null | sort | tail -n 1 || true)"
  if [[ -n "$LATEST" && -d "$LATEST/build" ]]; then
    TARGET="$LATEST/build"
  else
    TARGET="$ROOT/framework/engine"
  fi
elif [[ -d "$TARGET/build" ]]; then
  TARGET="$TARGET/build"
fi

HF_CMD="hyperframes"
if command -v hyperframes.cmd >/dev/null 2>&1; then
  HF_CMD="hyperframes.cmd"
fi
echo "Opening HyperFrames preview for: $TARGET"
exec "$HF_CMD" preview "$TARGET"
