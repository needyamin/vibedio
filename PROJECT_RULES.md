# PROJECT RULES — VIDEO / 2 January 2027 Launch Film

Permanent rules for all video work in `C:/Users/needyamin/OneDrive/Desktop/VIDEO`.
These rules apply to every new render, rebuild, revision, cutdown, and future AI agent session.
For the project overview and step-by-step usage guide, see `README.md` in this folder.

## RULE 1 (PERMANENT, NON-NEGOTIABLE) — NO VIDEO FOOTER OF ANY KIND

The video must have **no footer at all**. Specifically:

- **No slide / slider number** (no `01 / 11`, no page counter, no chapter counter, no progress digits).
- **No progress bar** or timeline strip of any kind.
- **No footer hairline / divider rule** across the bottom of the frame.
- **No footer text** — no "ANSNEW TECH. · 2 JANUARY 2027", no URLs, no social handles, no captions, no credits, no fine print, and no other bottom-bar content whatsoever.
- This applies to **every frame of every scene**, including opening, reveals, and closing.
- Do not reintroduce a footer in future edits, alternative cuts, or rebuilt projects. `footer()` and its call in `window.renderFrame()` are removed permanently from `framework/engine/index.html` (and every release `build/index.html` copy).

Implementation/verification:
- `framework/engine/index.html` and release `build/index.html` must not define or call a `footer()` function (or any equivalent bottom overlay).
- `framework/tests/checks/test_no_footer.py` enforces this automatically on source, all preview scene PNGs, and sampled final MP4 frames; thresholds are in `framework/config/quality_rules.json`.
- Before delivery, run `bash framework/scripts/run_tests.sh --release <release-dir>` and visually check rendered preview frames and final MP4 frames for any bottom-band text, dividers, counters, or progress bars.

## RULE 2 — AUTHORITATIVE CONCEPT & COPY

- Source of truth: the single latest note `text_notes/current_video_text.md` and the exact VO/copy lists in `agent.txt` (Sections 5 & 6).
- Audience: mostly non-technical (business decision-makers, partners, press, everyday users). Describe each of the six projects by what it is, what purpose it serves, what it can do, and why we made it.
- No direct comparison with any named product, company, or platform. Only one overall market contrast: rented/closed software vs. an open foundation you can understand, change, and own.
- No versions, licenses, benchmark numbers, ports, protocols, chip names, memory figures, or architecture terms in narration or on-screen text.
- Keep the six official unmodified logos in identical white rounded-square badges.

## RULE 3 — PRODUCTION SPEC & CACHE GOTCHAS

- Keep 11 scenes, 250.0 s / 7500 frames @ 30 fps, 1920x1080, H.264 CRF 18 + AAC 192 kbps 48 kHz stereo.
- Voice: `en-US-AndrewNeural`, rate `+2%`, pitch `-2Hz`, no pitch-shift time stretch.
- Always delete cached `<release>/build/audio/line_*.mp3`, `line_*.wav`, `final.wav` and `<release>/build/chunks/part_*.mp4`, `list.txt` before regenerating after a copy change (`bash framework/scripts/clean_cache.sh <release-dir>`).
- Never delete `.workbuddy-ai/` or any dated release under `videos/` without explicit user confirmation.

## RULE 4 — PERMANENT DOCUMENTATION

This no-footer rule is duplicated in `agent.txt` (top + Guardrails + QC checklist), `framework/config/quality_rules.json`, `framework/tests/checks/test_no_footer.py`, and `.workbuddy-ai/memory/MEMORY.md` so that any future agent sees it immediately.

## RULE 5 — FRAMEWORK STRUCTURE & DATED VIDEO STORAGE

- Canonical reusable engine: `framework/engine/` (source only, no caches). Config in `framework/config/`, orchestration scripts in `framework/scripts/`, automated quality suite in `framework/tests/`.
- One single authoritative text note lives in `text_notes/current_video_text.md`; project data/backups live in `.workbuddy-ai/` (never delete). `archive/` and `videos/` are empty placeholders.
- Every rendered video is stored in `videos/YYYY-MM-DD/HHMM_<slug>/` with `<slug>.mp4`, `manifest.json`, `qc_report.json`, `preview/`, `reports/`, and a self-contained `build/` workspace. Date/time is 24-hour local time at release creation (or source MP4 mtime for imported releases).
- `text_notes/current_video_text.md` is the single work text note to edit to make a video. Run `bash framework/scripts/video_from_text.sh` to create a new dated release from that note (11 VO lines + 6 product taglines), render it, and run the QC suite.
- Create a new release with `framework/scripts/new_release.sh`, build it with `framework/scripts/build_release.sh`, and validate it with `framework/scripts/run_tests.sh`. Do not modify archived releases; make a new dated release instead.
- On 28 December 2026 (18:05) the user explicitly approved removing all rendered videos, caches, previews, the old prototype, the two root `.miora` pointers, and the approved backup MP4 so that only the work text note + framework remain. A verified recovery copy was placed outside the workspace at `C:/Users/needyamin/AppData/Local/Temp/VIDEO_predelete_backup_20261228_1805/` (442 MB, 753 files; SHA-256 verified). `videos/` and `archive/` are now empty placeholders; regenerate any video with `bash framework/scripts/video_from_text.sh`.
