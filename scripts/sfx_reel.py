"""The film-reel sounds on the bookends (human interventions 22; decisions 31), made in code -> audio/sfx/.

The human: "for the video bookends, add film reel sounds for era-appropriate audio bookends". The agent has no
recordings, so these are made from noise alone, as Chapter One made its post sounds (scripts/sfx_broadband.py, same
author, MIT, read in place; its shape() and struck-burst recipe are copied here): first-order slopes only, nothing
pitched, each sound struck or broken into grains as the machine makes it. Seeds from config/seeds.json "sfx", one a take.

- reel_open (shot 1, under the VIEWER ADVISORY card, and on under the take's first bars): the switch's clack; the motor
  coming up to speed, the intermittent's claw clattering faster until it runs at 24 pulls a second; the film's hiss
  through the gate and the fan's rush, pulsing with the claw. Steady from about 2 s; it fades in the edit
  (config/edl.json) after the take comes in at 5 s.
- reel_close (from 6 s before the cut inside "INSTRUC-" to the end of 56's two seconds of black): the projector fades
  in under the last shouts, so it is already running when the music cuts out, which is the only abrupt thing (human
  interventions 24); then the film's tail runs out of the gate and slaps the take-up reel on every turn, the switch
  goes off and everything runs down, the slaps slowing with it, and the room's tail has died before 57. Version 2
  (archive/m4/sfx_reel_v2/) started at the cut and faded in under the black (human interventions 23).
- Heard from across the room (human interventions 23; decisions 32): every take is put in a small hall (an impulse
  response of decaying noise, its highs dying faster than its lows, seeded from "sfx"), wetter than dry, with its top
  rolled off and its lows thinned. Version 1 (archive/m4/sfx_reel_v1/) was dry, and its closing started on the cut.
Takes: a (a booth projector), b (a lighter, older machine: thinner clatter, more hiss; the human's pick) and c (a heavier
machine: lower, duller, slower run-up and run-down). Each -> audio/sfx/trial/<sound>_<take>.wav (48 kHz mono, 24-bit);
`pick <take>` copies a take to audio/sfx/<sound>.wav. With `audition [takes]`, review/m4/reel_sounds.wav: each take named
(all three by default) alone, then in place in the edit (the sound and the take's first 6 s; the take's last 8 s, under which the
closing fades in, the cut and 56's black).
Usage: .venv/bin/python -I scripts/sfx_reel.py [pick a|b|c] [audition [b]]
"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
SR = 48000
SEEDS = json.load(open(ROOT / "config/seeds.json"))["sfx"]
TAKES = "abc"
TRIAL = ROOT / "audio/sfx/trial"
DUR = {"reel_open": 8.0, "reel_close": 8.0}
PEAK = {"reel_open": -12.0, "reel_close": -9.0}
# The room: decay times (s) of its lows and highs, the pre-delay, the wet and dry levels, and the overall band.
ROOM = dict(rt_lo=0.75, rt_hi=0.35, split=1800, predelay=0.014, wet=0.8, dry=0.42, lo=170, hi=2600)
# The closing (s into its file): the cut inside the shout, the fade-in under the music, the tail out of the gate and the
# switch off. The file starts CLOSE_CUT s before the cut (config/edl.json lays it there) and ends at 57.
CLOSE_CUT = 6.0
CLOSE_FADE, CLOSE_TAIL, CLOSE_OFF = 4.0, CLOSE_CUT + 0.25, CLOSE_CUT + 0.8
# (weight of the claw's click, its low knock, hiss, fan; claw click band; run-up and run-down time constants)
MACHINE = {
    "a": dict(click=1.0, knock=0.8, hiss=0.22, fan=0.35, band=(900, 7000), up=0.42, down=0.38),
    "b": dict(click=0.8, knock=0.45, hiss=0.36, fan=0.25, band=(1400, 9000), up=0.34, down=0.3),
    "c": dict(click=0.75, knock=1.1, hiss=0.16, fan=0.5, band=(600, 4500), up=0.6, down=0.55),
}


def shape(x, lo=None, hi=None, tilt=0.0):
    """A gentle spectrum without a phase of its own: first-order corners at lo and hi, a tilt in dB an octave."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    f[0] = f[1]
    g = (f / 1000.0) ** (tilt / 6.02)
    if lo:
        g *= (f / lo) / np.sqrt(1 + (f / lo) ** 2)
    if hi:
        g /= np.sqrt(1 + (f / hi) ** 2)
    return np.fft.irfft(X * g, len(x))


