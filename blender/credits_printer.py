"""Timing and ribbon impressions for 59. Run with project Python to make the master."""
from pathlib import Path
from decimal import Decimal
import json

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "assets/gen/blender/lib/credits_59.png"
PAGE = json.loads((ROOT / 'config/credits.json').read_text())['page']
LINES = json.loads((ROOT / 'config/cards.json').read_text())['credits_typed']['lines']
EVENTS = json.loads((ROOT / 'timing/credits_typing.json').read_text(), parse_float=Decimal)['events']
COLS = PAGE['columns']
ROWS = len(LINES)
PITCH, LEADING = .01016, .01905
STOCK = .474
LINE = 1.024  # centre of the capitals, metres above the printer origin


def frame(e):
    return int((e['t'] - 28) * 24) + 1


def validate():
    row = col = 0
    strikes = []
    for e in EVENTS:
        kind = e['kind']
        if kind == 'bell':
            continue
        assert row == e['row']
        if kind in ('cr', 'lf'):
            assert col == len(LINES[row]) == e.get('from_col', 0)
            row += 1
            col = 0
        else:
            assert col == e['col'] and col < COLS and e['ch'] == LINES[row][col]
            assert kind == ('space' if e['ch'] == ' ' else 'char')
            if kind == 'char':
                strikes.append(frame(e))
            col += 1
    assert (row, col) == (ROWS-1, len(LINES[-1]))
    assert strikes[0] == 2 and strikes[-1] == 1151 and len(set(strikes)) == len(strikes)


def state(f):
    """Reconstruct from the schedule on each seek, including a seek into a return."""
    travel = column = 0.
    stop = -.5
    hit = False
    for e in EVENTS:
        start = frame(e)
        if start > f:
            break
        kind = e['kind']
        if kind in ('char', 'space'):
            # The shutter catches the impression just as the slug rebounds.
            hit = kind == 'char' and f == start
            column = e['col'] + (0 if hit else 1)
            stop = e['row'] * COLS + e['col'] + .5
        elif kind in ('cr', 'lf'):
            # Fractional duration, measured at the closing edge of each exposure.
            t = f - float((e['t'] - 28)*24)
            u = min(1., t / (float(e['dur'])*24 if kind == 'cr' else 3.))
            if kind == 'cr':
                column = e['from_col'] * (1 - u*u*(3-2*u))
            # Ratchet the platen one line during the return, including blank feeds.
            v = min(1., t/3.) if kind == 'lf' else min(1., u*1.4)
            travel += v*v*(3-2*v)
    return travel, column, hit, stop


def master():
    from PIL import Image, ImageDraw, ImageFont
    import numpy as np

    validate()
    rng = np.random.default_rng(json.loads((ROOT / "config/seeds.json").read_text())['main'])
    # One cell per position, in the physical aspect of the web. Grayscale
    # coverage only. The shader addresses the cells with the carriage clock.
    w, h = 136, 255
    font = ImageFont.truetype(str(ROOT / 'remotion/public/fonts' / PAGE['font']), 204)
    cap = -font.getbbox('H', anchor='ls')[1]
    page = Image.new('L', (COLS*w, ROWS*h))
    for r, line in enumerate(LINES):
        for c, ch in enumerate(line):
            if ch == ' ':
                continue
            tile = Image.new('L', (w,h))
            x, y = rng.uniform(-2,2,2)
            ImageDraw.Draw(tile).text((w/2+x, (h+cap)/2+y), ch, font=font, anchor='ms',
                                      fill=255, stroke_width=2)
            assert tile.getbbox()[0] > 0 and tile.getbbox()[2] < w
            # Lightly worn ribbon, small shifts in pressure and registration.
            strength = rng.uniform(.975, 1.)
            fibre = np.asarray(tile) * strength * rng.uniform(.972, 1.008, (h,w))
            page.paste(Image.fromarray(np.clip(fibre, 0, 255).astype('uint8')), (c*w, r*h))
    page.save(MASTER)
    print(MASTER, page.size, ROWS, 'rows', COLS, 'columns')


if __name__ == '__main__':
    master()
