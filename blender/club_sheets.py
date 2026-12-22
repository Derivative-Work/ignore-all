"""Project Python. Contact prints from the PNGs, plus adjacent-frame brightness check."""

from PIL import Image, ImageFont, ImageDraw
import numpy as np
from pathlib import Path

root = Path(__file__).resolve().parents[1]
out = root / "review/m3"
stills = root / "assets/gen/blender/m3/club_inserts"
motion = root / "scratch/ci/motion_fix"
frames = {
    25: [1, 25, 49, 72, 73, 88, 108, 125],
    35: [1, 71, 72, 111, 135, 169, 182, 211],
    49: [1, 13, 26, 41, 54, 64, 77, 90],
    54: [1, 2, 92, 188, 189, 198, 215, 300],
    55: [1, 3, 5, 6, 7, 8, 55, 112],
}


def sheet(paths, name, w=480, n=4):
    h = w * 9 // 16
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 17)
    page = Image.new("RGB", (w * n, (h + 31) * ((len(paths) + n - 1) // n)), "#120c10")
    draw = ImageDraw.Draw(page)
    for i, p in enumerate(paths):
        with Image.open(p) as im:
            x, y = i % n * w, i // n * (h + 31)
            page.paste(im.resize((w, h), Image.Resampling.LANCZOS), (x, y + 31))
        label = p.stem.replace("c_", "Detail   ").replace("_", "    /    ")
        draw.text((x + 12, y + 5), label, font=font, fill="#f7e6c9")
        if i % n == n - 1:
            draw.text(
                (x + w - 12, y + 5),
                "The Glass Room   •   Inserts",
                font=font,
                fill="#cea459",
                anchor="ra",
            )
    page.save(out / name, quality=95, subsampling=0)


if __name__ == "__main__":
    for s, picks in frames.items():
        take = motion / str(s)
        if s == 35:
            sheet([take / f"35_{f:03}.png" for f in picks], "club_inserts_35.jpg")
            continue
        paths = [take / f"{s}_{f:03}.png" for f in range(1, picks[-1] + 1)]
        if not paths[-1].exists():
            continue
        sheet([paths[i - 1] for i in picks], f"club_inserts_{s}.jpg")
        jumps = []
        prev = None
        for i, path in enumerate(paths):
            with Image.open(path) as im:
                assert im.size == (640, 360)
                y = np.asarray(im.convert("L"), dtype=np.int16)
            if i:
                jumps.append((round(float(abs(y - prev).mean()), 2), i + 1))
            prev = y
        print(s, len(paths), sorted(jumps, reverse=True)[:6])
    prints = []
    for shot, details in (
        (25, ("cards",)),
        (35, ("crowd", "wayout")),
        (49, ("ring",)),
        (54, ()),
        (55, ("tote", "flap")),
    ):
        prints.extend(sorted(stills.glob(f"{shot}_*.png")))
        prints.extend(stills / f"c_{name}.png" for name in details)
    if all(p.is_file() for p in prints):
        sheet(prints, "club_inserts.jpg", 480, 5)
