"""M6: the SRT of the lines as sung (confirmed: human interventions 5), on the edit's clock (timing/map.json 'lines':
edit time = song time + 5 s). Every sung line is in it, also where the picture carries its own words (the chant, the
margins) and the burned-in pad is off. A cue runs from the line's first word to the next line's, as the pad's page
does, where the next line follows within config/look.json captions.passage_gap_f; otherwise to the line's end plus
captions.hold_f, and never less than 0.7 s unless the next line cuts it.
With them, as in the live test's upload (scripts/livetest_cut.py; plan question 67, human interventions 74): the VIEWER
ADVISORY card while shot 1 holds it (config/cards.json "advisory"), and the blacklight card's writing in shot 44 from the
frame it reads (REVEAL, the upload's --reveal 56) to the shot's end (config/signs.json "blacklight_card", the human's
text): the one place on screen that asks anything of a reader, carried in the subtitles too.
Usage: .venv/bin/python -I scripts/srt.py [out]   (default subtitles/ignore-all.en.srt)
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TM = json.load(open(ROOT / "timing/map.json"))
C = json.load(open(ROOT / "config/look.json"))["captions"]
CARDS = json.load(open(ROOT / "config/cards.json"))
SIGNS = json.load(open(ROOT / "config/signs.json"))
REVEAL = 56  # 44's frame from which the card's writing reads (production log 77)
FPS = TM["fps"]
out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "subtitles/ignore-all.en.srt"
out.parent.mkdir(parents=True, exist_ok=True)


def stamp(t):
    ms = round(t * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


lines = sorted(TM["lines"], key=lambda l: l["start"])
cues = []
for i, l in enumerate(lines):
    nxt = lines[i + 1] if i + 1 < len(lines) else None
    end = max(l["end"] + C["hold_f"] / FPS, l["start"] + 0.7)
    if nxt and (nxt["start"] - l["end"] <= C["passage_gap_f"] / FPS or nxt["start"] < end):
        end = nxt["start"]
    cues.append((l["start"], end, l["text"]))
shots = {s["id"]: s for s in TM["shots"]}
a, one, card = CARDS["advisory"], shots["1"], shots["44"]
cues.append((one["start_frame"] / FPS, (one["start_frame"] + one["frames"]) / FPS,
             "\n".join([a["title"], *a["lines"], a["agent"], a["agent_small"]])))
cues.append(((card["start_frame"] + REVEAL - 1) / FPS, (card["start_frame"] + card["frames"]) / FPS,
             "\n".join(SIGNS["blacklight_card"]["lines"])))
cues.sort(key=lambda c: c[0])
out.write_text("".join(f"{k}\n{stamp(a)} --> {stamp(b)}\n{t}\n\n" for k, (a, b, t) in enumerate(cues, 1)))
short = min(b - a for a, b, _ in cues)
print(f"{out.relative_to(ROOT)}: {len(cues)} cues, {stamp(cues[0][0])} to {stamp(cues[-1][1])}; the shortest {short:.2f} s; the edit is {TM['duration']} s")
