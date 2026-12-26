"""M6: the creator's screen recording of setting up Skydive, inside the film (decisions 56; human interventions 59).

Three parts, each written as its shot's frames, which scripts/m5_stage.py stages before any other source for that shot:
  tv20     20 (95 frames): Codex m6_03's retimed blind and zoom (assets/gen/blender/m6/20_tv/), the recording laid on the
           neighbour's tube from its white, black and uv passes through phosphor()'s own picture curve and halo; where
           the glass fills the frame (89 to 95) it crosses to the recording itself, in colour, at the same framing.
  full20a  20a (295 frames): the recording full frame, zoomed and panned, held on the list of apps, the apps ringed in red
           as the line names them: Mail, Messages, and Safari with Chrome (human interventions 61).
  tv22     22 (382 frames): a pull-back out of the owner's TV, the recording shrinking into its screen and turning black
           and white; the TV keeps it to the end of "for.", then rolls to the static it has now.
Settings and their reasons: config/capture.json. The recording (assets/capture/skydive_setup/frames24/) is private and
git-ignored; so are these frames (assets/gen/m6/capture/<shot>/<shot>_NNN.png).
Usage: .venv/bin/python -I scripts/m6_capture.py [tv20] [full20a] [tv22] [--frames A:B] [--jobs N]
  (no part: all three, in that order; --frames: only the shot's frames A to B, for tests)
"""
import argparse
import json
import math
import os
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
    """An anchor (config/capture.json) as an edit frame (float)."""
    w = LINES[a["word"][0]]["words"][a["word"][1]]
    return (w[a.get("edge", "start")] + a.get("offset_s", 0.0)) * FPS


OFF = CFG["offset_frames"]
HOLD_K = CFG["hold"]["rec_frame"]
HOLD_E0 = HOLD_K + OFF
HOLD_E1 = round(anchor(CFG["hold"]["until"]))
HOLD_N = HOLD_E1 - HOLD_E0


def rec_frame(e):
    """The recording's frame shown at edit frame e: real speed, held on HOLD_K from HOLD_E0 to HOLD_E1."""
    k = e - OFF if e < HOLD_E0 else HOLD_K if e < HOLD_E1 else e - OFF - HOLD_N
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


# ---------------------------------------------------------------------------------------------------- the tube's uv
TV20 = CFG["tv20"]
PASSES = ROOT / TV20["passes"]


def uv_pass(f):
    """Codex's uv pass at 20's frame f: (u, v, coverage), each HxW float."""
    p = PASSES / "uv" / f"20_{f:03d}.png"
    if p.exists():
        a = cv2.imread(str(p), cv2.IMREAD_UNCHANGED).astype(np.float32)
        a = a / (65535.0 if a.max() > 255 else 255.0)
    else:  # an EXR, if Codex chose one
        a = cv2.imread(str(p.with_suffix(".exr")), cv2.IMREAD_UNCHANGED).astype(np.float32)
    return a[..., 2], a[..., 1], a[..., 0]  # BGR order: R = u, G = v, B = coverage


def frame_uv_box(f):
    """The part of the tube's picture (u0, u1, v0, v1) the frame sees at 20's frame f, from the covered pixels at its
    edges (the glass fills the frame there)."""
    u, v, c = uv_pass(f)
    ok = c > 0.99
    rows = [u[ok].min(), u[ok].max(), v[ok].min(), v[ok].max()]
    return rows


@lru_cache(maxsize=1)
def tube_region():
    """The 16:9 region of the recording [x, y, w, h] the tube's picture shows, set so that at 20's last frame the frame
    sees handover_width pixels of the recording centred on the guide and the warning (decisions 56)."""
    n = SHOT["20"]["frames"]
    u0, u1, v0, v1 = frame_uv_box(n)
    hw = TV20["handover_width"]
    cx, cy = 1340.0, 781.0  # between the guide's left edge (870) and the dialog's right (1810); the dialog's middle
    rw = hw / (u1 - u0)
    rh = rw * 9 / 16
    x0 = cx - hw / 2 - u0 * rw
    y0 = cy - (hw * 9 / 16) / 2 - (1 - v1) * rh
    return x0, y0, rw, rh


