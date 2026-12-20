"""Labelled sheets of a set's full-size GPU renders, for the human. Usage:
.venv/bin/python blender/m3_sheet.py <folder of PNGs> <out.jpg> <title> <name[=label]> ..."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

folder, out, title, *names = sys.argv[1:]
W, H, BAR, COLS = 960, 540, 34, 2
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 19)
rows = -(-len(names) // COLS)
sheet = Image.new("RGB", (W * COLS, (H + BAR) * rows), "#120a0c")
draw = ImageDraw.Draw(sheet)
for i, item in enumerate(names):
    name, _, label = item.partition("=")
    x, y = W * (i % COLS), (H + BAR) * (i // COLS)
    with Image.open(Path(folder) / f"{name}.png") as image:
        sheet.paste(image.convert("RGB").resize((W, H), Image.LANCZOS), (x, y + BAR))
    draw.text((x + 10, y + 6), f"{i + 1}. {label or name}", font=font, fill="#fbf3df")
    if i % COLS == COLS - 1:
        draw.text((x + W - 10, y + 6), title, font=font, fill="#c8963c", anchor="ra")
sheet.save(out, quality=90)
print(out, sheet.size)
