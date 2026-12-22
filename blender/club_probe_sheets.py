"""Project Python. Contact prints from the PNGs, plus adjacent-frame brightness check."""

from PIL import Image, ImageFont, ImageDraw
import numpy as np
from pathlib import Path

root = Path(__file__).resolve().parents[1]
out = root / "review/m3"
stills = root / "assets/gen/blender/m3/club_probe"
motion = root / "scratch/cp/probe_motion"
frames = {
    6: [1, 4, 19, 29, 35, 39, 45, 50],
    22: [1, 5, 29, 51, 99, 189, 295, 382],
    24: [1, 15, 31, 42, 59, 68, 71, 128],
    40: [1, 45, 79, 128, 149, 157, 165, 192],
    41: [1, 19, 30, 32, 43, 51, 75, 94],
    45: [1, 12, 25, 36, 43, 51, 58, 145],
    46: [1, 4, 12, 30, 39, 46, 52, 63],
    48: [1, 30, 81, 92, 140, 176, 230, 256],
    53: [1, 2, 3, 4, 6, 10, 18, 25],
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
        label = p.stem.replace("p_", "Detail   ").replace("_", "    /    ")
        draw.text((x + 12, y + 5), label, font=font, fill="#f7e6c9")
        if i % n == n - 1:
            draw.text(
                (x + w - 12, y + 5),
                "The Glass Room   •   Volunteer",
                font=font,
                fill="#cea459",
                anchor="ra",
            )
    page.save(out / name, quality=95, subsampling=0)


if __name__ == "__main__":
    for s, picks in frames.items():
        take = root / "scratch/band/motion" / str(s)
        if not take.exists():
            take = root / "scratch/cp/motion_fix" / str(s)
        if not take.exists():
            take = motion
        if s == 41 and (take / "41_094.png").exists():
            sheet([take / f"41_{f:03}.png" for f in picks], "club_probe_41.jpg")
            continue
        paths = [take / f"{s}_{f:03}.png" for f in range(1, picks[-1] + 1)]
        if not paths[-1].exists():
            continue
        sheet([paths[i - 1] for i in picks], f"club_probe_{s}.jpg")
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
        (6, ()),
        (22, ()),
        (24, ("envelope", "note")),
        (40, ("scroll", "card")),
        (41, ()),
        (45, ("folder", "tube")),
        (46, ()),
        (48, ("teletype", "paper", "band")),
        (53, ()),
    ):
        prints.extend(sorted(stills.glob(f"{shot}_*.png")))
        prints.extend(stills / f"p_{name}.png" for name in details)
    if all(p.is_file() for p in prints):
        sheet(prints, "club_probe.jpg", 480, 5)