def uv_to_box(f):
    """The recording's box [x, y, w] the frame sees at 20's frame f (through the tube)."""
    x0, y0, rw, rh = tube_region()
    u0, u1, v0, v1 = frame_uv_box(f)
    return [x0 + u0 * rw, y0 + (1 - v1) * rh, (u1 - u0) * rw]


# ---------------------------------------------------------------------------------------------- the full-frame view
F20A = CFG["full20a"]


def handover_box():
    n = SHOT["20"]["frames"]
    if (PASSES / "uv" / f"20_{n:03d}.png").exists() or (PASSES / "uv" / f"20_{n:03d}.exr").exists():
        return uv_to_box(n), [a - b for a, b in zip(uv_to_box(n), uv_to_box(n - 1))]
    hw = TV20["handover_width"]
    return [1340 - hw / 2, 781 - hw * 9 / 32, hw], [0.0, 0.0, 0.0]


@lru_cache(maxsize=1)
def box_keys():
    """[(edit frame, [x, y, w]), ...] and the velocity at the first (the tube's creep, carried on)."""
    s0 = SHOT["20a"]["start_frame"]
    s1 = s0 + SHOT["20a"]["frames"]
    hb, hv = handover_box()
    keys = []
    for k in F20A["boxes"]:
        at = k["at"]
        e = s0 if at == "start" else s1 - 1 if at == "end" else s1 - 1 - F20A["to_tv"]["frames"] if at == "fade" else anchor(at)
        keys.append((e, hb if k["box"] == "handover" else tv_box() if k["box"] == "tv" else k["box"]))
    return keys, hv


def tv_box():
    """The view [x, y, w] with the owner's TV's picture (tv22 region, 4:3) at to_tv height of the frame, centred."""
    x, y, w = CFG["tv22"]["region"]
    h = w * 3 / 4
    s = F20A["to_tv"]["height"] * H / h
    return [x - (W / s - w) / 2, y - (H / s - h) / 2, W / s]


def box_at(e):
    """The view's box at edit frame e: each step eased in and out (centre linear, width geometric), the first leaving with
    the tube's creep so the zoom carries through the handover."""
    keys, hv = box_keys()
    if e <= keys[0][0]:
        return list(keys[0][1])
    for (e0, b0), (e1, b1) in zip(keys, keys[1:]):
        if e <= e1:
            t = (e - e0) / (e1 - e0)
            c0 = np.array([b0[0] + b0[2] / 2, b0[1] + b0[2] * 9 / 32, math.log(b0[2])])
            c1 = np.array([b1[0] + b1[2] / 2, b1[1] + b1[2] * 9 / 32, math.log(b1[2])])
            if e0 == keys[0][0] and any(hv):  # cubic Hermite: the tube's velocity at the start, still at the end
                v0 = np.array([hv[0] + hv[2] / 2, hv[1] + hv[2] * 9 / 32, hv[2] / b0[2]]) * (e1 - e0)
                h00, h10, h01 = 2 * t**3 - 3 * t**2 + 1, t**3 - 2 * t**2 + t, -2 * t**3 + 3 * t**2
                c = h00 * c0 + h10 * v0 + h01 * c1
            else:
                c = c0 + (c1 - c0) * smooth(t)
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


# ------------------------------------------------------------------------------------------------------- tv20
def tube_picture(k):
    """phosphor()'s picture for recording frame k, relative to a white picture: the luminance, its halo, the shoulder.
    The shader's halo is 12 taps (0.135 of the light, 1.8 to 12.8 picture pixels out at 1280x720); magnified 2.3 times
    as the glass fills the frame, each tap of bright text on the dark screen shows as a copy of it. Here the same share
    of light is one smooth Gaussian of about the taps' spread (sigma 5 picture pixels), the glow the taps stand for."""
    x0, y0, rw, rh = tube_region()
    Y = luma(rec(k))
    lvl = 0.865 * Y + 0.135 * cv2.GaussianBlur(Y, (0, 0), 5.0 * rw / 1280)
    return (np.power(np.clip(lvl, 0, None), 0.77) * 2.939 + 0.059) / 2.998


