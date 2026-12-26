"""M6: the creator's screen recording of setting up Skydive, inside the film (decisions 56 to 58; human interventions 59 to 63).

Two parts, each written as its shot's frames, which scripts/m5_stage.py stages before any other source for that shot:
  blind20  20 (34 frames): Codex m6_05's push into the blind and its snap (assets/gen/blender/m6/20_blind/rgba/, transparent
           wherever the camera sees past the blind), over the recording as 20a opens on it, so the blind uncovers it.
  full20a  20a (356 frames): the recording full frame, zoomed and panned, cut once and held once, the apps ringed in red as
           the line names them (Mail, Messages, and Safari with Chrome), ending in a fade to grey onto the picture the
           owner's TV holds in 22.
Settings and their reasons: config/capture.json. The recording (assets/capture/skydive_setup/frames24/) is private and
git-ignored; so are these frames (assets/gen/m6/capture/<shot>/<shot>_NNN.png). Production log 143's parts (20 through
the neighbour's tube, 22's 2D pull-back) are in git history.
Usage: .venv/bin/python -I scripts/m6_capture.py [blind20] [full20a] [--frames A:B] [--jobs N]
  (no part: both; --frames: only the shot's frames A to B, for tests)
"""
import argparse
import json
import math
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
CFG = json.load(open(ROOT / "config/capture.json"))
MAP = json.load(open(ROOT / "timing/map.json"))
FPS = MAP["fps"]
W, H = 1920, 1080
SHOT = {s["id"]: s for s in MAP["shots"]}
LINES = {l["key"]: l for l in MAP["lines"]}
REC = ROOT / CFG["rec"]
NREC = len(list(REC.glob("rec_*.png")))
SW, SH = 2032, 1352  # the recording's size


def anchor(a):
    """An anchor (config/capture.json) as an edit frame (float): a word's edge plus offset_s, or a plain edit time."""
    if "time" in a:
        return a["time"] * FPS
    w = LINES[a["word"][0]]["words"][a["word"][1]]
    return (w[a.get("edge", "start")] + a.get("offset_s", 0.0)) * FPS


SEGS = sorted((s["edit_frame"] if "edit_frame" in s else round(s["edit_time"] * FPS), s["rec_frame"]) for s in CFG["segments"])
HOLD_K = CFG["hold"]["rec_frame"]
HOLD_E0 = SEGS[-1][0] + HOLD_K - SEGS[-1][1]  # where the last segment reaches the held frame
HOLD_E1 = round(anchor(CFG["hold"]["until"]))


def rec_frame(e):
    """The recording's frame shown at edit frame e: real speed within each segment (from its edit frame, at its recording
    frame), the last held on HOLD_K from HOLD_E0 to HOLD_E1. Before the first segment, its first frame."""
    e0, k0 = SEGS[0]
    for s in SEGS:
        if e >= s[0]:
            e0, k0 = s
    k = k0 + max(0, e - e0)
    if (e0, k0) == SEGS[-1] and e >= HOLD_E0:
        k = HOLD_K if e < HOLD_E1 else HOLD_K + (e - HOLD_E1)
    return int(min(max(k, 0), NREC - 1))


@lru_cache(maxsize=24)
def rec(k):
    return cv2.imread(str(REC / f"rec_{k:04d}.png"), cv2.IMREAD_COLOR)


def lin(img8):
    x = img8.astype(np.float32) / 255
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


def srgb(x):
    x = np.clip(x, 0, 1)
    return (np.where(x <= 0.0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - 0.055) * 255).round().astype(np.uint8)


def luma(img8):
    """Linear luminance (Rec. 709 weights, as Blender's RGBToBW in scene linear)."""
    L = lin(img8)
    return L[..., 2] * 0.2126 + L[..., 1] * 0.7152 + L[..., 0] * 0.0722


