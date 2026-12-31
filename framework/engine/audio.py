#!/usr/bin/env python3
"""Narration (with exact WordBoundary timestamps) + stereo keynote score for
'SPID3R ECOSYSTEM' (5:30 / 330s, Happy New Year 2027 Edition).
Natural en-US-AndrewNeural voice, no pitch-shift time stretch.
Emits: audio/final.wav, assets/audio/final.wav, audio/word_timings.json,
       timings.js (with word timings), env.js, transcript.txt.
"""
import asyncio, os, sys, json, shutil, subprocess, wave
import numpy as np
import edge_tts

ROOT = os.path.dirname(os.path.abspath(__file__))
AUD = os.path.join(ROOT, "audio")
HF_AUD = os.path.join(ROOT, "assets", "audio")
os.makedirs(AUD, exist_ok=True)
os.makedirs(HF_AUD, exist_ok=True)

LEGACY_FF = r"C:/Users/needyamin/AppData/Local/Media Downloader/ffmpeg/ffmpeg.exe"
FF = shutil.which("ffmpeg") or (LEGACY_FF if os.path.exists(LEGACY_FF) else "ffmpeg")
SR, FPS = 48000, 30
VOICE = "en-US-AndrewNeural"
RATE = "+2%"
PITCH = "-2Hz"

SCENES = [
    {"id":"opening",     "dur":18, "lead":1.0, "chapter":"00 / YAMOS RELEASE",
     "text":"Today, January second, twenty twenty seven, we are releasing YamOS — the capstone of a journey that began with one frustration in twenty twenty, and grew into one complete ecosystem built to last."},
    {"id":"origin2020",  "dur":26, "lead":1.0, "chapter":"01 / 2020 - DEPENDENCIES",
     "text":"It all started in twenty twenty, when we began learning web programming. Countless frameworks, tools, and external dependencies powered every project. Over time, many became deprecated or abandoned, causing software to break, crash, or stop working unexpectedly — leaving developers with little control over the foundation they relied on."},
    {"id":"turning2024", "dur":28, "lead":1.0, "chapter":"02 / 2024 - TURNING POINT",
     "text":"In twenty twenty four, we started an operating system project to learn from scratch, while new intelligent assistants gave us fresh confidence. Yet building a system exposed the exact same trap — every language fit one corner, demanding more tools, runtimes, and dependencies. That was the turning point. Instead of adapting to limits, we designed our own language: Spid3r."},
    {"id":"spid3r",      "dur":26, "lead":1.0, "chapter":"03 / SPID3R",
     "text":"Spid3r unites one clear language with four execution engines: an interpreter, a fast bytecode engine, standalone native programs, and a browser target. Switch engines while keeping the exact same code. With zero core dependencies, a rich built-in library, and a compiler that builds itself, Spid3r forms the independent foundation beneath everything we ship."},
    {"id":"yamos",       "dur":34, "lead":1.0, "chapter":"04 / YAMOS RELEASE",
     "text":"And today, our headline release — January second, twenty twenty seven: YamOS. A clean-slate headless server operating system designed to run on ground you truly own. On top of a minimal pure-integer core, its key kernel subsystems, system services, and command-line tools are built with Spid3r. It ships with a guided six-step installer, encrypted storage by default, strong isolation, and reliable recovery — ready for real server work without bloat."},
    {"id":"ysbase",      "dur":30, "lead":1.0, "chapter":"05 / YSBASE",
     "text":"Every server needs a dependable home for its data, so YamOS pairs directly with YSBASE — our unified database engine written in Spid3r with zero external runtime dependencies. Instead of splitting your work across separate systems, YSBASE combines fast temporary answers, power-safe long-term records, and compressed analytics inside one single binary. It even includes a visual control panel and a built-in browser manager so anyone can run, inspect, and trust their data effortlessly."},
    {"id":"web",         "dur":26, "lead":1.0, "chapter":"06 / SPID3RWEB",
     "text":"For building on the web, we created Spid3rWeb — a full-stack framework written in Spid3r with zero external dependencies. Routing, data models, validation, sessions, views, and live links all come built in. Five layered entrypoints let you start with a tiny service and grow into a complete platform without ever starting over."},
    {"id":"studio",      "dur":24, "lead":1.0, "chapter":"07 / SPID3R STUDIO",
     "text":"Next came Spid3r Studio, a cross-platform application builder written in Spid3r. From one codebase, you build interfaces for web, desktop, and mobile devices across six platforms, complete with a visual control panel and offline-first launch. Every built app carries zero extra runtime dependencies, so what you ship today stays dependable tomorrow."},
    {"id":"ide",         "dur":26, "lead":1.0, "chapter":"08 / ANSNEW IDE",
     "text":"To bring daily work under one roof, we created ANSNEW IDE — a dedicated workbench for Spid3r, Spid3r Studio, and Spid3rWeb. A five-mode wizard launches mobile, desktop, web, or full ecosystem projects in seconds. Live previews, a multi-engine runner, verified offline updates, local folder picking, and a private local assistant run right on your own computer."},
    {"id":"yconnect",    "dur":26, "lead":1.0, "chapter":"09 / YCONNECT",
     "text":"We also wanted our computer and phone to work together with zero cloud relay. YConnect is built in Spid3r and links your devices directly over your own local network. Transfer files with resume, use remote control, view your screen with sound and consent, or trigger cancelable power actions with strict per-device permissions."},
    {"id":"ecosystem",   "dur":28, "lead":1.8, "chapter":"10 / ONE ECOSYSTEM",
     "text":"Together, all seven projects make the YamOS release more than an operating system. YSBASE holds your data. Spid3r powers the language. Spid3rWeb publishes online. Spid3r Studio reaches every screen. ANSNEW IDE guides every build. YConnect links your devices. And YamOS runs the entire foundation — cutting external dependencies so you stand on ground you own."},
    {"id":"vision",      "dur":20, "lead":1.0, "chapter":"11 / THE VISION",
     "text":"Our vision is simple: build an ecosystem developers can rely on, where software continues to work long after trends fade, regardless of whether its original creators move on or stop maintaining it."},
    {"id":"download",    "dur":28, "lead":1.0, "chapter":"12 / DOWNLOAD",
     "text":"It is live today. Download YamOS and the full ecosystem from GitHub Releases — with Spid3r, YSBASE, and YConnect also packaged for the Microsoft Store. Start with YamOS, then explore Spid3r, YSBASE, Spid3rWeb, Spid3r Studio, ANSNEW IDE, and YConnect — complete with installers, source code, and verified release downloads."},
    {"id":"closing",     "dur":20, "lead":1.0, "chapter":"13 / 2 JAN 2027 & HAPPY NEW YEAR",
     "text":"This is the beginning of something new. Welcome to YamOS and the Spid3r ecosystem — available today, January second, twenty twenty seven. And Happy New Year twenty twenty seven!"},
]

