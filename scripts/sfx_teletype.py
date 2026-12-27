#!/usr/bin/env python3
"""Print the credits on three mechanical page printers, using the existing cue sheet.

    .venv/bin/python -I scripts/sfx_teletype.py

Mechanism offsets are in milliseconds. All acoustic paths are causal. The
music is used only for metering, peak clearance and the unity-gain preview.
FFmpeg meters the PCM and rasterizes the SVG review sheet in memory.
"""
import base64
import json
import re
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "audio/sfx/codex"
REVIEW = ROOT / "review/m6/teletype_sfx.jpg"
MUSIC = ROOT / "audio/credits/ignore-all-credits-mono-m6f10k-nofallback.wav"
SR = 48000
WINDOW = slice(29_750 * 48, 77_120 * 48)
PCM = 1 << 23
PARTS = ("keys", "spaces", "carriage", "motor", "bell")


@dataclass(frozen=True)
class Design:
    name: str
    scale: float      # metalwork modal frequencies
    damping: float    # modal decay times, relative
    cycle: float      # cam timing, relative
    print_force: float
    chatter: float
    case: float
    rack: int         # teeth passed per column
    gong: float       # relative to the sheet's F
    rim: tuple[float, float]  # frequency ratio and level of the next flexural mode
    ring: float       # gong amplitude e-folding time in seconds
    bell_db: float    # energy relative to one impression
    motor_db: float   # RMS relative to one 110 ms impression
    wet: float


DESIGNS = {
    "a": Design("Open window", scale=1, damping=1, cycle=1, print_force=1, chatter=1, case=1,
                rack=1, gong=1, rim=(2.78, .66), ring=.337, bell_db=.76, motor_db=-18, wet=.19),
    "b": Design("Felted cover", scale=.82, damping=.78, cycle=1.12, print_force=1.17, chatter=.77,
                case=1.45, rack=1, gong=2**(-5/12), rim=(2.79, .42), ring=.394,
                bell_db=.2, motor_db=-16, wet=.24),
    "c": Design("Loose guides", scale=1.09, damping=1.24, cycle=.89, print_force=.84, chatter=1.24,
                case=.76, rack=2, gong=2**(7/12), rim=(2.76, .52), ring=.286,
                bell_db=-.58, motor_db=-20, wet=.16),
}


def ms(t):
    return round(t * (SR / 1000))


def amp(db):
    return 10 ** (db / 20)


def db(x):
    return 20 * np.log10(np.maximum(x, 1e-12))


def norm(x):
    return np.sqrt(np.sum(x*x))


def unit(x):
    return x / norm(x)


def add(dst, i, src, gain=1):
    n = min(len(dst) - i, len(src))
    dst[i:i+n] += gain * src[:n]


def band(x, lo, hi, order=2):
    sos = signal.butter(order, (lo, hi), fs=SR, btype="bandpass", output="sos")
    return signal.sosfilt(sos, x)


# Groups of flexural modes. (Centre Hz, relative energy amplitude, decay ms).
# Each part is built once. Adjacent impulses share the *same* resonances.
MODES = {
    "apron": [(113, .38, 24), (195, .72, 18), (327, 1, 13), (554, .68, 9), (930, .29, 6)],
    "hood": [(241, .54, 18), (463, 1, 14), (764, .81, 12), (1218, .58, 10), (2670, .3, 6)],
    "platen": [(338, .62, 9), (580, 1, 6), (958, .96, 4), (1510, .7, 3), (2475, .4, 1.9)],
    "clutch": [(510, .51, 9), (910, 1, 7), (1627, .91, 5), (2750, .74, 3.7), (4670, .53, 2.1)],
    "slug": [(1280, .42, 5), (2180, .82, 4), (3470, 1, 3.8), (5680, .77, 2.6), (8220, .43, 1.7)],
    "selector": [(1940, .41, 5.7), (3320, 1, 4.1), (5260, .86, 3.5), (8170, .49, 2.6)],
    "rail": [(632, .33, 18), (1147, .69, 14), (1820, .82, 11), (2960, 1, 8), (4920, .67, 5)],
    "pawl": [(1220, .6, 7), (2240, 1, 5), (3760, .81, 3), (6340, .58, 2.6)],
}


