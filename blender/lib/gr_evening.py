"""Newsprint plate. Dimensions in millimetres along the folded sheet."""

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
DEST = ROOT / "assets/gen/blender/lib/evening.png"
SPEC = json.loads((ROOT / "config/signs.json").read_text())["evening_paper"]
S = 12
WIDTH, HEIGHT = 234, 165
POINTS = 8.5
LEAD = 3.33
COLUMNS = 4


def font(index, size):
    return ImageFont.truetype(ROOT / "remotion/public/fonts" / SPEC["fonts"][index], size)


def heading(page, field, index, top, height):
    # Cast condensed display type independently of the body measure.
    face = font(index, 580)
    text = SPEC[field]
    x, y, r, b = face.getbbox(text)
    line = Image.new("L", (r - x, b - y))
    ImageDraw.Draw(line).text((-x, -y), text, 255, face)
    line = line.crop(line.getbbox()).resize((222 * S, height * S), Image.Resampling.LANCZOS)
    page.paste(line, (6 * S, top * S))


def wrap(text, face, measure):
    lines = []
    line = ""
    for word in text.split(" "):
        candidate = line + " " + word if line else word
        if face.getlength(candidate) > measure:
            lines.append(line)
            line = word
        else:
            line = candidate
    assert " ".join([*lines, line]) == text
    return [*lines, line]


def compose():
    page = Image.new("L", (WIDTH * S, HEIGHT * S))
    draw = ImageDraw.Draw(page)
    for y, weight in [(9, 6), (50, 10), (52, 4), (80, 6)]:
        draw.line((6 * S, y * S, 228 * S, y * S), 255, weight)
    heading(page, "masthead", 0, 13, 33)
    heading(page, "headline", 1, 56, 20)
    measure = 55 * S
    face = font(2, round(POINTS * S * 25.4 / 72))
    lead = round(LEAD * S)
    paras = [wrap(p, face, measure - 3 * S) for p in SPEC["body"]]
    # Keep a paragraph intact, including below the visible fold at 127 mm.
    # Column breaks after complete paragraphs. Balance the measures without
    # stranding the short fifth paragraph by itself under the lip.
    breaks = (2, 4, 6, 7)
    at = 0
    for col in range(COLUMNS):
        start = (7 + col * 55) * S
        if col:
            draw.line((start, 83 * S, start, 150 * S), 238, 3)
        y = 86 * S
        while at < breaks[col]:
            assert y + (len(paras[at]) - 1) * lead <= 150 * S
            for j, line in enumerate(paras[at]):
                words = line.split(" ")
                x = start + 1.5 * S
                if len(words) == 1 or j == len(paras[at]) - 1:
                    draw.text((x, y), line, 255, face, anchor="ls")
                else:
                    lengths = [face.getlength(w) for w in words]
                    gap = (measure - 3 * S - sum(lengths)) / (len(words) - 1)
                    for word, width in zip(words, lengths):
                        draw.text((x, y), word, 255, face, anchor="ls")
                        x += width + gap
                y += lead
            print("Column", col + 1, "paragraph", at + 1, "to", (y - lead) / S, "mm")
            at += 1
    assert at == len(paras)
    return page


def main():
    page = compose()
    # A little ink gain in soft stock and uneven coverage from the press.
    rng = np.random.default_rng(json.loads((ROOT / "config/seeds.json").read_text())["main"])
    a = np.asarray(page.filter(ImageFilter.GaussianBlur(0.46)), dtype="f")
    ink = np.clip(a * rng.normal(0.991, 0.031, a.shape), 0, 255).astype("uint8")
    Image.fromarray(ink).save(DEST)


if __name__ == "__main__":
    main()
