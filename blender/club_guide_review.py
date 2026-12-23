"""Validate the M4 club and street guides and pair the key poses for review.

Adapted from blender/verse1_guide_review.py.
Run .venv/bin/python -B blender/club_guide_review.py after club_guides.py.
"""

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
PLATES = ROOT / "assets/gen/blender/m4/plates"
TIMING = {s["id"]: s for s in json.loads((ROOT / "timing/map.json").read_text())["shots"]}
FOLDERS = ("depth", "standin_mask")
FONT = ROOT / "remotion/public/fonts/Jost-VF.ttf"


def load(path):
    with Image.open(path) as im:
        assert im.size == (1280, 720) and im.mode == "L" and not im.info, path
        return np.asarray(im)


def check(shot):
    folder = PLATES / shot
    guides = json.loads((folder / "guides.json").read_text())
    marks = json.loads((folder / "marks.json").read_text())["frames"]
    frames = guides["frames"]
    assert frames == TIMING[shot]["frames"] and guides["fps"] == 24
    assert "1" in marks and str(frames) in marks
    names = [f"{shot}_{f:03}.png" for f in range(1, frames + 1)]
    for sub in FOLDERS:
        assert sorted(p.name for p in (folder / sub).glob("*.png")) == names
    bounds, values = [], set()
    tested = 0
    for f, name in enumerate(names, 1):
        z, ids = (load(folder / sub / name) for sub in FOLDERS)
        assert not ((ids != 0) & (ids != 255)).any(), name
        m = ids == 255
        assert m.any() and not m.all(), name
        levels = z[m]
        assert levels.min() > 0 and levels.max() < 255, name
        bounds.append((int(levels.min()), int(levels.max()), int(m.sum())))
        values.update(np.flatnonzero(np.bincount(z.ravel())))
        if str(f) in marks:
            # Check the crown and both hands against the 1080p plate marks.
            # Street shots are cropped above the feet, sometimes above the wrists.
            row = marks[str(f)]
            for part in ("head", "left_hand", "right_hand"):
                x, y = (round(a * 2 / 3) for a in row["pixels"][part])
                if 0 <= x < 1280 and 0 <= y < 720:
                    assert m[max(0, y - 6):y + 7, max(0, x - 6):x + 7].any(), (name, part)
                    tested += 1
            if shot == "29":
                x, y = (round(a * 2 / 3) for a in row["glasses_px"])
                assert m[y - 25:y + 26, x - 25:x + 26].any()
                tested += 1
    print(
        shot,
        frames,
        "pairs,",
        len(marks),
        "keys. Depth",
        min(values),
        max(values),
        "levels",
        len(values),
        "stand-in",
        min(a for a, b, c in bounds),
        max(b for a, b, c in bounds),
        "marks", tested, "mask area",
        min(c for a, b, c in bounds),
        max(c for a, b, c in bounds),
    )
    return guides, list(marks.values())


def sheet(takes):
    # Pair each mask with its own depth, at equal scale, in edit order.
    width, height, bar = 576, 324, 36
    inset, gutter, gap, heading = 24, 24, 4, 82
    pair = 2 * width + gap
    w = 2 * inset + 2 * pair + gutter
    h = sum(heading + ((len(rows) + 1) // 2) * (height + bar + 8) for _, rows in takes) + inset
    page = Image.new("L", (w, h), 18)
    d = ImageDraw.Draw(page)
    title, label, note = (ImageFont.truetype(str(FONT), size) for size in (38, 22, 25))
    y = 0
    for guides, rows in takes:
        shot = guides["shot"]
        d.rectangle((0, y, w, y + heading - 1), fill=40)
        d.text(
            (inset, y + heading // 2),
            f"M4     /     SHOT {shot}",
            font=title,
            anchor="lm",
            fill=252,
        )
        d.text(
            (w - inset, y + heading // 2),
            f"{guides['frames']} frames     /     24 fps          •          Near   {guides['near_m']:.2f} m     /     Far   {guides['far_m']:.2f} m",
            font=note,
            anchor="rm",
            fill=219,
        )
        y += heading
        for index, row in enumerate(rows):
            x = inset + (index % 2) * (pair + gutter)
            top = y + (index // 2) * (height + bar + 8)
            frame = row["frame"]
            for side, sub in enumerate(FOLDERS):
                left = x + (width + gap) * side
                name = f"{shot}_{frame:03}"
                with Image.open(PLATES / shot / sub / (name + ".png")) as im:
                    page.paste(
                        im.resize((width, height), Image.Resampling.LANCZOS), (left, top + bar)
                    )
                center = top + bar // 2
                d.text(
                    (left + 4, center),
                    f"{shot}    /    {frame:03}",
                    font=label,
                    fill=248,
                    anchor="lm",
                )
                d.text(
                    (left + width // 2, center),
                    ("Depth", "Stand-in mask")[side],
                    font=label,
                    fill=210,
                    anchor="mm",
                )
                d.text(
                    (left + width - 4, center),
                    f"Edit   {row['edit']:04}",
                    font=label,
                    fill=178,
                    anchor="rm",
                )
        y += ((len(rows) + 1) // 2) * (height + bar + 8)
    page.save(ROOT / "review/m4/guides_club.jpg", quality=96)


if __name__ == "__main__":
    sheet([check(shot) for shot in ("7", "29", "50")])