async def synth_line(text, mp3_path, lead):
    comm = edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH, boundary="WordBoundary")
    words = []
    with open(mp3_path, "wb") as fh:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                fh.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                words.append({
                    "t": round(lead + chunk["offset"] / 1e7, 3),
                    "d": round(chunk["duration"] / 1e7, 3),
                    "w": chunk["text"],
                })
    return words

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, check=True)

def wav_read(path):
    with wave.open(path, 'rb') as w:
        ch, sw, sr, nf = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        raw = w.readframes(nf)
    a = np.frombuffer(raw, dtype='<i2').astype(np.float32) / 32768.0 if sw == 2 else np.frombuffer(raw, dtype=np.float32)
    if ch > 1:
        a = a.reshape(-1, ch).mean(axis=1)
    if sr != SR:
        a = np.interp(np.arange(len(a) * SR / sr), np.arange(len(a)), a).astype(np.float32)
    return a

def write_wav_stereo(path, left, right):
    with wave.open(path, 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        l_pcm = (np.clip(left, -1.0, 1.0) * 32767.0).astype('<i2')
        r_pcm = (np.clip(right, -1.0, 1.0) * 32767.0).astype('<i2')
        w.writeframes(np.column_stack([l_pcm, r_pcm]).ravel().tobytes())

cursor = 0.0
audio_lines = []
word_map = {}
print("[1/4] Generating narration + WordBoundary sync map...")
for i, s in enumerate(SCENES):
    s["start"] = round(cursor, 3)
    s["end"] = round(cursor + s["dur"], 3)
    mp3 = os.path.join(AUD, f"line_{i:02d}.mp3")
    wav = os.path.join(AUD, f"line_{i:02d}.wav")
    wjson = os.path.join(AUD, f"line_{i:02d}.words.json")
    if not os.path.exists(mp3) or not os.path.exists(wjson):
        words = asyncio.run(synth_line(s["text"], mp3, s["lead"]))
        with open(wjson, "w", encoding="utf-8") as wf:
            json.dump(words, wf, ensure_ascii=False)
    else:
        with open(wjson, "r", encoding="utf-8") as wf:
            words = json.load(wf)
    word_map[s["id"]] = words
    run([FF, "-y", "-loglevel", "error", "-i", mp3, "-ar", str(SR), "-ac", "1", wav])
    a = wav_read(wav)
    f = min(480, len(a) // 8)
    a[:f] *= np.linspace(0, 1, f)
    a[-f:] *= np.linspace(1, 0, f)
    st = s["start"] + s["lead"]
    audio_lines.append((st, a))
    overflow = "  *** OVERFLOW ***" if (st + len(a) / SR) > s["end"] else ""
    print(f"  {i:02d} {s['id']:12s} scene {s['start']:6.2f}-{s['end']:6.2f}  speech {st:6.2f}-{st+len(a)/SR:6.2f}  dur={len(a)/SR:5.2f}s  words={len(words):2d}{overflow}")
    cursor += s["dur"]

with open(os.path.join(AUD, "word_timings.json"), "w", encoding="utf-8") as f:
    json.dump(word_map, f, ensure_ascii=False, indent=2)

DUR = round(cursor, 3)
N = int(round(DUR * SR))
TOTAL_FRAMES = int(round(DUR * FPS))
narr = np.zeros(N, dtype=np.float32)
for st, a in audio_lines:
    s0 = int(round(st * SR))
    e0 = min(N, s0 + len(a))
    narr[s0:e0] += a[:e0 - s0] * 0.98

print("[2/4] Synthesizing studio-polished stereo keynote score + subtle transitions...")
rng = np.random.default_rng(20270101)
mus_l = np.zeros(N, dtype=np.float32)
mus_r = np.zeros(N, dtype=np.float32)

def add_lr(start, sig_l, sig_r=None, gain=1.0):
    if sig_r is None:
        sig_r = sig_l
    s0 = int(round(start * SR))
    e0 = min(N, s0 + len(sig_l))
    if s0 >= 0 and s0 < N and e0 > s0:
        mus_l[s0:e0] += sig_l[:e0 - s0] * gain
        mus_r[s0:e0] += sig_r[:e0 - s0] * gain

def stereo_pad(freqs, dur=4.3):
    L = int(dur * SR)
    t = np.arange(L, dtype=np.float32) / SR
    sl = np.zeros(L, dtype=np.float32)
    sr_ = np.zeros(L, dtype=np.float32)
    for k, f in enumerate(freqs):
        sl += np.sin(2 * np.pi * f * 0.9991 * t + k * 0.4) * 0.21 + np.sin(2 * np.pi * f * 2.0 * t) * 0.035
        sr_ += np.sin(2 * np.pi * f * 1.0009 * t + k * 0.7) * 0.21 + np.sin(2 * np.pi * f * 2.0 * t + 0.3) * 0.035
    env = np.minimum(1.0, t / 0.95) * np.minimum(1.0, (dur - t) / 1.05)
    env = env * env * (3.0 - 2.0 * env)
    return sl * env * 0.135, sr_ * env * 0.135

def bell(freq, dur=1.4, pan=0.0):
    L = int(dur * SR)
    t = np.arange(L, dtype=np.float32) / SR
    s = (np.sin(2 * np.pi * freq * t)
         + 0.22 * np.sin(2 * np.pi * freq * 2 * t) * np.exp(-t * 1.2)
         + 0.07 * np.sin(2 * np.pi * freq * 3 * t) * np.exp(-t * 2.4))
    env = np.exp(-t * 3.1) * np.minimum(1.0, t * 140.0)
    mono = s * env * 0.062
    lg = np.cos((pan + 1.0) * np.pi * 0.25)
    rg = np.sin((pan + 1.0) * np.pi * 0.25)
    return mono * lg, mono * rg

def sub_pulse(strength=1.0):
    L = int(0.55 * SR)
    t = np.arange(L, dtype=np.float32) / SR
    f = 42.0 + 54.0 * np.exp(-t * 18.0)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7.5) * np.minimum(1.0, t * 220.0) * 0.13 * strength
    return s, s

def soft_air_whoosh(dur=0.65, gain=0.04):
    L = int(dur * SR)
    n = rng.standard_normal(L).astype(np.float32)
    k = 120
    ker = np.ones(k, dtype=np.float32) / k
    n = np.convolve(n, ker, mode='same')
    n = np.convolve(n, ker, mode='same')
    t = np.arange(L, dtype=np.float32) / SR
    env = np.sin(np.pi * np.clip(t / dur, 0.0, 1.0)) ** 2.2
    w = n * env * (gain / (np.max(np.abs(n)) + 1e-6))
    return w * np.linspace(0.65, 1.1, L), w * np.linspace(1.1, 0.65, L)

prog = [[130.81, 196.00, 261.63, 329.63],
        [110.00, 164.81, 220.00, 261.63],
        [174.61, 220.00, 261.63, 349.23],
        [146.83, 220.00, 293.66, 349.23]]
bar = 3.8
i = 0
while i * bar < DUR:
    bt = i * bar
    pl, pr = stereo_pad(prog[i % 4], bar + 0.65)
    add_lr(bt, pl, pr, 0.90)
    for k in range(4):
        st = bt + k * bar / 4
        if st >= DUR:
            break
        pan = -0.35 if (k % 2 == 0) else 0.35
        bl, br = bell(prog[i % 4][(i + k) % 4] * 2, 1.35, pan=pan)
        add_lr(st, bl, br, 0.44)
        if k == 0:
            sl, sr_ = sub_pulse(0.60)
            add_lr(st, sl, sr_, 1.0)
    i += 1

# Soft transition air-whooshes (skip before 'ecosystem' for deliberate silence!)
for idx in (1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13):
    st = max(0.0, SCENES[idx]["start"] - 0.25)
    wl, wr = soft_air_whoosh(0.65, gain=0.055)
    add_lr(st, wl, wr, 1.0)

# Hero chord on each product reveal + download
for idx in (3, 4, 5, 6, 7, 8, 9, 12):
    st = SCENES[idx]["start"] + 0.08
    ch = prog[(idx - 3) % 4]
    for ci, f in enumerate(ch):
        bl, br = bell(f * 2, 2.35, pan=(ci - 1.5) * 0.28)
        add_lr(st, bl, br, 0.50)
    sl, sr_ = sub_pulse(0.95)
    add_lr(st, sl, sr_, 1.0)

# Octave lift on Scene 10 (ecosystem) after silence beat
eco_start = SCENES[10]["start"]
for ci, f in enumerate([261.63, 329.63, 392.00, 523.25]):
    bl, br = bell(f * 2, 3.0, pan=(ci - 1.5) * 0.32)
    add_lr(eco_start + 0.04, bl, br, 0.62)
sl, sr_ = sub_pulse(1.2)
add_lr(eco_start + 0.04, sl, sr_, 1.0)

# Warm celebratory golden chord shimmer on YamOS Release & Happy New Year 2027 finale
cl_start = SCENES[13]["start"]
for ci, f in enumerate([261.63, 329.63, 392.00, 493.88, 523.25, 659.25]):
    bl, br = bell(f, 3.8, pan=(ci - 2.5) * 0.22)
    add_lr(cl_start + 4.4 + ci * 0.14, bl, br, 0.42)
for f in [130.81, 196.00, 261.63, 329.63, 392.00]:
    pl, pr = stereo_pad([f], 19.5)
    add_lr(cl_start + 0.15, pl, pr, 0.36)

# Ducking under narration
duck = np.ones(N, dtype=np.float32)
sm = int(0.16 * SR)
for st, a in audio_lines:
    s0 = max(0, int((st - 0.12) * SR))
    e0 = min(N, int((st + len(a) / SR + 0.20) * SR))
    d = np.ones(e0 - s0, dtype=np.float32) * 0.34
    if len(d) > sm * 2:
        d[:sm] = np.linspace(1.0, 0.34, sm)
        d[-sm:] = np.linspace(0.34, 1.0, sm)
    duck[s0:e0] = np.minimum(duck[s0:e0], d)

# Deliberate hard cut to silence before Scene 09 (ecosystem climax)
s0 = max(0, int((eco_start - 0.85) * SR))
e0 = min(N, int((eco_start + 0.03) * SR))
duck[s0:e0] = 0.0

fade = int(2.2 * SR)
duck[-fade:] *= np.linspace(1.0, 0.0, fade)

mus_l *= duck
mus_r *= duck
mus_l = np.tanh(mus_l * 1.15) * 0.54
mus_r = np.tanh(mus_r * 1.15) * 0.54

mix_l = np.tanh(narr * 0.96 + mus_l * 0.72) * 0.88
mix_r = np.tanh(narr * 0.96 + mus_r * 0.72) * 0.88

peak = max(float(np.max(np.abs(mix_l))), float(np.max(np.abs(mix_r))), 1e-6)
ceiling = 0.87
if peak > ceiling:
    scale = ceiling / peak
    mix_l *= scale
    mix_r *= scale

env_frames, music_frames = [], []
for f in range(TOTAL_FRAMES + 4):
    a0 = int(f / FPS * SR)
    a1 = a0 + int(SR / FPS)
    seg = narr[a0:a1]
    segm = 0.5 * (mus_l[a0:a1] + mus_r[a0:a1])
    env_frames.append(min(1.0, float(np.sqrt(np.mean(seg ** 2))) * 7.0 if len(seg) else 0.0))
    music_frames.append(min(1.0, float(np.sqrt(np.mean(segm ** 2))) * 2.6 if len(segm) else 0.0))

out_wav = os.path.join(AUD, "final.wav")
hf_wav = os.path.join(HF_AUD, "final.wav")
write_wav_stereo(out_wav, mix_l, mix_r)
shutil.copy2(out_wav, hf_wav)

with open(os.path.join(ROOT, "env.js"), "w", encoding="utf-8") as f:
    f.write("window.ENV={speech:" + json.dumps([round(x, 3) for x in env_frames])
            + ",music:" + json.dumps([round(x, 3) for x in music_frames]) + "};\n")
with open(os.path.join(ROOT, "timings.js"), "w", encoding="utf-8") as f:
    f.write("window.TIMINGS=" + json.dumps({
        "duration": DUR, "fps": FPS, "totalFrames": TOTAL_FRAMES,
        "slides": [{"id": s["id"], "chapter": s["chapter"], "start": s["start"], "end": s["end"],
                    "speechStart": round(s["start"] + s["lead"], 3), "text": s["text"],
                    "words": word_map[s["id"]]} for s in SCENES]
    }, ensure_ascii=False, indent=2) + ";\n")
with open(os.path.join(ROOT, "transcript.txt"), "w", encoding="utf-8") as f:
    f.write("YAMOS RELEASE — 2 JANUARY 2027 & Spid3r Ecosystem Film\n")
    f.write(f"Duration: {DUR:.1f}s | Voice: {VOICE}, rate {RATE}, pitch {PITCH} (no pitch-shift stretch)\n\n")
    for s in SCENES:
        m, sec = divmod(s["start"] + s["lead"], 60)
        f.write(f"[{int(m):02d}:{sec:05.2f}] ({s['id']}, {s['dur']}s) {s['text']}\n")

print(f"[3/4] Wrote audio/final.wav, assets/audio/final.wav, word_timings.json, env.js, timings.js, transcript.txt")
print(f"[4/4] Duration {DUR:.2f}s, {TOTAL_FRAMES} frames @ {FPS}fps (peak {20*np.log10(max(float(np.max(np.abs(mix_l))),1e-6)):.2f} dBFS)")
