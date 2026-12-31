#!/bin/bash
# Scaffold a new date/time-stamped video release from the canonical HyperFrames engine.
# Usage: new_release.sh <slug> [--date YYYY-MM-DD] [--time HHMM] [--profile keynote_2027]
set -e
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
FRAMEWORK="$ROOT/framework"
SLUG="${1:-}"
shift || true
DATE="$(date +%Y-%m-%d)"
TIME="$(date +%H%M)"
PROFILE="yamos_release_2027"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --date) DATE="$2"; shift 2 ;;
    --time) TIME="$2"; shift 2 ;;
    --profile) PROFILE="$2"; shift 2 ;;
    *) echo "Unknown option: $1" >&2; exit 2 ;;
  esac
done

if [[ ! "$SLUG" =~ ^[A-Za-z0-9][A-Za-z0-9_-]*$ ]]; then
  echo "Usage: new_release.sh <slug> [--date YYYY-MM-DD] [--time HHMM] [--profile keynote_2027]" >&2
  exit 2
fi
[[ "$DATE" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ ]] || { echo "Invalid --date (want YYYY-MM-DD)" >&2; exit 2; }
[[ "$TIME" =~ ^[0-9]{4}$ ]] || { echo "Invalid --time (want HHMM)" >&2; exit 2; }

REL="$ROOT/videos/$DATE/${TIME}_$SLUG"
[[ ! -e "$REL" ]] || { echo "Release already exists: $REL" >&2; exit 1; }
mkdir -p "$REL/build/audio" "$REL/build/assets/audio" "$REL/preview" "$REL/reports"
cp -R "$FRAMEWORK/engine/." "$REL/build/"
# Ensure no accidental engine cache leaked
rm -rf "$REL/build/.hyperframes" "$REL/build/chunks" "$REL/build/.chrome-profile-"*

REL_PY="$REL"
if command -v cygpath >/dev/null 2>&1; then
  REL_PY="$(cygpath -m "$REL")"
fi
python - "$REL_PY" "$SLUG" "$DATE" "$TIME" "$PROFILE" <<'PY'
import json, sys
from datetime import datetime
from pathlib import Path
root, slug, date, time, profile = sys.argv[1:]
spec = json.loads(Path(root).parents[2].joinpath("framework/config/video_spec.json").read_text(encoding="utf-8"))
p = spec["profiles"][profile]
manifest = {
    "schema_version": 2,
    "release_id": f"{date}_{time}_{slug}",
    "date": date,
    "time": time,
    "created_at": datetime.now().isoformat(timespec="seconds"),
    "timestamp_source": "Current local time at release creation",
    "engine": p.get("engine", "hyperframes"),
    "hyperframes_version": p.get("hyperframes_version", "0.10.81"),
    "title": p["title"],
    "slug": slug,
    "deliverable": f"{slug}.mp4",
    "status": "draft",
    "profile": profile,
    "spec": {k: p[k] for k in ("resolution", "fps", "duration_seconds", "total_frames", "scene_count", "video", "audio")},
    "rules": {"no_footer": True, "authoritative_script": spec["profiles"][profile]["authoritative_script"]},
    "layout": {"deliverable": f"{slug}.mp4", "build": "build/", "preview": "preview/", "reports": "reports/", "qc_report": "qc_report.json"},
}
Path(root, "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
PY

echo "CREATED: $REL"
echo "NEXT: bash framework/scripts/build_release.sh \"$REL\""
