"""Compile the club's copperplate into nib coordinates and ink arrival times.

Executed in the project Python by build_puppet. Only the font supplies ink.
The points below are a penman's guide through its glyphs, in thousandths
of an em, relative to the baseline. Negative y here means a descender.
"""

from pathlib import Path
import json
import re
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SPEC = json.loads((ROOT / "config/signs.json").read_text())["marionette_poem"]
SEED = json.loads((ROOT / "config/seeds.json").read_text())["main"]
# One frame clock for both the path compiler and the Blender rig.
WORDS, TITLE, WRITE, SECOND, THIRD, LAST, WORD_END, STOP = 28, 38, 61, 102, 155, 215, 227, 250
TITLE_END, FIRST_END, SECOND_END, THIRD_END = 58, 96, 139, 188
DIPS = ((WORDS, 32, 34, TITLE), (SECOND_END, 146, 149, THIRD))
LINES = (
    (TITLE, TITLE_END),
    (WRITE, FIRST_END),
    (SECOND, SECOND_END),
    (THIRD, THIRD_END),
    (LAST, WORD_END),
)

# The title and every verse line use one em. A new list denotes a lift.
OVAL = [
    (402, 334),
    (419, 491),
    (350, 578),
    (186, 533),
    (53, 342),
    (5, 137),
    (47, 19),
    (150, 16),
    (271, 106),
    (387, 287),
]
TAIL = [(378, 205), (348, 75), (409, 10), (541, 27), (648, 141), (733, 286)]
CAP_END = [
    (439, 498),
    (318, 204),
    (212, 63),
    (94, 0),
    (-46, 19),
    (-95, 116),
    (-70, 209),
    (-38, 219),
]
LOW = [(21, 235), (-16, 84), (10, 24), (97, 5), (232, 80), (369, 286)]
HUMP = [
    (54, 267),
    (199, 491),
    (308, 569),
    (403, 566),
    (442, 489),
    (404, 334),
    (338, 117),
    (365, 22),
    (482, 14),
    (590, 95),
    (715, 286),
]
DESC = [(288, -17), (219, -158), (107, -238), (-49, -246), (-98, -192), (-66, -136)]
PATHS = {
    "T": [
        [
            (396, 577),
            (246, 545),
            (155, 598),
            (166, 706),
            (298, 767),
            (512, 747),
            (783, 729),
            (896, 767),
            (797, 782),
            (679, 715),
            (583, 593),
        ]
        + [(x + 72, y) for x, y in CAP_END]
    ],
    "I": [
        [(287, 591), (288, 703), (376, 768), (567, 744), (747, 781), (640, 717), (521, 534)]
        + [(x + 67, y) for x, y in CAP_END]
    ],
    "L": [
        [
            (670, 480),
            (773, 608),
            (798, 728),
            (749, 783),
            (631, 744),
            (542, 633),
            (437, 381),
            (315, 137),
            (216, 30),
            (52, 0),
            (10, 42),
            (87, 71),
            (285, 41),
            (504, -4),
            (697, 31),
            (800, 153),
            (876, 285),
        ]
    ],
    "a": [OVAL, [(508, 583)] + TAIL],
    "d": [OVAL, [(601, 834)] + TAIL],
    "b": [
        [
            (237, 835),
            (60, 374),
            (-14, 110),
            (15, 34),
            (107, 6),
            (239, 67),
            (356, 202),
            (430, 396),
            (412, 540),
            (340, 579),
            (220, 535),
            (98, 401),
            (22, 266),
        ]
    ],
    "c": [
        [
            (368, 507),
            (381, 554),
            (303, 579),
            (143, 492),
            (39, 294),
            (28, 93),
            (90, 20),
            (215, 12),
            (360, 80),
            (460, 191),
            (522, 288),
        ]
    ],
    "e": [
        [
            (72, 323),
            (229, 342),
            (340, 407),
            (383, 499),
            (353, 562),
            (265, 575),
            (134, 477),
            (43, 298),
            (25, 100),
            (95, 18),
            (230, 16),
            (359, 81),
            (475, 206),
            (522, 286),
        ]
    ],
    "f": [
        [(400, 761), (419, 799), (346, 824), (266, 791), (184, 690), (105, 498), (-163, -254)],
        [(-37, 580), (315, 580)],
    ],
    "g": [OVAL, [(509, 582)] + DESC],
    "h": [[(236, 831), (-71, 0)], HUMP],
    "i": [[(143, 579)] + LOW],
    "k": [
        [(236, 831), (-71, 0)],
        [
            (51, 267),
            (171, 477),
            (290, 568),
            (394, 551),
            (432, 466),
            (381, 360),
            (208, 304),
            (301, 267),
            (322, 204),
            (294, 64),
            (342, 14),
            (485, 41),
            (604, 173),
            (671, 286),
        ],
    ],
    "l": [[(236, 831)] + LOW],
    "m": [[(142, 578), (-71, 0)], HUMP[:6] + [(286, 0)], [(x + 352, y) for x, y in HUMP]],
    "n": [[(142, 578), (-71, 0)], HUMP],
    "o": [
        [
            (369, 569),
            (225, 550),
            (74, 383),
            (15, 172),
            (65, 21),
            (180, 18),
            (322, 130),
            (421, 357),
            (429, 512),
            (369, 569),
        ]
    ],
    "r": [
        [(142, 578), (-71, 0)],
        [(52, 267), (169, 458), (272, 558), (355, 572), (385, 528), (350, 503)],
    ],
    "s": [
        [
            (0, 289),
            (73, 411),
            (253, 667),
            (225, 560),
            (264, 247),
            (232, 104),
            (123, 20),
            (19, 16),
            (-46, 97),
            (-42, 208),
            (26, 267),
        ]
    ],
    "t": [[(187, 704)] + LOW],
    "u": [
        [(143, 579), (37, 292), (-12, 109), (22, 27), (119, 8), (248, 91), (364, 262)],
        [(505, 579)] + TAIL,
    ],
    "w": [
        [(143, 579), (34, 260), (-12, 84), (39, 14), (145, 30), (332, 213)],
        [
            (463, 579),
            (345, 257),
            (310, 104),
            (342, 24),
            (435, 17),
            (554, 104),
            (660, 288),
            (690, 482),
            (666, 566),
        ],
    ],
    "y": [
        [(143, 579), (37, 292), (-12, 109), (22, 27), (119, 8), (248, 91), (364, 262)],
        [(499, 579)] + DESC,
    ],
    ",": [[(55, 46), (87, 9), (55, -46), (-18, -85)]],
    ".": [[(53, 45), (67, 45)]],
    ";": [[(217, 494), (230, 494)], [(55, 46), (87, 9), (55, -46), (-18, -85)]],
}
AFTER = {"i": [(179, 712), (189, 712)], "t": [(-35, 579), (325, 579)]}