def metalwork(rng, d, groups):
    """Two coupling points on one part. Modal residues differ with position."""
    t = np.arange(ms(6 * d.damping * max(g[2] for g in groups))) / SR
    ports = np.zeros((2, len(t)))
    for centre, gain, decay in groups:
        count = 5 if centre < 800 else 11
        f = centre * d.scale * np.exp(rng.uniform(-.24, .24, count))
        tau = decay * d.damping * rng.uniform(.72, 1.27, count) / 1000
        waves = np.sin(2*np.pi * f[:, None] * t) * np.exp(-t / tau[:, None])
        for port, weights in zip(ports, rng.normal(size=(2, count))):
            port += gain * unit((weights[:, None]*waves).sum(axis=0))
    return tuple(unit(p) for p in ports)


# Five selector fingers. These indices approximate physical movement only.
# Figures and punctuation share stops with letters, with no extra shift cues.
CODES = {ch: n for n, ch in enumerate("_E\nA SIU\rDRJNFCKTZLWHYPQOBG#MXV*")}
CODES.update({fig: CODES[key] for fig, key in zip("1234567890-(),.:/", "QWERTYUIOPAKLMNXC")})


class Printer:
    def __init__(self, d, seed):
        self.d = d
        self.rng = np.random.default_rng(seed)
        self.ports = {k: metalwork(self.rng, d, v) for k, v in MODES.items()}
        self.prev_code = 0
        self.velocity = 0.

    def hit(self, x, when, part, force, pos=.5):
        """Impact excitation at a point between the two pickups on this part."""
        a, b = self.ports[part]
        r = self.rng
        angle = 1.57 * (pos + r.normal(0, .125))
        force *= r.uniform(.89, 1.11)
        # Contact patches and mechanical play change the time it takes
        # the initial pressure wave to reach a particular piece of metal.
        i = ms(when + r.uniform(0, .14))
        add(x, i, a, force*np.cos(angle))
        add(x, i, b, force*np.sin(angle))

    def contact(self, x, when, width, force):
        """Short bipolar pressure pulse at the contact, separate from the ring."""
        w = width * self.rng.uniform(.89, 1.11) / self.d.scale
        q = np.arange(ms(5*w)) / (w * SR / 1000) - 2
        p = (1-q*q) * np.exp(-.5*q*q) * np.minimum(1, (q+2)*2)
        add(x, ms(when), unit(p), force)

    def rub(self, x, when, dur, lo, hi, envelope, force):
        """Friction, with uneven pressure rather than a steady hiss."""
        r = self.rng
        n = ms(dur)
        rough = r.standard_normal(n)
        pressure = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, 22), r.uniform(.25, 1.6, 22))
        y = band(rough*pressure, lo, hi)
        y *= np.interp(np.linspace(0, 1, n), *zip(*envelope))
        add(x, ms(when), unit(y), force)

    def cycle(self, e):
        d, r = self.d, self.rng
        x = np.zeros(ms(230))
        code = CODES[e["ch"]]
        pos = e["col"]/38
        # Cam speed is nearly constant. The sliding box loads the mechanism
        # according to both the selected stop and how far it had to shift.
        travel = abs((code & 7) - (self.prev_code & 7)) / 7
        self.velocity = .59*self.velocity + r.normal(0, .53)
        k = d.cycle * r.uniform(.978, 1.022)
        self.contact(x, 0, .071, .216)
        self.hit(x, 0, "clutch", .36, .32 + .35*pos)
        self.hit(x, .17, "hood", .205*d.case, pos)
        self.hit(x, r.uniform(.75, 1.6), "selector", .16*d.chatter, code/32)

        if e["kind"] == "char":
            # A hard slug, resilient platen, and the paper/ribbon squeezed
            # between. The impression itself is on the cue, including column 0.
            area = .84 if e["ch"] in ".,:-I1/" else 1.09 if e["ch"] in "MWOBG" else 1.
            f = d.print_force * area * r.uniform(.93, 1.07)
            self.contact(x, 0, .111/area, .41*f)
            self.hit(x, 0, "slug", .49*f, (code & 7)/7)
            self.hit(x, .06, "platen", .62*f, pos)
            self.hit(x, .35, "apron", .29*f*d.case, .2 + .6*pos)
            self.rub(x, .08, r.uniform(6, 11), 760, 8200*d.scale,
                     [(0, 0), (.065, 1), (.32, .51), (1, 0)], .405*f)
            self.hit(x, r.uniform(1.5, 2.9), "slug", .22*f, pos)
            # Hammer rebounding against its heel, fork lifting the ribbon.
            t = k*r.uniform(10.2, 14.1)
            self.hit(x, t, "clutch", .31*f, .76)
            self.hit(x, t+r.uniform(.9, 2.9), "rail", .21*f, pos)
            self.hit(x, t+4.3, "slug", .123*f, code/32)

        # Staggered selector fingers, then the escapement hands the rack
        # across to the other pawl and the clutch drops out. Also on spaces.
        for bit, t in enumerate((5.1, 16.7, 25.6, 37.4, 49.2)):
            changed = (code ^ self.prev_code) >> bit & 1
            up = code >> bit & 1
            a = k*(t + r.uniform(-1.55, 1.55) + 1.2*up)
            self.hit(x, a, "selector", (.066+.08*changed)*d.chatter, bit/4)
            if changed:
                self.hit(x, a+r.uniform(1, 3.7), "pawl", .081*d.chatter, up)
        t = k*(27.5+4.5*travel+r.uniform(-1.8, 1.8))
        self.hit(x, t, "rail", (.23+.14*travel)*d.chatter, pos)
        self.contact(x, t, .065, -.127*d.chatter)
        self.hit(x, t+1.7, "hood", .16*d.case, .54)
        self.hit(x, t+r.uniform(3.7, 7.4), "pawl", .214*d.chatter, .3)
        self.rub(x, 17*k, 33*k, 430, 5300, [(0, 0), (.27, .7), (.63, 1), (1, 0)], .16*d.chatter)
        t = k*r.uniform(55, 61)
        self.hit(x, t, "clutch", .292, .64)
        self.hit(x, t+.38, "hood", .176*d.case, .29)
        self.hit(x, t+r.uniform(2, 5), "selector", .117*d.chatter, .57)
        if d.rack == 2:  # extra play in the dogs on the older carriage
            self.hit(x, t+r.uniform(7, 12), "rail", .24, pos)
            self.hit(x, t+r.uniform(13, 17), "pawl", .147, .83)
        self.prev_code = code
        return x * amp(self.velocity + r.normal(0, .48))

    def feed(self, x):
        """A single line of paper. Load the pawl, roll the shaft, seat the detent."""
        r, d = self.rng, self.d
        k = d.cycle*r.uniform(.96, 1.05)
        self.hit(x, 0, "clutch", .46, .93)
        self.contact(x, 0, .08, -.24)
        self.hit(x, 1.2, "hood", .32*d.case, .87)
        self.hit(x, 6.1*k, "pawl", .43, .18)
        self.hit(x, 8.4*k, "selector", .21, .91)
        self.rub(x, 9*k, 109*k, 380, 6200,
                 [(0, 0), (.19, .55), (.48, 1), (.59, .28), (.7, .55), (1, 0)], .64)
        for tooth, t in enumerate((21, 40, 55)):
            t = (t+r.uniform(-1, 1))*k
            self.contact(x, t, .056, .16)
            self.hit(x, t, "pawl", .36, tooth*.4)
            self.hit(x, t+1.3, "platen", .19, .78)
            self.hit(x, t+3, "selector", .17, .89)
        t = r.uniform(71, 79)*k
        self.hit(x, t, "platen", .48, .88)
        self.hit(x, t, "rail", .31, .93)
        self.hit(x, t+2.3, "hood", .33*d.case, .81)
        self.hit(x, t+7.2, "pawl", .25, .83)
        self.hit(x, t+15.7, "clutch", .19, .23)

    def carriage(self, e):
        d, r = self.d, self.rng
        dur = 1000*e.get("dur", 0)
        x = np.zeros(ms(dur+265))
        self.feed(x)
        if e["kind"] == "lf":
            return x
        self.prev_code = 0
        # Feed leads the spring release. Integrate the speed to find *where*
        # a particular rack tooth crosses the dog. The dashpot brakes the
        # carriage hard near home. Preserve time for the catch inside dur.
        start, end = 23*d.cycle, dur-24*d.cycle
        self.hit(x, start, "rail", .45, e["from_col"]/38)
        self.hit(x, start+.9, "clutch", .47, .84)
        u = np.linspace(0, 1, ms(end-start))
        speed = (1-np.exp(-6*u)) * (1-.24*u) / (1+np.exp(28*(u-.89)))
        distance = np.cumsum(speed)
        distance /= distance[-1]
        teeth = d.rack*e["from_col"]
        crossings = (np.arange(teeth) + r.uniform(.39, .61, teeth))/teeth
        travel = e["from_col"]/32
        for p in crossings:
            index = np.searchsorted(distance, p)
            t = u[index]
            a = start + (end-start)*t
            force = (.14+.28*speed[index]) * r.uniform(.51, 1.25) / np.sqrt(d.rack)
            pos = (1-p)*e["from_col"]/38
            self.contact(x, a, .102, .55*force)
            self.hit(x, a, "pawl", .61*force, pos)
            self.hit(x, a+r.uniform(.18, .59), "rail", .77*force, pos)
            self.hit(x, a+r.uniform(.3, 1.3), "clutch", .63*force, .38)
            self.hit(x, a+.27, "hood", .36*force, pos)
        # Roughness of two rails heard through the moving bearing.
        rub = band(r.standard_normal(len(u)), 310, 3900*d.scale)
        rub *= speed * np.interp(u, np.linspace(0, 1, teeth*2), r.uniform(.16, 1.25, teeth*2))
        add(x, ms(start), unit(rub), .64*travel)
        self.rub(x, end-42, 56, 90, 1100, [(0, 0), (.57, 1), (1, 0)], .51)
        self.hit(x, end-4.7, "platen", .51, .08)
        self.contact(x, end, .21, .72)
        self.hit(x, end, "apron", 1.34*d.case, .11)
        self.hit(x, end+.32, "hood", .84, .1)
        self.hit(x, end+.6, "clutch", .71, .42)
        self.hit(x, end+2.2, "rail", .61, .07)
        self.hit(x, end+8*d.cycle, "pawl", .39, .81)
        self.hit(x, end+16*d.cycle, "clutch", .29, .31)
        return x

    def bell(self, root):
        """One clapper impact. Split rim modes beat against their near twins."""
        r, d = self.rng, self.d
        f = root*d.gong
        t = np.arange(ms(2900))/SR
        x = np.zeros_like(t)
        for ratio, weight, decay, split in (
            (1, 1, 1, 3.7), (*d.rim, .47, 7.9), (4.91, .23, .23, 11.1),
            (7.88, .114, .124, 17), (1.61, .16, .087, 4.3), (3.43, .19, .11, 9.6)
        ):
            if f*ratio > 15000:
                continue
            w = 2*np.pi*f*ratio
            a = np.sin(w*t)
            a += r.uniform(.19, .29)*np.sin((w+2*np.pi*split*d.scale)*t+.66)
            x += weight*a*np.exp(-t/(d.ring*decay))
        x = unit(x * -np.expm1(-t/.00047))
        self.contact(x, 0, .058, .041)
        self.hit(x, 0, "pawl", .065, .34)
        self.hit(x, .33, "hood", .057, .42)
        return x*r.uniform(.97, 1.03)

    def motor(self, n):
        """Four-pole synchronous drive. Rotor, laminations, fan, gear and bearings."""
        r, d = self.rng, self.d
        angle = np.arange(n)*(2*np.pi*30/SR)
        fan = 7 if d.scale < 1 else 9
        gear = round(23*d.scale)
        knots = np.arange(0, n+6000, 6000)
        pressure = np.interp(np.arange(n), knots, r.uniform(.85, 1.12, len(knots)))
        y = np.zeros(n)
        for order, gain in ((1, .15), (2, .65), (4, 1), (6, .28), (8, .17), (fan, .22)):
            y += gain * np.sin(angle*order+r.uniform(0, 2*np.pi))
        bearing = np.cos(angle+.44)
        y += (.124 + .05*bearing)*np.sin(gear*angle + .22*bearing)*pressure
        y += 2.4 * band(r.standard_normal(n), 125, 810) * pressure * (1+.14*bearing)
        y += .65 * band(r.standard_normal(n), 810, 3900) * (1+.16*np.sin(fan*angle))
        # Continuous right through the leader and pauses. Taper only file edges.
        y[:ms(18)] *= np.sin(np.linspace(0, np.pi/2, ms(18)))**2
        y[-ms(320):] *= np.cos(np.linspace(0, np.pi/2, ms(320)))**2
        return y

    def acoustic(self):
        """Common causal impulse response: window, apron, floor and a soft club."""
        r, d = self.rng, self.d
        x = np.zeros(ms(520))
        x[0] = 1.
        # Short paths inside the cover and the open slot above the ribbon.
        for path, level in ((.17, -.16), (.29, .12), (.51, .17), (.79, -.11), (1.24, .084)):
            x[round(path*SR/343)] += level*d.case
        for path, level in ((2.2, .15), (5.7, -.104), (8.2, .083), (13.5, -.071), (20, .063)):
            add(x, ms(path), band(np.r_[1., np.zeros(100)], 105, 5100), level*1.9)
        t = np.arange(len(x))/SR
        for lo, hi, rt60, gain in ((95, 880, .57, .48), (880, 3600, .44, .68), (3600, 8700, .31, .4)):
            field = band(r.standard_normal(len(t)), lo, hi)
            field *= np.clip((t-.009)/.018, 0, 1) * np.exp(-6.91*t/rt60)
            x += unit(field)*gain*d.wet
        return band(x, 46, min(15300, 12600*d.scale**2), order=3)


