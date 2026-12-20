"""Spray through a cut stencil. This file runs in the project Python during the build."""

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
spec = json.loads((ROOT / "config/signs.json").read_text())["fixed_board"]
rng = np.random.default_rng(json.loads((ROOT / "config/seeds.json").read_text())["main"])
w, h = 4320, 880
sheet = Image.new("L", (w, h))
draw = ImageDraw.Draw(sheet)
font = ImageFont.truetype(str(ROOT / "remotion/public/fonts" / spec["font"]), 755)
word = spec["text"]
left, bottom, right, top = draw.textbbox((0, 0), word, font=font)
tracking = 31
x = (w - right - left - tracking * (len(word) - 1)) // 2
y = (h - top - bottom) // 2
for letter in word:
    draw.text((round(x), y), letter, font=font, fill=248)
    x += draw.textlength(letter, font=font) + tracking
# One pair of continuous narrow ties across the whole stencil.
for z in [h * 0.39, h * 0.65]:
    draw.rectangle((0, z - 8, w, z + 8), fill=0)
a = np.array(sheet, dtype=np.float32)
halo = np.array(sheet.filter(ImageFilter.GaussianBlur(10)), dtype=np.float32)
fog = np.array(sheet.filter(ImageFilter.GaussianBlur(23)), dtype=np.float32)
fuzz = rng.random(a.shape, dtype=np.float32)
a = 0.942 * a + 0.058 * halo + np.where(fuzz < 0.0011 * fog, 104, 0)
a *= np.where(rng.random(a.shape) < 0.015, 0.37, 1)
Image.fromarray(np.clip(a, 0, 255).astype("uint8")).save(
    ROOT / "assets/gen/blender/lib/stencil.png"
)
