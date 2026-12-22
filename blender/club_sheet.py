"""Run with .venv/bin/python blender/club_sheet.py after the stills."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parents[1]
source = root / "assets/gen/blender/m3/club"
labels = [
    "3_001",
    "3_035",
    "3_069",
    "wide",
    "4",
    "5",
    "6",
    "plan",
    "d_booth",
    "d_table",
    "d_curtain",
    "d_valance",
    "d_mic",
    "d_band",
    "d_owner",
    "d_tv",
    "d_tv_static",
    "d_wall",
    "d_ceiling",
    "d_window",
    "d_bar",
    "d_bass",
    "d_owner_side",
    "d_foot",
    "d_setting",
]
sheet = Image.new("RGB", (5 * 496, 5 * 310), "#160b0c")
draw = ImageDraw.Draw(sheet)
font = ImageFont.truetype("DejaVuSans.ttf", 16)
for i, name in enumerate(labels):
    x, y = i % 5 * 496, i // 5 * 310
    with Image.open(source / (name + ".png")) as image:
        assert image.size == (1280, 720)
        sheet.paste(image.resize((480, 270), Image.Resampling.LANCZOS), (x + 8, y + 32))
    draw.text((x + 10, y + 6), "GLASS ROOM   /   M3", font=font, fill="#c8963c")
    draw.text((x + 486, y + 6), name, font=font, fill="#fbf3df", anchor="ra")
sheet.save(root / "review/m3/club.jpg", quality=94, subsampling=0)
