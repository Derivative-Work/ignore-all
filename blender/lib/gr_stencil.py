"""Project Python. Grain and saw tracks below a separate cut stencil, at four pixels/mm."""

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
dest = ROOT / "assets/gen/blender/lib"
rng = np.random.default_rng(json.loads((ROOT / "config/seeds.json").read_text())["main"])
w, h = 4320, 880


def save(pixels, name):
    Image.fromarray(np.clip(pixels, 0, 255).astype("uint8")).save(dest / name)


def stencil():
    spec = json.loads((ROOT / "config/signs.json").read_text())["fixed_board"]
    sheet = Image.new("L", (w, h))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype(str(ROOT / "remotion/public/fonts" / spec["font"]), 755)
    word = spec["text"]
    left, bottom, right, top = draw.textbbox((0, 0), word, font=font)
    tracking = 31
    x = (w - right - left - tracking * (len(word) - 1)) // 2
    y = (h - top - bottom) // 2
    for letter in word:
        draw.text((round(x), y), letter, font=font, fill=251)
        dx = draw.textlength(letter, font=font)
        if letter == "D":
            # Find the counter between the stem and the bowl. Two ties
            # on the same vertical keep the island from twisting.
            centre = np.asarray(sheet)[h // 2, round(x) : round(x + dx)] > 125
            edges = np.flatnonzero(centre[:-1] != centre[1:])
            assert len(edges) == 4
            tie = round(x + (edges[1] + edges[2]) * 0.5)
            draw.rectangle((tie - 11, 0, tie + 11, h), fill=0)
        elif letter == "I":
            drip = x + dx * 0.3
            lip = y + top - 2
            draw.polygon(
                [(drip - 7, lip), (drip + 5, lip), (drip + 2, lip + 28), (drip - 3, lip + 31)],
                fill=212,
            )
            draw.ellipse((drip - 4, lip + 26, drip + 3, lip + 34), fill=206)
        x += dx + tracking

    dense = np.asarray(sheet, dtype=np.float32) / 255
    close = np.asarray(sheet.filter(ImageFilter.GaussianBlur(7)), dtype=np.float32) / 255
    lifted = sheet.filter(ImageFilter.GaussianBlur(27))
    fog = np.roll(np.asarray(lifted, dtype=np.float32) / 255, (7, 11), (0, 1))
    grain = rng.random(dense.shape, dtype=np.float32)
    # Fine mist with larger spatters thrown down and to the right.
    flecks = Image.fromarray(np.uint8(grain < 0.063 * fog) * 195).filter(ImageFilter.MaxFilter(3))
    pigment = 0.918 * dense + 0.073 * close + 0.137 * fog * (1 - dense)
    pigment *= np.where(rng.random(dense.shape) < 0.013, 0.48, 1)
    pigment += (1 - dense) * np.asarray(flecks) / 255
    save(255 * pigment, "stencil.png")


def noise(sx, sy):
    field = rng.standard_normal((sy, sx), dtype=np.float32)
    return np.asarray(Image.fromarray(field).resize((w, h), Image.Resampling.BICUBIC))


def pine():
    x = (np.arange(w, dtype=np.float32)[None, :] + 0.5) / 4 - 540
    y = 110 - (np.arange(h, dtype=np.float32)[:, None] + 0.5) / 4
    # Deflect the growth rings around the two branch stubs. Preserve
    # continuity of each dark latewood band along the sawn face.
    field = (
        y
        + 0.015 * x
        + 2.3 * np.sin(0.006 * x + 0.027 * y)
        + 0.58 * noise(6, 9)
        + 0.081 * noise(68, 32)
    )
    knots = np.zeros((h, w), dtype=np.float32)
    for cx, cy, r, tilt in [(-386, -17, 18, 0.18), (394, 47, 12, -0.28)]:
        u = (x - cx) / r
        v = (y - cy) / r - tilt * u * np.exp(-0.12 * u * u)
        d = np.hypot(u, 1.47 * v) + 0.031 * noise(135, 22)
        field -= v * r * 0.79 * np.exp(-0.037 * u**2 - 0.274 * v**2)
        rings = 0.57 + 0.31 * np.sin(36 * d + 1.03 * np.sin(10 * d)) + 0.16 * noise(84, 49)
        knots += np.where(d < 1.07, 46 + 52 * rings, 0) + 31 * np.exp(-(((d - 1.09) / 0.091) ** 2))
        knots += 28 * np.exp(-d * d * 5) + 8 * np.exp(-(((d - 1.32) / 0.16) ** 2))
    phase = (
        field * 0.158
        + 0.49 * np.sin(field * 0.074)
        + 0.34 * np.sin(field * 0.186)
        + 0.02 * noise(63, 211)
    )
    grain = phase - np.floor(phase)
    band = np.exp(-(((grain - 0.82) / 0.088) ** 2))
    light = (
        7 * np.sin(phase * 6.28)
        - (25 + 7 * noise(4, 51)) * band
        - 10 * np.exp(-(((grain - 0.73) / 0.19) ** 2))
    )
    fibres = noise(39, 330) * 4.9 + noise(168, 604) * 2.8 + noise(w, h) * 3.3
    # A tooth leaves a transverse scratch with a pale raised lip.
    arc = x - 0.106 * y + 0.00048 * (y + 17) ** 2 + 0.1 * noise(21, 26)
    kerf = arc * 0.257 + 0.41 * np.sin(0.094 * arc) + 0.26 * np.sin(0.25 * arc)
    tooth = kerf - np.floor(kerf)
    cut = np.exp(-(((tooth - 0.46) / 0.06) ** 2)) - np.exp(-(((tooth - 0.63) / 0.082) ** 2))
    cut *= np.clip(6 + 6 * noise(96, 7) + 5 * noise(14, 6), 0, 24)
    ends = np.clip((abs(x) - 518) / 22 + 0.082 * noise(69, 69), 0, 1)
    chipped = ends * (43 + np.abs(noise(110, 124)) * 26)
    tone = light + fibres + 3.51 * noise(3, 9) - knots - cut - chipped
    channels = [base + weight * tone for base, weight in [(211, 0.86), (162, 1.02), (104, 0.87)]]
    save(np.stack(channels, axis=-1), "pine.png")
    save(148 + fibres * 2.11 - knots * 0.27 - 24 * band - 3.3 * cut - 0.85 * chipped, "sawn.png")


if __name__ == "__main__":
    stencil()
    pine()
