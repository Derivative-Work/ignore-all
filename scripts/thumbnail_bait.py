"""Thumbnail options for A/B tests (plan question 66; human interventions 82: "Make a bunch of options ... also make some
that would be considered 'clickbait-adjacent', including some options that have the title in them"). From
all-systems-operational/scripts/thumbnail_bait.py (same author, MIT): its outlined type, shade, ring and arrow, here
driven by config/thumbnails.json and drawn on the edit's own frames (scripts/thumb_stills.py: the `Plain` composition,
so the look is already on them; no grading here beyond a little gain, saturation and contrast for a small picture).

Rules the options keep (CLAUDE.md, the brief): every word is the title, a lyric, words already on screen in the video,
or a plain fact the video states; no hidden or faint text; no real logo, product screen or face (the live test's
captures stay in the video); no green but the probe's LED; nothing on the blacklight card (shot 44); no line asks
anything of a reader but the title itself.

Groups: A, the bare frame; B, the title set calmly in the edit's slab; C, louder (big outlined type, a ring or an
arrow, a face where the video has one).
Usage: .venv/bin/python -I scripts/thumbnail_bait.py [--only A1,C3]
       -> renders/thumbnails/ignore-all_thumbnail_<ID>_<name>.jpg (1280x720) and .png (1920x1080), and the boards
          review/thumbnail/thumbnail_options_<group>.jpg (each option big, and at the feed's size beside it),
          thumbnail_options_all.jpg (every option, 480x270) and thumbnail_options_small.jpg (every option at 168x94)
       .venv/bin/python -I scripts/thumbnail_bait.py --pick
       -> the human's pick (config "pick") copied to renders/final/ignore-all_thumbnail.jpg and .png, for the
          release; a full run copies it too
"""
import argparse
import shutil
import json
import math
from pathlib import Path

import numpy as np
from scipy import ndimage
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
CFG = json.load(open(ROOT / "config/thumbnails.json"))
FRAMES = ROOT / "review/thumbnail/frames"
OUT = ROOT / "review/thumbnail"          # the boards (in git)
FILES = ROOT / "renders/thumbnails"      # each option's JPG and PNG (git-ignored, in the manifest)
DW, DH = 1280, 720                      # the design's coordinates
W, H = CFG["size"]                      # drawn at this size, then the JPG at CFG["jpg"]
S = W / DW
COL = {k: tuple(v) for k, v in CFG["colours"].items()}
FONTS = {"black": ("Jost-VF.ttf", "Black"), "bold": ("Jost-VF.ttf", "Bold"), "slab": ("AlfaSlabOne-Regular.ttf", None)}


def font(kind, size):
    f, var = FONTS[kind]
    F = ImageFont.truetype(str(ROOT / "remotion/public/fonts" / f), int(size * S))
    if var:
        F.set_variation_by_name(var)
    return F


def c(v):
    return COL[v] if isinstance(v, str) else tuple(v)


def plate(spec, w=W, h=H):
    """An edit frame cropped (x0, y0, width as fractions of the frame; the crop takes the box's aspect), then a little
    gain, saturation and contrast for a small picture."""
    im = Image.open(FRAMES / f"f{spec['frame']}.png").convert("RGB")
    fw, fh = im.size
    x0, y0, cw = spec.get("crop", [0, 0, 1])
    cw = cw * fw
    ch = cw * h / w
    box = (x0 * fw, y0 * fh, x0 * fw + cw, y0 * fh + ch)
    assert box[2] <= fw + 1 and box[3] <= fh + 1, f"crop outside frame {spec['frame']}: {box}"
    im = im.resize((w, h), Image.LANCZOS, box=box)
    if spec.get("flip"):
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if spec.get("gain", 1) != 1:
        im = ImageEnhance.Brightness(im).enhance(spec["gain"])
    if spec.get("sat", 1) != 1:
        im = ImageEnhance.Color(im).enhance(spec["sat"])
    if spec.get("contrast", 1) != 1:
        im = ImageEnhance.Contrast(im).enhance(spec["contrast"])
    return im.convert("RGBA")


