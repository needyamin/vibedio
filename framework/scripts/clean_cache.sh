#!/bin/bash
# Delete regenerable TTS / video chunk / HyperFrames caches inside a dated release build folder.
# Never touches the deliverable MP4, manifest, preview PNGs, reports, or engine source.
# Usage: clean_cache.sh <release-dir>
set -e
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
REL="${1:?Usage: clean_cache.sh <release-dir>}"
REL="$(cd "$REL" && pwd)"
case "$REL" in
  "$ROOT/videos/"*) ;;
  *) echo "Refusing: release must be under $ROOT/videos" >&2; exit 2 ;;
esac
BUILD="$REL/build"
[[ -d "$BUILD" ]] || { echo "Missing build folder: $BUILD" >&2; exit 1; }

for pattern in "audio/line_*.mp3" "audio/line_*.wav" "audio/line_*.words.json" "audio/word_timings.json" "audio/final.wav" "assets/audio/final.wav" "chunks/part_*.mp4" "chunks/list.txt"; do
  find "$BUILD" -path "$BUILD/$pattern" -type f -delete 2>/dev/null || true
done
rm -rf "$BUILD/.hyperframes" "$BUILD/.chrome-profile-"* 2>/dev/null || true
echo "Cleared regenerable caches in $BUILD"
