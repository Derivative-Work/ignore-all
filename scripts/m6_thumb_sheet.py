"""Thumbnail candidates for question 66 (docs/plan.md), from the 1080 frames before the film look (Edit.tsx adds the look,
the grain and the gate in the edit; the thumbnail would be made as a still with the same look once one is picked).
Three frames each: 51's watch before the probe (51f) and its crowd on their feet (51a, 51b), 54's tote board at 99 with
the shout, 53's probe close-up ("No."), 26's marquee across the street.
→ review/m6/thumbnail_candidates.jpg
Usage: .venv/bin/python -I scripts/m6_thumb_sheet.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
ROWS = [
    ("51: the watch before the probe", "assets/gen/m6/comp/m4_51_720p_gated_s102", "51", (215, 262, 300)),
    ("51: the crowd on its feet", "assets/gen/m6/comp/m4_51_720p_gated_s102", "51", (30, 60, 380)),
    ("54: the tote board at 99, the shout", "assets/gen/m6/hybrid/54/s102", "54", (40, 150, 260)),
    ("53: the probe, \"No.\"", "assets/gen/blender/m6/53", "53", (5, 13, 22)),
    ("26: the marquee across the street", "assets/gen/blender/m6/26", "26", (30, 60, 90)),
]
TW, TH = 640, 360


def main():
    page = Image.new("RGB", (3 * TW + 40, len(ROWS) * (TH + 40) + 10), "#151215")
    d = ImageDraw.Draw(page)
    for r, (title, folder, shot, frames) in enumerate(ROWS):
        y = 10 + r * (TH + 40)
        for c, f in enumerate(frames):
            x = 10 + c * (TW + 10)
            with Image.open(ROOT / folder / f"{shot}_{f:03}.png") as im:
                page.paste(im.convert("RGB").resize((TW, TH), Image.Resampling.LANCZOS), (x, y + 30))
            d.text((x, y + 4), f"{title}  /  {f:03}" if c == 0 else f"{f:03}", font=F, fill="#ffca68")
    page.save(ROOT / "review/m6/thumbnail_candidates.jpg", quality=88)


if __name__ == "__main__":
    main()