def shade(pil, side, depth=0.55, strength=190):
    """Darken toward one edge (top, bottom, left, right) so the type reads."""
    g = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(g)
    n = int((H if side in ("top", "bottom") else W) * depth)
    for k in range(n):
        v = int(strength * (1 - k / n) ** 1.6)
        if side == "top":
            d.line([(0, k), (W, k)], fill=v)
        elif side == "bottom":
            d.line([(0, H - 1 - k), (W, H - 1 - k)], fill=v)
        elif side == "left":
            d.line([(k, 0), (k, H)], fill=v)
        else:
            d.line([(W - 1 - k, 0), (W - 1 - k, H)], fill=v)
    return Image.composite(Image.new("RGBA", (W, H), (6, 6, 8, 255)), pil, g)


def words(pil, w):
    """Lines of type, each [[text, colour], ...], outlined in ink with a soft drop shadow. 'at' and 'size' in the
    design's pixels; anchor l, m or r."""
    F = font(w.get("font", "black"), w["size"])
    stroke = int(w.get("stroke", 10) * S)
    x, y = w["at"][0] * S, w["at"][1] * S
    gap = w.get("gap", 0.95)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d, ds = ImageDraw.Draw(lay), ImageDraw.Draw(sh)
    ink = c(w.get("ink", "ink"))
    for ln in w["lines"]:
        total = sum(d.textlength(t, font=F) for t, _ in ln)
        a = w.get("anchor", "l")
        cx = x - total if a == "r" else x - total / 2 if a == "m" else x
        for t, col in ln:
            if w.get("shadow", True):
                ds.text((cx + 6 * S, y + 9 * S), t, font=F, fill=(0, 0, 0, 190), stroke_width=stroke, stroke_fill=(0, 0, 0, 190))
            d.text((cx, y), t, font=F, fill=c(col), stroke_width=stroke, stroke_fill=ink)
            cx += d.textlength(t, font=F)
        y += w["size"] * S * gap
    if w.get("shadow", True):
        pil = Image.alpha_composite(pil, sh.filter(ImageFilter.GaussianBlur(8 * S)))
    return Image.alpha_composite(pil, lay)


