"""The music map: what the band plays, hit by hit and frame by frame, so the band can be keyed to the take (decisions 30).

After All Systems Operational's scripts/music_map.py (same author, MIT; read in place): its band-limited onset finder
(RMS in 5 ms windows, a hit where the level rises over the previous 30 ms) and its 0-1 envelopes, here on this take's
five stems for the brief's five players, with a pitch for the vibes and the bass, high or low for the bongos, and the
trumpet's phrases.

Inputs: the Suno Studio stems (audio/stems/suno/, song time), timing/bars.json (scripts/bars.py: the estimated bar
lines), timing/map.json (the shots; the edit's length) and config/edl.json (edit time = song time + 5 s, the take cut
at 328.625 s of song time).
  vibes    Keyboard stem: onsets 300 Hz-5 kHz (the mallet's strike); pitch = the strongest peak 160-2200 Hz in the
           120 ms after the strike, as a MIDI note.
  bongos   Percussion stem: onsets 120 Hz-3 kHz; "hi" or "lo" drum by the onset's 500 Hz-2 kHz to 100-450 Hz energy
           against the median of all onsets.
  bass     Bass stem: onsets 30-400 Hz; pitch = the lowest strong peak 35-330 Hz in the 150 ms after the pluck.
  drums    Drums stem: "brush", the 2-8 kHz envelope (the brushes sweeping the snare); "accent", onsets 1.5-6 kHz;
           "kick", onsets 30-150 Hz; "cymbal", onsets above 7 kHz.
  trumpet  Brass stem: "phrases", where its 300 Hz-4 kHz envelope is above its threshold (gaps under 0.25 s closed,
           phrases under 0.3 s dropped); "notes", onsets 300 Hz-3 kHz inside them.
  lead     Lead Vocals stem: the envelope only (for reference; the Volunteer's LED has its own).
Envelopes are one value per edit frame (24 fps, frame 0 = the first frame of shot 1), 0-1 over the 30 dB below the
stem's 99th percentile, zero before the take and after the cut. Hits carry song time t, edit frame f and a 0-1
strength (the rise, scaled to the list's 95th percentile). "playing" gives each player's spans of edit frames where its
stem is up, with short gaps closed, so a player rests where its stem rests.
Output: timing/music_map.json; plot review/m3/music_map.png with --plot.
No random process, so no seed is read.  Usage: .venv/bin/python -I scripts/music_map.py [--plot]
"""
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfiltfilt

ROOT = Path(__file__).resolve().parents[1]
EDL = json.load(open(ROOT / "config/edl.json"))
MAP = json.load(open(ROOT / "timing/map.json"))
BARS = json.load(open(ROOT / "timing/bars.json"))
STEMS = ROOT / "audio/stems/suno"
OUT = ROOT / "timing/music_map.json"
PNG = ROOT / "review/m3/music_map.png"
FPS = 24
HOP_S = 0.005
OFFSET = next(s["dur_s"] for s in EDL["segments"] if s["id"] == "advisory")
CUT = next(s["to"]["song_s"] for s in EDL["segments"] if s["id"] == "song")
N_FRAMES = sum(s["frames"] for s in MAP["shots"])


def load(name):
    path = next(STEMS.glob(f"* {name}.wav"))
    y, sr = sf.read(str(path), always_2d=True)
    return y.mean(1), sr


def band(y, sr, lo=None, hi=None):
    if lo and hi:
        sos = butter(4, [lo, hi], "bandpass", fs=sr, output="sos")
    elif lo:
        sos = butter(4, lo, "highpass", fs=sr, output="sos")
    else:
        sos = butter(4, hi, "lowpass", fs=sr, output="sos")
    return sosfiltfilt(sos, y)


def rms_db(y, sr, win_s):
    hop = int(sr * win_s)
    n = len(y) // hop
    fr = y[:n * hop].reshape(n, hop)
    return 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)


def env01(db, span=30.0):
    top = np.percentile(db, 99)
    return np.clip((db - (top - span)) / span, 0, 1)


