# VIDEO — HyperFrames Text-to-Video Production Framework

A reusable, deterministic **HyperFrames** video production framework for the **ANSNEW TECH. / YamOS Ecosystem** launch film, *"SIX. ONE FOUNDATION."* (2 January 2027).

The canonical engine in `framework/engine/` is powered by **HyperFrames (`0.10.81`)**: modular HTML/CSS/SVG + GSAP 3.15 sub-compositions (`compositions/00-cold.html`..`10-closing.html`), CSS 3D isometric glass stacks, live interactive timeline preview (`hyperframes preview`), automated checks (`hyperframes check`), and parallel headless-Chrome MP4 rendering (`hyperframes render`).

---

## 1. Quick Start — Make a Video from Text

1. Open **`text_notes/current_video_text.md`** and edit the 11 voiceover lines and 6 product taglines.
2. Save the file.
3. Run from Git Bash at the workspace root (`C:/Users/needyamin/OneDrive/Desktop/VIDEO`):

```bash
bash framework/scripts/video_from_text.sh
```

Or open the interactive HyperFrames Studio preview in your browser at any time:

```bash
bash framework/scripts/preview_release.sh
```

The automated build pipeline:
- creates a dated release folder `videos/YYYY-MM-DD/HHMM_<slug>/`,
- copies the canonical HyperFrames engine (`index.html`, `compositions/`, `assets/`, `audio.py`, `render.mjs`) into `build/`,
- injects your 11 voiceover lines into `build/audio.py` and 6 product taglines into `build/index.html` (`data-composition-variables`) + `build/compositions/03..08-*.html`,
- generates stereo narration + keynote score (`audio/final.wav` + `assets/audio/final.wav`) + `timings.js` + `env.js` + `transcript.txt`,
- runs `hyperframes check`,
- captures 11 midpoint preview PNGs (`preview/scene_00..scene_10.png`),
- renders the final 1080p MP4 with parallel HyperFrames workers,
- verifies exact spec (`7500` frames, `yuv420p`, AAC `48 kHz` stereo, `+faststart`),
- runs the full Python quality suite (`framework/tests/run_tests.py`) and writes `qc_report.json` + SHA-256 in `manifest.json`.

> **Windows PowerShell tip:** If PowerShell execution policy blocks `.ps1` shims (`hyperframes.ps1`, `npm.ps1`), call `hyperframes.cmd` (or `npm.cmd` / `npx.cmd`). Use Git Bash (`C:\Program Files\Git\bin\bash.exe`) for `.sh` scripts.

---

## 2. Folder Structure

```
VIDEO/
├── README.md                       This guide
├── PROJECT_RULES.md                Permanent rules (no footer, copy, spec, layout)
├── agent.txt                       Detailed AI agent handoff & operational manual
├── text_notes/
│   └── current_video_text.md       Single editable work text note (11 VO + 6 taglines)
├── framework/
│   ├── config/
│   │   ├── video_spec.json         HyperFrames spec, codecs, voice, tool paths, naming
│   │   └── quality_rules.json      No-footer gates (root + compositions), banned copy, spec
│   ├── engine/                     Canonical HyperFrames project (zero caches)
│   │   ├── index.html              Root composition + data-composition-variables + master audio
│   │   ├── hyperframes.json        HyperFrames registry/path config
│   │   ├── package.json            npm scripts (dev / check / render / share)
│   │   ├── SPEC.md                 Visual system tokens & shot sheet
│   │   ├── REVIEW.md               Visual & audio review record
│   │   ├── compositions/           11 modular <template> scenes (00-cold .. 10-closing)
│   │   ├── assets/logos/           6 official unmodified logos (PNG + web.svg)
│   │   ├── assets.js               Legacy base64 logo map (kept for compatibility)
│   │   ├── audio.py                edge_tts narration + stereo keynote score + timings/env
│   │   ├── render.mjs              HyperFrames wrapper (--preview / --review / --render)
│   │   └── build.sh                Release-local HyperFrames build helper
│   ├── scripts/
│   │   ├── video_from_text.sh      One-command build from text_notes/current_video_text.md
│   │   ├── apply_text_note.py      Inject VO + taglines into HyperFrames or legacy builds
│   │   ├── new_release.sh          Scaffold dated videos/YYYY-MM-DD/HHMM_<slug>/
│   │   ├── clean_cache.sh          Clear TTS/chunk/HyperFrames caches inside a release build/
│   │   ├── build_release.sh        Full build + check + preview + render + conform + QC
│   │   ├── preview_release.sh      Launch interactive HyperFrames preview in browser
│   │   └── run_tests.sh            Quality suite wrapper
│   └── tests/
│       ├── run_tests.py            Suite runner + JSON reporting
│       └── checks/                 5 stdlib test modules (structure, no_footer, copy, timings, media)
├── videos/                         Dated releases (videos/YYYY-MM-DD/HHMM_<slug>/)
├── archive/                        Empty placeholder
└── .workbuddy-ai/                  Project data, memory, backups (never delete)
```

---

## 3. Useful Commands

```bash
# Preview interactively in browser (scrub timeline, edit variables)
bash framework/scripts/preview_release.sh

# Fast preview check (audio + hyperframes check + 11 scene PNGs)
bash framework/scripts/build_release.sh <release-dir> --preview-only

# Full release render & QC (default quality: delivery)
bash framework/scripts/build_release.sh <release-dir>

# Resume without regenerating finished audio/previews/MP4
bash framework/scripts/build_release.sh <release-dir> --resume

# Run automated QC suite on latest release
bash framework/scripts/run_tests.sh
```

Direct HyperFrames commands (PowerShell — use `hyperframes.cmd`):

```powershell
hyperframes.cmd check   "videos\YYYY-MM-DD\HHMM_<slug>\build"
hyperframes.cmd snapshot "videos\YYYY-MM-DD\HHMM_<slug>\build" --review
hyperframes.cmd preview "videos\YYYY-MM-DD\HHMM_<slug>\build"
hyperframes.cmd render  "videos\YYYY-MM-DD\HHMM_<slug>\build" --fps 30 --quality delivery -o out.mp4
hyperframes.cmd audio   "videos\YYYY-MM-DD\HHMM_<slug>\<slug>.mp4" --json
```

---

## 4. Production Spec & Permanent Rules

| Item | Value |
|---|---|
| Resolution / fps | 1920×1080, 30 fps |
| Duration / frames | 360.0 s (6:00), 10,800 frames, 14 scenes (`yamos_release_2027` default profile: YamOS headline, dedicated YSBASE slide, latest ANSNEW IDE logo, GitHub Releases, Happy New Year 2027) |
| Concept doc | `text_notes/yamos_release_concept_2027.md` |
| Sync | `edge-tts` `WordBoundary` timestamps (`audio/word_timings.json`, embedded in `timings.js`) |
| Video | H.264 (`libx264`, `yuv420p`, `+faststart`, HyperFrames `delivery` preset) |
| Audio | AAC 192 kbps, 48 kHz stereo |
| Voice | `en-US-AndrewNeural`, rate `+2%`, pitch `-2Hz`, no pitch-shift stretch |
| Footer | **NONE (Permanent Rule 1):** `y: 980..1080` is pure `#000000` on every frame of every scene |
| Copy | Plain language (`text_notes/current_video_text.md`, verbatim founder note in `text_notes/founder_story_note.md`) |
| Logos | 7 official unmodified logos in identical white rounded-square badges (`assets/logos/`) |
