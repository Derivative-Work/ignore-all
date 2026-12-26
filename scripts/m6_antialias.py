"""M6: the chatter test and temporal smoothing of blender/verse1_antialias.py (Codex m4_03, production log 81) for a plate
rendered at 1920x1080 (Codex m6_02 left 8's and 12's raw). Same test and same filter: a pixel chatters if its linear
luma rises and falls by 0.1 more than three times in 24 frames, measured on the frame and on 2x2 blocks; where it does,
a three-tap linear-light shutter over neighbouring frames, feathered, up to six passes. No warping, no new poses.

Report only (default): the peaks and the count of pixels over three, for each folder given. --publish: write the
smoothed frames over the plate's, the raw ones first copied to scratch/m6aa/before_aa/<shot>/<folder>/ (kept), only
the frames that change. A copy of the M4 script's functions with the size taken from the frames.
Usage: .venv/bin/python -I scripts/m6_antialias.py <frames folder> ... [--publish]
"""
import shutil
import sys
from collections import deque
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "scratch/m6aa/before_aa"
CODES = np.arange(256, dtype=np.float32) / 255
LINEAR = np.where(CODES <= 0.04045, CODES / 12.92, ((CODES + 0.055) / 1.055) ** 2.4).astype(np.float32)
Y = np.array([[0.0722, 0.7152, 0.2126]], np.float32)


def peaks(images, scale):
    h, w = images.shape[1:3]
    history = deque()
    for index, img in enumerate(images):
        level = cv2.transform(cv2.LUT(img, LINEAR), Y)
        if scale > 1:
            level = cv2.resize(level, (w // scale, h // scale), interpolation=cv2.INTER_AREA)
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


def finish(folder, publish):
    files = sorted(folder.glob("*_[0-9][0-9][0-9].png"))
    images = np.stack([cv2.imread(str(f)) for f in files])
    h, w = images.shape[1:3]
    changed = np.zeros(images.shape[:3], bool)
    for iteration in range(6):
        pixels, pairs = peaks(images, 1), peaks(images, 2)
        print(f"{folder.relative_to(ROOT)} pass {iteration}: peak {pixels.max()} {pairs.max()}, over 3: "
              f"{(pixels > 3).sum()} pixels, {(pairs > 3).sum()} blocks", flush=True)
        if max(pixels.max(), pairs.max()) <= 3:
            break
        if not publish and iteration == 0:
            return int((pixels > 3).sum()), int((pairs > 3).sum())
        area = (pixels > 3) | (cv2.resize((pairs > 3).astype(np.uint8), (w, h), interpolation=cv2.INTER_NEAREST) > 0)
        blend = cv2.GaussianBlur(cv2.dilate(area.astype(np.float32), np.ones((3, 3), np.uint8)), (5, 5), 0.8)
        active = blend > 0
        values = images[:, active]
        rgb = LINEAR[values]
        smooth = rgb.copy()
        smooth[1:-1] = 0.25 * (rgb[:-2] + rgb[2:]) + 0.5 * rgb[1:-1]
        rgb += (smooth - rgb) * blend[active][None, :, None]
        replacement = np.searchsorted((LINEAR[1:] + LINEAR[:-1]) * 0.5, rgb).astype(np.uint8)
        changed[:, active] |= np.any(replacement != values, axis=-1)
        images[:, active] = replacement
    else:
        raise RuntimeError(f"{folder}: chatter left after six passes, nothing written")
    if publish and changed.any():
        raw = RAW / folder.relative_to(ROOT / "assets/gen/blender/m6/plates")
        raw.mkdir(parents=True, exist_ok=True)
        for f, image, mask in zip(files, images, changed):
            if mask.any():
                if not (raw / f.name).exists():
                    shutil.copy2(f, raw / f.name)
                cv2.imwrite(str(f), image)
        print(f"{folder.relative_to(ROOT)}: {int(changed.sum())} pixels changed, at most "
              f"{int(changed.sum((1, 2)).max())} in a frame; raw frames in {raw.relative_to(ROOT)}", flush=True)
    return 0, 0


if __name__ == "__main__":
    cv2.setNumThreads(2)
    for arg in sys.argv[1:]:
        if arg != "--publish":
            finish(Path(arg).resolve(), "--publish" in sys.argv)
