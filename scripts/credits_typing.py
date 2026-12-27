#!/usr/bin/env python3
"""M6: the credits typed on the Volunteer's teletype, timed to the credits music, and the typing's sound (a mock-up;
human interventions 69, after the planning chat's message 30).

1. The schedule (config/credits.json "typing"; the words in config/cards.json "credits_typed"; the music's beats and
   last chord in timing/credits_music.json): each beat split into four sixteenths; one character a sixteenth, spaces
   included; after a line, the carriage returns over "return" sixteenths and the next line starts on the next beat; a
   blank line is one more line feed, a beat. No line is typed through the music's rest ("hold"): the next one
   starts as the music comes back. The last line is typed
   so that its last character lands on the last chord; the beats left before it are shared out at the blank lines, one at
   a time from the first. The bell is a margin bell, as on the real machine (human interventions 74; decisions 62): it
   rings once on a line that reaches the bell's column ("bell_col", eight from the right margin), on that character's
   sixteenth, wherever it falls; shorter lines don't ring (before: one on every line's last character, human
   interventions 70). -> timing/credits_typing.json (times in seconds of the music, which
   starts with shot 57).
2. The sound, made in code like the reel sounds (scripts/sfx_reel.py; its noise burst recipe): for each character a
   struck burst, the type bar on the platen (a lighter one for a space, where nothing strikes); at each return the
   carriage's slide and thunk and the feed's ratchet; at each blank line the ratchet alone; the motor's hum from the
   first character to a second after the last; and the bell, tuned to the last chord's root (its strongest pitch class
   in a chromagram of the chord's first half second). Each strike varies a little (seed config/seeds.json "sfx", the
   first). A small room, drier than the reel sounds' hall: the teletype is near.
   -> audio/sfx/teletype_typing.wav (48 kHz mono, 24-bit, the music's length plus 2 s, aligned to it), and
   audio/credits/credits_mockup.wav: the music's mono and the typing together, for the mock-up.
Usage: .venv/bin/python -I scripts/credits_typing.py      (CPU, seconds)
"""
import json
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf
from scipy import signal

ROOT = Path(__file__).resolve().parents[1]
SR = 48000
CFG = json.load(open(ROOT / "config/credits.json"))
LINES = json.load(open(ROOT / "config/cards.json"))["credits_typed"]["lines"]
MUSIC = json.load(open(ROOT / "timing/credits_music.json"))
SEED = json.load(open(ROOT / "config/seeds.json"))["sfx"][0]


def sixteenths(beats, until):
    """The beats split in four, carried on at the median beat past the last one."""
    b = list(beats)
    step = float(np.median(np.diff(b)))
    while b[-1] < until + 1:
        b.append(b[-1] + step)
    return np.array([b[i] + k * (b[i + 1] - b[i]) / 4 for i in range(len(b) - 1) for k in range(4)])


def schedule(extra):
    """Events from the start, with extra[k] more beats at the k-th blank line; returns (events, next free sixteenth)."""
    ty = CFG["typing"]
    g = GRID
    i = int(np.flatnonzero(g >= CFG["start"] - 1e-6)[0])
    i += (-i) % 4  # on a beat
    ev, row, blank = [], 0, 0
    for n, text in enumerate(LINES[:-1]):
        if not text:
            ev.append({"t": g[i], "kind": "lf", "row": row})
            row += 1
            i += 4 * (1 + extra[blank])
            blank += 1
            continue
        span = len(text) + ty["return"]
        h0, h1 = ty["hold"]
        if g[i] < h1 and g[i + span] > h0:
            i = int(np.flatnonzero(g >= h1 - 0.02)[0])  # with the music coming back, wherever the tracker's beat falls
        for c, ch in enumerate(text):
            ev.append({"t": g[i + c], "kind": "char" if ch != " " else "space", "row": row, "col": c, "ch": ch})
        if len(text) >= ty["bell_col"]:  # the margin bell (human interventions 74)
            ev.append({"t": g[i + ty["bell_col"] - 1], "kind": "bell", "row": row, "col": ty["bell_col"] - 1})
        ev.append({"t": g[i + len(text)], "kind": "cr", "row": row, "from_col": len(text),
                   "dur": g[i + span] - g[i + len(text)]})
        row += 1
        i += span
        i += (-i) % 4
    return ev, i, row