def arrow(pil, p0, p1, width=30, head=70, colour="red", bend=0.18):
    """A fat curved arrow from p0 to p1 (head at p1), outlined white, with a shadow."""
    (x0, y0), (x1, y1) = [(a * S, b * S) for a, b in (p0, p1)]
    width, head = width * S, head * S
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    nx, ny = -(y1 - y0), x1 - x0
    cx, cy = mx + nx * bend, my + ny * bend
    pts = [((1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * x1, (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * y1)
           for t in (i / 40 for i in range(41))]
    ax, ay = pts[-1]
    bx, by = pts[-6]
    ang = math.atan2(ay - by, ax - bx)
    base = (ax - head * 0.8 * math.cos(ang), ay - head * 0.8 * math.sin(ang))
    shaft = [p for p in pts if math.hypot(p[0] - ax, p[1] - ay) > head * 0.7]
    tip = [(ax, ay), (base[0] + head * 0.62 * math.cos(ang + math.pi / 2), base[1] + head * 0.62 * math.sin(ang + math.pi / 2)),
           (base[0] + head * 0.62 * math.cos(ang - math.pi / 2), base[1] + head * 0.62 * math.sin(ang - math.pi / 2))]
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for img, off, col, grow in ((sh, (6 * S, 9 * S), (0, 0, 0, 170), 10 * S), (lay, (0, 0), c("white"), 10 * S),
                                (lay, (0, 0), c(colour), 0)):
        d = ImageDraw.Draw(img)
        s = [(px + off[0], py + off[1]) for px, py in shaft]
        d.line(s, fill=col, width=int(width + grow), joint="curve")
        r = (width + grow) / 2
        d.ellipse([s[0][0] - r, s[0][1] - r, s[0][0] + r, s[0][1] + r], fill=col)
        t = [(px + off[0], py + off[1]) for px, py in tip]
        if grow:
            m = (sum(p[0] for p in t) / 3, sum(p[1] for p in t) / 3)
            t = [(m[0] + (p[0] - m[0]) * 1.22, m[1] + (p[1] - m[1]) * 1.22) for p in t]
        d.polygon(t, fill=col)
    pil = Image.alpha_composite(pil, sh.filter(ImageFilter.GaussianBlur(6 * S)))
    return Image.alpha_composite(pil, lay)


def ring(pil, box, width=11, colour="red"):
    """A hand-drawn-looking ring: two loose ellipse passes, outlined white."""
    x0, y0, x1, y1 = [v * S for v in box]
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    for w, col in ((int((width + 8) * S), c("white")), (int(width * S), c(colour))):
        for s, e, j in ((-100, 255, 1.0), (240, 300, 1.07)):
            pts = [(cx + rx * j * math.cos(math.radians(a)) * (1 + 0.03 * math.sin(a / 23)),
                    cy + ry * j * math.sin(math.radians(a))) for a in range(s, e + 1, 3)]
            d.line(pts, fill=col, width=w, joint="curve")
    return Image.alpha_composite(pil, lay)


def bar(pil, b):
    """A flat band behind a line of type (the calm title's ground)."""
    x0, y0, x1, y1 = [v * S for v in b["box"]]
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rectangle([x0, y0, x1, y1], fill=c(b.get("fill", [10, 8, 10, 200])))
    return Image.alpha_composite(pil, lay)


def led_box(pil, pad=14):
    """The probe's LED (the only green in the set) in the design's pixels: the box of its bright green pixels, with a
    margin, for a ring or an arrow's head ("led" in the config)."""
    a = np.asarray(pil.convert("RGB")).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lab, n = ndimage.label((g > 150) & (g > r + 60) & (g >= b - 10))
    assert n, "no LED in this picture"
    sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
    ys, xs = np.nonzero(lab == 1 + int(np.argmax(sizes)))   # the biggest blob: the lens, not the little lamp on top
    x0, x1 = np.percentile(xs, [1, 99]) / S
    y0, y1 = np.percentile(ys, [1, 99]) / S
    return [x0 - pad, y0 - pad, x1 + pad, y1 + pad]


def make(tid, t):
    if "split" in t:
        pil = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        x = 0
        for part in t["split"]:
            pw = int(part["w"] * S)
            pil.alpha_composite(plate(part, pw, H), (x, 0))
            x += pw
        if t.get("seam"):
            d = ImageDraw.Draw(pil)
            for xs in t["seam"]:
                d.line([(xs * S, 0), (xs * S, H)], fill=c("ink"), width=int(10 * S))
    else:
        pil = plate(t["base"])
    for s in t.get("shade", []):
        pil = shade(pil, *s)
    for b in t.get("bars", []):
        pil = bar(pil, b)
    led = None
    for r in t.get("rings", []):
        if r == "led" or isinstance(r, dict):
            led = led or led_box(pil, (r.get("pad", 14) if isinstance(r, dict) else 14))
            r = led
        pil = ring(pil, r)
    for a in t.get("arrows", []):
        p1 = a[1]
        if p1 == "led":
            led = led or led_box(pil)
            p1 = (led[0] - 6, (led[1] + led[3]) / 2) if a[0][0] < led[0] else (led[2] + 6, (led[1] + led[3]) / 2)
        pil = arrow(pil, a[0], p1, bend=a[2] if len(a) > 2 else 0.18)
    for w in t.get("words", []):
        pil = words(pil, w)
    rgb = pil.convert("RGB")
    FILES.mkdir(parents=True, exist_ok=True)
    stem = FILES / f"ignore-all_thumbnail_{tid}_{t['name']}"
    rgb.save(f"{stem}.png", optimize=True)
    rgb.resize(tuple(CFG["jpg"]), Image.LANCZOS).save(f"{stem}.jpg", quality=92)
    return rgb


def board(group, items):
    """Each option at 960x540 with the feed's size (360x202, YouTube's home feed on a phone) and the search list's
    small one (168x94) beside it, so the type can be judged where it will be seen."""
    big, mid, small, pad = (960, 540), (360, 202), (168, 94), 16
    F = ImageFont.truetype(str(ROOT / "remotion/public/fonts/Jost-VF.ttf"), 26)
    rowh = big[1] + 48
    page = Image.new("RGB", (big[0] + mid[0] + 3 * pad, len(items) * rowh + pad), "#151215")
    d = ImageDraw.Draw(page)
    for i, (tid, t, im) in enumerate(items):
        y = pad + i * rowh
        d.text((pad, y), f"{tid} · {t['name']} · {t['why']}"[:120], font=F, fill="#e8d9b0")
        page.paste(im.resize(big, Image.LANCZOS), (pad, y + 38))
        page.paste(im.resize(mid, Image.LANCZOS), (big[0] + 2 * pad, y + 38))
        page.paste(im.resize(small, Image.LANCZOS), (big[0] + 2 * pad, y + 38 + mid[1] + pad))
    p = OUT / f"thumbnail_options_{group}.jpg"
    page.save(p, quality=86)
    print(p.relative_to(ROOT))


def overview(items, name, tw, th, cols, label=True):
    """Every option in one grid: at 480x270 with its ID, or at the sidebar's 168x94 to see what still reads."""
    F = ImageFont.truetype(str(ROOT / "remotion/public/fonts/Jost-VF.ttf"), 22 if label else 14)
    lh = 30 if label else 20
    rows = (len(items) + cols - 1) // cols
    page = Image.new("RGB", (cols * (tw + 12) + 12, rows * (th + lh + 12) + 12), "#151215")
    d = ImageDraw.Draw(page)
    for i, (tid, t, im) in enumerate(items):
        x, y = 12 + (i % cols) * (tw + 12), 12 + (i // cols) * (th + lh + 12)
        d.text((x, y), f"{tid} · {t['name']}" if label else tid, font=F, fill="#e8d9b0")
        page.paste(im.resize((tw, th), Image.LANCZOS), (x, y + lh))
    p = OUT / f"{name}.jpg"
    page.save(p, quality=88)
    print(p.relative_to(ROOT))


def copy_pick():
    """The human's pick (config "pick") to renders/final/ignore-all_thumbnail.jpg and .png, for the release."""
    pick = CFG.get("pick")
    if not pick:
        return
    final = ROOT / "renders/final"
    for ext in ("jpg", "png"):
        src = ROOT / f"renders/thumbnails/ignore-all_thumbnail_{pick}_{CFG['thumbs'][pick]['name']}.{ext}"
        shutil.copy2(src, final / f"ignore-all_thumbnail.{ext}")
        print(f"{src.relative_to(ROOT)} -> renders/final/ignore-all_thumbnail.{ext}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only")
    ap.add_argument("--pick", action="store_true", help="only copy the pick to renders/final")
    a = ap.parse_args()
    if a.pick:
        return copy_pick()
    only = set(a.only.split(",")) if a.only else None
    groups = {}
    for tid, t in CFG["thumbs"].items():
        if tid.startswith("_") or (only and tid not in only):
            continue
        im = make(tid, t)
        groups.setdefault(tid[0], []).append((tid, t, im))
        print(f"{tid}  {t['name']}")
    for g, items in groups.items():
        board(g, items)
    if not only:
        every = [x for g in groups.values() for x in g]
        overview(every, "thumbnail_options_all", 480, 270, 4)
        overview(every, "thumbnail_options_small", 168, 94, 6, label=False)
    copy_pick()


if __name__ == "__main__":
    main()