def do_tv20(f):
    e = SHOT["20"]["start_frame"] + f - 1
    k = rec_frame(e)
    white = lin(cv2.imread(str(PASSES / "white" / f"20_{f:03d}.png")))
    black = lin(cv2.imread(str(PASSES / "black" / f"20_{f:03d}.png")))
    u, v, c = uv_pass(f)
    x0, y0, rw, rh = tube_region()
    mx, my = (x0 + u * rw).astype(np.float32), (y0 + (1 - v) * rh).astype(np.float32)
    a, b = TV20["crossfade_frames"]
    t = smooth((f - a + 1) / (b - a + 1)) if f >= a else 0.0
    if t > 0:  # the glass fills the frame: both pictures morph from the tube's curve to the flat framing 20a starts from
        bx, by, bw = uv_to_box(f)
        sc = W / bw
        ax = (bx + (np.arange(W, dtype=np.float32) + 0.5) / sc)[None, :].repeat(H, 0)
        ay = (by + (np.arange(H, dtype=np.float32) + 0.5) / sc)[:, None].repeat(W, 1)
        mx, my = mx * (1 - t) + ax * t, my * (1 - t) + ay * t
    rel = cv2.remap(tube_picture(k), mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0.059 / 2.998)
    cov = np.clip(c, 0, 1)
    seen = cov > 0.5
    mean = float(rel[seen].mean()) if seen.any() else 0.1
    rel = cov * rel + (1 - cov) * mean  # off the tube: its spill and bloom, at the picture's mean
    img = srgb(black + (white - black) * rel[..., None])
    if t > 0:  # ... and the tube gives way to the recording itself, in colour
        if f == b:
            clean = full_frame(e, uv_to_box(f))
        else:
            clean = cv2.remap(rec(k), mx, my, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_CONSTANT)
            soft = cv2.GaussianBlur(clean, (0, 0), 0.6 * sc)
            clean = cv2.addWeighted(clean, 1 + F20A["sharpen"], soft, -F20A["sharpen"], 0)
        img = (img.astype(np.float32) * (1 - t) + clean.astype(np.float32) * t).round().astype(np.uint8)
    cv2.imwrite(str(out_dir("tv20") / f"20_{f:03d}.png"), img, [cv2.IMWRITE_PNG_COMPRESSION, 1])


# ------------------------------------------------------------------------------------------------------- tv22
T22 = CFG["tv22"]
Q = np.array(T22["quad"], np.float32)
SRC22 = ROOT / T22["src"]


