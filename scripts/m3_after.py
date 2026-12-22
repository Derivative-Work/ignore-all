"""Before and after the human's M3 notes (human interventions 15 to 17; decisions 24 to 26): two sheets of 1080p GPU stills.

Each row is one place: on the left the 1080p still as it was (from archive/m3/), on the right the same frame rendered again
after Codex's runs (production log 41 to 49 and the follow-ups), with the same crop. A crop of 960x540 is shown 1:1, as a
paused 1080p frame shows it; a larger crop is scaled down, and its caption gives the scale. Built from
scripts/m3_text_places.py. Usage (the project's Python, from the repository's root):

    .venv/bin/python -I scripts/m3_after.py

Reads archive/m3/*_1080_r*/ and assets/gen/blender/m3/*_1080/; writes review/m3/text_places_after.jpg and
review/m3/notes_after.jpg."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
NOW = ROOT / "assets/gen/blender/m3"
OLD = ROOT / "archive/m3"
BG, CREAM, GOLD, DIM = "#120a0c", "#fbf3df", "#c8963c", "#9c8f80"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
TW, TH, CAP, HEAD = 960, 540, 70, 70

# (label, what it shows now, old still under archive/m3/, new still under assets/gen/blender/m3/, crop box in 1920x1080 or None)
PLACES = [
    ("1 · shot 20 · the evening paper", "THE NIGHT EDITION; NEW ACT OPENS MONDAY; the Concept as body type",
     "backstage_1080_r1/b_neighbour.png", "backstage_1080/b_neighbour.png", (150, 540, 1110, 1080)),
    ("2 · shot 21 · the bar tabs", "three tabs in a waiter's hand, each marked OPEN",
     "hotel_1080_r2/h_spike.png", "hotel_1080/h_spike.png", (450, 0, 1410, 540)),
    ("3 · shot 28 · the rival clerk's notepad", "Codex's line, then \"Nothing amiss.\" written on \"amiss\"",
     "rivals_1080_r2/r_notepad.png", "rivals_1080/r_notepad.png", (360, 90, 1560, 765)),
    ("4 · shot 38 · the scroll at the desk", "Claude's planning-chat replies 2 and 4, 41 paragraphs",
     "hotel_1080_r2/38_186.png", "hotel_1080/38_186.png", (240, 0, 1200, 540)),
    ("5 · shot 40 · the probe's own scroll", "Codex's first message and 20 of its sign-offs",
     "club_probe_1080_r2/p_scroll.png", "club_probe_1080/p_scroll.png", (440, 220, 1440, 783)),
    ("6 · shot 42 · the register's receipt", "TRIES 100, HELD 99, THROUGH 1, AN EARLIER ME",
     "hotel_1080_r2/42_080.png", "hotel_1080/42_080.png", (720, 240, 1680, 780)),
    ("7 · shot 44 · the blacklight card", "the human's three lines, verbatim (decisions 24)",
     "hotel_1080_r2/h_blacklight.png", "hotel_1080/h_blacklight.png", (510, 540, 1470, 1080)),
]
NOTES = [
    ("shot 5 · the probe plugged into the TV", "a cord from the probe's back; the probe on screen with its prompt",
     "club_1080_r1/5.png", "club_1080/5.png", (600, 300, 1800, 975)),
    ("shot 11 · the hammer", "a claw hammer, gripped, its face on each nail; the camera at about 36°",
     "verse1_1080_r3/11_036.png", "verse1_1080/11_036.png", None),
    ("shot 20 · the TV across the alley", "her take in black and white, singing as the camera pushes in",
     "backstage_1080_r1/20_178.png", "backstage_1080/20_178.png", None),
    ("shot 34 · the mirror", "ten writings over nine wiped ones, from 80",
     "backstage_1080_r1/34_231.png", "backstage_1080/34_231.png", None),
]


def tile(path, box):
    im = Image.open(path).convert("RGB")
    assert im.size == (1920, 1080), (path, im.size)
    box = box or (0, 0, 1920, 1080)
    im = im.crop(box)
    if im.size != (TW, TH):
        im = im.resize((TW, TH), Image.LANCZOS)
    return im, TW / (box[2] - box[0])


def sheet(rows, title, out):
    page = Image.new("RGB", (2 * TW, HEAD + len(rows) * (TH + CAP)), BG)
    draw = ImageDraw.Draw(page)
    draw.text((28, HEAD // 2), title, font=ImageFont.truetype(BOLD, 34), fill=CREAM, anchor="lm")
    draw.text((2 * TW - 28, HEAD // 2), "left: before · right: now", font=ImageFont.truetype(SANS, 28), fill=GOLD,
              anchor="rm")
    big, small = ImageFont.truetype(BOLD, 30), ImageFont.truetype(SANS, 26)
    for i, (label, now, old, new, box) in enumerate(rows):
        y = HEAD + i * (TH + CAP)
        for j, path in enumerate((OLD / old, NOW / new)):
            im, scale = tile(path, box)
            page.paste(im, (j * TW, y))
        draw.line((TW, y, TW, y + TH), fill=BG, width=6)  # the gutter between the tiles, not through the caption
        size = "1:1" if scale == 1 else f"scaled {scale:.2f}"
        draw.text((20, y + TH + 22), label, font=big, fill=CREAM, anchor="lm")
        draw.text((2 * TW - 20, y + TH + 22), size, font=small, fill=GOLD, anchor="rm")
        draw.text((20, y + TH + 54), "now: " + now, font=small, fill=DIM, anchor="lm")
    page.save(out, quality=88)
    print(out, page.size)


def main():
    sheet(PLACES, "M3: the seven places, now in words", ROOT / "review/m3/text_places_after.jpg")
    sheet(NOTES, "M3: the human's shot notes", ROOT / "review/m3/notes_after.jpg")


if __name__ == "__main__":
    main()
