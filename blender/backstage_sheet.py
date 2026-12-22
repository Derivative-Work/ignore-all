"""Backstage motion strips and exposure report. Based on blender/verse1_sheet.py."""

from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
MOTION = ROOT / "scratch/bs/motion2"
FINAL = ROOT / "assets/gen/blender/m3/backstage"
REVIEW = ROOT / "review/m3"
VIEWS = {
    "16": [1, 35, 57, 99, 131, 174, 197, 274],
    "17": [1, 18, 39, 55, 78, 86, 95, 118],
    "18": [1, 9, 14, 20, 30, 38, 48, 60],
    "19": [1, 21, 40, 56, 67, 75, 88, 102],
    "20": [1, 75, 77, 78, 110, 130, 160, 178],
    "34": [1, 31, 61, 98, 133, 165, 201, 231],
}
STUDIES = {
    "b_mirror": "Ten fresh inscriptions over nine wiped ones",
    "b_lipstick": "Lipstick on glass",
    "b_vanity": "The shared dressing table",
    "b_edge": "The unsigned corner and the silver",
    "b_coat": "Overcoat on the dressing chair",
    "b_towel": "Terry towel and rail",
    "b_corridor": "Behind the flats",
    "b_door": "The door and ramp",
    "b_plate": "Engraved brass",
    "b_blind": "Roller and pull",
    "b_view": "Across the airshaft",
    "b_brick": "Paint and pointing",
    "b_rack": "Costumes and travelling covers",
    "b_table": "The dressing table",
    "b_neighbour": "Through both windows",
    "18_001_mask": "Shot 18, frame 1, photograph mask",
    "18_020_mask": "Shot 18, frame 20, photograph mask",
    "18_048_mask": "Shot 18, frame 48, photograph mask",
}
TITLES = {
    "16": "The unsigned corner",
    "17": "The Volunteer",
    "18": "The opening",
    "19": "The threshold",
    "20": "The neighbour’s window",
    "34": "The crowded mirror",
}


def sheet(path, frames, columns, w):
    h = w * 9 // 16
    font = ImageFont.truetype(
        str(ROOT / "remotion/public/fonts/Inter-VF.ttf"), min(20, max(13, w // 32))
    )
    header = 34 if w >= 960 else 32
    panel = Image.new(
        "RGB", (w * columns, (h + header) * ((len(frames) + columns - 1) // columns)), "#190f13"
    )
    draw = ImageDraw.Draw(panel)
    for i, file in enumerate(frames):
        x = i % columns * w
        if len(frames) - i <= len(frames) % columns:
            x += (columns - len(frames) % columns) * w // 2
        y = i // columns * (h + header)
        with Image.open(file) as image:
            panel.paste(image.resize((w, h), Image.Resampling.LANCZOS), (x, y + header))
        if file.stem in STUDIES:
            title = STUDIES[file.stem]
        else:
            shot, frame = file.stem.split("_")
            title = f"{shot}   /   {int(frame)}      {TITLES[shot]}"
        draw.text((x + 9, y + 4), title, font=font, fill="#f4e6c6")
        if (i + 1) % columns == 0:
            draw.text(
                (x + w - 10, y + 4), "The Glass Room, M3", font=font, fill="#d5a159", anchor="ra"
            )
    panel.save(path, quality=94, subsampling=0)


def motion(shot):
    frames = VIEWS[shot]
    # After the gate the mirror and cloth changes only need fresh strip
    # frames. Do not calculate temporal changes between non-adjacent frames.
    if shot in ("16", "34"):
        folder = MOTION.parent / "gate/motion"
        files = [folder / f"{shot}_{f:03}.png" for f in frames]
        if all(file.exists() for file in files):
            for file in files:
                with Image.open(file) as im:
                    assert im.size == (640, 360)
            sheet(REVIEW / f"backstage_{shot}.jpg", files, 4, 540)
            return
    folder = {
        "17": MOTION.parent / "arms/motion",
        "19": MOTION.parent / "arms/motion",
        "20": MOTION.with_name("motion_tv"),
        "34": MOTION.with_name("motion_34"),
    }.get(shot, MOTION)
    files = [folder / f"{shot}_{f:03}.png" for f in range(1, frames[-1] + 1)]
    prev = None
    peak = delta = 0
    means = []
    for f, file in enumerate(files, 1):
        with Image.open(file) as im:
            assert im.size == (640, 360)
            rgb = np.asarray(im.convert("RGB"), dtype=np.float32) / 255
        if shot == "18":
            with Image.open(file.with_stem(file.stem + "_mask")) as mask:
                assert mask.mode == "L" and mask.size == (640, 360)
                if f == 1:
                    assert mask.getextrema() == (0, 0)
                elif f >= 48:
                    assert mask.getextrema() == (255, 255)
        linear = np.where(rgb < 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
        y = linear[:, :, 0] * 0.2126 + linear[:, :, 1] * 0.7152 + linear[:, :, 2] * 0.0722
        means.append(float(y.mean()))
        if prev is not None:
            change = np.abs(y - prev)
            peak = max(peak, (change > 0.1).mean())
            delta = max(delta, abs(means[-1] - means[-2]))
        prev = y
    print(
        shot,
        len(files),
        "mean linear Y range %.5f to %.5f, largest step %.5f, max area changing by >0.1 = %.3f%%"
        % (min(means), max(means), delta, peak * 100),
    )
    sheet(REVIEW / f"backstage_{shot}.jpg", [files[i - 1] for i in frames], 4, 540)


def contact():
    files = []
    for shot in VIEWS:
        stills = sorted(FINAL.glob(shot + "_???.png"))
        assert len(stills) == (5 if shot == "20" else 3)
        files.extend(stills)
    shots = list(files)
    studies = []
    for name in STUDIES:
        image = FINAL / f"{name}.png"
        # These two contextual views also see the television. Refresh their
        # panels without replacing the earlier approved window studies.
        if name in ("b_blind", "b_view"):
            panel = ROOT / "scratch/bs/words/panels" / image.name
            if panel.exists() and panel.stat().st_mtime > image.stat().st_mtime:
                image = panel
        files.append(image)
        if name.startswith("b_"):
            studies.append(image)
    assert len(files) == 38
    for mask in ("18_001_mask", "18_020_mask", "18_048_mask"):
        with Image.open(FINAL / f"{mask}.png") as m:
            assert m.mode == "L" and m.size == (1280, 720)
    for path in files:
        with Image.open(path) as im:
            assert im.size == (1280, 720)
    sheet(REVIEW / "backstage.jpg", files, 5, 528)
    sheet(REVIEW / "backstage_shots.jpg", shots, 2, 960)
    sheet(REVIEW / "backstage_closeups.jpg", studies, 2, 960)


if __name__ == "__main__":
    for shot in sys.argv[1:] or [*VIEWS, "sheet"]:
        if shot == "sheet":
            contact()
        else:
            motion(shot)
