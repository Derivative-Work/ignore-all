"""Project Python. Ink coverage in red, shot-relative impression frame in green.
The green channel is timing data only. Never connected to a colour input.
"""

from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "assets/gen/blender/lib"
FONTS = ROOT / "remotion/public/fonts"
SIGNS = json.loads((ROOT / "config/signs.json").read_text())
TIMING = json.loads((ROOT / "timing/map.json").read_text())


def onsets(shot):
    s = next(row for row in TIMING["shots"] if row["id"] == shot)
    first = s["start_frame"]
    return [
        w["frame"] - first + 1
        for line in TIMING["lines"]
        if line["part"] == "volunteer"
        for w in line["words"]
        if first <= w["frame"] < first + s["frames"]
    ]


# End of each line (exclusive), line feeds in the pauses.
BREAKS = (4, 7, 9, 12, 15, 19, 23, 25)
NOTICE = SIGNS["teletype_notice"]
WORDS = NOTICE["text"].split()
KEYS = []
STRIKES = onsets("48")
start = 0
for row, end in enumerate(BREAKS):
    for i in range(start, end):
        col = sum(len(w) + 1 for w in WORDS[start:i])
        KEYS.append((STRIKES[i], row, col, WORDS[i]))
    start = end
assert len(KEYS) == len(WORDS)


def print_masks():
    from PIL import Image, ImageFont, ImageDraw, ImageFilter

    OUTPUT.mkdir(exist_ok=True, parents=True)

    def save(name, words, size, face, blur):
        mono = Image.new("L", size)
        time = Image.new("L", size)
        for f, x, y, w in words:
            ImageDraw.Draw(mono).text((x, y), w, font=face, fill=255, anchor="ls", stroke_width=2)
            l, t, r, b = face.getbbox(w, anchor="ls")
            ImageDraw.Draw(time).rectangle((x + l - 11, y + t - 11, x + r + 11, y + b + 11), fill=f)
        ink = mono.filter(ImageFilter.GaussianBlur(blur))
        Image.merge("RGB", (ink, time, Image.new("L", size))).save(OUTPUT / ("probe_" + name + ".png"))

    # Twenty-six columns at 60 pixels pitch. Leave room under the last baseline for the platen.
    font = ImageFont.truetype(FONTS / NOTICE["font"], 100)
    save("wire", [(f, 120 + 60 * x, 146 + 103 * y, w) for f, y, x, w in KEYS], (1560, 960), font, 0.73)
    notes = SIGNS["envelope_notes"]
    times = iter(onsets("24"))
    for j, length in enumerate((3, 2)):
        face = ImageFont.truetype(FONTS / notes["fonts"][j], 232 if not j else 157)
        lines = notes["lines"][j].split()
        impressions = []
        for row, parts in enumerate([lines[:length], lines[length:]]):
            x = (1680 - face.getlength(" ".join(parts))) / 2
            for w in parts:
                impressions.append((next(times), x, 326 + row * 241, w))
                x += face.getlength(w + " ")
        save(f"note{j}", impressions, (1680, 800), face, 3.5)


if __name__ == "__main__":
    print_masks()
