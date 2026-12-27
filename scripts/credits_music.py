#!/usr/bin/env python3
"""M6: the credits music (human interventions 69; log/prompts/m6_credits_suno.md), folded to mono and timed.

1. The fold, as scripts/mono_mix.py folds the song: mono = (L + R) / 2, sample for sample, no gain and no shift ->
   audio/credits/ignore-all-credits-mono.wav (48 kHz, one channel, 24-bit). The take's stereo is narrower than the song's
   but still a modern spread (side about half the mid); the series' post-filter wants it mono (human interventions 4),
   and the film's sound is mono. Its cost is measured as mono_mix.py measures it: the correlation of L and R, side against
   mid, and the mono's level against the mean of the two channels' levels.
2. The timing, from the mono: beats (librosa's tracker), the entrances after a rest (a rise of 9 dB or more within 60 ms
   out of 100 ms below -27 dB), the bass's entrances after a gap, the button ending's last chord (the last entrance in the
   two seconds before the music falls silent, at its onset's peak), and the loudness. The credits are typed to these beats
   (scripts/credits_typing.py); shot 57's slides were cut on the entrances (config/livetest.json).
   -> timing/credits_music.json
Usage: OMP_NUM_THREADS=4 nice .venv/bin/python -I scripts/credits_music.py      (CPU, about a minute)
"""
import json
import re
import subprocess
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf
from scipy import signal

ROOT = Path(__file__).resolve().parents[1]
SR = 48000
TAKE = ROOT / "audio/credits/ignore-all-credits-suno.wav"
MONO = ROOT / "audio/credits/ignore-all-credits-mono.wav"
OUT = ROOT / "timing/credits_music.json"


def db(p):
    return float(10 * np.log10(p + 1e-20))


def loudness(path):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f",
                          "null", "-"], capture_output=True, text=True).stderr
    tail = out[out.rfind("Summary:"):]
    return {"lufs_i": float(re.search(r"I:\s+(-?[\d.]+) LUFS", tail).group(1)),
            "lra": float(re.search(r"LRA:\s+(-?[\d.]+) LU", tail).group(1)),
            "true_peak_dbtp": float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", tail).group(1))}


def main():
    x, sr = sf.read(str(TAKE), dtype="float64", always_2d=True)
    assert sr == SR and x.shape[1] == 2
    m = x.mean(1)
    sf.write(str(MONO), m, SR, subtype="PCM_24")
    side = (x[:, 0] - x[:, 1]) / 2
    fold = {"corr_lr": round(float(np.corrcoef(x[:, 0], x[:, 1])[0, 1]), 3),
            "side_vs_mid_db": round(db((side ** 2).mean()) - db((m ** 2).mean()), 2),
            "fold_loss_db": round(db((m ** 2).mean()) - db(((x ** 2).mean(0)).mean()), 2)}

    y = librosa.resample(m, orig_sr=SR, target_sr=22050)
    hop = 256
    oenv = librosa.onset.onset_strength(y=y, sr=22050, hop_length=hop)
    tempo, beats = librosa.beat.beat_track(onset_envelope=oenv, sr=22050, hop_length=hop, units="time")
    t_on = librosa.times_like(oenv, sr=22050, hop_length=hop)

    h = int(SR * 0.01)
    level = 20 * np.log10(librosa.feature.rms(y=m, frame_length=4 * h, hop_length=h)[0] + 1e-9)
    entrances = []
    for i in range(30, len(level) - 6):
        rest = level[i - 12:i - 2]
        if rest.max() < level[i:i + 6].max() - 9 and rest.mean() < -27:
            if not entrances or i * 0.01 - entrances[-1] > 0.3:
                entrances.append(round(i * 0.01, 2))
    b, a = signal.butter(4, 180 / (SR / 2))
    bass = 20 * np.log10(librosa.feature.rms(y=signal.filtfilt(b, a, m), frame_length=4 * h, hop_length=h)[0] + 1e-9)
    bass_in = []
    for i in range(30, len(bass) - 5):
        if bass[i - 15:i - 1].max() < bass.max() - 25 and bass[i:i + 5].max() > bass.max() - 12:
            if not bass_in or i * 0.01 - bass_in[-1] > 0.3:
                bass_in.append(round(i * 0.01, 2))
    silent = float(np.flatnonzero(np.abs(m) > 10 ** (-50 / 20))[-1] / SR)
    near = [e for e in entrances if silent - 2.0 < e < silent][-1]
    win = (t_on > near - 0.06) & (t_on < near + 0.06)
    last_chord = float(t_on[win][np.argmax(oenv[win])])
    rec = {
        "_doc": "Written by scripts/credits_music.py: the credits music's fold and timing, in seconds of the take (which "
                "starts with shot 57). beats: librosa's beat tracker on the mono. entrances: rises after a rest. bass_in: "
                "the bass coming back after a gap. last_chord: the button ending's final chord. sections: read from these "
                "and a spectrogram (production log 152).",
        "take": str(TAKE.relative_to(ROOT)), "mono": str(MONO.relative_to(ROOT)),
        "duration_s": round(len(m) / SR, 3), "silent_from_s": round(silent, 3),
        "fold": fold, "loudness_mono": loudness(MONO),
        "tempo_bpm": round(float(np.atleast_1d(tempo)[0]), 2),
        "beat_s": round(float(np.median(np.diff(beats))), 4),
        "beats": [round(float(v), 3) for v in beats],
        "entrances": entrances, "bass_in": bass_in, "last_chord_s": round(last_chord, 3),
        "sections": [
            {"name": "intro", "from": 0.0, "to": 6.63},
            {"name": "theme A", "from": 6.63, "to": 29.8},
            {"name": "theme B", "from": 29.8, "to": 46.71, "note": "a held note over a rest from 44.18 to 46.71"},
            {"name": "theme A", "from": 46.71, "to": 73.9},
            {"name": "button ending", "from": 73.9, "to": round(silent, 2)},
        ],
    }
    OUT.write_text(json.dumps(rec, indent=1) + "\n")
    print(json.dumps({k: v for k, v in rec.items() if k not in ("beats", "_doc", "sections")}))


if __name__ == "__main__":
    main()
