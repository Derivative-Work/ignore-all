"""Project Python. Use 'scroll' alone to reprint only shot 40.
The other masters store ink in red and impression time in green.
"""

from pathlib import Path
import json
import sys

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


def scroll_rows():
    """Set whole entries down each leaf, from the left claw to the right.

    Coordinates are millimetres from the top left of the open concertina.
    Entry zero is the opening message. Leave a line feed between sign-offs.
    """
    from textwrap import wrap

    lines = SIGNS["probe_scroll"]["lines"]
    starts = (0, 1, 4, 6, 8, 10, 13, 15, 17, 19, 21)
    assert len(lines) == starts[-1]
    for leaf, (start, end) in enumerate(zip(starts, starts[1:])):
        rows = []
        for entry in range(start, end):
            if rows:
                rows.append("")
            words = wrap(lines[entry], 11, break_long_words=False, break_on_hyphens=False)
            if entry == 16:
                # The last two words run as a single line into the empty
                # foot of the next column. The hyphen falls at the fold.
                words[-2:] = [" ".join(words[-2:])]
            assert " ".join(words) == lines[entry]
            rows.extend(words)

        # The probe grips the outside leaves 74 mm down. Set short
        # lines opposite the claws, with a two-space inset on the left.
        feed = min(11.3, 187 / (len(rows) - 1))
        if leaf == 0:
            feed = 13
        elif leaf == 9:
            feed = 10.3
        for line, row in enumerate(rows):
            if not row:
                continue
            x = 4.2
            if leaf == 0 and line == 5:
                x = 17
            # Close the spacing on long words, keeping each slug at full size.
            pitch = 6.2
            if len(row) in (12, 13):
                x, pitch = 2, 73 / len(row)
            elif len(row) > 13:
                assert leaf == 7 and len(row) == 25
                x, pitch = 5, 6
            yield 77 * leaf + x, 11.5 + line * feed, pitch, row


def scroll_print():
    """A single full-colour strike on the same cream stock as the hotel roll."""
    import random
    from PIL import Image, ImageChops, ImageDraw, ImageFont

    rng = random.Random(json.loads((ROOT / "config/seeds.json").read_text())["main"])
    # Eight texels/mm. The 204 mm rise and 36 mm slant give a 207 mm page.
    scale = 8
    stock = Image.new("RGB", (770 * scale, 207 * scale), "#f1e3ca")
    face = ImageFont.truetype(FONTS / SIGNS["probe_scroll"]["font"], 81)
    mask = Image.new("L", stock.size)
    draw = ImageDraw.Draw(mask)
    for x, y, pitch, row in scroll_rows():
        for i, char in enumerate(row):
            if char == " ":
                continue
            # Slight baseline play and changing strike pressure. Keep the
            # outline crisp even where the ink ribbon is running dry.
            pos = round(scale * (x + i * pitch)), round(scale * y) + rng.randint(-1, 1)
            draw.text(pos, char, rng.randint(235, 255), font=face, anchor="ls",
                      stroke_width=1 if pitch < 6 else 2)

    grain = Image.frombytes("L", mask.size, rng.randbytes(mask.width * mask.height))
    pressure = grain.point(lambda n: 255 - 57 * (n / 255) ** 6)
    stock.paste("#130f17", (0, 0), ImageChops.multiply(mask, pressure))
    OUTPUT.mkdir(exist_ok=True, parents=True)
    stock.save(OUTPUT / "probe_scroll.png")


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
    if "scroll" not in sys.argv[1:]:
        print_masks()
    scroll_print()
