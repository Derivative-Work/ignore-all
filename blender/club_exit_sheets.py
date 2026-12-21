"""Project Python. Check the complete exit pass and make review prints from the PNGs."""

from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
REVIEW = ROOT / "review/m3"
DETAILS = ("e_rise", "e_jacket", "e_walk", "e_table")
STILLS = (1, 6, 18, 30, 40, 60, 86)
STRIP = (1, 6, 18, 30, 40, 47, 60, 86)


def print_sheet(rows, name, width, dimensions):
    height = width * 9 // 16
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 17)
    page = Image.new("RGB", (4 * width, (height + 31) * len(rows)), "#120c10")
    draw = ImageDraw.Draw(page)
    for row, paths in enumerate(rows):
        y = row * (height + 31)
        for i, path in enumerate(paths):
            x = (4 - len(paths)) * width // 2 + i * width
            with Image.open(path) as im:
                assert im.size == dimensions, path
                page.paste(im.resize((width, height), Image.Resampling.LANCZOS), (x, y + 31))
            label = path.stem.replace("e_", "Detail   ").replace("_", "    /    ")
            draw.text((x + 12, y + 5), label, font=font, fill="#f7e6c9")
        draw.text(
            (x + width - 12, y + 5), "The Glass Room   •   Exit", font=font, fill="#cea459", anchor="ra"
        )
    page.save(REVIEW / name, quality=95, subsampling=0)


def motion():
    directory = ROOT / "scratch/ce/exit_motion"
    frames = [directory / f"32_{i:03}.png" for i in range(1, 87)]
    previous = None
    changes = []
    for i, path in enumerate(frames, 1):
        with Image.open(path) as im:
            assert im.size == (640, 360), path
            y = np.asarray(im.convert("L"), dtype=np.int16)
        if previous is not None:
            changes.append((round(float(abs(y - previous).mean()), 3), i))
        previous = y
    print(len(frames), "frames. Largest adjacent luma changes", sorted(changes, reverse=True)[:6])
    strip = [frames[i - 1] for i in STRIP]
    print_sheet((strip[:4], strip[4:]), "club_exit_32.jpg", 480, (640, 360))


def contact():
    directory = ROOT / "assets/gen/blender/m3/club_exit"
    views = [directory / f"32_{i:03}.png" for i in STILLS]
    details = [directory / f"{name}.png" for name in DETAILS]
    print_sheet((views[:4], views[4:], details), "club_exit.jpg", 560, (1280, 720))


if __name__ == "__main__":
    motion()
    contact()
