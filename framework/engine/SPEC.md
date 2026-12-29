# SPEC.md — SIX. ONE FOUNDATION. (HyperFrames Keynote Edition)

**Film:** `SIX. ONE FOUNDATION.` — ANSNEW TECH. / YamOS Ecosystem Launch Film (2 January 2027)
**Format:** 1920 × 1080, 30 fps, 250.0 s (7500 frames), 11 scenes, H.264 (`yuv420p`) + AAC 48 kHz stereo
**Engine:** HyperFrames (`index.html` + 11 modular `<template>` sub-compositions in `compositions/`)

## 1. Non-Negotiable Rules
- **ZERO FOOTER (Permanent Rule 1):** `y: 980..1080` is pure `#000000` in every frame of every scene. No counters, progress bars, hairlines, branding, URLs, or fine print.
- **Plain-Language Copy (Rule 2):** Exact 11 voiceover lines and 6 product taglines from `text_notes/current_video_text.md`. Zero banned technical terms, version numbers, benchmarks, or named product comparisons.
- **Official Unmodified Logos:** All 6 logos (`spid3r.png`, `yamos.png`, `ysbase.png`, `ansnew.png`, `yconnect.png`, `web.svg`) displayed inside identical white rounded-square badges (`border-radius: 20%`).
- **Voiceover:** `en-US-AndrewNeural`, rate `+2%`, pitch `-2Hz`, no pitch-shift stretch, deliberate silence beat (`-0.85 s`) before Scene 09 (`one`).

## 2. Visual System (Tokens)
- Ground: `#000000` with subtle center-masked architectural grid (`rgba(255,255,255,0.032)`), zero horizontal banding.
- Ink: `#F5F5F7` (primary), `#C4C4CE` (secondary), `#8E8E9A` (muted label, AA+ contrast on black).
- Fonts (HyperFrames bundled): `Inter` (300/400/500/600/700) for display/body; `JetBrains Mono` (400/500) for uppercase roles and micro-labels.
- Product accents: Spid3r `#A78BFA`, YamOS `#FF5A4E`, YSBASE `#2DD4BF`, ANSNEW IDE `#38BDF8`, YConnect `#FF8A75`, Spid3rWeb `#C084FC`.
- Safe layout: `140px` left/right gutters (`x: 140..1780`), content bottom capped at `y <= 925`.

## 3. Scene Map (250.0 s Exact)
| # | File | ID | Start | Dur | Lead | Signature Visual |
|---|------|----|-------|-----|------|------------------|
| 00 | `compositions/00-cold.html` | `cold` | 0 | 16s | 1.2s | Horizon line draw + caret, 24-tick countdown collapsing to luminous node, hero title reveal, 6 accent dots |
| 01 | `compositions/01-thesis.html` | `thesis` | 16 | 20s | 1.0s | Staggered thesis headlines, "Rented Ground" lock card vs. illuminated 3D 6-layer glass stack + light sweep |
| 02 | `compositions/02-six.html` | `six` | 36 | 16s | 1.0s | Hero 3D isometric 6-layer foundation stack with rising axis pulse + 6 official logo badges + focus transition to Spid3r |
| 03 | `compositions/03-spid3r.html` | `spid3r` | 52 | 24s | 1.0s | Source idea card branching via animated dashed SVG Bezier paths & glowing packets to 4 destination cards |
| 04 | `compositions/04-yamos.html` | `yamos` | 76 | 26s | 1.0s | 4 architectural glass strata with glowing capability node graph on protection layer + rotating orbital shield ring |
| 05 | `compositions/05-ysbase.html` | `ysbase` | 102 | 28s | 1.0s | Animated quick-answer columns, live transfer stream to 3 durable record bars, FAST/SAFE/BOTH active pill cycle |
| 06 | `compositions/06-ide.html` | `ide` | 130 | 24s | 1.0s | 5 project starter cards morphing focus into clean glass workbench window with live typing cursor & local privacy pill |
| 07 | `compositions/07-yconnect.html` | `yconnect` | 154 | 22s | 1.0s | Private network dashed boundary linking PC & phone with dual curved packet streams, dissolving crossed-out cloud, permission pills |
| 08 | `compositions/08-web.html` | `web` | 176 | 22s | 1.0s | 5 nested translucent growth frames + one-site-to-growing-parts Bezier fan + 3 plain value callouts |
| 09 | `compositions/09-one.html` | `one` | 198 | 30s | 2.1s | Silence beat -> "One more thing." -> Full 3D 6-layer stack igniting bottom-to-top with traveling core pulse, callout cards, stack compression |
| 10 | `compositions/10-closing.html` | `closing` | 228 | 22s | 1.0s | All 6 official white badges aligned above crisp luminous hero title, event date, and open-foundation promise |

## 4. BANNED by Default
- Any bottom footer bar, progress indicator, slide counter, hairline, or URL.
- Flat rectangular radial glow fill boxes that cause horizontal banding on `#000000`.
- Banned technical terms or named competitor comparisons (`quality_rules.json`).
- Generic identical fade+slide-up on every title; frozen static stretches > 3 s.
- `gsap.from()` inside sub-compositions (use `gsap.fromTo()` for seek-safe determinism).
