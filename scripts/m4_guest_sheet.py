"""M4: the guests seen close, each as Blender renders them now beside the FLUX.2 references Codex models them against
(human interventions 30; config/stills.json guest_*): the figure, the picked front / three-quarter / profile sheet and the
picked shout (config/picks.json "stills"), one row a guest, labelled with where the guest is seen. Missing picks are left
blank. → review/m4/guest_refs.jpg
Usage: .venv/bin/python -I scripts/m4_guest_sheet.py
"""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
T, K = ROOT / "assets/gen/blender/m4/people_test", ROOT / "assets/gen/blender/m4/51"
STILLS = ROOT / "assets/gen/stills"
CFG = json.load(open(ROOT / "config/stills.json"))["items"]
PICKS = json.load(open(ROOT / "config/picks.json"))["stills"]
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 24)
H, BAR = 420, 40
# the figure now: (image, crop box or None for the whole frame)
NOW = {"blue": (T / "blue_before.png", None), "glass": (T / "listen_before.png", None),
       "redstole": (T / "toast_before.png", None),
       "left51": (K / "51_001.png", (60, 150, 560, 650)), "moustache51": (K / "51_001.png", (680, 260, 1030, 610)),
       "shawl51": (K / "51_001.png", (1150, 100, 1700, 650)), "grey51": (K / "51_295.png", (650, 280, 1150, 780)),
       "bob51": (K / "51_295.png", (1100, 250, 1600, 750)), "owner": (T / "owner_before.png", None)}


def fit(path, box, h):
    im = Image.open(path).convert("RGB")
    if box:
        im = im.crop(box)
    return im.resize((round(im.width * h / im.height), h), Image.LANCZOS)


def picked(item):
    pick = PICKS.get(item)
    return STILLS / item / f"{pick}.png" if pick else None


def main():
    rows = []
    for k, (src, box) in NOW.items():
        sheet = picked("guest_owner_back" if k == "owner" else f"guest_{k}_sheet")
        shout = None if k == "owner" else picked(f"guest_{k}_shout")
        cells = [fit(src, box, H)] + [fit(p, None, H) for p in (sheet, shout) if p]
        where = CFG["guest_owner_back" if k == "owner" else f"guest_{k}_sheet"]["for"]
        row = Image.new("RGB", (sum(c.width for c in cells) + 10 * len(cells), H + BAR), "#120a0c")
        ImageDraw.Draw(row).text((10, 8), f"{k}: {where}  ·  Blender now | reference sheet | shout", font=FONT,
                                 fill="#fbf3df")
        x = 0
        for c in cells:
            row.paste(c, (x, BAR))
            x += c.width + 10
        rows.append(row)
    w = max(r.width for r in rows)
    out = Image.new("RGB", (w, sum(r.height for r in rows)), "#120a0c")
    y = 0
    for r in rows:
        out.paste(r, (0, y))
        y += r.height
    out.thumbnail((3000, 6000), Image.LANCZOS)
    out.save(ROOT / "review/m4/guest_refs.jpg", quality=88)
    print("review/m4/guest_refs.jpg", out.size)


if __name__ == "__main__":
    main()