def strokes(line, font, origin, baseline, em, first, last):
    """Shape with the same kerning as the printed mask. Defer i and t."""
    from scipy.interpolate import CubicSpline

    track = []

    def add(points, x):
        pts = np.asarray(points) * [1, -1]
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
        t = np.linspace(0, s[-1], int(s[-1] / 2) + 2)
        xy = CubicSpline(s, pts, bc_type="natural")(t) * em / 1000 + [x, baseline]
        # Account for pen-up travel without ever painting the chord.
        lift = np.linalg.norm(xy[0] - track[-1][-1, :2]) if track else 0
        begin = track[-1][-1, 2] if track else 0
        clock = (
            begin + lift * 0.39 + np.r_[0, np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]
        )
        track.append(np.column_stack((xy, clock)))

    for word in re.finditer(r"[A-Za-z]+|[^ A-Za-z]", line[first:last]):
        marks = []
        for i in range(first + word.start(), first + word.end()):
            ch = line[i]
            x = origin + font.getlength(line[: i + 1]) - font.getlength(ch)
            for path in PATHS[ch]:
                add(path, x)
            if ch == "o" and i + 1 < first + word.end():
                add([(401, 312), (361, 243), (407, 167), (499, 169), (583, 284)], x)
            if ch in AFTER:
                marks.append((AFTER[ch], x))
        for mark in marks:
            add(*mark)
    return track