def hits(db, gap, floor_db, min_rise, look=6):
    """Peaks of the rise over the previous `look` windows (30 ms), above floor_db and min_rise dB, at least gap s apart."""
    rise = np.zeros_like(db)
    rise[look:] = db[look:] - np.min(np.lib.stride_tricks.sliding_window_view(db, look)[:-1], axis=1)
    out = []
    k, n, g = 1, len(db), int(gap / HOP_S)
    while k < n - 1:
        if rise[k] >= min_rise and db[k] > floor_db and rise[k] >= rise[k - 1] and rise[k] >= rise[k + 1]:
            best = max(range(k, min(n, k + g // 2)), key=lambda q: rise[q])
            out.append((best * HOP_S, float(rise[best])))
            k = best + g
        else:
            k += 1
    return [(t, r) for t, r in out if t < CUT]


def frame(t):
    return int(round((t + OFFSET) * FPS))


def hit_list(raw, extra=None):
    if not raw:
        return []
    p95 = np.percentile([r for _, r in raw], 95)
    out = []
    for t, r in raw:
        h = {"t": round(t, 3), "f": frame(t), "strength": round(min(1.0, r / p95), 3)}
        if extra:
            h.update(extra(t))
        out.append(h)
    return out


def midi(f):
    return int(round(69 + 12 * np.log2(f / 440.0)))


def peak_pitch(y, sr, t, dur, lo, hi, lowest=False):
    a = int(t * sr)
    seg = y[a:a + int(dur * sr)]
    if len(seg) < 256:
        return None
    n = 1 << int(np.ceil(np.log2(len(seg) * 4)))
    spec = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), n))
    freqs = np.fft.rfftfreq(n, 1 / sr)
    m = (freqs >= lo) & (freqs <= hi)
    s, f = spec[m], freqs[m]
    if s.max() <= 0:
        return None
    if lowest:  # the lowest peak within 6 dB of the strongest, so an octave's harmonic isn't taken for the note
        strong = np.nonzero(s >= s.max() * 0.5)[0]
        i = strong[0]
        while i + 1 < len(s) and s[i + 1] > s[i]:
            i += 1
        return midi(f[i])
    return midi(f[int(np.argmax(s))])


def frames_env(db):
    """5 ms dB windows -> one 0-1 value per edit frame (the loudest window in each frame), zero outside the take."""
    e = env01(db)
    out = np.zeros(N_FRAMES)
    for fi in range(N_FRAMES):
        t0, t1 = fi / FPS - OFFSET, (fi + 1) / FPS - OFFSET
        if t1 <= 0 or t0 >= CUT:
            continue
        a, b = max(0, int(t0 / HOP_S)), min(len(e), int(np.ceil(min(t1, CUT) / HOP_S)))
        if b > a:
            out[fi] = e[a:b].max()
    return out


def spans(env, on=0.35, close_s=0.6, min_s=0.4):
    up = env >= on
    out, i = [], 0
    while i < len(up):
        if up[i]:
            j = i
            while j < len(up) and up[j]:
                j += 1
            out.append([i, j - 1])
            i = j
        else:
            i += 1
    merged = []
    for a, b in out:
        if merged and a - merged[-1][1] <= close_s * FPS:
            merged[-1][1] = b
        else:
            merged.append([a, b])
    return [s for s in merged if s[1] - s[0] + 1 >= min_s * FPS]


def beats():
    downs = [b["s"] for b in BARS["bars"]]
    out = []
    for a, b in zip(downs, downs[1:] + [downs[-1] + BARS["pulse_median_s"] * BARS["pulses_per_bar"]]):
        out += [a + (b - a) * k / BARS["pulses_per_bar"] for k in range(BARS["pulses_per_bar"])]
    return [round(t, 3) for t in out if t < CUT], [round(t, 3) for t in downs if t < CUT]


