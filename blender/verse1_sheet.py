"""Build the motion strips and exposure report with .venv/bin/python -B blender/verse1_sheet.py."""

from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
MOTION = ROOT / "scratch/v1/motion"
FIXES = ROOT / "scratch/v1/motion_fixes"
FINAL = ROOT / "assets/gen/blender/m3/verse1"
REVIEW = ROOT / "review/m3"
VIEWS = {
    "8": [1, 25, 50, 77, 89, 117, 152, 177],
    "9": [1, 40, 48, 57, 72, 79, 83, 173],
    "9a": [200, 215, 227, 250, 251, 259, 265, 283],
    "10": [1, 3, 12, 20, 33, 43, 63, 96],
    "11": [1, 12, 19, 24, 31, 36, 46, 70],
    "12": [1, 19, 38, 52, 59, 70, 85, 115],
    "52": [1, 6, 19, 29, 38, 41, 48, 62],
}


def sheet(path, frames, columns, w):
    h = w * 9 // 16
    font = ImageFont.truetype(
        str(ROOT / "remotion/public/fonts/Inter-VF.ttf"), min(21, max(13, w // 32))
    )
    panel = Image.new(
        "RGB", (w * columns, (h + 32) * ((len(frames) + columns - 1) // columns)), "#190f13"
    )
    draw = ImageDraw.Draw(panel)
    for i, file in enumerate(frames):
        x = i % columns * w
        y = i // columns * (h + 32)
        with Image.open(file) as image:
            panel.paste(image.resize((w, h), Image.Resampling.LANCZOS), (x, y))
        draw.text((x + 9, y + h + 5), file.stem.replace("_", "   "), font=font, fill="#f4e6c6")
    panel.save(path, quality=94, subsampling=0)


def motion(shot):
    frames = VIEWS[shot]
    src = FIXES if shot in ("9a", "10", "11") else MOTION
    files = [src / f"{shot}_{f:03}.png" for f in range(frames[0], frames[-1] + 1)]
    prev = None
    peak = delta = 0
    means = []
    for file in files:
        with Image.open(file) as im:
            assert im.size == (640, 360)
            rgb = np.asarray(im.convert("RGB"), dtype=np.float32) / 255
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
    out = REVIEW if shot not in ("8", "9") else MOTION.parent
    sheet(out / f"verse1_{shot}.jpg", [files[i - frames[0]] for i in frames], 4, 540)


def contact():
    shots = []
    # Seven rows of cues plus the three related material studies.
    studies = {
        "8": ("bar",),
        "9": ("face",),
        "9a": (),
        "10": ("suit",),
        "11": (),
        "12": ("trap",),
        "52": ("tangerines",),
    }
    for name, extras in studies.items():
        files = sorted(FINAL.glob(name + "_*.png"))
        assert len(files) == {"9a": 4, "11": 5}.get(name, 3), (name, len(files))
        if name == "11":
            shots.extend(files[:4])
            shots.extend(
                [files[4], FINAL / "p_board.png", FINAL / "p_hands.png", FINAL / "p_card.png"]
            )
        else:
            shots.extend(files)
        shots.extend(FINAL / f"p_{study}.png" for study in extras)
    shots.extend(FINAL / f"p_{study}.png" for study in ("ear", "segments"))
    sheet(REVIEW / "verse1.jpg", shots, 4, 640)


def poem():
    src = ROOT / "scratch/v1d/strip"
    frames = (58, 100, 150, 188, 213, 227, 250, 256)
    sheet(REVIEW / "verse1_poem.jpg", [src / f"poem_{f:03}.png" for f in frames], 2, 1152)


if __name__ == "__main__":
    for shot in sys.argv[1:] or [*VIEWS, "sheet"]:
        if shot == "sheet":
            contact()
        elif shot == "poem":
            poem()
        else:
            motion(shot)
