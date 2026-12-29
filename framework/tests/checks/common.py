"""Shared helpers and context for the framework quality test suite (stdlib only)."""
import json
import os
import re
import shutil
import subprocess
import unittest
from pathlib import Path

FRAMEWORK_DIR = Path(__file__).resolve().parents[2]
WORKSPACE_ROOT = FRAMEWORK_DIR.parent
CONFIG_DIR = FRAMEWORK_DIR / "config"

# Populated by run_tests.py before unittest discovery.
CTX = {}


def load_json(path):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def spec():
    return load_json(CONFIG_DIR / "video_spec.json")


def rules():
    return load_json(CONFIG_DIR / "quality_rules.json")


def profile():
    name = CTX.get("profile") or spec()["default_profile"]
    return spec()["profiles"][name]


def release_dir():
    return Path(CTX["release"])


def build_dir():
    return release_dir() / "build"


def deliverable():
    return release_dir() / f"{CTX['slug']}.mp4"


def _resolve_tool(key, legacy_key):
    tools = profile()["tools"]
    candidate = tools.get(key)
    if candidate:
        if os.path.isabs(candidate) and Path(candidate).exists():
            return candidate
        found = shutil.which(candidate)
        if found:
            return found
    legacy = tools.get(legacy_key)
    if legacy and Path(legacy).exists():
        return legacy
    return candidate or key


def ffmpeg():
    return _resolve_tool("ffmpeg", "legacy_ffmpeg")


def ffprobe():
    return _resolve_tool("ffprobe", "legacy_ffprobe")


def probe(path):
    cmd = [ffprobe(), "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)]
    out = subprocess.check_output(cmd, text=True, encoding="utf-8", errors="replace")
    return json.loads(out)


def decode_frame_rgb(source, seconds=None, width=1920, height=1080):
    """Return raw RGB24 bytes for one frame of an image or video file."""
    cmd = [ffmpeg(), "-v", "error"]
    if seconds is not None:
        cmd += ["-ss", str(seconds), "-i", str(source), "-frames:v", "1"]
    else:
        cmd += ["-i", str(source), "-frames:v", "1"]
    cmd += ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.check_output(cmd)
    expected = width * height * 3
    if len(raw) < expected:
        raise AssertionError(f"Unexpected frame size for {source}: {len(raw)} bytes (expected {expected})")
    return raw[:expected]


def bright_pixels_in_bottom_band(raw, band_px, threshold, width=1920, height=1080):
    """Count bright channel samples in the bottom band (footer / divider detector)."""
    band = raw[(height - band_px) * width * 3:]
    return sum(1 for value in band if value > threshold)


def string_literals(source_text):
    """Extract quoted string literals from JS/HTML (video copy) without code identifiers."""
    pattern = r"'(?:\\.|[^'\\])*'|\"(?:\\.|[^\"\\])*\""
    return "\n".join(match.group(0) for match in re.finditer(pattern, source_text))


def html_visible_text(source_text):
    """Strip <style>/<script>/HTML tags to expose visible copy inside HyperFrames compositions."""
    no_comments = re.sub(r"<!--.*?-->", " ", source_text, flags=re.S)
    no_style = re.sub(r"<style\b[^>]*>.*?</style>", " ", no_comments, flags=re.I | re.S)
    no_script = re.sub(r"<script\b[^>]*>.*?</script>", " ", no_style, flags=re.I | re.S)
    return re.sub(r"<[^>]+>", " ", no_script)


def scenes_block(source_text):
    """Extract the SCENES = [...] block from audio.py (narration copy)."""
    match = re.search(r"SCENES\s*=\s*\[.*?\n\]", source_text, re.S)
    return match.group(0) if match else ""


def timings_data():
    text = (build_dir() / "timings.js").read_text(encoding="utf-8")
    match = re.search(r"window\.TIMINGS\s*=\s*(\{.*\})\s*;?\s*$", text, re.S)
    if not match:
        raise AssertionError("timings.js does not contain a valid window.TIMINGS object")
    return json.loads(match.group(1))


class FrameworkTestCase(unittest.TestCase):
    """Base test case providing a helpful context description in failures."""

    @classmethod
    def setUpClass(cls):
        cls.release = release_dir()
        cls.build = build_dir()
        cls.slug = CTX["slug"]
        cls.cfg = rules()
        cls.prof = profile()
