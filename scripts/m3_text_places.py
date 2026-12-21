"""A sheet of the places in the M3 sets that show scribbles or grey bars where words would be (human interventions 14).

Seven tiles, numbered in song order, each a crop of a 1080p GPU still, with its shot and what is there now; an eighth
tile shows four surfaces that are simply blank. The options for each place are in log/decisions.md, entry 23. Usage
(the project's Python, from the repository's root):

    .venv/bin/python -I scripts/m3_text_places.py

Reads assets/gen/blender/m3/*_1080/ only; writes review/m3/text_places.jpg."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets/gen/blender/m3"
OUT = ROOT / "review/m3/text_places.jpg"
BG, CREAM, GOLD, DIM = "#120a0c", "#fbf3df", "#c8963c", "#9c8f80"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
TW, TH, CAP, HEAD = 960, 540, 70, 70

# (number, shot, what it is, what is there now, still, crop box in the 1920x1080 still or None for the whole frame)
PLACES = [
    ("1", "20", "The evening paper across the alley", "grey blocks for columns", "backstage_1080/b_neighbour.png", (290, 700, 290 + 704, 700 + 380)),
    ("2", "21", "The bar tabs on the spike", "scribbled tabs", "hotel_1080/h_spike.png", (480, 90, 1440, 630)),
    ("3", "28", "The rival clerk's notepad", "scribbles, written as we watch", "rivals_1080/r_notepad.png", None),
    ("4", "38", "The scroll at the hotel desk", "grey dashes for type", "hotel_1080/38_186.png", None),
    ("5", "40", "The probe's own scroll", "grey dashes for type", "club_probe_1080/p_scroll.png", None),
    ("6", "42", "The register's receipt", "letter-like marks", "hotel_1080/42_080.png", None),
    ("7", "44", "The blacklight card", "glowing squiggles", "hotel_1080/h_blacklight.png", (500, 560, 1460, 1080)),
]
BLANKS = [
    ("backstage_1080/b_corridor.png", (0, 120, 420, 356)),
    ("club_probe_1080/p_folder.png", None),
    ("hotel_1080/h_slots.png", None),
    ("rivals_1080/r_panel.png", None),
]


def fit(path, box, w, h):
    im = Image.open(SRC / path).convert("RGB")
    if box:
        im = im.crop(box)
    scale = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def main():
    sheet = Image.new("RGB", (2 * TW, HEAD + 4 * (TH + CAP)), BG)
    draw = ImageDraw.Draw(sheet)
    draw.text((28, HEAD // 2), "M3: where the sets show scribbles or grey bars instead of words", font=ImageFont.truetype(BOLD, 34),
              fill=CREAM, anchor="lm")
    draw.text((2 * TW - 28, HEAD // 2), "options: decisions 23", font=ImageFont.truetype(SANS, 28), fill=GOLD, anchor="rm")
    big, small = ImageFont.truetype(BOLD, 30), ImageFont.truetype(SANS, 26)
    tiles = [(n, f"{n}  ·  shot {s}  ·  {what}", now, fit(p, b, TW, TH)) for n, s, what, now, p, b in PLACES]
    blank = Image.new("RGB", (TW, TH), BG)
    for i, (p, b) in enumerate(BLANKS):
        blank.paste(fit(p, b, TW // 2, TH // 2), ((i % 2) * TW // 2, (i // 2) * TH // 2))
    tiles.append(("", "Blank, not scribbled", "call board, folder pages, mail slots' plates, switch labels", blank))
    for i, (_, title, now, im) in enumerate(tiles):
        x, y = (i % 2) * TW, HEAD + (i // 2) * (TH + CAP)
        sheet.paste(im, (x, y))
        draw.text((x + 20, y + TH + 22), title, font=big, fill=CREAM, anchor="lm")
        draw.text((x + 20, y + TH + 54), "now: " + now, font=small, fill=DIM, anchor="lm")
    for i in range(1, 2):
        draw.line((i * TW, HEAD, i * TW, sheet.height), fill=BG, width=6)
    sheet.save(OUT, quality=88)
    print(OUT, sheet.size)


if __name__ == "__main__":
    main()
