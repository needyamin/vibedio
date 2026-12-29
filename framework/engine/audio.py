#!/usr/bin/env python3
"""Narration + original restrained keynote score for 'SIX. ONE FOUNDATION.' (4:10).
Natural en-US-AndrewNeural voice, no pitch-shift time stretch.
Emits audio/final.wav, assets/audio/final.wav (for HyperFrames), timings.js, env.js, transcript.txt.
"""
import os, sys, json, shutil, subprocess, wave
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
AUD = os.path.join(ROOT, "audio")
HF_AUD = os.path.join(ROOT, "assets", "audio")
os.makedirs(AUD, exist_ok=True)
os.makedirs(HF_AUD, exist_ok=True)

LEGACY_FF = r"C:/Users/needyamin/AppData/Local/Media Downloader/ffmpeg/ffmpeg.exe"
FF = shutil.which("ffmpeg") or (LEGACY_FF if os.path.exists(LEGACY_FF) else "ffmpeg")
SR, FPS = 48000, 30

SCENES = [
    {"id":"cold",     "dur":16, "lead":1.2, "chapter":"00 / A QUESTION OF GROUND",
     "text":"On the second of January, we are sharing something we have built from the ground up. Six free, open projects. One foundation you can call your own."},
    {"id":"thesis",   "dur":20, "lead":1.0, "chapter":"01 / OWN THE GROUND",
     "text":"Today, most software is built on borrowed ground. You subscribe, you trust someone else's systems, and hope the rules and the price stay the same. What if the whole foundation belonged to the people who use it?"},
    {"id":"six",      "dur":16, "lead":1.0, "chapter":"02 / SIX. ONE FOUNDATION.",
     "text":"Six open projects. Each with one clear job. Together, they make one complete place to create, run, store, connect, and share. Six. One foundation."},
    {"id":"spid3r",   "dur":24, "lead":1.0, "chapter":"03 / REVEAL 01 - SPID3R",
     "text":"First, Spid3r. It is a language — a way to give instructions to a computer. One set of instructions works for websites, everyday tools, and more. It catches common mistakes early, and it can even build itself. We made it so creating software begins with a tool that belongs to everyone who uses it."},
    {"id":"yamos",    "dur":26, "lead":1.0, "chapter":"04 / REVEAL 02 - YAMOS",
     "text":"Software needs somewhere to live. That is YamOS — the operating system that wakes up a computer and looks after everything on it. It gives your work a private, dependable place to run, protects it from the moment the machine starts, and recovers safely when something goes wrong. We made it so your work stands on a foundation you own, not rent."},
    {"id":"ysbase",   "dur":28, "lead":1.0, "chapter":"05 / REVEAL 03 - YSBASE",
     "text":"Every organization has information it cannot afford to lose. YSBASE is where that information lives. It keeps answers close at hand when speed matters, and records safe for the long term — in one place, rather than two separate systems. Even if the power fails, your records stay intact. We made it so your data has one honest home that is fast and dependable."},
    {"id":"ide",      "dur":24, "lead":1.0, "chapter":"06 / REVEAL 04 - ANSNEW IDE",
     "text":"All of it comes together in ANSNEW IDE — one workbench for the whole journey. You start a project, shape it, see it run, and finish it, without juggling separate tools. A helpful assistant runs right on your own computer, so your ideas stay private. We made it so building feels simple."},
    {"id":"yconnect", "dur":22, "lead":1.0, "chapter":"07 / REVEAL 05 - YCONNECT",
     "text":"Your computer and your phone should work together easily. YConnect connects them directly over your own network. Move files, see your screen, control your computer, manage its power — no online service in the middle. You choose what each device may do. We made it so your devices stay yours."},
    {"id":"web",      "dur":22, "lead":1.0, "chapter":"08 / REVEAL 06 - SPID3RWEB",
     "text":"When you are ready to share, Spid3rWeb takes your work to the world. It turns an idea into a website or an online service. Start small, add only what you need, and grow without starting over. We made it so going online is simple, and you pay only for what you use."},
    {"id":"one",      "dur":30, "lead":2.1, "chapter":"09 / ONE MORE THING",
     "text":"One more thing. All six, working together as one. The language gives it shape. The foundation runs it. The memory keeps it. The workbench brings it together. The web shares it with the world. And your devices connect to it. Not six separate tools. One complete foundation, built to be understood, changed, and owned."},
    {"id":"closing",  "dur":22, "lead":1.0, "chapter":"10 / SIX. ONE FOUNDATION.",
     "text":"Six free, open projects. One independent foundation. Built in the open, for anyone who wants software they can truly call their own. January the second, 2027. See you there."},
]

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
print("[1/4] Generating narration...")
for i, s in enumerate(SCENES):
    s["start"] = round(cursor, 3)
    s["end"] = round(cursor + s["dur"], 3)
    mp3 = os.path.join(AUD, f"line_{i:02d}.mp3")
    wav = os.path.join(AUD, f"line_{i:02d}.wav")
    if not os.path.exists(mp3):
        run([sys.executable, "-m", "edge_tts", "--voice", "en-US-AndrewNeural",
             "--rate=+2%", "--pitch=-2Hz", "--text", s["text"], "--write-media", mp3])
    run([FF, "-y", "-loglevel", "error", "-i", mp3, "-ar", str(SR), "-ac", "1", wav])
    a = wav_read(wav)
    f = min(480, len(a) // 8)
    a[:f] *= np.linspace(0, 1, f)
    a[-f:] *= np.linspace(1, 0, f)
    st = s["start"] + s["lead"]
    audio_lines.append((st, a))
    print(f"  {i:02d} {s['id']:10s} scene {s['start']:6.2f}-{s['end']:6.2f}  speech {st:6.2f}-{st+len(a)/SR:6.2f}")
    cursor += s["dur"]

DUR = round(cursor, 3)
N = int(round(DUR * SR))
TOTAL_FRAMES = int(round(DUR * FPS))
narr = np.zeros(N, dtype=np.float32)
for st, a in audio_lines:
    s0 = int(round(st * SR))
    e0 = min(N, s0 + len(a))
    narr[s0:e0] += a[:e0 - s0] * 0.98

print("[2/4] Synthesizing studio-polished stereo keynote score + subtle transitions...")
rng = np.random.default_rng(20270102)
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
        # Gentle stereo detuning for wide cinema warmth without phase cancellation
        sl += np.sin(2 * np.pi * f * 0.9991 * t + k * 0.4) * 0.21 + np.sin(2 * np.pi * f * 2.0 * t) * 0.035
        sr_ += np.sin(2 * np.pi * f * 1.0009 * t + k * 0.7) * 0.21 + np.sin(2 * np.pi * f * 2.0 * t + 0.3) * 0.035
    env = np.minimum(1.0, t / 0.95) * np.minimum(1.0, (dur - t) / 1.05)
    env = env * env * (3.0 - 2.0 * env)  # smoothstep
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
    # Subtle low-passed noise swell for scene seam continuity
    L = int(dur * SR)
    n = rng.standard_normal(L).astype(np.float32)
    # 2-pass moving average lowpass for warm cinematic air
    k = 120
    ker = np.ones(k, dtype=np.float32) / k
    n = np.convolve(n, ker, mode='same')
    n = np.convolve(n, ker, mode='same')
    t = np.arange(L, dtype=np.float32) / SR
    env = np.sin(np.pi * np.clip(t / dur, 0.0, 1.0)) ** 2.2
    w = n * env * (gain / (np.max(np.abs(n)) + 1e-6))
    return w * np.linspace(0.65, 1.1, L), w * np.linspace(1.1, 0.65, L)

# Four-chord warm progression (Cadd9 - Am7 - Fmaj7 - Dm9) + recurring 3-note motif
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

# Soft transition air-whoosh into major act/product transitions (skip before 'one' for deliberate silence!)
for idx in (1, 2, 3, 4, 5, 6, 7, 8, 10):
    st = max(0.0, SCENES[idx]["start"] - 0.25)
    wl, wr = soft_air_whoosh(0.65, gain=0.055)
    add_lr(st, wl, wr, 1.0)

# Hero chord on each product reveal
for idx in (3, 4, 5, 6, 7, 8):
    st = SCENES[idx]["start"] + 0.08
    ch = prog[(idx - 3) % 4]
    for ci, f in enumerate(ch):
        bl, br = bell(f * 2, 2.35, pan=(ci - 1.5) * 0.28)
        add_lr(st, bl, br, 0.50)
    sl, sr_ = sub_pulse(0.95)
    add_lr(st, sl, sr_, 1.0)

# Octave lift on "One more thing" (after silence beat)
one_start = SCENES[9]["start"]
for ci, f in enumerate([261.63, 329.63, 392.00, 523.25]):
    bl, br = bell(f * 2, 3.0, pan=(ci - 1.5) * 0.32)
    add_lr(one_start + 0.04, bl, br, 0.62)
sl, sr_ = sub_pulse(1.2)
add_lr(one_start + 0.04, sl, sr_, 1.0)

# Final resolving chord
for f in [130.81, 196.00, 261.63, 329.63, 392.00]:
    pl, pr = stereo_pad([f], 13.5)
    add_lr(SCENES[10]["start"] + 0.15, pl, pr, 0.34)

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

# Deliberate hard cut to silence before "One more thing"
s0 = max(0, int((one_start - 0.85) * SR))
e0 = min(N, int((one_start + 0.03) * SR))
duck[s0:e0] = 0.0

# Gentle tail fade
fade = int(1.8 * SR)
duck[-fade:] *= np.linspace(1.0, 0.0, fade)

mus_l *= duck
mus_r *= duck
mus_l = np.tanh(mus_l * 1.15) * 0.54
mus_r = np.tanh(mus_r * 1.15) * 0.54

mix_l = np.tanh(narr * 0.96 + mus_l * 0.72) * 0.88
mix_r = np.tanh(narr * 0.96 + mus_r * 0.72) * 0.88

# Safety peak normalize to <= -1.2 dBFS (never clip)
peak = max(float(np.max(np.abs(mix_l))), float(np.max(np.abs(mix_r))), 1e-6)
ceiling = 0.87  # ~ -1.2 dBFS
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
                    "speechStart": round(s["start"] + s["lead"], 3), "text": s["text"]} for s in SCENES]
    }, ensure_ascii=False, indent=2) + ";\n")
with open(os.path.join(ROOT, "transcript.txt"), "w", encoding="utf-8") as f:
    f.write("SIX. ONE FOUNDATION. — 2 January 2027 Launch Film\n")
    f.write(f"Duration: {DUR:.1f}s | Voice: en-US-AndrewNeural, rate +2%, pitch -2Hz (no pitch-shift stretch)\n\n")
    for s in SCENES:
        m, sec = divmod(s["start"] + s["lead"], 60)
        f.write(f"[{int(m):02d}:{sec:05.2f}] ({s['id']}, {s['dur']}s) {s['text']}\n")

print(f"[3/4] Wrote audio/final.wav, assets/audio/final.wav, env.js, timings.js, transcript.txt")
print(f"[4/4] Duration {DUR:.2f}s, {TOTAL_FRAMES} frames @ {FPS}fps (peak {20*np.log10(max(float(np.max(np.abs(mix_l))),1e-6)):.2f} dBFS)")