class Maker:
    def __init__(self, name, take):
        self.rng = np.random.default_rng([SEEDS[TAKES.index(take)], list(DUR).index(name)])
        self.m = MACHINE[take]
        self.n = int(DUR[name] * SR)
        self.y = np.zeros(self.n)
        self.t = np.arange(self.n) / SR

    def noise(self, n, lo, hi, tilt=0.0):
        x = shape(self.rng.standard_normal(max(n, 2048)), lo, hi, tilt)[:n]
        return x / (np.sqrt(np.mean(x ** 2)) + 1e-12)

    def hit(self, at, tau, lo, hi, tilt=0.0, amp=1.0, attack=0.0004):
        """A struck burst: noise that dies away over tau seconds."""
        i = int(at * SR)
        if i >= self.n:
            return
        n = min(self.n - i, int(tau * 9 * SR))
        t = np.arange(n) / SR
        self.y[i:i + n] += amp * self.noise(n, lo, hi, tilt) * np.exp(-t / tau) * np.minimum(1, t / attack)

    def claw(self, speed, gate=None):
        """The intermittent: one pull-down per frame, so 24 a second at full speed; speed is 0-1 per sample. Each pull is
        a click and a knock, a little uneven in time and level. gate: 0-1 per sample, how much film is in the gate (the
        film damps the click). Returns the pull times."""
        phase = np.cumsum(24.0 * speed) / SR
        pulls = np.nonzero(np.diff(np.floor(phase)) > 0)[0] + 1
        times = []
        for i in pulls:
            s = speed[i]
            at = i / SR + self.rng.normal(0, 0.0005)
            if at < 0 or at >= self.n / SR:
                continue
            film = 1.0 if gate is None else gate[i]
            lvl = (0.25 + 0.75 * s) * 10 ** (self.rng.normal(0, 1.2) / 20)
            lo, hi = self.m["band"]
            bright = 1.0 + 0.6 * (1 - film)  # an empty gate rattles brighter
            self.hit(at, 0.0016 + 0.0016 * (1 - s), lo * bright, hi * bright, amp=self.m["click"] * lvl)
            self.hit(at + 0.0015, 0.007 + 0.006 * film, 120, 900, tilt=-2, amp=self.m["knock"] * lvl * (0.6 + 0.4 * film))
            times.append(at)
        return times

    def bed(self, speed, gate=None):
        """The fan's rush and the film's hiss, both noise, rising with the motor and pulsing with the claw."""
        film = np.ones(self.n) if gate is None else gate
        phase = np.cumsum(24.0 * speed) / SR
        pulse = 0.75 + 0.25 * np.abs(np.cos(np.pi * phase))
        w = shape(self.rng.standard_normal(self.n), None, 3.0)
        wobble = np.clip(1 + 0.08 * w / (np.sqrt(np.mean(w ** 2)) + 1e-12), 0.8, 1.2)
        fan = self.noise(self.n, 80, 1600, tilt=-1.5) * self.m["fan"] * speed ** 1.5 * wobble
        hiss = self.noise(self.n, 2500, 9000) * self.m["hiss"] * speed * pulse * film
        self.y += 0.06 * (fan + hiss)

    def switch(self, at, amp=1.0):
        """A bakelite toggle: a sharp click, then the mechanism's dull knock."""
        self.hit(at, 0.0012, 2000, 10000, amp=1.6 * amp)
        self.hit(at + 0.004, 0.018, 150, 1500, tilt=-1, amp=1.2 * amp)

    def out(self, name):
        k = int(0.004 * SR)
        self.y[-k:] *= np.linspace(1, 0, k)
        return self.y / np.abs(self.y).max() * 10 ** (PEAK[name] / 20)


