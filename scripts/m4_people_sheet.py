"""M4: one sheet of the people as they are and as photographs would show them (decisions 40; production log 86), for the
human and for Codex's look test (m4_05): each Blender crop beside the same crop of the agent's FLUX.2 test frames (the
people redrawn over the room, scripts/m4_people_mask.py and config/stills.json look_*), and her generated face from a
composite, all at the same pixel scale. → review/m4/people_now.jpg (and the full test frames side by side,
review/m4/people_generated.jpg).
Usage: .venv/bin/python -I scripts/m4_people_sheet.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
B = ROOT / "assets/gen/blender/m4"
G = ROOT / "assets/gen/stills"
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
CW, CH = 900, 560  # one cell
# (label, image, crop box in that image's pixels); pairs: Blender now, then generated
ROWS = [
    (("14 / 32, Blender now", B / "14/14_032.png", (150, 380, 950, 900)),
     ("14 / 32, the people redrawn by FLUX.2 (test)", G / "look_crowd_14/look_crowd_14_s100.png", (150, 380, 950, 900))),
    (("51 / 1, Blender now", B / "51/51_001.png", (0, 60, 1300, 640)),
     ("51 / 1, the people redrawn by FLUX.2 (test)", G / "look_crowd_51/look_crowd_51_s100.png", (0, 60, 1300, 640))),
    (("15b / 50, her hand, Blender now", B / "plates/15b/15b_050.png", (0, 150, 1000, 750)),
     ("15b / 50, the hand redrawn by FLUX.2 (test)", G / "look_hand_15b/look_hand_15b_s100.png", (0, 150, 1000, 750))),
    (("23 / 24, her take (LongCat) over the plate", ROOT / "assets/gen/m4/comp/m4_23_720p_gated_s100/23_024.png",
      (80, 60, 620, 395)),
     ("14 / 32, the whole frame redrawn (test, the room too)", G / "look_room_14/look_room_14_s100.png", (150, 380, 950, 900))),
]


def cell(label, path, box):
    im = Image.open(path).convert("RGB").crop(box)
    im.thumbnail((CW, CH - 34), Image.LANCZOS)
    out = Image.new("RGB", (CW, CH), "#120a0c")
    out.paste(im, ((CW - im.width) // 2, 34))
    ImageDraw.Draw(out).text((10, 6), label, font=FONT, fill="#fbf3df")
    return out


def main():
    sheet = Image.new("RGB", (2 * CW, len(ROWS) * CH), "black")
    for r, pair in enumerate(ROWS):
        for c, spec in enumerate(pair):
            sheet.paste(cell(*spec), (c * CW, r * CH))
    sheet.save(ROOT / "review/m4/people_now.jpg", quality=88)
    full = [G / f"{n}/{n}_s{s}.png" for n in ("look_crowd_14", "look_crowd_51", "look_room_14", "look_hand_15b")
            for s in (100, 101)]
    grid = Image.new("RGB", (2 * 960, 4 * 540), "black")
    for i, p in enumerate(full):
        im = Image.open(p).convert("RGB").resize((960, 540), Image.LANCZOS)
        ImageDraw.Draw(im).text((10, 8), p.stem, font=FONT, fill="#fbf3df")
        grid.paste(im, ((i % 2) * 960, (i // 2) * 540))
    grid.save(ROOT / "review/m4/people_generated.jpg", quality=85)
    print("review/m4/people_now.jpg, review/m4/people_generated.jpg")


if __name__ == "__main__":
    main()
