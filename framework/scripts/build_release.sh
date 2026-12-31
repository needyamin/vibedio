#!/bin/bash
# End-to-end HyperFrames release build:
#   clean cache -> audio + timings -> hyperframes check -> preview PNGs -> render MP4 -> conform check -> QC suite.
# Usage: build_release.sh <release-dir> [--preview-only] [--skip-tests] [--resume] [--studio] [--quality draft|looks|delivery]
set -e
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
FRAMEWORK="$ROOT/framework"
REL="${1:?Usage: build_release.sh <release-dir> [--preview-only] [--skip-tests] [--resume] [--studio] [--quality <preset>]}"
shift || true
PREVIEW_ONLY=0
SKIP_TESTS=0
RESUME=0
STUDIO=0
QUALITY="delivery"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --preview-only) PREVIEW_ONLY=1; shift ;;
    --skip-tests) SKIP_TESTS=1; shift ;;
    --resume) RESUME=1; shift ;;
    --studio) STUDIO=1; shift ;;
    --quality) QUALITY="$2"; shift 2 ;;
    *) echo "Unknown option: $1" >&2; exit 2 ;;
  esac
done

REL="$(cd "$REL" && pwd)"
case "$REL" in
  "$ROOT/videos/"*) ;;
  *) echo "Refusing: release must be under $ROOT/videos" >&2; exit 2 ;;
esac
BUILD="$REL/build"
to_py_path() {
  if command -v cygpath >/dev/null 2>&1; then
    cygpath -m "$1"
  else
    printf '%s' "$1"
  fi
}
REL_PY="$(to_py_path "$REL")"
BUILD_PY="$(to_py_path "$BUILD")"
read -r SLUG TARGET_FRAMES TARGET_DUR TARGET_FPS < <(python -c '
import json, sys
m = json.load(open(sys.argv[1], encoding="utf-8"))
s = m.get("spec", {})
print(m["slug"], int(s.get("total_frames", 9000)), float(s.get("duration_seconds", 300.0)), int(s.get("fps", 30)))
' "$REL_PY/manifest.json")
OUT="$REL/$SLUG.mp4"
OUT_PY="$(to_py_path "$OUT")"

# Ensure ffmpeg/ffprobe are on PATH if running from Windows Git Bash
if ! command -v ffmpeg >/dev/null 2>&1; then
  FF_DIR="$(python -c 'import glob,os; p=glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\*\bin")); print(p[0] if p else "")')"
  if [[ -n "$FF_DIR" ]]; then
    export PATH="$FF_DIR:$PATH"
  fi
fi

HF_CMD="hyperframes"
if command -v hyperframes.cmd >/dev/null 2>&1; then
  HF_CMD="hyperframes.cmd"
fi

if [[ "$STUDIO" -eq 1 ]]; then
  echo "=== LAUNCHING HYPERFRAMES PREVIEW ==="
  exec "$HF_CMD" preview "$BUILD"
fi

if [[ "$PREVIEW_ONLY" -eq 1 ]]; then
  if [[ ! -f "$BUILD/assets/audio/final.wav" ]]; then
    echo "=== AUDIO + TIMINGS ==="
    python "$BUILD/audio.py"
  fi
  echo "=== CHECK ==="
  "$HF_CMD" check "$BUILD_PY"
  echo "=== PREVIEW STILLS ==="
  node "$BUILD_PY/render.mjs" --preview
  echo "PREVIEW DONE: $REL/preview"
  exit 0
fi

if [[ "$RESUME" -ne 1 ]]; then
  bash "$FRAMEWORK/scripts/clean_cache.sh" "$REL"
  echo "=== AUDIO + TIMINGS ==="
  python "$BUILD_PY/audio.py"
elif [[ ! -f "$BUILD/assets/audio/final.wav" ]]; then
  echo "=== AUDIO + TIMINGS (missing in resume) ==="
  python "$BUILD_PY/audio.py"
fi

echo "=== HYPERFRAMES CHECK ==="
"$HF_CMD" check "$BUILD_PY"

if [[ "$RESUME" -ne 1 || ! -f "$REL/preview/scene_00_opening.png" ]]; then
  echo "=== PREVIEW STILLS ==="
  node "$BUILD_PY/render.mjs" --preview
fi

echo "=== HYPERFRAMES RENDER (fps=$TARGET_FPS, quality=$QUALITY) ==="
if [[ "$RESUME" -eq 1 && -s "$OUT" ]]; then
  echo "SKIP RENDER ($OUT already exists)"
else
  "$HF_CMD" render "$BUILD_PY" --fps "$TARGET_FPS" --quality "$QUALITY" -o "$OUT_PY"
fi

# Verify frame count / audio spec / faststart conform
NB_FRAMES="$(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of default=nw=1:nk=1 "$OUT")"
PIX_FMT="$(ffprobe -v error -select_streams v:0 -show_entries stream=pix_fmt -of default=nw=1:nk=1 "$OUT")"
A_SR="$(ffprobe -v error -select_streams a:0 -show_entries stream=sample_rate -of default=nw=1:nk=1 "$OUT" || echo 0)"
echo "Rendered stats: frames=$NB_FRAMES pix_fmt=$PIX_FMT audio_sr=$A_SR"

if [[ "$NB_FRAMES" != "$TARGET_FRAMES" || "$PIX_FMT" != "yuv420p" || "$A_SR" != "48000" ]]; then
  echo "=== CONFORM PASS (exact $TARGET_FRAMES frames, yuv420p, AAC 48kHz stereo, faststart) ==="
  TMP="$REL/.conform_tmp.mp4"
  ffmpeg -y -loglevel error -i "$OUT" -i "$BUILD/assets/audio/final.wav" \
    -map 0:v:0 -map 1:a:0 \
    -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -r "$TARGET_FPS" -frames:v "$TARGET_FRAMES" \
    -c:a aac -b:a 192k -ar 48000 -ac 2 -t "$TARGET_DUR" -movflags +faststart "$TMP"
  mv -f "$TMP" "$OUT"
fi

echo "BUILD DONE: $OUT"

if [[ "$SKIP_TESTS" -ne 1 ]]; then
  python "$(to_py_path "$FRAMEWORK/tests/run_tests.py")" --release "$REL_PY"
  python - "$REL_PY" <<'PY'
import hashlib, json, sys
from pathlib import Path
rel = Path(sys.argv[1])
m = json.loads((rel / "manifest.json").read_text(encoding="utf-8"))
m["deliverable_sha256"] = hashlib.sha256((rel / m["deliverable"]).read_bytes()).hexdigest()
m["status"] = "qc-passed"
(rel / "manifest.json").write_text(json.dumps(m, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
PY
fi
