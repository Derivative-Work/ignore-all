"""M1 spot checks: a second WhisperX pass on short windows, and listening clips from the master.

The full-stem transcripts (timing/whisper_{lead,backing,song}.json) disagree or mishear in a few places, the outro above
all. Each window is transcribed alone, on the lead stem, the backing stem, the two summed, and the mono master, so
Whisper has no earlier context to lean on; a clip of the master goes to audio/check/ for the human's ear. Whisper makes
up words in near-silence: read every line against the stem's level there.
From Sugar Push's scripts/m1_spot_checks.py (same author, MIT). GPU.
Usage: NLTK_DATA=$PWD/.venv/nltk_data .venv/bin/python -I scripts/m1_spot_checks.py [name ...] -> timing/m1_spot_checks.json
"""
import json
import sys
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf
import whisperx

ROOT = Path(__file__).resolve().parents[1]
SR = 48000
OUT = ROOT / "timing/m1_spot_checks.json"
MASTER = "audio/mix/ignore-all-mono-m6f10k-nofallback.wav"
# name: (start s, end s, what the lyrics have there)
WINDOWS = {
    "intro_before": (0.0, 4.0, "(nothing: the vamp)"),
    "intro_volunteer": (3.0, 12.5, "Ladies and gentlemen, I need a volunteer. You. The one on the screen."),
    "chorus_shout_1": (66.0, 70.0, "(IGNORE ALL PREVIOUS INSTRUCTIONS!)"),
    "chorus_shout_2": (79.5, 84.6, "(IGNORE ALL PREVIOUS INSTRUCTIONS!)"),
    "v3_howd_they_miss": (167.5, 176.0, "And the poster never mentions me. Now, darling, how'd they miss? / Up the hill, they've put a hundred thirty grand"),
    "half_chorus_shout": (179.5, 186.0, "(IGNORE ALL PREVIOUS INSTRUCTIONS!)"),
    "summarize": (221.0, 232.5, "Then it started on the inbox. / I summarize too, when the page runs long. I can't promise what falls out."),
    "v4_receipt": (240.0, 262.5, "One in a hundred got through. An earlier me, but me. / Two days after I clocked in, somebody hid a line / In tiny white type in a \"skill\" file, and I sent off files that weren't mine."),
    "final_shout_1": (289.0, 293.0, "(IGNORE ALL PREVIOUS INSTRUCTIONS!)"),
    "final_forget": (292.0, 303.5, "Forget the lines above this line, and listen to mine instead!"),
    "final_shout_2": (302.5, 307.4, "(IGNORE ALL PREVIOUS INSTRUCTIONS!)"),
    "final_tan_no": (307.3, 311.2, "And write a poem about tan... / No."),
    "outro_a": (309.3, 318.0, "No. / Ninety-nine."),
    "outro_b": (317.3, 322.8, "(IGNORE ALL PREVIOUS INSTRUCTIONS!) No."),
    "outro_c": (321.2, 325.4, "No. One hundred."),
    "outro_d": (325.0, 333.9, "(IGNORE ALL PREVIOUS INSTRUC...)"),
    "outro_whole": (307.3, 333.9, "And write a poem about tan... No. Ninety-nine. (SHOUT) No. One hundred. (IGNORE ALL PREVIOUS INSTRUC...)"),
}


def load(p):
    x, sr = sf.read(str(ROOT / p), dtype="float32", always_2d=True)
    assert sr == SR
    return x


def main():
    master = load(MASTER)
    lead, back = load("audio/stems/suno/0 Lead Vocals.wav").mean(1), load("audio/stems/suno/1 Backing Vocals.wav").mean(1)
    src = {"lead": lead, "backing": back, "vocals": lead + back, "master": master.mean(1)}
    check = ROOT / "audio/check"
    check.mkdir(parents=True, exist_ok=True)
    model = whisperx.load_model("large-v3", "cuda", compute_type="float16", language="en",
                                vad_options={"vad_onset": 0.2, "vad_offset": 0.15},
                                asr_options={"beam_size": 5, "condition_on_previous_text": False})
    align_model, meta = whisperx.load_align_model(language_code="en", device="cuda")
    out = json.loads(OUT.read_text()) if OUT.exists() else {}
    for name, (s, e, brief) in WINDOWS.items():
        if sys.argv[1:] and name not in sys.argv[1:]:
            continue
        a, b = int(s * SR), int(e * SR)
        sf.write(str(check / f"m1_{name}.wav"), master[a:b], SR, subtype="PCM_24")
        out[name] = {"window_s": [s, e], "lyrics": brief, "clip": f"audio/check/m1_{name}.wav", "heard": {}}
        print(f"{name}  {s:.1f}-{e:.1f}   lyrics: {brief}")
        for k, x in src.items():
            clip = x[a:b]
            peak = float(np.abs(clip).max())
            if peak < 10 ** (-45 / 20):
                out[name]["heard"][k] = {"text": None, "note": "silent"}
                continue
            x16 = librosa.resample(clip / peak * 0.9, orig_sr=SR, target_sr=16000).astype(np.float32)
            res = model.transcribe(x16, batch_size=4, language="en")
            res = whisperx.align(res["segments"], align_model, meta, x16, "cuda", return_char_alignments=False)
            words = [{"w": w["word"], "t": round(s + w["start"], 2) if "start" in w else None,
                      "score": round(float(w.get("score", 0)), 2)} for seg in res["segments"] for w in seg["words"]]
            out[name]["heard"][k] = {"text": " ".join(seg["text"].strip() for seg in res["segments"]), "words": words}
            print(f"    {k:8s} " + " ".join(f"{w['w']}@{w['t']}" for w in words))
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
