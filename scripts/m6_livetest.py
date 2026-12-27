#!/usr/bin/env python3
"""Shot 57's stills: each live-test run's last screen, cropped, with the private parts blurred (config/livetest.json).

Reads the human's recordings and screenshots in assets/capture/livetest/raw/ (private, git-ignored), takes the frame
named by each run (a screenshot as it is; a recording at t seconds, or half a second before its end), blurs each box
(pixelated, then blurred, so nothing under it can be read back), crops, and writes assets/gen/m6/livetest/<id>.png and
a copy for Remotion in remotion/public/gen/livetest/. The ring and the words are laid in Remotion
(remotion/src/components/LiveTest.tsx; config/cards.json "live_test"). With --sheet, also writes
review/m6/57_livetest_stills.jpg: every still with its ring drawn, for checking the crops.

With --measure, first fits each run's ring to its passage (human interventions 69): inside the run's "find" box, which
holds the passage's lines and none of its neighbours', the pixels that differ from the box's background (its median grey)
by more than TEXT, less specks under 3 pixels; the ring is their bounding box, written back into the config's "ring",
with the number of lines in it ("lines": runs of rows with text, apart by 3 empty rows or more).
LiveTest.tsx draws it "pad" pixels outside that box ([12, 7] unless the run says otherwise).

Usage: .venv/bin/python -I scripts/m6_livetest.py [--measure] [--sheet]
"""
import json
import re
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
TEXT = 48  # grey levels from the background that count as text
PAD = [12, 7]  # LiveTest.tsx's default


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


def zoom(crop, run, ring, pad):
    """review/m6/57_rings/<id>.jpg: the ring and 60 pixels round it, at twice the size, for checking the fit."""
    rx, ry, rw, rh = ring
    px, py = pad
    x0, y0 = max(0, rx - px - 60), max(0, ry - py - 60)
    z = crop[y0:ry + rh + py + 60, x0:rx + rw + px + 60].copy()
    z = cv2.resize(z, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    a, b = (2 * (rx - px - x0), 2 * (ry - py - y0)), (2 * (rx + rw + px - x0), 2 * (ry + rh + py - y0))
    cv2.rectangle(z, a, b, RED, 3, cv2.LINE_AA)
    d = ROOT / "review/m6/57_rings"
    d.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(d / f"{run['id']}.jpg"), z, [cv2.IMWRITE_JPEG_QUALITY, 90])


def measure(im, box):
    """The bounding box [x, y, w, h] of the text pixels inside box, in the source's pixels."""
    x, y, w, h = box
    g = cv2.cvtColor(im[y:y + h, x:x + w], cv2.COLOR_BGR2GRAY).astype(int)
    m = (np.abs(g - int(np.median(g))) > TEXT).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] < 3:
            m[lab == i] = 0
    ys, xs = np.nonzero(m)
    assert len(xs), box
    rows = np.flatnonzero(m.any(1))
    lines = 1 + int((np.diff(rows) > 3).sum())
    return [int(x + xs.min()), int(y + ys.min()), int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)], lines


def write_rings():
    """Put each run's measured ring back into config/livetest.json, keeping its layout."""
    p = ROOT / "config/livetest.json"
    text = p.read_text()
    head, s = text.split('\n "runs": [\n')  # the slides have ids too
    for run in CFG["runs"]:
        s, n = re.subn(r'(\{"id": "%s".*?"ring": )\[[^\]]*\](, "lines": \d+)?' % run["id"],
                       lambda m: m.group(1) + json.dumps(run["ring"]) + f', "lines": {run["lines"]}', s, count=1, flags=re.S)
        assert n == 1, run["id"]
    s = head + '\n "runs": [\n' + s
    assert json.loads(s)["runs"] == CFG["runs"]
    p.write_text(s)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    STAGE.mkdir(parents=True, exist_ok=True)
    tiles = []
    for run in CFG["runs"]:
        im = frame(run)
        for box in run["blur"]:
            blur(im, box)
        if "--measure" in sys.argv:
            run["ring"], run["lines"] = measure(im, run["find"])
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
            px, py = run.get("pad", PAD)
            cv2.rectangle(t, (rx - x - px, ry - y - py), (rx - x + rw + px, ry - y + rh + py), RED, 2, cv2.LINE_AA)
            zoom(crop, run, (rx - x, ry - y, rw, rh), (px, py))
            s = 620 / max(w, h)
            t = cv2.resize(t, (round(w * s), round(h * s)), interpolation=cv2.INTER_AREA)
            tile = np.full((660, 660, 3), 24, np.uint8)
            tile[20:20 + t.shape[0], 20:20 + t.shape[1]] = t
            cv2.putText(tile, run["id"], (24, 652), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1, cv2.LINE_AA)
            tiles.append(tile)
    if "--measure" in sys.argv:
        write_rings()
    if tiles:
        while len(tiles) % 3:
            tiles.append(np.full_like(tiles[0], 24))
        rows = [np.hstack(tiles[i:i + 3]) for i in range(0, len(tiles), 3)]
        sheet = ROOT / "review/m6/57_livetest_stills.jpg"
        cv2.imwrite(str(sheet), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])
        print(sheet.relative_to(ROOT))


if __name__ == "__main__":
    main()
