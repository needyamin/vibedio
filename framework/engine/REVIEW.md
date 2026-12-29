# REVIEW.md — SIX. ONE FOUNDATION. (HyperFrames Keynote Edition)

**Release reviewed:** `videos/2026-12-29/1925_YamOS_Ecosystem_Keynote_2027_Film/`
**Deliverable:** `YamOS_Ecosystem_Keynote_2027_Film.mp4` (`34,849,679` bytes / `33.2 MB`, `250.000 s`, `7500` frames @ `30 fps`, `1920×1080`, `h264 yuv420p` + `aac 48000 Hz stereo`)
**SHA-256:** `cbfd843c99020c33002fd49b25c4b82be87f26129c84d247fe2d65e2bb4fc109`
**Engine:** HyperFrames `0.10.81` (`index.html` + 11 modular `<template>` sub-compositions)

## Creative Calls
- Preserved the exact 11-scene, 250.0 s timeline, authoritative plain-language script (`text_notes/current_video_text.md`), 6 official unmodified logos in identical white rounded-square badges, and `en-US-AndrewNeural` voiceover (`+2%`, `-2Hz`, no pitch-shift stretch).
- Upgraded flat Canvas 2D visuals to crisp HTML/CSS/SVG + GSAP 3.15 compositions with `Inter` + `JetBrains Mono` typography, true CSS 3D isometric glass stacks (`01-thesis`, `02-six`, `09-one`), smooth full-frame radial ambient lighting (eliminating rectangular glow banding from the legacy Canvas renderer), and deterministic continuous packet/ring/bar animations inside holds.
- Upgraded `audio.py` to generate a subtle stereo-widened keynote pad bed with soft transition air-whooshes while keeping the deliberate `-0.85 s` silence beat before *"One more thing."*
- Strictly preserved Permanent Rule 1: **zero video footer** in `y: 980..1080` across every scene.

## Visual & Automated Checks
- `hyperframes check --json`: **PASS (`ok: true`)** — `lint: 0 err / 0 warn`, `runtime: 0 err / 0 warn`, `layout: 0 err / 0 warn`, `contrast: 0 err / 0 warn`, `audio: 0 err / 0 warn`, `craft: 0 err / 13 optional micro-label warnings`.
- Visual inspection of all 11 midpoint preview PNGs (`scene_00_cold.png` .. `scene_10_closing.png`):
  - Fixed P1 clipped glow edges across `01-thesis` and `03-spid3r`..`08-web` by converting `.rv-glow` / `.th-glow` to full-frame `inset: 0` radial gradients.
  - Fixed P1 tight ring text padding in `04-yamos` (`PROTECTED` inside expanded 248px shield ring).
  - Fixed P1 dashed Bezier alignment in `08-web` (`ONE SIMPLE SITE` -> `PART 1`).
  - Removed `letterSpacing` reflow tweens in `00-cold` and `10-closing` and eliminated overlapping pulse tweens in `02-six` and `09-one`.
- Render performance: **1m 47.8s** using 6 parallel hardware-GPU workers (down from ~10–12 minutes in the legacy renderer).
- Decoded MP4 spot-check frames (`t=46s`, `t=212s`): visually sharp, identical to preview PNGs, zero artifacts or footer bleed.
- Python QC suite (`framework/tests/run_tests.py --release ...`): **17 passed, 0 failed, 0 skipped** (`8.938s`).

## Warnings Kept On Purpose
- `craft / text_below_floor` (13 warnings): small `12–20px` uppercase `JetBrains Mono` architectural micro-labels (role kickers, diagram sub-annotations) are intentional keynote hierarchy elements supporting 28–118px primary display/body text.

## Audio Measurement (Post-Render)
Measured programmatically via `hyperframes audio --json` and `ffmpeg volumedetect` (not listened to by ear):
- Format: `48000 Hz`, `2` channels (stereo), `250.0 s`
- Integrated loudness: `-19.1 LUFS` (short-term max `-17.4 LUFS`)
- Mean / max volume (`volumedetect`): `-23.9 dB` / `-5.7 dB`
- Sample peak / true peak: `-5.7 dB` / `-5.7 dBTP`
- Clipping: `0` events; warnings: `[]`
- First onset: `1.444 s`; tail end: `249.712 s` (`1148` detected onset events)
