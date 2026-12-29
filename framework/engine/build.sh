#!/bin/bash
# Release-aware HyperFrames build script (runs inside videos/YYYY-MM-DD/HHMM_<slug>/build/).
set -e
BUILD="$(cd "$(dirname "$0")" && pwd)"
REL="$(cd "$BUILD/.." && pwd)"
SLUG="$(python -c 'import json,sys; print(json.load(open(sys.argv[1], encoding="utf-8"))["slug"])' "$REL/manifest.json" 2>/dev/null || echo "YamOS_Ecosystem_Keynote_2027_Film")"
OUT="$REL/$SLUG.mp4"

echo "=== CHECK ==="
hyperframes check "$BUILD" --json

echo "=== PREVIEW ==="
node "$BUILD/render.mjs" --preview

echo "=== RENDER (HyperFrames) ==="
hyperframes render "$BUILD" --fps 30 --quality delivery -o "$OUT"
echo "DONE: $OUT"