def reel_open(take):
    mk = Maker("reel_open", take)
    on = 0.3
    mk.switch(on)
    u = np.clip(mk.t - on - 0.06, 0, None)
    speed = 1 - np.exp(-u / mk.m["up"])
    speed = np.where(mk.t > on + 0.06, speed, 0.0)
    speed = speed * (1 + 0.004 * np.sin(2 * np.pi * 0.7 * mk.t))  # the motor never quite steady
    mk.claw(speed)
    mk.bed(speed)
    return mk.out("reel_open")


def reel_close(take):
    mk = Maker("reel_close", take)
    tail_out, off = CLOSE_TAIL, CLOSE_OFF
    u = np.clip(mk.t - off, 0, None)
    speed = np.where(mk.t < off, 1.0, np.exp(-u / (0.8 * mk.m["down"])))
    speed = np.where(speed < 0.06, 0.0, speed)
    gate = np.where(mk.t < tail_out, 1.0, 0.0)
    mk.claw(speed, gate)
    mk.bed(speed, gate)
    # The tail slaps the take-up reel once a turn: about 5 turns a second at speed, slowing with the motor.
    phase = np.cumsum(5.2 * speed) / SR
    turns = np.nonzero(np.diff(np.floor(phase - 0.15)) > 0)[0] + 1
    for i in turns:
        at = i / SR
        if at < tail_out + 0.05:
            continue
        s = speed[i]
        lvl = (0.35 + 0.65 * s) * 10 ** (mk.rng.normal(0, 1.0) / 20)
        mk.hit(at, 0.006, 350, 5000, amp=2.6 * lvl)            # the film's end striking
        mk.hit(at + 0.009, 0.012, 200, 2500, tilt=-1, amp=1.4 * lvl)  # and flapping against the arm
    mk.switch(off, 0.8)
    # Already running under the last shouts: it fades in with the music, so only the music's cut is abrupt.
    mk.y *= np.where(mk.t < CLOSE_FADE, np.sin(0.5 * np.pi * np.clip(mk.t / CLOSE_FADE, 0, 1)) ** 2, 1.0)
    return mk.out("reel_close")


MAKE = {"reel_open": reel_open, "reel_close": reel_close}


def distant(y, name, take):
    """From across the room: a small hall's impulse response (decaying noise, the highs dying faster), mixed wetter than
    dry after a short pre-delay, then the top rolled off and the lows thinned. The same length as y; the tail is cut by
    the sound's own end (the closing's events are over by 1.6 s, and its room has died by 2 s)."""
    from scipy.signal import fftconvolve
    rng = np.random.default_rng([SEEDS[TAKES.index(take)], list(DUR).index(name), 7])
    r = ROOM
    n = int(1.6 * SR)
    t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    lo_part = shape(noise, None, r["split"]) * np.exp(-6.91 * t / r["rt_lo"])
    hi_part = shape(noise, r["split"], None) * np.exp(-6.91 * t / r["rt_hi"])
    ir = (lo_part + hi_part) * np.minimum(1, t / 0.004)
    for d, g in ((0.007, 0.5), (0.011, 0.35), (0.019, 0.3), (0.026, 0.22)):  # early reflections off the booth walls
        ir[int(d * SR)] += g * np.abs(ir).max()
    ir /= np.sqrt(np.sum(ir ** 2))
    wet = fftconvolve(y, ir)[:len(y)]
    k = int(r["predelay"] * SR)
    wet = np.concatenate([np.zeros(k), wet[:-k]])
    out = r["dry"] * y / (np.sqrt(np.mean(y ** 2)) + 1e-12) + r["wet"] * wet / (np.sqrt(np.mean(wet ** 2)) + 1e-12)
    out = shape(out, r["lo"], r["hi"])
    f = int(0.08 * SR)
    out[-f:] *= np.cos(np.linspace(0, np.pi / 2, f)) ** 2
    return out / np.abs(out).max() * 10 ** (PEAK[name] / 20)


