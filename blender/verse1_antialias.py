"""Temporal antialiasing for the M4 clean sequences, after Blender and before review.

Run .venv/bin/python -B blender/verse1_antialias.py [--publish]. Keep the raw
Cycles takes in scratch. No warping or interpolation of poses. A short symmetric
exposure kernel suppresses isolated pixel chatter on thin moving edges. Stable
pixels, key pairs, shadow references and the animation curves stay unchanged.
"""

import json, shutil, struct, sys
from collections import deque
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, PngImagePlugin

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "scratch/m4v/before_aa"
OUT = ROOT / "scratch/m4v/aa"
PLATES = ROOT / "assets/gen/blender/m4/plates"
CODES = np.arange(256, dtype=np.float32) / 255
LINEAR = np.where(CODES <= 0.04045, CODES / 12.92, ((CODES + 0.055) / 1.055) ** 2.4)
Y = np.array([[0.0722, 0.7152, 0.2126]], np.float32)


def peaks(images, scale):
    history = deque()
    for index, img in enumerate(images):
        level = cv2.transform(cv2.LUT(img, LINEAR), Y)
        if scale > 1:
            level = cv2.resize(level, (960 // scale, 540 // scale), interpolation=cv2.INTER_AREA)
        if index == 0:
            high = low = level
            up = np.zeros_like(level, dtype=bool)
            peak = count = np.zeros_like(level, dtype=np.int16)
        rise = (~up) & (level >= low + 0.1)
        high = np.where(rise, level, np.maximum(high, level))
        up |= rise
        fall = up & (level <= high - 0.1)
        up &= ~fall
        low = np.where(fall, level, np.minimum(low, level))
        history.append(fall)
        count = count + fall
        if len(history) > 24:
            count -= history.popleft()
        peak = np.maximum(peak, count)
    return peak


def write_rgb(frame, path, image):
    # Match the raw Cycles colour tags and carry through its sample/frame stamps.
    with Image.open(frame) as source:
        info = PngImagePlugin.PngInfo()
        tags = source.info
        info.add(b"gAMA", struct.pack(">I", round(100000 * tags["gamma"])))
        info.add(b"cHRM", struct.pack(">8I", *[round(100000 * x) for x in tags["chromaticity"]]))
        info.add(b"sRGB", bytes([tags["srgb"]]))
        for key, value in source.text.items():
            info.add_text(key, value)
        Image.fromarray(image[:, :, ::-1].copy()).save(
            path, pnginfo=info, dpi=tags["dpi"], exif=tags["exif"], compress_level=2
        )
    with Image.open(path) as saved:
        assert saved.info == tags
    assert np.array_equal(cv2.imread(str(path)), image)


def finish(shot, publish):
    folder = PLATES / shot / "motion"
    files = sorted(folder.glob("*.png"))
    timing = json.loads((ROOT / "timing/map.json").read_text())
    assert len(files) == next(s["frames"] for s in timing["shots"] if s["id"] == shot)
    images = np.stack([cv2.imread(str(f)) for f in files])
    changed = np.zeros(images.shape[:3], bool)
    for iteration in range(6):
        pixels = peaks(images, 1)
        pairs = peaks(images, 2)
        print(
            shot,
            iteration,
            "peak",
            pixels.max(),
            pairs.max(),
            "above 3",
            (pixels > 3).sum(),
            (pairs > 3).sum(),
            flush=True,
        )
        if max(pixels.max(), pairs.max()) <= 3:
            break
        area = (pixels > 3) | (
            cv2.resize((pairs > 3).astype(np.uint8), (960, 540), interpolation=cv2.INTER_NEAREST)
            > 0
        )
        # Keep the selection steady in screen space and feather the boundary.
        blend = cv2.GaussianBlur(
            cv2.dilate(area.astype(np.float32), np.ones((3, 3), np.uint8)), (5, 5), 0.8
        )
        active = blend > 0
        values = images[:, active]
        rgb = LINEAR[values]
        # Linear-light three-tap shutter, centred on each existing sample.
        smooth = rgb.copy()
        smooth[1:-1] = 0.25 * (rgb[:-2] + rgb[2:]) + 0.5 * rgb[1:-1]
        rgb += (smooth - rgb) * blend[active][None, :, None]
        replacement = np.searchsorted((LINEAR[1:] + LINEAR[:-1]) * 0.5, rgb).astype(np.uint8)
        changed[:, active] |= np.any(replacement != values, axis=-1)
        images[:, active] = replacement
    else:
        raise RuntimeError("Residual excursions, no output written")
    dest = OUT / shot
    dest.mkdir(parents=True, exist_ok=True)
    for frame, image, mask in zip(files, images, changed):
        if not mask.any():
            continue
        path = dest / frame.name
        write_rgb(frame, path, image)
        if publish:
            raw = RAW / shot / frame.name
            raw.parent.mkdir(parents=True, exist_ok=True)
            if not raw.exists():
                shutil.copy2(frame, raw)
            path.replace(frame)
    print(
        shot,
        "pixels changed",
        int(changed.sum()),
        "max per frame",
        int(changed.sum((1, 2)).max()),
        flush=True,
    )


if __name__ == "__main__":
    cv2.setNumThreads(2)
    for shot in ("8", "12"):
        finish(shot, "--publish" in sys.argv)