def compile_pen():
    from scipy.spatial import cKDTree
    from PIL import Image, ImageDraw, ImageFont
    from scipy.ndimage import gaussian_filter

    # Calibrated on a 124 x 56 mm piece of cream stock.
    w, h = 3968, 1792
    scale = w / 124
    em = 201
    font = ImageFont.truetype(str(ROOT / "remotion/public/fonts" / SPEC["font"]), em)
    mask = Image.new("L", (w, h))
    brush = ImageDraw.Draw(mask)
    track = []
    for i, line in enumerate(SPEC["lines"]):
        origin = (21 if i == 0 else 4.2) * scale
        baseline = (11 + 9.52 * i) * scale
        brush.text((origin, baseline), line, fill=255, font=font, anchor="ls")
        groups = [(0, len(line), *LINES[i])]
        if i == 4:
            n = line.index(",")
            groups = [
                (0, n, *LINES[i]),
                (n, n + 1, 228, 228.35),
                (n + 1, len(line) - 1, 229, 249),
                (len(line) - 1, len(line), STOP - 0.35, STOP),
            ]
        for first, last, a, b in groups:
            paths = strokes(line, font, origin, baseline, em, first, last)
            duration = paths[-1][-1, 2]
            for path in paths:
                path[:, 2] = a + (b - a) * path[:, 2] / duration
            track.extend(paths)
    samples = np.concatenate(track)
    raw = np.asarray(mask, dtype=np.float32) / 255
    rng = np.random.default_rng(SEED)
    # Slight spread into the fibres helps preserve the hairlines.
    feather = gaussian_filter(raw, 1.53)
    stain = np.clip(raw + (0.43 + rng.uniform(-0.13, 0.14, raw.shape)) * feather, 0, 1).astype(
        "float32"
    )
    yy, xx = np.nonzero(stain > 0.011)
    # Centre each guide on the actual raster stroke. A bounded window
    # keeps nearby hairlines distinct at the joins.
    lookup = cKDTree(np.column_stack((xx + 0.5, yy + 0.5)))
    for _ in range(2):
        d, q = lookup.query(samples[:, :2], k=84)
        weight = raw[yy[q], xx[q]] * np.exp(-0.04 * d * d)
        norm = weight.sum(axis=1) + 1e-12
        samples[:, 0] = (weight * (xx[q] + 0.5)).sum(axis=1) / norm
        samples[:, 1] = (weight * (yy[q] + 0.5)).sum(axis=1) / norm
    distance, idx = cKDTree(samples[:, :2]).query(np.column_stack((xx + 0.5, yy + 0.5)))
    print(
        "Ink pixels, 99th percentile and maximum distance to pen in mm:",
        len(idx),
        np.percentile(distance, 99) / scale,
        distance.max() / scale,
    )
    # Store distances in fractions of the workshop unit, y up on the desk.
    samples[:, :2] = (samples[:, :2] - [w / 2, h / 2]) / [scale, -scale]
    np.savez_compressed(
        ROOT / "assets/gen/blender/lib/pen.npz",
        pixels=((h - 1 - yy) * w + xx).astype("int32"),
        shape=[h, w],
        strength=stain[yy, xx],
        when=samples[idx, 2].astype("float32"),
        path=samples.astype("float32"),
        starts=np.cumsum([0] + [len(a) for a in track]),
    )


if __name__ == "__main__":
    compile_pen()