def main():
    tracks = {k: load(n) for k, n in [("vibes", "Keyboard"), ("bongos", "Percussion"), ("bass", "Bass"),
                                         ("drums", "Drums"), ("trumpet", "Brass"), ("lead", "Lead Vocals")]}
    sr = tracks["vibes"][1]
    y = {k: v[0] for k, v in tracks.items()}
    env, hit, report = {}, {}, {}

    vib_db = rms_db(band(y["vibes"], sr, 300, 5000), sr, HOP_S)
    hit["vibes"] = hit_list(hits(vib_db, 0.07, np.percentile(vib_db, 99) - 30, 6),
                            lambda t: {"midi": peak_pitch(y["vibes"], sr, t + 0.01, 0.12, 160, 2200)})
    env["vibes"] = frames_env(rms_db(y["vibes"], sr, HOP_S))

    bg = y["bongos"]
    bg_db = rms_db(band(bg, sr, 120, 3000), sr, HOP_S)
    hi_db = rms_db(band(bg, sr, 500, 2000), sr, HOP_S)
    lo_db = rms_db(band(bg, sr, 100, 450), sr, HOP_S)
    raw = hits(bg_db, 0.06, np.percentile(bg_db, 99) - 28, 7)
    ratios = [float(hi_db[int(t / HOP_S):int(t / HOP_S) + 8].max() - lo_db[int(t / HOP_S):int(t / HOP_S) + 8].max())
              for t, _ in raw]
    med = float(np.median(ratios)) if ratios else 0.0
    hit["bongos"] = hit_list(raw)
    for h, r in zip(hit["bongos"], ratios):
        h["drum"] = "hi" if r >= med else "lo"
    env["bongos"] = frames_env(bg_db)

    bs_db = rms_db(band(y["bass"], sr, 30, 400), sr, HOP_S)
    hit["bass"] = hit_list(hits(bs_db, 0.1, np.percentile(bs_db, 99) - 28, 5),
                           lambda t: {"midi": peak_pitch(y["bass"], sr, t + 0.02, 0.15, 35, 330, lowest=True)})
    env["bass"] = frames_env(bs_db)

    d = y["drums"]
    brush = rms_db(band(d, sr, 2000, 8000), sr, HOP_S)
    acc = rms_db(band(d, sr, 1500, 6000), sr, HOP_S)
    kick = rms_db(band(d, sr, 30, 150), sr, HOP_S)
    cym = rms_db(band(d, sr, 7000, None), sr, HOP_S)
    hit["drums_accent"] = hit_list(hits(acc, 0.12, np.percentile(acc, 99) - 24, 8))
    hit["drums_kick"] = hit_list(hits(kick, 0.2, np.percentile(kick, 99) - 24, 8))
    hit["drums_cymbal"] = hit_list(hits(cym, 0.2, np.percentile(cym, 99) - 20, 9))
    env["drums_brush"] = frames_env(brush)
    env["drums"] = frames_env(rms_db(d, sr, HOP_S))

    tr_db = rms_db(band(y["trumpet"], sr, 300, 4000), sr, HOP_S)
    env["trumpet"] = frames_env(tr_db)
    phrases = []
    for a, b in spans(env["trumpet"], on=0.3, close_s=0.25, min_s=0.3):
        phrases.append({"f0": a, "f1": b, "t0": round(a / FPS - OFFSET, 3), "t1": round((b + 1) / FPS - OFFSET, 3)})
    notes = hit_list(hits(rms_db(band(y["trumpet"], sr, 300, 3000), sr, HOP_S), 0.09,
                          np.percentile(tr_db, 99) - 28, 6))
    hit["trumpet_notes"] = [h for h in notes if any(p["f0"] <= h["f"] <= p["f1"] for p in phrases)]

    env["lead"] = frames_env(rms_db(band(y["lead"], sr, 150, 5000), sr, HOP_S))
    playing = {k: spans(env[k]) for k in ("vibes", "bongos", "bass", "drums", "trumpet")}
    playing["trumpet"] = [[p["f0"], p["f1"]] for p in phrases]
    bt, dn = beats()
    for k, v in hit.items():
        report[k] = len(v)
    out = {
        "_doc": __doc__.split("\n\n")[0] + " See scripts/music_map.py for the method.",
        "fps": FPS, "edit_offset_s": OFFSET, "song_cut_s": CUT, "n_frames": N_FRAMES,
        "players": {"vibes": "Keyboard", "bongos": "Percussion", "bass": "Bass", "drums": "Drums", "trumpet": "Brass"},
        "beats_song_s": bt, "downbeats_song_s": dn,
        "beat_frames": [frame(t) for t in bt], "downbeat_frames": [frame(t) for t in dn],
        "hits": hit, "trumpet_phrases": phrases, "playing": playing,
        "env": {k: [round(float(v), 3) for v in a] for k, a in env.items()},
        "shots": {s["id"]: {"start_frame": s["start_frame"], "frames": s["frames"]} for s in MAP["shots"]},
    }
    OUT.write_text(json.dumps(out, separators=(",", ":")) + "\n")
    print(OUT, {k: report[k] for k in report}, "phrases", len(phrases),
          {k: sum(b - a + 1 for a, b in v) for k, v in playing.items()})
    if "--plot" in sys.argv:
        plot(out)


def plot(m):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    rows = ["vibes", "bongos", "bass", "drums_brush", "trumpet", "lead"]
    fig, ax = plt.subplots(len(rows), 1, figsize=(22, 13), sharex=True)
    x = np.arange(m["n_frames"]) / FPS
    hits_for = {"vibes": "vibes", "bongos": "bongos", "bass": "bass", "drums_brush": "drums_accent",
                "trumpet": "trumpet_notes"}
    for a, k in zip(ax, rows):
        a.plot(x, m["env"][k], lw=0.5, color="#444")
        if k in hits_for:
            hs = m["hits"][hits_for[k]]
            a.vlines([h["f"] / FPS for h in hs], 0, [h["strength"] for h in hs], lw=0.4, color="#b03a2e")
        for s in m["playing"].get(k.split("_")[0], []):
            a.axvspan(s[0] / FPS, (s[1] + 1) / FPS, color="#e8c37a", alpha=0.25, lw=0)
        a.set_ylabel(k, rotation=0, ha="right")
        a.set_ylim(0, 1.05)
    for s in MAP["shots"]:
        for a in ax:
            a.axvline(s["start_frame"] / FPS, lw=0.3, color="#88a")
        ax[0].text(s["start_frame"] / FPS, 1.07, s["id"], fontsize=6)
    ax[-1].set_xlabel("edit time (s)")
    fig.tight_layout()
    PNG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(PNG, dpi=90)
    print(PNG)


if __name__ == "__main__":
    main()
