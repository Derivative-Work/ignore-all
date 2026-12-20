"""M1: the pitch of every line, by who has it -> timing/voices.json. A check that the Hypnotist (a woman) and the
Volunteer (a man) keep their own lines through the take; the human confirmed the voices by ear (human interventions 5).

pYIN on the lead stem (16 kHz, 55-700 Hz, 10 ms, 128 ms frames); a line's pitch is the median over the frames pYIN calls
voiced that are within 25 dB of the line's loudest. Spoken lines have few steady frames, so voiced_s matters there.
CPU, about a minute. Usage: OMP_NUM_THREADS=4 nice .venv/bin/python -I scripts/voices_check.py
"""
import json
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]


def main():
    x, sr = sf.read(str(ROOT / "audio/stems/suno/0 Lead Vocals.wav"), dtype="float32", always_2d=True)
    y = librosa.resample(x.mean(1), orig_sr=sr, target_sr=16000)
    f, v, p = librosa.pyin(y, fmin=55, fmax=700, sr=16000, frame_length=2048, hop_length=160)
    r = librosa.feature.rms(y=y, frame_length=1024, hop_length=160)[0][:len(f)]
    t = np.arange(len(f)) * 0.01
    out = []
    for l in json.load(open(ROOT / "timing/words.json"))["lines"]:
        if l["stem"] != "lead":
            continue
        m = (t >= l["start"]) & (t <= l["end"])
        m &= v & (r > r[m].max() * 10 ** (-25 / 20))
        hz = round(float(np.median(f[m])), 1) if m.sum() >= 10 else None
        out.append({"key": l["key"], "part": l["part"], "spoken": l["spoken"], "median_hz": hz, "voiced_s": round(m.sum() / 100, 2)})
        print(f"{l['part'][:4]} {'spoken' if l['spoken'] else 'sung  '} {hz or '-':>6} Hz {m.sum() / 100:5.2f} s  {l['key']:18s} {l['text'][:60]}")
    res = {"_doc": "Made by scripts/voices_check.py.", "lines": out, "median_hz": {}}
    for part in ("hypnotist", "volunteer"):
        for sp in (False, True):
            h = [o["median_hz"] for o in out if o["part"] == part and o["spoken"] == sp and o["median_hz"]]
            if h:
                res["median_hz"][f"{part} {'spoken' if sp else 'sung'}"] = {"median": float(np.median(h)), "min": min(h), "max": max(h), "lines": len(h)}
    print(res["median_hz"])
    json.dump(res, open(ROOT / "timing/voices.json", "w"), indent=1)


if __name__ == "__main__":
    main()
