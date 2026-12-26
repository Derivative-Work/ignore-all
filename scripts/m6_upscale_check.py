"""The SeedVR2 test of production log 135 (scripts/m6_upscale.py on 33 at 1x and 47 at 1.5x, scratch/m6_upscale_test/):
1:1 crops of the source (Lanczos to the output's size) beside SeedVR2's → review/m6/upscale_test.jpg; frame-to-frame
change and mean colour of each; six consecutive face crops of 47 → review/m6/upscale_test_47_strip.jpg; 33's coupe at
44 to 54 with its count of mint pixels → review/m6/upscale_test_33_coupe.jpg (question 50).
Usage: .venv/bin/python -I scripts/m6_upscale_check.py
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

R = Path('/home/antiai-aiclub/Projects/ignore-all')
T = R / 'scratch/m6_upscale_test'
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)
CASES = [
    ('33', R / 'assets/gen/m4/hybrid/33/s101', range(40, 89), [(48, (600, 600)), (49, (1000, 560)), (70, (600, 600))]),
    ('47', R / 'assets/gen/m4/comp/m4_47_720p_gated_s100', range(1, 50), [(13, (340, 60)), (37, (340, 60)), (25, (1150, 600))]),
]
W, H = 640, 360


def load(p, size=None):
    im = Image.open(p).convert('RGB')
    return im.resize(size, Image.Resampling.LANCZOS) if size and im.size != size else im


rows = []
for s, src, rng, picks in CASES:
    for f, (x, y) in picks:
        up = load(T / s / f'{s}_{f:03}.png')
        lz = load(src / f'{s}_{f:03}.png', up.size)
        rows.append((f'{s} / {f:03} at {x},{y}', lz.crop((x, y, x + W, y + H)), up.crop((x, y, x + W, y + H))))
    # flicker: mean abs frame-to-frame change at 480x270
    def steps(folder, size=None):
        prev, out = None, []
        for f in rng:
            a = np.asarray(load(folder / f'{s}_{f:03}.png').resize((480, 270), Image.Resampling.BOX), np.float32)
            if prev is not None:
                out.append(np.abs(a - prev).mean())
            prev = a
        return np.array(out)
    a, b = steps(src), steps(T / s)
    print(s, f'source median {np.median(a):.2f} max {a.max():.2f}; seedvr2 median {np.median(b):.2f} max {b.max():.2f}; '
          f'corr {np.corrcoef(a, b)[0, 1]:.3f}; worst extra {np.max(b - a):.2f} at {int(np.argmax(b - a)) + rng.start + 1}')
    # mean colour shift
    sa = np.mean([np.asarray(load(src / f'{s}_{f:03}.png').resize((480, 270)), np.float32).mean((0, 1)) for f in rng[::8]], 0)
    sb = np.mean([np.asarray(load(T / s / f'{s}_{f:03}.png').resize((480, 270)), np.float32).mean((0, 1)) for f in rng[::8]], 0)
    print(s, 'mean RGB source', sa.round(1), 'seedvr2', sb.round(1))

page = Image.new('RGB', (20 + 2 * (W + 16), 50 + len(rows) * (H + 36)), '#151215')
d = ImageDraw.Draw(page)
d.text((20, 14), 'left: source, Lanczos to the output size        right: SeedVR2 7B sharp', font=F, fill='#fff2dc')
for i, (label, a, b) in enumerate(rows):
    y = 50 + i * (H + 36)
    d.text((20, y), label, font=F, fill='#ffca68')
    page.paste(a, (20, y + 24))
    page.paste(b, (36 + W, y + 24))
page.save(R / 'review/m6/upscale_test.jpg', quality=92, subsampling=0)
print('sheet', R / 'review/m6/upscale_test.jpg')


# six consecutive frames of 47's face, both ways
src = R / 'assets/gen/m4/comp/m4_47_720p_gated_s100'
box, fr = (600, 110, 840, 350), range(20, 26)
w, h = box[2] - box[0], box[3] - box[1]
page = Image.new('RGB', (10 + len(fr) * (w + 6), 40 + 2 * (h + 24)), '#151215')
d = ImageDraw.Draw(page)
for r, (label, get) in enumerate([('Lanczos', lambda f: load(src / f'47_{f:03}.png', (1920, 1080))),
                                  ('SeedVR2', lambda f: load(T / '47' / f'47_{f:03}.png'))]):
    for i, f in enumerate(fr):
        x, y = 10 + i * (w + 6), 10 + r * (h + 24)
        d.text((x, y), f'{label} {f}', font=F, fill='#ffca68')
        page.paste(get(f).crop(box), (x, y + 20))
page.resize((page.width * 3 // 2, page.height * 3 // 2), Image.Resampling.NEAREST).save(
    R / 'review/m6/upscale_test_47_strip.jpg', quality=92, subsampling=0)

# 33's coupe, 44 to 54: pale mint pixels (G over R by 10% and over B by 5%, G over 90) in a 220 px box
src = R / 'assets/gen/m4/hybrid/33/s101'
box, fr, w = (1150, 500, 1370, 720), range(44, 55, 2), 220
page = Image.new('RGB', (10 + len(fr) * (w + 6), 30 + 2 * (w + 22)), '#151215')
d = ImageDraw.Draw(page)
for r, (label, folder) in enumerate([('s101', src), ('SeedVR2', T / '33')]):
    for i, f in enumerate(fr):
        im = load(folder / f'33_{f:03}.png').crop(box)
        a = np.asarray(im, np.float32)
        g = int(((a[..., 1] > a[..., 0] * 1.1) & (a[..., 1] > a[..., 2] * 1.05) & (a[..., 1] > 90)).sum())
        x, y = 10 + i * (w + 6), 8 + r * (w + 22)
        d.text((x, y), f'{label} {f}  mint px {g}', font=F, fill='#ffca68')
        page.paste(im, (x, y + 18))
        print('coupe', label, f, g)
page.resize((page.width * 2, page.height * 2), Image.Resampling.LANCZOS).save(
    R / 'review/m6/upscale_test_33_coupe.jpg', quality=92, subsampling=0)
