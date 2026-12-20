"""M0: fold the take to mono before the post-filter -> audio/mix/ignore-all-mono.wav (48 kHz, one channel, 24-bit), and
measure what the fold costs -> timing/mono_check.json.

Why: the take's stereo is far wider than the 1950s record it imitates, and music-deslop breaks down on very wide,
decorrelated stereo (its model card; human interventions 4). Mono = (L + R) / 2, sample for sample, no gain and no
shift, so song time is unchanged. Suno's stereo export stays untouched beside it.

Measured on the song and every stem: the correlation of L and R, side against mid (dB), and the fold's loss: the mono's
level against the mean of the two channels' levels (0 dB = the same in both, -3 dB = unrelated, lower = cancelling).
For the song also per 5 s window and per band.
Usage: OMP_NUM_THREADS=4 nice .venv/bin/python -I scripts/mono_mix.py
"""
import json
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

ROOT = Path(__file__).resolve().parents[1]
SR = 48000
SONG = ROOT / "audio/song/ignore-all-suno.wav"
OUT = ROOT / "audio/mix/ignore-all-mono.wav"
STEMS = sorted((ROOT / "audio/stems/suno").glob("*.wav"), key=lambda p: int(p.name.split()[0]))
BANDS = (("under 150 Hz", 20, 150), ("150 Hz-1 kHz", 150, 1e3), ("1-4 kHz", 1e3, 4e3), ("4-10 kHz", 4e3, 1e4),
         ("10-18 kHz", 1e4, 1.8e4))


def db(p):
    return float(10 * np.log10(p + 1e-20))


def width(x):
    left, right = x[:, 0], x[:, 1]
    pl, pr, c = (left ** 2).mean(), (right ** 2).mean(), (left * right).mean()
    mid, side = (pl + pr + 2 * c) / 4, (pl + pr - 2 * c) / 4
    return {"correlation": round(float(c / np.sqrt(pl * pr + 1e-30)), 3), "side_vs_mid_db": round(db(side) - db(mid), 1),
            "mono_loss_db": round(db(mid) - db((pl + pr) / 2), 1)}


def main():
    x, sr = sf.read(str(SONG), dtype="float64", always_2d=True)
    assert sr == SR and x.shape[1] == 2
    mono = x.mean(1)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(OUT), mono, SR, subtype="PCM_24")
    res = {"_doc": "Made by scripts/mono_mix.py. mono = (L + R) / 2.", "in": str(SONG.relative_to(ROOT)),
           "out": str(OUT.relative_to(ROOT)), "samples": len(mono),
           "peak_dbfs": round(float(20 * np.log10(np.abs(mono).max())), 2), "song": width(x), "bands": {}, "stems": {}}
    for name, lo, hi in BANDS:
        res["bands"][name] = width(signal.sosfiltfilt(signal.butter(4, (lo, hi), "band", fs=SR, output="sos"), x, axis=0))
    w = 5 * SR
    res["per_5s"] = [{"t0": i // SR, **width(x[i:i + w])} for i in range(0, len(x) - w + 1, w)
                     if db((x[i:i + w] ** 2).mean()) > -60]
    for p in STEMS:
        s, _ = sf.read(str(p), dtype="float64", always_2d=True)
        res["stems"][p.stem] = width(s)
    (ROOT / "timing").mkdir(exist_ok=True)
    json.dump(res, open(ROOT / "timing/mono_check.json", "w"), indent=1)
    print("song", res["song"], "mono peak", res["peak_dbfs"], "dBFS")
    for k in ("bands", "stems"):
        for n, v in res[k].items():
            print(f"  {n:18s} corr {v['correlation']:6.3f}  side/mid {v['side_vs_mid_db']:6.1f} dB  mono loss {v['mono_loss_db']:5.1f} dB")
    loss = [p["mono_loss_db"] for p in res["per_5s"]]
    print("per 5 s: loss min", min(loss), "median", float(np.median(loss)), "max", max(loss),
          "| worst windows:", [(p["t0"], p["mono_loss_db"], p["correlation"]) for p in sorted(res["per_5s"], key=lambda p: p["mono_loss_db"])[:8]])


if __name__ == "__main__":
    main()
