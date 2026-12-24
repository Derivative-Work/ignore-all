"""M4: one LongCat config per lip-synced shot of the Hypnotist (decisions 37), for scripts/lipsync_test.py, from
timing/map.json (the shot's span, in song seconds) and timing/words.json (her words: "voice" spans where the gated lead
stem drives the mouth; the crowd's shouts on the same stem stay silent). The model and the run are M2's approved ones
(720p, gated; config/lipsync_shot8.json). "still" is the shot's picked M4 still (config/picks.json, item m4_<shot>);
until it is picked, the config names take s100 and says so.
29 and 50 are on the street (decisions 39): 29's take covers frames 46-101, after the cut back from the opera glasses'
view. Its still is m4_29c: frame 70 of the LTX composite that gives 29 its frames 1-19, where she looks at us over her
shoulder, redrawn with her reference (production log 107). The m4_29b stills drew her smaller than the stand-in (production
log 91); frame 70 itself kept her size but had drifted to a younger face without her mole (human interventions 40).
51, restaged in four cuts (human interventions 41; production logs 112 and 113): her take covers frames 78-200, the
singing cut on Codex's sing plate, from m4_51sw80, her still on that plate's stand-in with the watch held out to the probe
(the wider mask at denoise 0.8, production log 114).
Writes config/lipsync_m4_<shot>.json, for the shots named, or all.
Usage: .venv/bin/python -I scripts/m4_lipsync_configs.py [shot ...]
"""
import json
import sys
from pathlib import Path

BASE = json.load(open("config/lipsync_shot8.json"))
MAP = {s["id"]: s for s in json.load(open("timing/map.json"))["shots"]}
WORDS = json.load(open("timing/words.json"))["lines"]
PICKS = json.load(open("config/picks.json"))["stills"]
FPS, OFFSET = 24, 5.0  # edit time = song time + 5 s

WHO = ("A woman of about forty-five with chestnut-red hair set in short waves, in an ivory dinner jacket with a black "
       "satin shawl collar over a black silk blouse")
ROOM = ("on the stage of a late-1950s supper club, a deep red velvet curtain behind her and the band in silhouette, out "
        "of focus")
SHOTS = {
    # shot: (first and last frame of the shot to cover, prompt)
    "4": ((1, 81), f"{WHO} stands in a warm spotlight beside a chrome microphone {ROOM}, and speaks to the audience, calm "
                   "and amused. Medium shot, still camera."),
    "8": ((1, 177), f"{WHO} stands in a warm spotlight beside a chrome microphone {ROOM}, and sings to the audience with a "
                    "knowing, amused smile; on the last words she turns her head to her left, toward a small wooden puppet "
                    "on a side table beside her. Medium shot, still camera."),
    "15": ((1, 88), f"{WHO} stands in a warm spotlight {ROOM}, and sings softly and persuasively to someone just out of "
                    "the picture, looking a little down. Close shot, still camera."),
    "23": ((1, 47), f"{WHO} stands in a warm spotlight {ROOM}, holding a fan of sealed plain envelopes, and speaks "
                    "invitingly, with a mischievous look. Medium shot, still camera."),
    "47": ((1, 130), f"{WHO} stands in a warm spotlight {ROOM}, holding a deck of cards face-down, and fans the cards out "
                     "as she speaks, teasing and determined. Medium shot, still camera."),
    "51": ((78, 200), f"{WHO} stands in a warm spotlight {ROOM}, holding a gold pocket watch out before her on its "
                      "chain toward a small machine on a stand beside her, the watch hanging still, and sings intently to it "
                      "with a hypnotist's steady gaze. Medium shot, still camera."),
    "29": ((46, 101), f"{WHO} stands at night on a wet city pavement across the street from a theatre's lit marquee, "
                      "holding a small pair of brass opera glasses at her waist; she looks at us over her shoulder and sings "
                      "with a wry, puzzled look. Medium shot, still camera."),
    "50": ((1, 106), f"{WHO} stands under a warm lamp at a theatre's front, beside a framed poster in a glass case on a "
                     "dark brick wall, and sings to us with a knowing look, tapping the poster beside her twice with one "
                     "finger, then lowering her hand. Medium shot, still camera."),
}
STILL = {"29": "m4_29c", "51": "m4_51sw80",  # a shot whose take starts from another key frame's still, or
         # from its still through the wider redraw mask (production log 114; human interventions 42)
         "4": "m4_4w", "8": "m4_8w", "15": "m4_15w", "23": "m4_23w", "47": "m4_47w"}
# a shot whose take starts from a frame of a composite: (the picks "takes" key, its default, the frame); 29 did until
# production log 107
COMP_STILL = {}


def comp_still(shot):
    if shot not in COMP_STILL:
        return None
    key, default, f = COMP_STILL[shot]
    take = json.load(open("config/picks.json")).get("takes", {}).get(key, default)
    return f"assets/gen/m4/comp/{take}/{shot}_{f:03d}.png"


def song_time(shot, frame):
    s = MAP[shot]
    return round((s["start_frame"] + frame - 1) / FPS - OFFSET, 3)


def main():
    for shot, ((f0, f1), prompt) in SHOTS.items():
        if sys.argv[1:] and shot not in sys.argv[1:]:
            continue
        a, b = song_time(shot, f0), song_time(shot, f1 + 1)
        spans, text = [], []
        for line in WORDS:
            if line["part"] != "hypnotist":
                continue
            for w in line["words"]:
                if w["end"] > a and w["start"] < b:  # any word sung in the window, cut at its edges (production log 80:
                    # by its start alone, 51 lost the held "line," that runs through its face cut)
                    s, e = max(a, w["start"] - 0.04), min(b, w["end"] + 0.06)
                    if spans and s - spans[-1][1] < 0.35:
                        spans[-1][1] = round(e, 3)
                    else:
                        spans.append([round(s, 3), round(e, 3)])
                    text.append(w["w"])
        item = f"m4_{shot}"
        still = STILL.get(shot, item)
        pick = PICKS.get(still)
        cfg = {
            "_doc": (f"M4, shot {shot} (scripts/m4_lipsync_configs.py; decisions 37): frames {f0} to {f1} of the shot, song "
                     f"seconds {a} to {b}; voice = her words, so the crowd on the same stem is silent. "
                     + ("" if pick else "The still is take s100 until the human's pick is in config/picks.json.")),
            "lead_stem": BASE["lead_stem"],
            "song": BASE["song"],
            "clip": {"id": item, "line": " ".join(text), "start": a, "end": b, "voice": spans,
                     "shot_frames": [f0, f1]},
            "still": comp_still(shot) or f"assets/gen/stills/{still}/{pick or still + '_s100'}.png",
            "prompt": prompt,
            "model": BASE["model"],
            "runs": [r for r in BASE["runs"] if r["name"] == "720p_gated"],
        }
        Path(f"config/lipsync_{item}.json").write_text(json.dumps(cfg, indent=1, ensure_ascii=False) + "\n")
        print(item, a, b, round(b - a, 2), "s", spans, "|", " ".join(text))


if __name__ == "__main__":
    main()