def flatness(y):
    """How noise-like the spectrum is between 60 Hz and 12 kHz (1 = white noise, 0 = one sine), and the share of the
    energy within a third of an octave of the strongest frequency (Chapter One's check)."""
    X = np.abs(np.fft.rfft(y * np.hanning(len(y)), 1 << 16)) ** 2
    f = np.fft.rfftfreq(1 << 16, 1 / SR)
    k = (f >= 60) & (f <= 12000)
    X, f = X[k], f[k]
    top = f[np.argmax(X)]
    near = (f > top / 2 ** (1 / 6)) & (f < top * 2 ** (1 / 6))
    return float(np.exp(np.mean(np.log(X + 1e-20))) / np.mean(X)), float(top), float(X[near].sum() / X.sum())


def audition(takes=TAKES):
    """Each take alone, then in place: the opening with the take's first 6 s after 5 s of the card, the closing laid
    over the take's last 8 s, under which it fades in, then the cut and 56's black. Levels as in the edit (config/edl.json gains; the edit's own gain left out)."""
    edl = json.load(open(ROOT / "config/edl.json"))
    gains = {s["file"]: s.get("gain_db", 0) for s in edl["sounds"]}
    fades = {s["file"]: s.get("fade_out_s", 0) for s in edl["sounds"]}
    song, sr = sf.read(str(ROOT / edl["masters"][edl["default_master"]]), dtype="float64", always_2d=True)
    song = song.mean(1)
    cut = next(s["to"]["song_s"] for s in edl["segments"] if s["id"] == "song")
    gap = np.zeros(int(1.2 * SR))
    parts = []
    for take in takes:
        for name in DUR:
            y, _ = sf.read(str(TRIAL / f"{name}_{take}.wav"), dtype="float64")
            y = y * 10 ** (gains.get(name, 0) / 20)
            if fades.get(name):
                k = int(fades[name] * SR)
                y[-k:] *= np.cos(np.linspace(0, np.pi / 2, k)) ** 2
            parts += [y, gap]
            if name == "reel_open":
                bed = np.zeros(int(11 * SR))
                bed[int(5 * SR):] += song[:int(6 * SR)]
                bed[:len(y)] += y
            else:  # the take's last 8 s to the cut, the closing laid from CLOSE_CUT s before it
                tail = song[int((cut - 8) * SR):int(cut * SR)].copy()
                tail[-int(0.003 * SR):] *= np.linspace(1, 0, int(0.003 * SR))
                bed = np.concatenate([tail, np.zeros(len(y) - int(CLOSE_CUT * SR))])
                i = int((8 - CLOSE_CUT) * SR)
                bed[i:i + len(y)] += y
            parts += [bed, gap, gap]
    out = ROOT / "review/m4/reel_sounds.wav"
    out.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(out), np.concatenate(parts), SR, subtype="PCM_24")
    print(out, f"order: for each take ({', '.join(takes)}): the opening alone, in place; the closing alone, in place")


def main():
    TRIAL.mkdir(parents=True, exist_ok=True)
    for name, make in MAKE.items():
        for take in TAKES:
            y = distant(make(take), name, take)
            path = TRIAL / f"{name}_{take}.wav"
            sf.write(str(path), y, SR, subtype="PCM_24")
            fl, top, near = flatness(y)
            print(f"{path.relative_to(ROOT)}  {len(y) / SR:.2f} s  peak {20 * np.log10(np.abs(y).max()):.1f} dBFS  "
                  f"flatness {fl:.3f}  strongest {top:.0f} Hz holding {near:.1%} of the energy")
    if "pick" in sys.argv:
        take = sys.argv[sys.argv.index("pick") + 1]
        for name in MAKE:
            shutil.copyfile(TRIAL / f"{name}_{take}.wav", ROOT / f"audio/sfx/{name}.wav")
            print("picked", name, take)
    if "audition" in sys.argv:
        rest = sys.argv[sys.argv.index("audition") + 1:]
        audition(rest[0] if rest and set(rest[0]) <= set(TAKES) else TAKES)


if __name__ == "__main__":
    main()