def integrated(x):
    """Run the specified R128 meter on just the comparison interval."""
    cmd = ["ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-f", "f64le", "-ar", str(SR),
           "-ac", "1", "-i", "-", "-af", "ebur128=framelog=verbose", "-f", "null", "-"]
    log = subprocess.run(cmd, input=x[WINDOW].astype("<f8").tobytes(), capture_output=True, check=True)
    return float(re.findall(rb"I:\s+(-?[\d.]+) LUFS", log.stderr)[-1])


def peak(x):
    return db(np.max(np.abs(x)))


def oversample(x):
    return signal.resample_poly(x, 4, 1, window=("kaiser", 8.6))


def make_headroom(music, effects):
    """Find coincident peaks at 4x. Trim only the printer at those instants.

    Solve |music + gain * effects| <= ceiling. Take the lower envelope
    of small cosine dips so adjacent hot samples don't compound the cut.
    """
    ceiling = amp(-2.57)
    mix = oversample(music + effects)
    indices = np.flatnonzero(abs(mix) > ceiling)
    envelope = np.ones(len(effects))
    if len(indices):
        hot = oversample(effects)[indices]
        cuts = (abs(mix[indices])-ceiling) / abs(hot)
        assert cuts.max() < 1
        width = ms(9)
        shape = np.cos(np.linspace(-np.pi/2, np.pi/2, 2*width+1))**2
        for i, cut in zip(indices//4, cuts):
            region = envelope[i-width:i+width+1]
            np.minimum(region, 1-cut*shape, out=region)
    return envelope


def attack_gap(events, stems):
    """First 20% peak crossing in each isolated key/space, including pre-cue audio."""
    gaps = []
    for e in events:
        if e["kind"] not in ("char", "space"):
            continue
        stem = stems["keys" if e["kind"] == "char" else "spaces"]
        t = e["t"] * SR
        i = round(t) - ms(3)
        magnitudes = abs(stem[i:i+ms(11)])
        onset = i + np.flatnonzero(magnitudes >= .2*magnitudes.max())[0]
        gaps.append(abs(onset-t)*1000/SR)
    return max(gaps)


def synthesize(d, seed, sheet, n):
    printer = Printer(d, seed)
    parts = {key: np.zeros(n) for key in PARTS if key != "motor"}
    counts = dict.fromkeys(parts, 0)
    for e in sheet["events"]:
        kind = e["kind"]
        if kind in ("char", "space"):
            name = "keys" if kind == "char" else "spaces"
            x = printer.cycle(e)
        elif kind in ("cr", "lf"):
            name = "carriage"
            x = printer.carriage(e)
        elif kind == "bell":
            name = "bell"
            x = printer.bell(sheet["bell_hz"])
        else:
            raise ValueError(kind)
        add(parts[name], round(e["t"] * SR), x)
        counts[name] += 1
    parts["motor"] = printer.motor(n)
    ir = printer.acoustic()
    for name, x in parts.items():
        # Mild rounding of hard impacts at the close pickup, before reflections.
        if name != "motor":
            x = .21*np.tanh(x/.21)
        parts[name] = signal.oaconvolve(x, ir)[:n].copy()

    # Balance per action, retaining variations *within* each part. Return
    # energy includes the line feed. The motor uses a whole keystroke period.
    reference = norm(parts["keys"])/np.sqrt(counts["keys"])
    for name, offset in (("spaces", -5.6), ("carriage", 5.2), ("bell", d.bell_db)):
        parts[name] *= reference*amp(offset)*np.sqrt(counts[name])/norm(parts[name])
    parts["motor"] *= reference*amp(d.motor_db)*np.sqrt(n/ms(110))/norm(parts["motor"])

    # Keep even a soft line-ending key in front of the bell over its
    # first 100 ms. Scale the entire ring, leaving the decay intact.
    bells = [round(e["t"]*SR) for e in sheet["events"] if e["kind"] == "bell"]
    for i, end in zip(bells, bells[1:]+[n]):
        attack = slice(i, i+ms(100))
        bound = amp(-1)*norm(parts["keys"][attack])
        parts["bell"][i:end] *= min(1, bound/norm(parts["bell"][attack]))
    return parts


def save(path, samples):
    """Pass left-justified integer PCM to libsndfile. Verify the saved integers."""
    assert np.max(abs(samples)) < PCM
    sf.write(path, samples.astype(np.int32) << 8, SR, subtype="PCM_24")
    data, rate = sf.read(path, dtype="int32")
    assert rate == SR and np.array_equal(data >> 8, samples)


def render(take, d, seed, sheet, music, music_i):
    parts = synthesize(d, seed, sheet, len(music))
    effects = sum(parts.values())
    gain = amp(music_i-6-integrated(effects))
    gain *= make_headroom(music, effects*gain)
    for name, x in parts.items():
        parts[name] = np.rint(x * (gain*PCM)).astype(np.int32)
    total = sum(parts.values())
    # The source is already PCM24. Both additions are exact in the file's
    # integer domain, even counting all five stems and the two-second tail.
    mix = total + np.rint(music*PCM).astype(np.int32)
    dry, listen = total/PCM, mix/PCM
    stats = (integrated(dry), peak(dry), integrated(listen), peak(listen),
             peak(oversample(listen)), attack_gap(sheet["events"], parts))
    print(take, d.name, "SFX I / pk, mix I / pk / 4x pk, max gap ms", np.round(stats, 4), flush=True)
    assert abs(stats[0]-music_i+6) <= .2 and max(stats[3:5]) <= -2.5 and stats[5] <= 1
    for name, x in parts.items():
        save(OUT / f"stems/teletype_{take}_{name}.wav", x)
    save(OUT / f"teletype_{take}.wav", total)
    save(OUT / f"teletype_{take}_mix.wav", mix)
    return stats


# All panels use the same time-centred analysis and amplitude reference.
PALETTE = np.array([[10, 20, 34], [21, 40, 61], [26, 72, 89], [24, 123, 134],
                    [67, 173, 160], [183, 220, 161], [255, 209, 113], [255, 136, 68], [255, 249, 218]])
DB_MIN, DB_MAX = -78, -27


def colour(values):
    knots = np.linspace(DB_MIN, DB_MAX, len(PALETTE))
    return np.stack([np.interp(values, knots, c) for c in PALETTE.T], axis=-1).astype('uint8')


def height_at(hz):
    return 1 - np.arcsinh(hz/220)/np.arcsinh(16000/220)


def spectrum(x, left, right, width, height):
    """Shorter Hann windows at high frequencies, equal peak-sine calibration."""
    at = np.rint(np.linspace(left*SR, right*SR, width)).astype(int)
    freq = 220*np.sinh(np.linspace(np.arcsinh(16000/220), 0, height))
    pixels = np.empty((height, width))
    for n, lo, hi in ((2048, 0, 420), (1024, 420, 1200), (512, 1200, 3900), (256, 3900, 17000)):
        w = np.hanning(n)
        frames = x[at[:, None] + np.arange(n) - n//2]
        stft = np.abs(np.fft.rfft(frames*w, n=2*n)) * (2/w.sum())
        rows = (freq >= lo) & (freq < hi)
        bins = freq[rows]*2*n/SR
        i = bins.astype(int)
        pixels[rows] = (stft[:, i]*(1-(bins-i)) + stft[:, i+1]*(bins-i)).T
    return colour(db(pixels))


def review(sheet, stats, music_i):
    """Lay out spectra, cues and measurements, then rasterize in memory."""
    w, h = 2640, 1856
    ink, muted, hair, paper = "#142c36", "#435e62", "#b4c1b8", "#f7f5ed"
    rust, teal, violet = "#ae3e19", "#00706e", "#694d95"
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}">']
    put = svg.append

    def text(x, y, s, size=22, fill=ink, anchor="start", bold=False, mono=False):
        family = "DejaVu Sans Mono" if mono else "DejaVu Sans"
        weight = 700 if bold else 400
        put(f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" fill="{fill}">{s}</text>')

    def line(x1, y1, x2, y2, stroke=hair, width=2, opacity=1):
        put(f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{stroke}" stroke-width="{width}" opacity="{opacity}"/>')

    def rect(x, y, width, height, fill):
        put(f'<rect x="{x}" y="{y}" width="{width}" height="{height}" fill="{fill}"/>')

    def bitmap(x, y, rgb):
        rows, cols = rgb.shape[:2]
        cmd = ["ffmpeg", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
               "-s", f"{cols}x{rows}", "-i", "-", "-f", "image2pipe", "-vcodec", "png", "-"]
        png = subprocess.run(cmd, input=rgb.tobytes(), stdout=subprocess.PIPE, check=True).stdout
        data = base64.b64encode(png).decode()
        put(f'<image x="{x}" y="{y}" width="{cols}" height="{rows}" xlink:href="data:image/png;base64,{data}"/>')

    def symbol(kind, x, y, span=0):
        if kind == "char":
            line(x, y-8, x, y+8, ink, 4)
        elif kind == "space":
            put(f'<circle cx="{x}" cy="{y}" r="5" fill="none" stroke="{teal}" stroke-width="3"/>')
        elif kind == "cr":
            rect(x, y-5, span, 10, teal)
        elif kind == "lf":
            put(f'<path d="M{x-7} {y-7}h14l-7 15z" fill="{violet}"/>')
        else:
            put(f'<path d="M{x} {y-8}l8 8 -8 8 -8 -8z" fill="{rust}"/>')

    rect(0, 0, w, h, paper)
    for x in (30, w-30):
        for y in range(36, h, 56):
            put(f'<circle cx="{x}" cy="{y}" r="11" fill="#d6d9ce"/>')
    for x in (59, w-59):
        line(x, 0, x, h, "#d6d9ce", 1)
    text(96, 55, "SHOT 57    /    TYPED CREDITS", 23, rust, bold=True, mono=True)
    text(92, 124, "The Volunteer’s page printer", 58, bold=True)
    for x, name, label in ((1410, "char", "Strike"), (1590, "space", "Space"),
                           (1770, "cr", "Return + feed"), (2065, "lf", "Blank feed"), (2320, "bell", "Bell")):
        symbol(name, x, 48, 38)
        text(x+(54 if name == "cr" else 23), 56, label, 24, bold=True)
    text(1400, 115, "Machine alone", 24, muted)
    text(1668, 115, f"−{-DB_MIN}", 22, muted, "end", mono=True)
    bitmap(1686, 97, colour(np.tile(np.linspace(DB_MIN, DB_MAX, 610), (19, 1))))
    text(2312, 115, f"−{-DB_MAX} dBFS", 22, muted, mono=True)
    line(96, 159, 2544, 159, ink, 3)

    pw, ph = 1064, 278
    windows = ((336, 29.5, 35, "First line and return"), (1480, 72, 77.12, "Last lines and final bell"))
    text(96, 206, "TAKE", 22, muted, bold=True, mono=True)
    for left, a, b, title in windows:
        text(left, 207, title, 29, bold=True)
        text(left+pw, 207, f"{a:g} – {b:g} s", 25, muted, "end", mono=True)

    for row, (take, d) in enumerate(DESIGNS.items()):
        samples, _ = sf.read(OUT / f"teletype_{take}.wav")
        top = 276+375*row
        text(96, top+66, take.upper(), 68, rust, bold=True)
        for i, word in enumerate(d.name.split()):
            text(96, top+115+32*i, word, 26, bold=True)
        text(96, top+212, "BELL", 20, muted, bold=True, mono=True)
        text(96, top+244, f'{d.gong*sheet["bell_hz"]:.1f} Hz', 21, ink, mono=True)
        for left, a, b, _ in windows:
            def xpos(t):
                return left+(t-a)/(b-a)*pw

            bitmap(left, top, spectrum(samples, a, b, pw, ph))
            for hz, label in ((16000, "16k"), (8000, "8k"), (4000, "4k"), (2000, "2k"),
                              (1000, "1k"), (500, "500"), (250, "250"), (0, "0")):
                y = top+ph*height_at(hz)
                text(left-13, y+7, label, 19, muted, "end", mono=True)
                line(left, y, left+pw, y, "#f5feff", 1, .19)
            for t in range(int(np.ceil(a)), int(b)+1):
                x = xpos(t)
                line(x, top, x, top+ph, "#f5feff", 1.5, .24)
                text(x, top+ph+28, str(t), 20, muted, "middle", mono=True)
            for e in sheet["events"]:
                if a <= e["t"] <= b:
                    x = xpos(e["t"])
                    bell = e["kind"] == "bell"
                    symbol(e["kind"], x, top-(37 if bell else 14), e.get("dur", 0)*pw/(b-a))
                    if bell:
                        text(x+15, top-30, str(e["t"]), 20, rust, bold=True, mono=True)
        if row < 2:
            line(96, top+ph+46, 2544, top+ph+46)

    line(96, 1362, 2544, 1362, ink, 3)
    text(96, 1413, "Level and timing checks", 32, bold=True)
    text(2544, 1412, f"29.75 – 77.12 s     /     Music {music_i:.1f} LUFS     /     Unity gain".replace("-", "−"),
         24, muted, "end", mono=True)
    rect(96, 1440, 2448, 57, ink)
    columns = (121, 694, 929, 1260, 1545, 1855, 2168, 2516)
    for i, (x, label) in enumerate(zip(columns, ("Take", "SFX · LUFS", "Δ LU", "SFX · dBFS", "Mix · LUFS",
                                                "Mix · dBFS", "Mix · dBTP", "Max gap · ms"))):
        text(x, 1477, label, 23, paper, "end" if i else "start", bold=True)
    for j, (take, values) in enumerate(stats.items()):
        y = 1537+55*j
        level, pk, combined, mx, tp, gap = values
        if j == 1:
            rect(96, y-38, 2448, 55, "#e9ede4")
        text(121, y, take.upper(), 25, rust, bold=True)
        text(174, y, DESIGNS[take].name, 24, bold=True)
        for x, v in zip(columns[1:], (f"{level:.1f}", f"{level-music_i:.1f}", f"{pk:.2f}",
                                     f"{combined:.1f}", f"{mx:.2f}", f"{tp:.2f}", f"{gap:.3f}")):
            text(x, y, v.replace("-", "−"), 26, ink, "end", mono=True)
    line(96, 1672, 2544, 1672)
    text(96, 1716, "Loudness uses FFmpeg EBU R128 over the indicated interval. Sample and 4× true peaks cover the full 79.12 s.", 23, muted)
    text(96, 1756, "Max gap measures the first 20% peak crossing against each of the 299 strike and space cues on its isolated stem.", 23, muted)
    text(96, 1811, "FREQUENCY IN Hz    /    TIME IN SECONDS    /    HANN WINDOWS   256 – 2048 SAMPLES", 20, teal, bold=True, mono=True)
    text(2544, 1811, "48 kHz    /    24-BIT MONO", 20, teal, "end", bold=True, mono=True)
    put("</svg>")
    data = "".join(svg).encode()
    REVIEW.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "image2pipe", "-frame_size", str(len(data)),
           "-c:v", "librsvg", "-i", "-", "-frames:v", "1", "-q:v", "1", "-pix_fmt", "yuvj444p", str(REVIEW)]
    subprocess.run(cmd, input=data, check=True)


def main():
    start = time.monotonic()
    sheet = json.loads((ROOT / "timing/credits_typing.json").read_text())
    seeds = json.loads((ROOT / "config/seeds.json").read_text())["sfx"]
    src, rate = sf.read(MUSIC)
    assert rate == SR and len(src) == WINDOW.stop
    music = np.pad(src[:, 0], (0, 2*SR))
    music_i = integrated(music)
    print(f"Music {music_i:.1f} LUFS, {peak(music):.2f} dBFS", flush=True)
    (OUT / "stems").mkdir(parents=True, exist_ok=True)
    stats = {}
    for (take, d), seed in zip(DESIGNS.items(), seeds, strict=True):
        stats[take] = render(take, d, seed, sheet, music, music_i)
    review(sheet, stats, music_i)
    print(f"Elapsed {time.monotonic()-start:.2f} s")


if __name__ == "__main__":
    main()
