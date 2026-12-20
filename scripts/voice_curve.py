"""The Volunteer's voice as a light: one value per edit frame for the probe's "led" and "sing" (blender/lib/sr_kit.py).

The level is the Suno lead stem's, inside the Volunteer's own lines only (timing/map.json, part "volunteer"): the stem has
both singers on it, and the Hypnotist must never light the LED. Level = RMS in a 1/24 s window, in dB, scaled between
the 10th and 95th percentile of his sung and of his spoken frames separately (he speaks more quietly than he sings), then
opened over ATTACK frames and closed over RELEASE.
  sing  0..1, zero outside his lines
  led   FLOOR..1: the light never goes out while the probe is awake; shots may override it (46 dims, 53 holds steady)
Writes timing/voice.json. GPU no; a second or two.
  .venv/bin/python scripts/voice_curve.py
"""
import json
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
STEM = ROOT / "audio/stems/suno/0 Lead Vocals.wav"
FLOOR, ATTACK, RELEASE, PAD_IN, PAD_OUT = 0.3, 2, 6, 2, 8

m = json.loads((ROOT / "timing/map.json").read_text())
fps, n = m["fps"], m["frames"]
song = next(s for s in m["segments"] if s["type"] == "song")
x, sr = sf.read(STEM)
x = x.mean(axis=1)

rms = np.zeros(n)
for f in range(n):
    t = f / fps
    if song["edit_start"] <= t < song["edit_end"]:
        a = int((t - song["edit_start"] + song["song_from"]) * sr)
        w = x[a:a + sr // fps]
        rms[f] = np.sqrt(np.mean(w ** 2)) if len(w) else 0
db = 20 * np.log10(rms + 1e-6)

mine = [l for l in m["lines"] if l["part"] == "volunteer"]
others = np.zeros(n, bool)
for l in m["lines"]:
    if l["part"] == "hypnotist":
        for w in l["words"]:
            others[w["frame"]:int(np.ceil(w["end"] * fps))] = True
inside, spoken = np.zeros(n, bool), np.zeros(n, bool)
for l in mine:
    a, b = max(0, l["start_frame"] - PAD_IN), min(n, l["end_frame"] + PAD_OUT)
    inside[a:b] = True
    spoken[a:b] = bool(l["spoken"])
inside &= ~others

target, scale = np.zeros(n), {}
for name, sel in (("sung", inside & ~spoken), ("spoken", inside & spoken)):
    lo, hi = np.percentile(db[sel], [10, 95])
    scale[name] = [round(float(lo), 1), round(float(hi), 1)]
    target[sel] = np.clip((db[sel] - lo) / (hi - lo), 0, 1)
sing, v = np.zeros(n), 0.0
for f in range(n):
    v += (target[f] - v) / (ATTACK if target[f] > v else RELEASE)
    sing[f] = v if v > 0.004 else 0.0

out = {"_doc": "Made by scripts/voice_curve.py; see its docstring. One value per edit frame.", "fps": fps, "frames": n,
       "floor": FLOOR, "attack_f": ATTACK, "release_f": RELEASE, "scale_db": scale,
       "sing": [round(float(s), 3) for s in sing], "led": [round(float(FLOOR + (1 - FLOOR) * s), 3) for s in sing]}
(ROOT / "timing/voice.json").write_text(json.dumps(out) + "\n")
print("scale dB", scale, "| frames lit", int((sing > 0.05).sum()), "of", n)
for s in m["shots"]:
    a, b = s["start_frame"], s["end_frame"]
    if sing[a:b].max(initial=0) > 0.05:
        print(f'{s["id"]:>4} {s["type"]}  max {sing[a:b].max():.2f}  mean {sing[a:b].mean():.2f}  lit {int((sing[a:b] > 0.05).sum())}/{b - a}')
