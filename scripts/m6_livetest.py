#!/usr/bin/env python3
"""Shot 57's stills: each live-test run's last screen, cropped, with the private parts blurred (config/livetest.json).

Reads the human's recordings and screenshots in assets/capture/livetest/raw/ (private, git-ignored), takes the frame
named by each run (a screenshot as it is; a recording at t seconds, or half a second before its end), blurs each box
(pixelated, then blurred, so nothing under it can be read back), crops, and writes assets/gen/m6/livetest/<id>.png and
a copy for Remotion in remotion/public/gen/livetest/. The ring and the words are laid in Remotion
(remotion/src/components/LiveTest.tsx; config/cards.json "live_test"). With --sheet, also writes
review/m6/57_livetest_stills.jpg: every still with its ring drawn, for checking the crops.

Usage: .venv/bin/python -I scripts/m6_livetest.py [--sheet]
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "config/livetest.json").read_text())
RAW, OUT, STAGE = (ROOT / CFG[k] for k in ("raw", "out", "stage"))
RED = (43, 20, 200)  # #c8142b, the honest card's rings, in BGR


def frame(run):
    src = RAW / run["src"]
    if src.suffix.lower() == ".png":
        return cv2.imread(str(src), cv2.IMREAD_COLOR)
    t = run["t"]
    if t == "end":
        dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                             "csv=p=0", str(src)], text=True))
        t = dur - 0.5
    with tempfile.TemporaryDirectory(dir=ROOT / "scratch/tmp") as d:
        p = Path(d) / "f.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(src), "-frames:v", "1", str(p)],
                       check=True)
        return cv2.imread(str(p), cv2.IMREAD_COLOR)


def blur(im, box):
    x, y, w, h = box
    b, s = CFG["blur"]["block"], CFG["blur"]["sigma"]
    roi = im[y:y + h, x:x + w]
    small = cv2.resize(roi, (max(1, w // b), max(1, h // b)), interpolation=cv2.INTER_AREA)
    roi[:] = cv2.GaussianBlur(cv2.resize(small, (w, h), interpolation=cv2.INTER_NEAREST), (0, 0), s)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    STAGE.mkdir(parents=True, exist_ok=True)
    tiles = []
    for run in CFG["runs"]:
        im = frame(run)
        for box in run["blur"]:
            blur(im, box)
        x, y, w, h = run["crop"]
        crop = im[y:y + h, x:x + w].copy()
        assert crop.shape[:2] == (h, w), (run["id"], crop.shape)
        out = OUT / f"{run['id']}.png"
        cv2.imwrite(str(out), crop)
        shutil.copy2(out, STAGE / out.name)
        rx, ry, rw, rh = run["ring"]
        print(f"{run['id']}: {w}x{h} from {run['src']}" + (f" at {run['t']}" if "t" in run else "") +
              f", {len(run['blur'])} blurred, ring {rx - x},{ry - y} {rw}x{rh}")
        if "--sheet" in sys.argv:
            t = crop.copy()
            cv2.rectangle(t, (rx - x - 6, ry - y - 4), (rx - x + rw + 6, ry - y + rh + 4), RED, 3, cv2.LINE_AA)
            s = 620 / max(w, h)
            t = cv2.resize(t, (round(w * s), round(h * s)), interpolation=cv2.INTER_AREA)
            tile = np.full((660, 660, 3), 24, np.uint8)
            tile[20:20 + t.shape[0], 20:20 + t.shape[1]] = t
            cv2.putText(tile, run["id"], (24, 652), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1, cv2.LINE_AA)
            tiles.append(tile)
    if tiles:
        while len(tiles) % 3:
            tiles.append(np.full_like(tiles[0], 24))
        rows = [np.hstack(tiles[i:i + 3]) for i in range(0, len(tiles), 3)]
        sheet = ROOT / "review/m6/57_livetest_stills.jpg"
        cv2.imwrite(str(sheet), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])
        print(sheet.relative_to(ROOT))


if __name__ == "__main__":
    main()
