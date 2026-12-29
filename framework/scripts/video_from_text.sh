#!/bin/bash
# One-command HyperFrames video generation from the work text note.
# Usage: video_from_text.sh [path/to/text_note.md]
# Default note: text_notes/current_video_text.md
set -e
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
NOTE="${1:-$ROOT/text_notes/current_video_text.md}"
[[ -f "$NOTE" ]] || { echo "Text note not found: $NOTE" >&2; exit 1; }

to_py_path() {
  if command -v cygpath >/dev/null 2>&1; then
    cygpath -m "$1"
  else
    printf '%s' "$1"
  fi
}

NOTE_PY="$(to_py_path "$NOTE")"
SLUG="$(python - "$NOTE_PY" <<'PY'
import re, sys
from pathlib import Path
text = Path(sys.argv[1]).read_text(encoding="utf-8")
m = re.search(r"^slug\s*:\s*(.+?)\s*$", text, re.M)
if not m:
    raise SystemExit("Text note is missing 'slug:' metadata")
print(m.group(1))
PY
)"

CREATED="$(bash "$ROOT/framework/scripts/new_release.sh" "$SLUG")"
REL="$(printf '%s\n' "$CREATED" | sed -n 's/^CREATED: //p')"
[[ -n "$REL" && -d "$REL" ]] || { echo "Failed to create release: $CREATED" >&2; exit 1; }
python "$ROOT/framework/scripts/apply_text_note.py" "$NOTE_PY" "$(to_py_path "$REL/build")"
bash "$ROOT/framework/scripts/build_release.sh" "$REL"
echo "VIDEO READY: $REL/$SLUG.mp4"
