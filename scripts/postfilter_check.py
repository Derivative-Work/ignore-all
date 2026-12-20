"""M0: check the post-filtered mono runs against their input -> timing/postfilter_check.json.

1. Same length and no shift against the input (cross-correlation over 60-90 s).
2. Is the output still mono? music-deslop reads the mono file as two equal channels and runs a stereo model; its two
   output channels are compared (side against mid).
3. Did the fallback step in? The with-fallback run against the no-fallback run, whole song and worst 0.5 s window.
4. How much the filter changed: output minus input, whole song and per band.
CPU. Usage: OMP_NUM_THREADS=4 nice .venv/bin/python -I scripts/postfilter_check.py
"""
import json
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

ROOT = Path(__file__).resolve().parents[1]
SR = 48000
BANDS = (("under 150 Hz", 20, 150), ("150 Hz-1 kHz", 150, 1e3), ("1-4 kHz", 1e3, 4e3), ("4-10 kHz", 4e3, 1e4),
         ("10-18 kHz", 1e4, 1.8e4), ("18-24 kHz", 1.8e4, 2.39e4))


def db(x):
    return round(float(10 * np.log10((x ** 2).mean() + 1e-20)), 1)


def main():
    x, sr = sf.read(str(ROOT / "audio/mix/ignore-all-mono.wav"), dtype="float64")
    assert sr == SR and x.ndim == 1
    res = {"_doc": "Made by scripts/postfilter_check.py.", "runs": {}}
    ys = {}
    for mode in ("nofallback", "fallback"):
        y, sr = sf.read(str(ROOT / f"audio/mix/ignore-all-mono-m6f10k-{mode}.wav"), dtype="float64", always_2d=True)
        assert sr == SR
        ys[mode] = y
        m, s = y.mean(1), (y[:, 0] - y[:, 1]) / 2
        seg = slice(60 * SR, 90 * SR)
        c = signal.correlate(m[seg], x[seg], mode="full", method="fft")
        res["runs"][mode] = {
            "same_length": len(y) == len(x), "lag_samples": int(np.argmax(c) - (seg.stop - seg.start - 1)),
            "peak_dbfs": round(float(20 * np.log10(np.abs(y).max())), 2), "level_db": db(m), "input_level_db": db(x),
            "side_vs_mid_db": round(db(s) - db(m), 1), "side_peak_dbfs": round(float(20 * np.log10(np.abs(s).max() + 1e-12)), 1),
            "change_rel_db": round(db(m - x) - db(x), 1),
            "change_rel_db_by_band": {n: round(db(signal.sosfiltfilt(b, m - x)) - db(signal.sosfiltfilt(b, x)), 1)
                                      for n, b in ((n, signal.butter(4, (lo, hi), "band", fs=SR, output="sos")) for n, lo, hi in BANDS)}}
    d = (ys["nofallback"] - ys["fallback"]).mean(1)
    w = SR // 2
    lv = [db(d[i:i + w]) for i in range(0, len(d) - w + 1, w)]
    k = int(np.argmax(lv))
    res["nofallback_minus_fallback"] = {"identical": bool(np.array_equal(ys["nofallback"], ys["fallback"])),
                                        "level_db": db(d), "worst_0.5s": {"song_s": k * 0.5, "level_db": lv[k]}}
    json.dump(res, open(ROOT / "timing/postfilter_check.json", "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