def smooth(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def smoother(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * t * (t * (6 * t - 15) + 10)


def out_dir(part):
    d = ROOT / CFG[part]["out"]
    d.mkdir(parents=True, exist_ok=True)
    return d


# ---------------------------------------------------------------------------------------------- the full-frame view
F20A = CFG["full20a"]


@lru_cache(maxsize=1)
def box_keys():
    """[(edit frame, [x, y, w]), ...]."""
    s0 = SHOT["20a"]["start_frame"]
    s1 = s0 + SHOT["20a"]["frames"]
    keys = []
    for k in F20A["boxes"]:
        at = k["at"]
        e = s0 if at == "start" else s1 - 1 if at == "end" else s1 - 1 - F20A["to_tv"]["frames"] if at == "fade" else anchor(at)
        keys.append((e, tv_box() if k["box"] == "tv" else k["box"]))
    return keys


def tv_box():
    """The view [x, y, w] with the owner's TV's picture (tv22 region, 4:3) at to_tv height of the frame, centred."""
    x, y, w = CFG["tv22"]["region"]
    h = w * 3 / 4
    s = F20A["to_tv"]["height"] * H / h
    return [x - (W / s - w) / 2, y - (H / s - h) / 2, W / s]


def box_at(e):
    """The view's box at edit frame e: each step eased in and out, the centre linear, the width geometric."""
    keys = box_keys()
    if e <= keys[0][0]:
        return list(keys[0][1])
    for (e0, b0), (e1, b1) in zip(keys, keys[1:]):
        if e <= e1:
            t = smooth((e - e0) / (e1 - e0))
            c0 = np.array([b0[0] + b0[2] / 2, b0[1] + b0[2] * 9 / 32, math.log(b0[2])])
            c1 = np.array([b1[0] + b1[2] / 2, b1[1] + b1[2] * 9 / 32, math.log(b1[2])])
            c = c0 + (c1 - c0) * t
            w = math.exp(c[2])
            return [c[0] - w / 2, c[1] - w * 9 / 32, w]
    return list(keys[-1][1])


def view(img, box, sharpen=0.0):
    """The recording's box [x, y, w] (16:9) at 1920x1080."""
    x, y, w = box
    s = W / w
    M = np.array([[s, 0, -x * s], [0, s, -y * s]], np.float32)
    out = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_CONSTANT)
    if sharpen and s > 1.5:
        soft = cv2.GaussianBlur(out, (0, 0), 0.6 * s)
        out = cv2.addWeighted(out, 1 + sharpen, soft, -sharpen, 0)
    return out


SEED = json.load(open(ROOT / "config/seeds.json"))["main"]


def ring_points(i, el, frac):
    """Circle i's ring (cx, cy, rx, ry in the recording's pixels) drawn on to frac (0..1) of its sweep: a marker's ring,
    the radius wobbling a little, carried past its start."""
    c = F20A["circle"]
    rng = np.random.default_rng(SEED + i)
    ph, amp = rng.uniform(0, 2 * np.pi, 3), c["wobble"] * rng.uniform(0.6, 1.0, 3)
    n = max(2, int(120 * frac))
    th = np.radians(c["start_deg"] + c["sweep"] * frac * np.linspace(0, 1, n))
    k = np.linspace(0, frac, n)
    wob = 1 + amp[0] * np.sin(2 * th + ph[0]) + amp[1] * np.sin(3 * th + ph[1]) + 0.6 * amp[2] * k  # spirals out a hair
    cx, cy, rx, ry = el
    return np.stack([cx + rx * wob * np.cos(th), cy - ry * wob * np.sin(th)], 1)


def draw_circles(img, e, box):
    """The red rings over the view at edit frame e (box [x, y, w])."""
    c = F20A["circle"]
    off = anchor(F20A["circles_off"])
    fade = 1 - smooth((e - off) / c["off_frames"]) if e >= off else 1.0
    if fade <= 0:
        return img
    x, y, w = box
    s = W / w
    hexc = c["colour"].lstrip("#")
    col = np.array([int(hexc[4:6], 16), int(hexc[2:4], 16), int(hexc[0:2], 16)], np.float32)  # BGR
    layer = np.zeros((H, W), np.uint8)
    for i, ci in enumerate(F20A["circles"]):
        e0 = anchor(ci["from"])
        if e < e0:
            continue
        frac = smoother(min(1.0, (e - e0 + 1) / c["draw_frames"]))
        pts = (ring_points(i, ci["ellipse"], frac) - [x, y]) * s
        cv2.polylines(layer, [np.round(pts * 16).astype(np.int32)], False, 255, c["width"], cv2.LINE_AA, shift=4)
    a = (layer.astype(np.float32) / 255 * fade)[..., None]
    return (img.astype(np.float32) * (1 - a) + col * a).round().astype(np.uint8)


def full_frame(e, box=None):
    """The recording full frame at edit frame e, in colour: the view, then the red rings."""
    box = box or box_at(e)
    img = view(rec(rec_frame(e)), box, F20A["sharpen"])
    return draw_circles(img, e, box)


def to_tv(img, e, box):
    """20a's last frames: the colour gives way to the TV's black and white, the view outside its picture dims."""
    s1 = SHOT["20a"]["start_frame"] + SHOT["20a"]["frames"] - 1
    tt = F20A["to_tv"]
    t = smooth((e - (s1 - tt["frames"])) / tt["frames"])
    if t <= 0:
        return img
    x, y, w = box
    sc = W / w
    rx, ry, rw = CFG["tv22"]["region"]
    rh = rw * 3 / 4
    x0, y0, x1, y1 = (rx - x) * sc, (ry - y) * sc, (rx + rw - x) * sc, (ry + rh - y) * sc
    r = tt["corner"] * (y1 - y0)
    m = np.zeros((H, W), np.float32)
    cv2.rectangle(m, (int(x0 + r), int(y0)), (int(x1 - r), int(y1)), 1, -1)
    cv2.rectangle(m, (int(x0), int(y0 + r)), (int(x1), int(y1 - r)), 1, -1)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        cv2.circle(m, (int(cx), int(cy)), int(r), 1, -1)
    m = cv2.GaussianBlur(m, (0, 0), 4)
    grey = tv_look(img).astype(np.float32)
    out = img.astype(np.float32) * (1 - t) + grey * t
    dim = 1 - t * (1 - tt["surround"]) * (1 - m)
    return (out * dim[..., None]).round().clip(0, 255).astype(np.uint8)


def do_full20a(f):
    e = SHOT["20a"]["start_frame"] + f - 1
    box = box_at(e)
    img = to_tv(full_frame(e, box), e, box)
    cv2.imwrite(str(out_dir("full20a") / f"20a_{f:03d}.png"), img, [cv2.IMWRITE_PNG_COMPRESSION, 1])


# ------------------------------------------------------------------------------------------------------- blind20
B20 = CFG["blind20"]


def do_blind20(f):
    """20's frame f: Codex's frame (straight alpha) over the recording as 20a opens on it."""
    e = SHOT["20"]["start_frame"] + f - 1
    a = cv2.imread(str(ROOT / B20["passes"] / f"20_{f:03d}.png"), cv2.IMREAD_UNCHANGED)
    if a.dtype == np.uint16:
        a = (a.astype(np.float32) / 257).round().astype(np.uint8)
    rgb, al = a[..., :3].astype(np.float32), (a[..., 3:4].astype(np.float32) / 255)
    if al.min() >= 1:
        img = a[..., :3]
    else:
        behind = full_frame(e, box_at(SHOT["20a"]["start_frame"])).astype(np.float32)
        img = (rgb * al + behind * (1 - al)).round().clip(0, 255).astype(np.uint8)
    cv2.imwrite(str(out_dir("blind20") / f"20_{f:03d}.png"), img, [cv2.IMWRITE_PNG_COMPRESSION, 1])


# ------------------------------------------------------------------------------------------------------- the TV
T22 = CFG["tv22"]


def tv_look(img8):
    """The club TV's picture: black and white through a tube's curve, between its off and full levels."""
    b, w = lin(np.uint8([T22["black"]]))[0], lin(np.uint8([T22["white"]]))[0]
    Y = np.power(np.clip(luma(img8), 0, None), 0.77)
    g = srgb(b + (w - b) * Y)
    return np.repeat(g[..., None], 3, 2)


PARTS = {"blind20": ("20", do_blind20), "full20a": ("20a", do_full20a)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("parts", nargs="*", default=list(PARTS))
    ap.add_argument("--frames")
    ap.add_argument("--jobs", type=int, default=6)
    a = ap.parse_args()
    print(f"segments {SEGS}; hold: rec frame {HOLD_K} from edit frame {HOLD_E0} to {HOLD_E1} ({HOLD_E1 - HOLD_E0} frames); rec frames {NREC}")
    for part in a.parts:
        sid, fn = PARTS[part]
        n = SHOT[sid]["frames"]
        lo, hi = (int(x) for x in a.frames.split(":")) if a.frames else (1, n)
        frames = list(range(lo, min(hi, n) + 1))
        with Pool(a.jobs) as p:
            p.map(fn, frames, chunksize=4)
        print(f"{part}: {len(frames)} frames -> {CFG[part]['out']}", flush=True)


if __name__ == "__main__":
    main()
