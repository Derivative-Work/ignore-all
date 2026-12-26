"""Contact sheets and measurements for the M6 plates under her shots (Codex m6_02; scripts/m6_renders.sh plates →
assets/gen/blender/m6/plates/<shot>/<folder>/, 1920x1080), against the approved M4 plates (assets/gen/blender/m4/plates/,
960x540; 8's and 12's smoothed after Blender at both sizes, production logs 81 and 139).

- review/m6/plates/<shot>_<folder>.jpg: eight frames through the job's ranges, the 1080 plate over the M4 plate.
- review/m6/plates_final.csv: per job, frames (wanted, there), size, the mean luma of the job against M4's at the same
  frames (at 320x180), the frame-to-frame change of both and its correlation, the largest step and where, and the share
  of saturated green (only the probe's LED and its light may be green).

Usage: .venv/bin/python -I scripts/m6_plate_sheets.py [job ...]   (jobs as in m6_renders.sh --list-plates: p4, p29pov)
"""
import csv
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from m6_sheets import BG, DIM, GOLD, INK, font, green_share, luma, small  # noqa: E402

NEW, OLD = ROOT / "assets/gen/blender/m6/plates", ROOT / "assets/gen/blender/m4/plates"
REVIEW = ROOT / "review/m6"


def jobs():
    out = {}
    for row in subprocess.check_output([ROOT / "scripts/m6_renders.sh", "--list-plates"], text=True).splitlines():
        job, shot, folder, ranges, script, spp, *flags = row.split()
        frames = [f for r in ranges.split(",") for a, b in [map(int, r.split(":"))] for f in range(a, b + 1)]
        out[job] = dict(shot=shot, folder=folder, frames=frames, script=script, spp=spp, flags=" ".join(flags))
    return out


def path(root, j, f):
    return root / j["shot"] / j["folder"] / f"{j['shot']}_{f:03}.png"


def measure(name, j):
    have = [f for f in j["frames"] if path(NEW, j, f).exists()]
    row = dict(job=name, wanted=len(j["frames"]), frames=len(have))
    if len(have) < len(j["frames"]):
        return row
    with Image.open(path(NEW, j, have[0])) as im:
        row["size"] = "x".join(map(str, im.size))
    ln, lo, sn, so, greens, prev = [], [], [], [], [], None
    for f in have:
        a, b = small(path(NEW, j, f)), small(path(OLD, j, f))
        ln.append(luma(a).mean())
        lo.append(luma(b).mean())
        greens.append(green_share(a))
        if prev is not None and f == prev[0] + 1:  # steps only within a range
            sn.append(np.abs(a - prev[1]).mean())
            so.append(np.abs(b - prev[2]).mean())
        prev = (f, a, b)
    sn, so = np.array(sn), np.array(so)
    row.update(luma=round(float(np.mean(ln)), 2), luma_m4=round(float(np.mean(lo)), 2),
               luma_vs_m4=round(float(np.mean(ln) - np.mean(lo)), 2), step=round(float(sn.mean()), 3),
               step_m4=round(float(so.mean()), 3), corr=round(float(np.corrcoef(sn, so)[0, 1]), 3),
               step_max=round(float(sn.max()), 3), step_max_m4=round(float(so.max()), 3),
               green_pct_max=round(max(greens), 3), green_at=have[int(np.argmax(greens))])
    return row


def sheet(name, j, row):
    fs = j["frames"]
    picks = sorted({fs[round((len(fs) - 1) * k / 7)] for k in range(8)})
    tw, th, cols = 480, 270, 4
    rows = (len(picks) + cols - 1) // cols
    page = Image.new("RGB", (20 + cols * (tw + 16), 96 + rows * (2 * th + 64)), BG)
    d = ImageDraw.Draw(page)
    d.text((20, 16), f"M6 plate  /  shot {j['shot']}  /  {j['folder']}", font=font(30, True), fill=INK)
    d.text((20, 56), f"{row.get('size', '')}  •  {j['spp']} spp  •  {j['script']} {j['flags']}  •  {len(fs)} frames  •  "
           "top: 1080 plate   bottom: approved M4 plate (960x540)", font=font(17), fill=DIM)
    for i, f in enumerate(picks):
        x, y = 20 + (i % cols) * (tw + 16), 96 + (i // cols) * (2 * th + 64)
        d.text((x, y), f"{f:03}", font=font(18, True), fill=GOLD)
        for k, root in enumerate((NEW, OLD)):
            with Image.open(path(root, j, f)) as im:
                page.paste(im.convert("RGB").resize((tw, th), Image.Resampling.LANCZOS), (x, y + 24 + k * (th + 4)))
    (REVIEW / "plates").mkdir(parents=True, exist_ok=True)
    page.save(REVIEW / "plates" / f"{j['shot']}_{j['folder'].replace('/', '_')}.jpg", quality=90, subsampling=0)


def main():
    js = jobs()
    want = sys.argv[1:] or list(js)
    rows = []
    for name in want:
        row = measure(name, js[name])
        rows.append(row)
        if row["frames"] == row["wanted"]:
            sheet(name, js[name], row)
        print(" ".join(f"{k}={v}" for k, v in row.items()), flush=True)
    if not sys.argv[1:]:
        with (REVIEW / "plates_final.csv").open("w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(max(rows, key=len)))
            w.writeheader()
            w.writerows(rows)


if __name__ == "__main__":
    main()
