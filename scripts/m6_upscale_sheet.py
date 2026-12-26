"""The check of the M6 SeedVR2 batch (production log 138; scripts/m6_upscale_jobs.py): for each of its 46 jobs, the
upscale brought back to the source's size against the source, frame by frame, and the frame-to-frame change of both.

- review/m6/upscale_batch.csv: per job, frames (source, upscale), mean and worst frame's mean difference (levels, 0-255,
  at the source's size), mean colour shift per channel, the frame-to-frame change of the source and of the upscale
  (at 480 wide), and the worst single step of each. A bad piece or a seam at a cross-fade shows as a worst frame or a
  worst step far above the job's mean.
- review/m6/upscale_batch.jpg: each job's middle frame, upscale, as a contact sheet (3 per row, labelled).
- review/m6/upscale_batch_crops.jpg: 1:1 crops at the centre of the middle frame, source (Lanczos up) beside upscale,
  for the jobs named in CROPS.

Usage: .venv/bin/python -I scripts/m6_upscale_sheet.py
"""
import csv
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import m6_upscale_jobs as uj  # noqa: E402

SRC = ROOT / "scratch/m6_upscale_src"
REV = ROOT / "review/m6"
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 16)
CROPS = ["m4_47_720p_gated_s100", "m4_51_720p_gated_s102", "m4_29_s100", "m4_7_s101", "hyb_22_s103", "hyb_35_p2_s105",
         "hyb_54_s102", "hyb_55_s105"]


def frames(d):
    return sorted(p for p in d.glob("*.png") if p.stem[-3:].isdigit() and p.stem[-4] == "_")


def load(p, size=None):
    im = Image.open(p).convert("RGB")
    return im.resize(size, Image.Resampling.BOX) if size and im.size != size else im


def main():
    rows, thumbs, crops = [], [], []
    for j in uj.jobs():
        src_dir = j["src"] if j["kind"] == "comp" else SRC / j["src"].stem
        s, u = frames(src_dir), frames(j["out"])
        assert len(s) == len(u), (j["name"], len(s), len(u))
        size = load(s[0]).size
        diffs, cols, steps_s, steps_u = [], [], [], []
        prev = None
        for a, b in zip(s, u):
            A = np.asarray(load(a), np.float32)
            B = np.asarray(load(b, size), np.float32)
            diffs.append(np.abs(A - B).mean())
            cols.append((B - A).reshape(-1, 3).mean(0))
            sm = (np.asarray(load(a, (480, 480 * size[1] // size[0])), np.float32),
                  np.asarray(load(b, (480, 480 * size[1] // size[0])), np.float32))
            if prev is not None:
                steps_s.append(np.abs(sm[0] - prev[0]).mean())
                steps_u.append(np.abs(sm[1] - prev[1]).mean())
            prev = sm
        cols = np.array(cols).mean(0)
        r = dict(job=j["name"], frames=len(u), diff=round(float(np.mean(diffs)), 2), worst=round(float(max(diffs)), 2),
                 worst_at=int(np.argmax(diffs)) + 1, shift_r=round(float(cols[0]), 2), shift_g=round(float(cols[1]), 2),
                 shift_b=round(float(cols[2]), 2), step_src=round(float(np.mean(steps_s)), 2),
                 step_up=round(float(np.mean(steps_u)), 2), worst_step_src=round(float(max(steps_s)), 2),
                 worst_step_up=round(float(max(steps_u)), 2), worst_step_at=int(np.argmax(steps_u)) + 2)
        rows.append(r)
        print(*r.values(), flush=True)
        mid = len(u) // 2
        t = load(u[mid]).resize((480, 480 * load(u[mid]).size[1] // load(u[mid]).size[0]), Image.Resampling.LANCZOS)
        ImageDraw.Draw(t).text((6, 4), f"{j['name']} {mid + 1:03}", fill="white", font=F, stroke_width=2,
                               stroke_fill="black")
        thumbs.append(t)
        if j["name"] in CROPS:
            U = load(u[mid])
            L = load(s[mid]).resize(U.size, Image.Resampling.LANCZOS)
            x, y = U.size[0] // 2 - 320, U.size[1] // 2 - 180
            pair = Image.new("RGB", (1280, 360))
            pair.paste(L.crop((x, y, x + 640, y + 360)), (0, 0))
            pair.paste(U.crop((x, y, x + 640, y + 360)), (640, 0))
            ImageDraw.Draw(pair).text((6, 4), f"{j['name']} {mid + 1:03}: source (Lanczos) | SeedVR2", fill="white",
                                      font=F, stroke_width=2, stroke_fill="black")
            crops.append(pair)
    REV.mkdir(parents=True, exist_ok=True)
    with open(REV / "upscale_batch.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    th = max(t.size[1] for t in thumbs)
    sheet = Image.new("RGB", (480 * 3, th * ((len(thumbs) + 2) // 3)))
    for i, t in enumerate(thumbs):
        sheet.paste(t, (480 * (i % 3), th * (i // 3)))
    sheet.save(REV / "upscale_batch.jpg", quality=85)
    cs = Image.new("RGB", (1280, 360 * len(crops)))
    for i, c in enumerate(crops):
        cs.paste(c, (0, 360 * i))
    cs.save(REV / "upscale_batch_crops.jpg", quality=88)


if __name__ == "__main__":
    main()