@lru_cache(maxsize=1)
def screen22():
    """The owner's TV screen at full size: the quad with its corners rounded, the knob on its left cut out."""
    poly = np.zeros((H, W), np.uint8)
    cv2.fillPoly(poly, [Q.round().astype(np.int32)], 1)
    rounded = cv2.morphologyEx(poly, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41)))
    mean = np.mean([cv2.imread(str(SRC22 / f"22_{f:03d}.png")).astype(np.float32) for f in range(1, 21)], 0)
    hsv = cv2.cvtColor(mean.clip(0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV)
    knob = ((hsv[..., 1] > 70) & (rounded > 0)).astype(np.uint8)
    knob = cv2.dilate(cv2.morphologyEx(knob, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), np.ones((3, 3), np.uint8))
    m = (rounded & (1 - knob)).astype(np.float32)
    return cv2.GaussianBlur(m, (0, 0), 0.8)


def tv_look(img8):
    """The club TV's picture: black and white through a tube's curve, between its off and full levels."""
    b, w = lin(np.uint8([T22["black"]]))[0], lin(np.uint8([T22["white"]]))[0]
    Y = np.power(np.clip(luma(img8), 0, None), 0.77)
    g = srgb(b + (w - b) * Y)
    return np.repeat(g[..., None], 3, 2)


def rect(b):
    x, y, w = b[:3]
    h = b[3] if len(b) > 3 else w * 9 / 16
    return np.array([[x, y], [x + w, y], [x + w, y + h], [x, y + h]], np.float32)


def render22(e, t, base):
    """22 at edit frame e, t = 0 (the recording full frame) .. 1 (in the owner's TV)."""
    s22 = SHOT["22"]["start_frame"]
    k = rec_frame(e)
    ez = smooth(t)

    def zoom(e):
        S = 1 + (T22["pull_back"]["zoom_from"] - 1) * (1 - e)
        c = Q.mean(0)
        d = (1 - e) * (np.array([W / 2, H / 2], np.float32) - c)
        return np.array([[S, 0, c[0] - S * c[0] + d[0]], [0, S, c[1] - S * c[1] + d[1]]], np.float32)

    Z, Z0 = zoom(ez), zoom(0.0)
    bg = cv2.warpAffine(base, Z, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    full = np.array([[0, 0], [W, 0], [W, H], [0, H]], np.float32)
    room0 = (full - Z0[:, 2]) / Z0[0, 0]  # the frame's corners at the start, in the room's own pixels
    P = ((1 - ez) * room0 + ez * Q) @ Z[:, :2].T + Z[:, 2]  # the picture's corners move in the room, the room zooms out
    b_end = box_at(s22)
    r0 = rect(b_end)
    r1 = rect(T22["region"] + [T22["region"][2] * 3 / 4])
    R = (1 - ez) * r0 + ez * r1
    src = rec(k)
    col = src if ez < 1e-3 else (src.astype(np.float32) * (1 - ez) + tv_look(src).astype(np.float32) * ez).round().astype(np.uint8)
    Hm = cv2.getPerspectiveTransform(R, P)
    pic = cv2.warpPerspective(col, Hm, (W, H), flags=cv2.INTER_LANCZOS4 if ez < 0.5 else cv2.INTER_AREA,
                              borderMode=cv2.BORDER_CONSTANT)
    quad = cv2.warpPerspective(np.ones((SH, SW), np.float32), Hm, (W, H), flags=cv2.INTER_LINEAR)
    scr = cv2.warpAffine(screen22(), Z, (W, H), flags=cv2.INTER_LINEAR)
    dark = cv2.warpAffine((cv2.cvtColor(base, cv2.COLOR_BGR2GRAY) < T22["dark_skip"]).astype(np.float32), Z, (W, H),
                          flags=cv2.INTER_LINEAR)
    r = smooth((ez - 0.7) / 0.3)  # the screen's rounded corners, its knob and the shoulder over it, only near the end
    alpha = quad * (1 - r + r * scr) * (1 - r * dark * scr)
    return bg.astype(np.float32) * (1 - alpha[..., None]) + pic.astype(np.float32) * alpha[..., None], alpha


def do_tv22(f):
    s22 = SHOT["22"]["start_frame"]
    e = s22 + f - 1
    e_to = anchor(T22["pull_back"]["to"])
    e_off = round(anchor(T22["off"]))
    roll = T22["roll_frames"]
    out = out_dir("tv22") / f"22_{f:03d}.png"
    base = cv2.imread(str(SRC22 / f"22_{f:03d}.png"))
    if e >= e_off + roll:
        cv2.imwrite(str(out), base, [cv2.IMWRITE_PNG_COMPRESSION, 1])
        return
    span = e_to - s22
    if e < e_to:  # the pull-back, with a shutter's blur from subframes
        n, sh = T22["pull_back"]["subframes"], T22["pull_back"].get("shutter", 1.0)
        acc = np.zeros((H, W, 3), np.float32)
        for j in range(n):
            acc += render22(e, max(0.0, (e - s22 + sh * ((j + 0.5) / n - 0.5)) / span), base)[0]
        img = acc / n
    else:
        img, alpha = render22(e, 1.0, base)
        if e >= e_off:  # rolls to the static: the picture slips up and fades out
            w = (e - e_off + 1) / (roll + 1)
            img = base.astype(np.float32) * w + img * (1 - w)
    cv2.imwrite(str(out), img.round().clip(0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])


PARTS = {"tv20": ("20", do_tv20), "full20a": ("20a", do_full20a), "tv22": ("22", do_tv22)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("parts", nargs="*", default=list(PARTS))
    ap.add_argument("--frames")
    ap.add_argument("--jobs", type=int, default=6)
    a = ap.parse_args()
    print(f"hold: rec frame {HOLD_K} from edit frame {HOLD_E0} to {HOLD_E1} ({HOLD_N} frames); rec frames {NREC}")
    for part in a.parts:
        sid, fn = PARTS[part]
        n = SHOT[sid]["frames"]
        lo, hi = (int(x) for x in a.frames.split(":")) if a.frames else (1, n)
        frames = list(range(lo, min(hi, n) + 1))
        if part == "tv20":
            print(f"tube region {[round(v, 1) for v in tube_region()]}; handover box {[round(v, 1) for v in handover_box()[0]]}")
        with Pool(a.jobs) as p:
            p.map(fn, frames, chunksize=4)
        print(f"{part}: {len(frames)} frames -> {CFG[part]['out']}", flush=True)


if __name__ == "__main__":
    main()