def plan():
    last = LINES[-1]
    chord = MUSIC["last_chord_s"]
    j = int(np.argmin(np.abs(GRID - chord)))  # the last character's sixteenth
    start_last = j - (len(last) - 1)
    nblank = sum(1 for t in LINES[:-1] if not t)
    extra = [0] * nblank
    ev, free, row = schedule(extra)
    assert free <= start_last, f"the credits run {free - start_last} sixteenths too long"
    k = 0
    while nblank:
        trial = extra.copy()
        trial[k % nblank] += 1
        e2, f2, _ = schedule(trial)
        if f2 > start_last:
            break
        extra, ev, free = trial, e2, f2
        k += 1
    for c, ch in enumerate(last):
        t = GRID[start_last + c] if c < len(last) - 1 else chord
        ev.append({"t": t, "kind": "char" if ch != " " else "space", "row": row, "col": c, "ch": ch})
    bc = CFG["typing"]["bell_col"]
    if len(last) >= bc:
        ev.append({"t": GRID[start_last + bc - 1], "kind": "bell", "row": row, "col": bc - 1})
    ev.sort(key=lambda e: e["t"])  # stable: a bell after the key that moves the carriage to it
    for e in ev:
        for k2 in ("t", "dur"):
            if k2 in e:
                e[k2] = round(float(e[k2]), 4)
    return ev, extra, (start_last - free) / 4


# ---- sound ----
RNG = np.random.default_rng(SEED)


def shaped_noise(n, lo, hi):
    x = RNG.standard_normal(n)
    sos = signal.butter(2, [lo / (SR / 2), min(hi, SR / 2 - 100) / (SR / 2)], btype="band", output="sos")
    return signal.sosfilt(sos, x)


def env(n, attack, decay):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(attack, 1e-4)) * np.exp(-t / decay)


def strike(space=False):
    """The type bar's blow on the platen and the cycle's clatter: a sharp noise click, a short woody body, a ring."""
    n = int(0.12 * SR)
    v = 10 ** (RNG.normal(0, 1.2) / 20)
    click = shaped_noise(n, 2500, 9000) * env(n, 0.0004, 0.004 * RNG.uniform(0.8, 1.2))
    body = shaped_noise(n, 300, 1800) * env(n, 0.001, 0.016 * RNG.uniform(0.8, 1.25))
    t = np.arange(n) / SR
    f = RNG.uniform(2300, 2600)
    ring = np.sin(2 * np.pi * f * t) * env(n, 0.0005, 0.012) * 0.25
    clatter = shaped_noise(n, 800, 5000) * env(n, 0.002, 0.03) * 0.25  # the selector and the cams turning
    x = (clatter + 0.5 * body) if space else (0.6 * click + body + ring + clatter)
    return v * x / (np.abs(x).max() + 1e-9)


def carriage(dur):
    """The carriage running back (a falling rattle), its thunk against the stop, and the feed's two ratchet clicks."""
    n = int((dur + 0.25) * SR)
    x = np.zeros(n)
    slide = int(dur * 0.8 * SR)
    t = np.arange(slide) / SR
    rate = np.linspace(90, 40, slide)  # rattle grains a second, slowing
    phase = np.cumsum(rate / SR)
    grains = (np.diff(np.floor(phase), prepend=0) > 0).astype(float)
    rattle = signal.lfilter([1], [1, -0.6], grains) * shaped_noise(slide, 600, 4000)
    x[:slide] += 0.35 * rattle * np.linspace(0.6, 1, slide)
    th = int(0.2 * SR)
    thunk = shaped_noise(th, 60, 700) * env(th, 0.001, 0.04) + 0.5 * np.sin(2 * np.pi * 95 * np.arange(th) / SR) * env(th, 0.001, 0.05)
    x[slide:slide + th] += thunk / np.abs(thunk).max()
    for k, off in enumerate((0.02, 0.07)):
        a = slide + int(off * SR)
        c = shaped_noise(int(0.03 * SR), 1500, 7000) * env(int(0.03 * SR), 0.0003, 0.005)
        x[a:a + len(c)] += 0.5 * c / np.abs(c).max()
    return x / (np.abs(x).max() + 1e-9)


def ratchet():
    n = int(0.12 * SR)
    x = np.zeros(n)
    for off in (0.0, 0.05):
        a = int(off * SR)
        c = shaped_noise(int(0.03 * SR), 1500, 7000) * env(int(0.03 * SR), 0.0003, 0.006)
        x[a:a + len(c)] += c / np.abs(c).max()
    return x / np.abs(x).max()


