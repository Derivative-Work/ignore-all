"""Run .venv/bin/python blender/club_ink.py once for the ink and enamel masks."""

from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageFont, ImageFilter

root = Path(__file__).resolve().parents[1]
signs = json.loads((root / "config/signs.json").read_text())
dest = root / "assets/gen/blender/lib"
dest.mkdir(exist_ok=True, parents=True)


def mask(spec, text, size, path):
    w, h = size
    font = ImageFont.truetype(str(root / "remotion/public/fonts" / signs[spec]["font"]), 720)
    left, top, right, bottom = font.getbbox(text)
    ink = Image.new("L", (right - left + 30, bottom - top + 30))
    pen = ImageDraw.Draw(ink)
    pen.text(
        (15 - left, 15 - top), text, font=font, fill=255, stroke_width=6 if spec == "place_cards" else 0
    )
    scale = (
        min(0.83 * w / ink.width, 0.78 * h / ink.height)
        if spec == "place_cards"
        else 0.86 * h / ink.height
    )
    ink = ink.resize((round(ink.width * scale), round(ink.height * scale)), Image.Resampling.LANCZOS)
    page = Image.new("L", size)
    page.paste(ink, ((w - ink.width) // 2, (h - ink.height) // 2))
    page.filter(ImageFilter.GaussianBlur(0.92)).save(dest / path)


if __name__ == "__main__":
    for i, name in enumerate(signs["place_cards"]["names"]):
        mask("place_cards", name, (1920, 960), f"guest{i}.png")
    before, after = map(int, signs["tote_board"]["numbers"])
    # A decimal carry. These are the ten positions of the running units drum.
    for count in range(before, after + 9):
        digit = str(count % 10)
        mask("tote_board", digit, (1280, 1728), f"wheel{digit}.png")
