"""The clerk's graphite. Compile the page in project Python, play it in Blender.
Coordinates are millimetres in the top sheet. Only the font deposits graphite.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = json.loads((ROOT / "config/signs.json").read_text())["clerk_notepad"]
SEED = json.loads((ROOT / "config/seeds.json").read_text())["main"]
CACHE = ROOT / "assets/gen/blender/lib/clerk.npz"
WRITE, FIRST_END, SECOND, AMISS, PERIOD, STOP = 42, 66, 68, 74, 85, 86
DENSITY = 18
TIP_RADIUS = 1.59  # mm, including texel corners and subframe interpolation
W, H = 180 * DENSITY, 234 * DENSITY
TOP, PITCH = 70, 22
RULES = tuple(TOP - i * PITCH for i in range(9))
LEFT = -79
NOTE_LEFT = -72
NOTE_Y = RULES[6]
NOTE_EM = (21, 23)


def rows():
    words = SPEC["lines"][0].split(" ")
    if len(words) != 17:
        raise ValueError("Reflow the opening quotation for the new copy")
    for i, (a, b) in enumerate(zip((0, 3, 7, 11, 14), (3, 7, 11, 14, 17))):
        yield " ".join(words[a:b]), LEFT, RULES[i], (15.9, 20.5)
    yield SPEC["lines"][1], NOTE_LEFT, NOTE_Y, NOTE_EM


def lettering():
    from PIL import Image, ImageDraw, ImageFont
    import numpy as np

    # Render at the final vertical scale. A small amount of graphite
    # spread keeps the fine tapers visible on the wide opening.
    paper = Image.new("L", (W, H))
    for line, x, y, (ex, ey) in rows():
        font = ImageFont.truetype(
            str(ROOT / "remotion/public/fonts" / SPEC["font"]), round(ey * DENSITY)
        )
        img = Image.new("L", (int(font.getlength(line)) + 60, font.size * 2))
        brush = ImageDraw.Draw(img)
        brush.text((20, font.size), line, fill=255, stroke_width=3, anchor="ls", font=font)
        img = img.resize((round(img.width * ex / ey), img.height), Image.Resampling.LANCZOS)
        paper.paste(
            img, (round((90 + x) * DENSITY - 20 * ex / ey), round((117 - y) * DENSITY - font.size))
        )
    return np.asarray(paper), font


def flat(path):
    from PIL import Image, ImageDraw

    ink, _ = lettering()
    page = Image.new("RGB", (W, H), "#f2e6d0")
    brush = ImageDraw.Draw(page)
    for y in RULES:
        brush.line((0, (117 - y) * DENSITY, W, (117 - y) * DENSITY), fill="#bfa99f", width=5)
    for x in (-0.61, 0.61):
        brush.line(((90 + x) * DENSITY, 0, (90 + x) * DENSITY, H), fill="#df9e8d", width=6)
    page.paste("#352b2e", (0, 0, W, H), Image.fromarray(ink))
    page.save(path / "flat.png")
    page.resize((800, 1040), Image.Resampling.LANCZOS).save(path / "layout.png")


# Pencil centre lines traced in thousandths of this face's em. Split paths
# at lifts (crossbar, dots and period). The outlines come from FreeType.
GUIDES = {
    "N": [
        [
            (23, 10),
            (198, 352),
            (340, 569),
            (383, 524),
            (458, 218),
            (535, 85),
            (604, 126),
            (712, 346),
            (840, 685),
        ]
    ],
    "o": [
        [
            (349, 315),
            (298, 359),
            (212, 352),
            (82, 243),
            (40, 119),
            (69, 44),
            (156, 18),
            (262, 72),
            (356, 214),
            (365, 281),
            (349, 315),
        ]
    ],
    "t": [
        [(311, 650), (252, 493), (190, 319), (110, 25)],
        [(24, 302), (187, 330), (335, 359), (468, 357)],
    ],
    "h": [
        [
            (451, 735),
            (254, 432),
            (123, 205),
            (31, 23),
            (215, 203),
            (374, 312),
            (422, 291),
            (425, 123),
            (456, 52),
            (492, 24),
        ]
    ],
    "i": [[(155, 329), (83, 155), (24, 13)], [(202, 503), (210, 467)]],
    "n": [
        [
            (195, 376),
            (126, 223),
            (34, 72),
            (207, 229),
            (401, 365),
            (489, 392),
            (510, 338),
            (465, 206),
            (397, 14),
        ]
    ],
    "g": [
        [
            (258, 388),
            (206, 423),
            (109, 350),
            (41, 223),
            (51, 141),
            (125, 147),
            (212, 209),
            (285, 332),
            (281, 414),
            (291, 170),
            (220, -34),
            (81, -201),
            (-86, -268),
            (-184, -218),
            (-207, -90),
        ]
    ],
    "a": [
        [
            (418, 441),
            (357, 502),
            (232, 463),
            (85, 280),
            (44, 105),
            (89, 22),
            (194, 49),
            (332, 192),
            (416, 362),
            (392, 157),
            (465, 92),
            (609, 129),
            (771, 241),
        ]
    ],
    "m": [
        [
            (215, 384),
            (48, 50),
            (224, 271),
            (375, 374),
            (314, 73),
            (497, 232),
            (734, 391),
            (682, 203),
            (620, 36),
            (629, 8),
        ]
    ],
    "s": [[(328, 462), (187, 383), (87, 318), (150, 288), (334, 238), (310, 173), (152, 74), (41, 23)]],
    ".": [[(63, 68), (77, 36)]],
}
# Each span includes the drawn parts only. Flight between them stays dry.
SPANS = [
    (WRITE, 46.5),
    (47, 49.4),
    (50, 51.4),
    (51.85, 52.68),
    (53, 56.4),
    (56.9, 57.75),
    (58.2, 58.44),
    (58.95, 61.5),
    (61.95, FIRST_END),
    (SECOND, 71.95),
    (72.25, 76.75),
    (77, 77.72),
    (78.06, 78.34),
    (78.64, 80.8),
    (81.25, 83.55),
    (PERIOD, STOP),
]


def compile_clerk():
    import numpy as np
    from scipy.interpolate import CubicSpline
    from scipy.spatial import cKDTree

    mask, font = lettering()
    line = SPEC["lines"][1]
    # Use the font's own bearings and kerning, including the overhanging g.
    guide = []
    start = np.array([NOTE_LEFT, NOTE_Y])
    for j, ch in enumerate(line):
        if ch == " ":
            continue
        offset = (font.getlength(line[: j + 1]) - font.getlength(ch)) / font.size
        for stroke in GUIDES[ch]:
            xy = (np.array(stroke) * 0.001 + [offset, 0]) * NOTE_EM + start
            s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]
            guide.append(
                CubicSpline(s, xy, bc_type="natural")(np.linspace(0, s[-1], int(s[-1] * 24) + 2))
            )

    y, x = np.nonzero(mask > 7)
    xy = np.column_stack(((x + 0.5) / DENSITY - 90, 117 - (y + 0.5) / DENSITY))
    active = xy[:, 1] < NOTE_Y + NOTE_EM[1] * 0.81
    if len(guide) != len(SPANS):
        raise ValueError("Each pen-down interval needs one stroke")
    path = np.concatenate(guide)
    points = xy[active]
    tree = cKDTree(points)
    for _ in range(3):
        d, ix = tree.query(path, k=192)
        w = mask[y[active][ix], x[active][ix]] * np.exp(-3.1 * d * d)
        path = (w[:, :, None] * points[ix]).sum(1) / w.sum(1)[:, None]
    starts = np.cumsum([0] + list(map(len, guide)))
    clock = []
    for i, (a, b) in enumerate(SPANS):
        seg = path[starts[i] : starts[i + 1]]
        length = np.r_[0, np.cumsum(np.linalg.norm(np.diff(seg, axis=0), axis=1))]
        clock.extend(a + (b - a) * length / length[-1])
    assert len(clock) == len(path)
    # Assign only font pixels, never the straight chord between strokes.
    dist, ix = cKDTree(path).query(points)
    if dist.max() > TIP_RADIUS - 0.06:
        raise ValueError("Graphite outside the ground tip")
    print(
        "Clerk. Stroke distances p99/max in mm",
        np.percentile(dist, 99),
        dist.max(),
        "at",
        points[dist.argmax()],
        "max centre error",
        tree.query(path)[0].max(),
    )
    when = np.zeros(len(x), dtype=np.float32)
    when[active] = np.asarray(clock)[ix]
    rng = np.random.default_rng(SEED)
    strength = (mask[y, x] / 255 * rng.uniform(0.92, 1, len(x))).astype("f")
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        CACHE,
        offset=((H - 1 - y) * W + x).astype("i"),
        strength=strength,
        when=when,
        path=np.column_stack([path, clock]),
        starts=starts,
    )


if __name__ == "__main__":
    compile_clerk()
