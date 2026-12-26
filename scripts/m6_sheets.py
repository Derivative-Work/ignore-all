"""Contact sheets and measurements for the M6 Blender finals (assets/gen/blender/m6/<shot>/<shot>_NNN.png).
One sheet per shot, review/m6/<shot>.jpg: eight frames spread through the shot, each over the approved M5 preview at
the same frame, scaled to the same size. review/m6/finals.csv: per shot, the frame count, the mean luma against the
preview, frame-to-frame change (crawl or fireflies show as spikes), the darkest and brightest frame, and the share of
saturated green pixels (only the probe's LED and its light may be green). review/m6/finals.jpg: the middle frame of
every shot on one page.
Usage: .venv/bin/python -I scripts/m6_sheets.py [shot ...]
"""
import csv
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FINALS = ROOT / 'assets/gen/blender/m6'
REVIEW = ROOT / 'review/m6'
OLD = json.loads((ROOT / 'timing/m5_animatic_sources.json').read_text())['shots']  # the approved previews (M5)
BG, INK, DIM, GOLD = '#151215', '#fff2dc', '#c2afb1', '#ffca68'


def font(pt, bold=False):
    name = 'DejaVuSans-Bold' if bold else 'DejaVuSans'
    return ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/{name}.ttf', pt)


def jobs():
    out = {}
    for row in subprocess.check_output([ROOT / 'scripts/m6_renders.sh', '--list'], text=True).splitlines():
        s, n, script, size, preview, final, *flags = row.split()
        out[s] = dict(n=int(n), script=script, size=size, final=int(final), flags=' '.join(flags))
    return out


def luma(a):
    return a[..., 0] * 0.2126 + a[..., 1] * 0.7152 + a[..., 2] * 0.0722


def green_share(a):
    # Saturated green: G well above both R and B, and bright enough to read as a colour.
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return float(((g > r * 1.35) & (g > b * 1.25) & (g > 60)).mean() * 100)


def small(path, w=320, h=180):
    with Image.open(path) as im:
        return np.asarray(im.convert('RGB').resize((w, h), Image.Resampling.BOX), dtype=np.float32)


def measure(s, job):
    files = [FINALS / s / f'{s}_{f:03}.png' for f in range(1, job['n'] + 1)]
    missing = [p.name for p in files if not p.exists()]
    if missing:
        return dict(shot=s, frames=len(files) - len(missing), missing=len(missing))
    with Image.open(files[0]) as im:
        size = im.size
    lum, steps, greens, prev = [], [], [], None
    for p in files:
        a = small(p)
        lum.append(float(luma(a).mean()))
        greens.append(green_share(a))
        if prev is not None:
            steps.append(float(np.abs(a - prev).mean()))
        prev = a
    src = OLD[s].get('source')
    old_lum = None
    if src:
        mids = [max(1, round(job['n'] * k / 8)) for k in range(1, 8)]
        pairs = [(ROOT / src / f'{s}_{f:03}.png', files[f - 1]) for f in mids]
        pairs = [(a, b) for a, b in pairs if a.exists()]
        if pairs:
            old_lum = float(np.mean([luma(small(a)).mean() for a, _ in pairs]))
            new_lum = float(np.mean([luma(small(b)).mean() for _, b in pairs]))
    steps = np.array(steps or [0.0])
    med = float(np.median(steps))
    return dict(shot=s, frames=len(files), missing=0, size='x'.join(map(str, size)), samples=job['final'],
                flags=job['flags'], mean_luma=round(float(np.mean(lum)), 2),
                preview_luma=round(old_lum, 2) if old_lum is not None else '',
                luma_vs_preview=round(new_lum - old_lum, 2) if old_lum is not None else '',
                darkest=round(min(lum), 2), brightest=round(max(lum), 2),
                step_median=round(med, 3), step_max=round(float(steps.max()), 3),
                step_max_at=int(steps.argmax()) + 2, spikes=int((steps > max(3 * med, 1.0)).sum()),
                green_pct_max=round(max(greens), 3), green_at=int(np.argmax(greens)) + 1,
                source=src or '')


def sheet(s, job, row):
    n = job['n']
    picks = sorted({max(1, min(n, round(1 + (n - 1) * k / 7))) for k in range(8)})
    src = OLD[s].get('source')
    tw, th = 480, 270
    cols = 4
    rows = (len(picks) + cols - 1) // cols
    page = Image.new('RGB', (20 + cols * (tw + 16), 96 + rows * (2 * th + 64)), BG)
    d = ImageDraw.Draw(page)
    d.text((20, 16), f'M6 final  /  shot {s}', font=font(30, True), fill=INK)
    d.text((20, 56), f"{row.get('size','')}  •  {job['final']} spp ceiling  •  {job['script']} {job['flags']}  •  "
           f"{n} frames  •  top: final   bottom: approved M5 preview ({src or 'none'})", font=font(17), fill=DIM)
    for i, f in enumerate(picks):
        x, y = 20 + (i % cols) * (tw + 16), 96 + (i // cols) * (2 * th + 64)
        d.text((x, y), f'{f:03}', font=font(18, True), fill=GOLD)
        with Image.open(FINALS / s / f'{s}_{f:03}.png') as im:
            page.paste(im.convert('RGB').resize((tw, th), Image.Resampling.LANCZOS), (x, y + 24))
        old = ROOT / src / f'{s}_{f:03}.png' if src else None
        if old and old.exists():
            with Image.open(old) as im:
                page.paste(im.convert('RGB').resize((tw, th), Image.Resampling.LANCZOS), (x, y + 28 + th))
    page.save(REVIEW / f'{s}.jpg', quality=90, subsampling=0)


def overview(js):
    shots = sorted(js, key=lambda s: (int(''.join(c for c in s if c.isdigit())), s))
    tw, th, cols = 384, 216, 5
    rows = (len(shots) + cols - 1) // cols
    page = Image.new('RGB', (20 + cols * (tw + 12), 70 + rows * (th + 40)), BG)
    d = ImageDraw.Draw(page)
    d.text((20, 16), 'M6 Blender finals at 1080  /  middle frames', font=font(28, True), fill=INK)
    for i, s in enumerate(shots):
        x, y = 20 + (i % cols) * (tw + 12), 70 + (i // cols) * (th + 40)
        mid = (js[s]['n'] + 1) // 2
        d.text((x, y), f'{s}  /  {mid:03}', font=font(17, True), fill=GOLD)
        with Image.open(FINALS / s / f'{s}_{mid:03}.png') as im:
            page.paste(im.convert('RGB').resize((tw, th), Image.Resampling.LANCZOS), (x, y + 22))
    page.save(REVIEW / 'finals.jpg', quality=90, subsampling=0)


def main():
    js = jobs()
    done = {p.name for p in FINALS.iterdir() if p.is_dir()}
    want = sys.argv[1:] or [s for s in js if s in done]
    rows = []
    for s in want:
        row = measure(s, js[s])
        rows.append(row)
        if not row['missing']:
            sheet(s, js[s], row)
        print(' '.join(f'{k}={v}' for k, v in row.items() if k not in ('source', 'flags')), flush=True)
    if not sys.argv[1:]:
        keys = list(max(rows, key=len))
        with (REVIEW / 'finals.csv').open('w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=keys)
            w.writeheader()
            w.writerows(rows)
        overview({s: js[s] for s in want})


if __name__ == '__main__':
    main()
