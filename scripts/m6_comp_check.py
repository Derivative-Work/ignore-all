"""The check of the 1080 composites (production log 139; scripts/m6_comp.py) against the approved M4 ones: each picked
hybrid (config/picks.json hyb_<clip>: assets/gen/m6/hybrid/<clip>/<tag> against assets/gen/m4/hybrid/<clip>/<tag>) and
each of her takes (m4_<shot>: assets/gen/m6/comp/<take> against assets/gen/m4/comp/<take>), when its M6 folder is whole.

- review/m6/comp_check_<kind>.csv, per composite: frames; the 1080 frames brought back to M4's size (area), their mean
  difference from M4's and the share of pixels more than 24 levels off (where the people's new detail is, or a fault);
  the frame-to-frame change of both at 480 wide, its correlation, and the largest excess of the 1080 version over M4's in
  one step, with its frame (flicker shows there).
- review/m6/comp_check_<kind>.jpg, a row per composite: M4's middle frame and the 1080 one at 480 wide, then 1:1 crops
  (480x270 at 1080) where the two differ most: M4's (Lanczos up) beside the 1080 one.

Usage: .venv/bin/python -I scripts/m6_comp_check.py [--only hyb|her] [key ...]   (keys as in picks: hyb_22, m4_47)
"""
import argparse
import csv
import json
import re
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
PICKS = json.load(open(ROOT / "config/picks.json"))["takes"]
REV = ROOT / "review/m6"
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 15)


def frames(d):
    return sorted(p for p in d.glob("*.png") if re.fullmatch(r".+_\d{3}", p.stem))


def pairs(only, keys):
    for k, tag in PICKS.items():
        if keys and k not in keys:
            continue
        if k.startswith("hyb_") and only in (None, "hyb"):
            yield "hyb", k, ROOT / "assets/gen/m4/hybrid" / k[4:] / tag, ROOT / "assets/gen/m6/hybrid" / k[4:] / tag
        elif re.fullmatch(r"m4_\d+[a-z]?(_open)?", k) and only in (None, "her"):
            yield "her", k, ROOT / "assets/gen/m4/comp" / tag, ROOT / "assets/gen/m6/comp" / tag


def small(im, w=480):
    return cv2.resize(im, (w, w * im.shape[0] // im.shape[1]), interpolation=cv2.INTER_AREA).astype(np.float32)


def label(im, text):
    p = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB))
    ImageDraw.Draw(p).text((5, 3), text, fill="white", font=F, stroke_width=2, stroke_fill="black")
    return cv2.cvtColor(np.asarray(p), cv2.COLOR_RGB2BGR)


def check(key, old, new):
    a, b = frames(old), frames(new)
    if not b or len(a) != len(b):
        print(f"{key}: skipped, {len(a)} M4 frames, {len(b)} 1080 frames")
        return None, None
    diffs, over, sa, sb = [], [], [], []
    prev, heat = None, None
    for fa, fb in zip(a, b):
        A, B = cv2.imread(str(fa)), cv2.imread(str(fb))
        assert B.shape[:2] == (1080, 1920), (fb, B.shape)
        Bd = cv2.resize(B, (A.shape[1], A.shape[0]), interpolation=cv2.INTER_AREA)
        d = np.abs(A.astype(np.float32) - Bd.astype(np.float32)).max(2)
        diffs.append(d.mean())
        over.append((d > 24).mean())
        heat = d if heat is None else heat + d
        cur = small(A), small(B)
        if prev is not None:
            sa.append(np.abs(cur[0] - prev[0]).mean())
            sb.append(np.abs(cur[1] - prev[1]).mean())
        prev = cur
    sa, sb = np.array(sa), np.array(sb)
    ex = sb - sa
    r = dict(key=key, frames=len(b), diff=round(float(np.mean(diffs)), 2), worst=round(float(max(diffs)), 2),
             over24=round(100 * float(np.mean(over)), 2), step_m4=round(float(sa.mean()), 2),
             step_hd=round(float(sb.mean()), 2), corr=round(float(np.corrcoef(sa, sb)[0, 1]), 3) if sa.std() > 0 else 1,
             excess=round(float(ex.max()), 2), excess_at=int(ex.argmax()) + 2)
    # the row: middle frames, then crops where the clip differs most on average
    mid = len(b) // 2
    A, B = cv2.imread(str(a[mid])), cv2.imread(str(b[mid]))
    hb = cv2.GaussianBlur(cv2.resize(heat, (1920, 1080)), (0, 0), 40)
    y, x = np.unravel_index(np.argmax(hb), hb.shape)
    x, y = int(np.clip(x - 240, 0, 1920 - 480)), int(np.clip(y - 135, 0, 1080 - 270))
    Au = cv2.resize(A, (1920, 1080), interpolation=cv2.INTER_LANCZOS4)
    row = np.hstack([label(cv2.resize(A, (480, 270), interpolation=cv2.INTER_AREA), f"{key} M4 {mid + 1:03}"),
                     label(cv2.resize(B, (480, 270), interpolation=cv2.INTER_AREA), "1080"),
                     label(Au[y:y + 270, x:x + 480].copy(), f"M4 1:1 at {x},{y}"),
                     label(B[y:y + 270, x:x + 480].copy(), "1080 1:1")])
    print(*r.values(), flush=True)
    return r, row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("keys", nargs="*")
    ap.add_argument("--only", choices=["hyb", "her"])
    o = ap.parse_args()
    out = {}
    for kind, key, old, new in pairs(o.only, o.keys):
        r, row = check(key, old, new)
        if r:
            out.setdefault(kind, []).append((r, row))
    for kind, rs in out.items():
        name = f"comp_check_{kind}" + ("_" + "_".join(o.keys) if o.keys else "")
        with open(REV / f"{name}.csv", "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rs[0][0]))
            w.writeheader()
            w.writerows(r for r, _ in rs)
        cv2.imwrite(str(REV / f"{name}.jpg"), np.vstack([row for _, row in rs]), [cv2.IMWRITE_JPEG_QUALITY, 85])


if __name__ == "__main__":
    main()
