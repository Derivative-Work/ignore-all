"""M4: masks for the Hypnotist's inpainted stills (decisions 37). A plate's key frame with the stand-in and the same frame
without it differ where she is, with her shadow, the light she bounces and her image in chrome (the microphone, the
probe). The part that holds her head mark (marks.json), cut to a box round her marks (head, hands, feet) with a margin, then
grown and feathered, is where FLUX.2 redraws her (scripts/stills.py "mask"; white = redraw), so she stands where the plate needs her.
Outputs assets/gen/stills/m4_masks/<shot>_<frame>.png (grey, plate size) and a check picture <shot>_<frame>_check.jpg
(the mask's edge over the stand-in frame).
A plate in a subfolder of its shot's (51/sing, production log 113) is named as shot/plate:frame; its clean key frame
may be in its motion/, and the outputs are named <shot>_<plate>_<frame>.
The default grow (0.03 of the height) hugs the stand-in, and FLUX fits her inside it: her elbows folded into her sides,
47's right elbow gone (the human, production log 113). --tag writes a wider trial beside it.
Usage: .venv/bin/python -I scripts/m4_masks.py 4:1 15:1 51/sing:78 ... [--grow 0.03] [--feather 0.012] [--min 14] [--margin 0.25] [--tag wide]
"""
import argparse
import json
from pathlib import Path

import cv2
import numpy as np

PLATES, OUT = Path("assets/gen/blender/m4/plates"), Path("assets/gen/stills/m4_masks")


def mask_for(shot, frame, grow, feather, least, margin):
    folder, stem = PLATES / shot, shot.split("/")[0]
    key = folder / f"{stem}_{frame:03d}.png"
    if not key.exists():
        key = folder / "motion" / key.name
    clean, stand = cv2.imread(str(key)), cv2.imread(str(folder / f"{stem}_{frame:03d}_standin.png"))
    if clean is None or stand is None or clean.shape != stand.shape:
        raise SystemExit(f"{shot}:{frame}: missing or mismatched key frame")
    clean, stand = clean.astype(np.int16), stand.astype(np.int16)
    h = clean.shape[0]
    diff = np.abs(stand - clean).max(axis=2)
    hit = (diff >= least).astype(np.uint8)
    # Drop render-noise specks before growing: only regions of some size count.
    n, lab, stats, _ = cv2.connectedComponentsWithStats(hit, 8)
    keep = np.zeros_like(hit)
    for i in range(1, n):
        if stats[i, cv2.CC_STAT_AREA] >= (h * 0.004) ** 2:
            keep[lab == i] = 1
    k = max(3, int(h * 0.01) | 1)
    keep = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    # Her own region: the part holding her head mark, inside a box round all her marks. Reflections in chrome
    # are separate parts; a long shadow is cut by the box.
    marks = json.load(open(folder / "marks.json"))["frames"]
    mk = next(v for v in marks.values() if v["frame"] == frame)
    pts = np.array([v for v in mk["pixels"].values()], float)
    head = mk["pixels"]["head"]
    n, lab = cv2.connectedComponents(keep, connectivity=8)
    hx, hy = int(np.clip(head[0], 0, keep.shape[1] - 1)), int(np.clip(head[1], 0, keep.shape[0] - 1))
    near = lab[hy, hx]
    if near == 0:  # the head mark sits a little off her pixels: take the nearest part
        ys, xs = np.nonzero(lab)
        near = lab[ys[np.argmin((xs - hx) ** 2 + (ys - hy) ** 2)], xs[np.argmin((xs - hx) ** 2 + (ys - hy) ** 2)]]
    keep = (lab == near).astype(np.uint8)
    tall = max(pts[:, 1].max() - pts[:, 1].min(), h * 0.2)
    m = margin * tall
    x0, y0 = int(max(0, pts[:, 0].min() - m)), int(max(0, pts[:, 1].min() - m))
    x1, y1 = int(min(keep.shape[1], pts[:, 0].max() + m)), int(min(h, pts[:, 1].max() + m * 0.4))
    box = np.zeros_like(keep)
    box[y0:y1, x0:x1] = 1
    keep &= box
    g = max(3, int(h * grow) | 1)
    keep = cv2.dilate(keep, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (g, g)))
    f = max(3, int(h * feather) | 1)
    soft = cv2.GaussianBlur(keep.astype(np.float32) * 255, (f * 2 + 1, f * 2 + 1), f / 2)
    return stand.astype(np.uint8), np.clip(soft, 0, 255).astype(np.uint8), diff


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("keys", nargs="+", help="shot:frame")
    ap.add_argument("--grow", type=float, default=0.03)
    ap.add_argument("--feather", type=float, default=0.012)
    ap.add_argument("--min", type=int, default=14, help="least channel difference (of 255) that counts")
    ap.add_argument("--margin", type=float, default=0.25, help="box margin round her marks, as a share of her height")
    ap.add_argument("--tag", default="", help="written as <shot>_<frame>_<tag>.png beside the mask without one")
    ap.add_argument("--tight-below", type=int, default=0,
                    help="plate row below which the mask keeps the default grow (12: the FIXED stencil at her feet)")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    for key in a.keys:
        shot, frame = key.split(":")
        stand, soft, diff = mask_for(shot, int(frame), a.grow, a.feather, a.min, a.margin)
        if a.tight_below:
            soft[a.tight_below:] = mask_for(shot, int(frame), 0.03, a.feather, a.min, a.margin)[1][a.tight_below:]
        name = f"{shot.replace('/', '_')}_{int(frame):03d}" + (f"_{a.tag}" if a.tag else "")
        cv2.imwrite(str(OUT / f"{name}.png"), soft)
        edge = cv2.Canny((soft > 127).astype(np.uint8) * 255, 50, 150)
        check = stand.copy()
        check[cv2.dilate(edge, np.ones((5, 5), np.uint8)) > 0] = (255, 255, 0)
        cv2.imwrite(str(OUT / f"{name}_check.jpg"), cv2.resize(check, (960, 540)), [cv2.IMWRITE_JPEG_QUALITY, 85])
        print(f"{name}: {100 * (soft > 127).mean():.1f}% of the frame, difference max {int(diff.max())}")


if __name__ == "__main__":
    main()