def bell(f0):
    """A small desk bell, struck once: inharmonic partials, the higher dying faster."""
    n = int(2.6 * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for ratio, amp, dec in ((1.0, 1.0, 1.1), (2.76, 0.45, 0.45), (5.40, 0.22, 0.22), (8.93, 0.12, 0.12)):
        x += amp * np.sin(2 * np.pi * f0 * ratio * t + RNG.uniform(0, 6.28)) * np.exp(-t / dec)
    x += shaped_noise(n, 3000, 9000) * env(n, 0.0002, 0.003) * 0.6  # the clapper's tick
    return x / np.abs(x).max()


def motor(n):
    t = np.arange(n) / SR
    f = 29.5  # a 1,770 rpm synchronous motor's hum and its harmonics, and the gears' whine
    x = sum(a * np.sin(2 * np.pi * f * h * t) for h, a in ((2, 1.0), (4, 0.5), (6, 0.25), (8, 0.12)))
    x += 0.4 * shaped_noise(n, 200, 2500)
    x *= 1 + 0.05 * np.sin(2 * np.pi * 0.7 * t)
    return x / np.abs(x).max()


def room(x):
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    ir = RNG.standard_normal(n) * np.exp(-t / 0.07)
    ir = signal.sosfilt(signal.butter(2, 5000 / (SR / 2), output="sos"), ir)
    wet = signal.fftconvolve(x, ir)[:len(x)]
    wet *= np.sqrt((x ** 2).sum() / ((wet ** 2).sum() + 1e-12))
    return 0.8 * x + 0.3 * wet


def chord_root():
    y, sr = sf.read(str(ROOT / MUSIC["mono"]), dtype="float64")
    a = int(MUSIC["last_chord_s"] * sr)
    c = librosa.feature.chroma_stft(y=y[a:a + sr // 2], sr=sr, n_fft=8192, hop_length=2048).mean(1)
    pc = int(np.argmax(c))  # 0 = C
    return pc, 440 * 2 ** ((pc - 9) / 12) * 4  # two octaves above A440's octave: around 1 to 2 kHz


def main():
    global GRID
    GRID = sixteenths(MUSIC["beats"], MUSIC["duration_s"])
    ev, extra, idle = plan()
    pc, f0 = chord_root()
    names = "C C# D D# E F F# G G# A A# B".split()
    rec = {"_doc": "Written by scripts/credits_typing.py from config/credits.json, config/cards.json \"credits_typed\" and "
                   "timing/credits_music.json. Seconds of the credits music (shot 57's start = 0). kind: char, space, cr "
                   "(the carriage's return and the line feed, over dur), lf (a blank line's feed), bell. row: the line on "
                   "the page, blank lines counted.",
           "lines": LINES, "start": CFG["start"], "extra_beats_at_blanks": extra, "idle_beats_before_last": idle,
           "bell_hz": round(f0, 1), "chord_root": names[pc], "events": ev}
    (ROOT / "timing/credits_typing.json").write_text(json.dumps(rec, indent=1) + "\n")

    snd = CFG["sound"]
    n = int((MUSIC["duration_s"] + 2) * SR)
    x = np.zeros(n)

    def put(y, t, gain_db):
        a = int(round(t * SR))
        y = y[:max(0, n - a)] * 10 ** (gain_db / 20)
        x[a:a + len(y)] += y

    for e in ev:
        if e["kind"] in ("char", "space"):
            put(strike(e["kind"] == "space"), e["t"], snd["space_db" if e["kind"] == "space" else "strike_db"])
        elif e["kind"] == "cr":
            put(carriage(e["dur"]), e["t"] + 0.03, snd["return_db"])
        elif e["kind"] == "lf":
            put(ratchet(), e["t"], snd["return_db"] - 4)
        elif e["kind"] == "bell":
            put(bell(f0), e["t"], snd["bell_db"])
    first, last = ev[0]["t"] - 0.25, ev[-1]["t"] + 1.0
    a, b = int(first * SR), int(last * SR)
    m = motor(b - a + int(0.8 * SR))
    ramp = np.minimum(1, np.arange(len(m)) / (0.3 * SR)) * np.minimum(1, (len(m) - np.arange(len(m))) / (0.8 * SR))
    put(m * ramp, first, snd["motor_db"])
    x = room(x)
    out = ROOT / "audio/sfx/teletype_typing.wav"
    sf.write(str(out), x, SR, subtype="PCM_24")
    music, _ = sf.read(str(ROOT / MUSIC["mono"]), dtype="float64")
    mix = np.zeros(n)
    mix[:len(music)] += music * 10 ** (snd["music_db"] / 20)
    mix += x
    sf.write(str(ROOT / "audio/credits/credits_mockup.wav"), mix, SR, subtype="PCM_24")
    chars = sum(1 for e in ev if e["kind"] in ("char", "space"))
    bells = [e["t"] for e in ev if e["kind"] == "bell"]
    print(json.dumps({"events": len(ev), "characters": chars, "first": ev[0]["t"], "last": ev[-1]["t"], "bells": bells,
                      "extra_beats_at_blanks": extra, "idle_beats_before_last": idle, "chord_root": names[pc],
                      "bell_hz": round(f0, 1), "peak_mix_dbfs": round(20 * np.log10(np.abs(mix).max()), 2)}))


if __name__ == "__main__":
    main()
