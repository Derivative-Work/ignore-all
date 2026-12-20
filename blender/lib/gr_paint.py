"""Flat brush marks on the front of the carving, in millimetres (project Python)."""

from pathlib import Path
from math import sin, pi, cos
from PIL import Image, ImageDraw, ImageFilter

root = Path(__file__).resolve().parents[2]
scale = 24
layer = Image.new("RGBA", (80 * scale, 90 * scale))
brush = ImageDraw.Draw(layer)


def stroke(points, colour):
    brush.polygon([((40 + x) * scale, (90 - z) * scale) for x, z in points], fill=colour)


def ribbon(fn, colour):
    pairs = [fn(i / 128) for i in range(129)]
    stroke([(x, z + d) for x, z, d in pairs] + [(x, z - d) for x, z, d in reversed(pairs)], colour)


for s in (-1, 1):
    offset = 0.19 * s

    def lid(t, top):
        return 42 + 0.39 * t + offset + (2.54 if top else -1.96) * max(0, 1 - t * t) ** 0.98

    def eye(t):
        return s * (12.35 + 6.28 * t)

    path = [i / 64 - 1 for i in range(129)]
    stroke(
        [(eye(t), lid(t, True)) for t in path] + [(eye(t), lid(t, False)) for t in reversed(path)],
        "#f6e2bf",
    )
    for r, c in ((2.52, "#553120"), (1.86, "#221613")):

        def dot(t):
            x = r * (2 * t - 1)
            z = (r * r - x * x) ** 0.5
            a = (x - 0.48) / 6.28
            lo, hi = max(lid(a, False), 42.44 + offset - z), min(lid(a, True), 42.44 + offset + z)
            return eye(a), (hi + lo) / 2, (hi - lo) / 2

        ribbon(dot, c)
    ribbon(lambda t: (eye(2 * t - 1), lid(2 * t - 1, False), 0.108 * sin(t * pi) ** 0.6), "#8a5034")
    ribbon(
        lambda t: (eye(2.08 * t - 1), lid(2 * t - 1, True) + 0.05, 0.37 * sin(t * pi) ** 0.51),
        "#381e17",
    )
    ribbon(
        lambda t: (
            s * (5.4 + 15.1 * t),
            49.98 - 1.9 * t + 1.56 * sin(t * pi) + 0.41 * s,
            0.63 * sin(t * pi) ** 0.55 * (1.25 - 0.69 * t),
        ),
        "#482517",
    )
    ribbon(
        lambda t: (
            s * (2.1 + 2.53 * t),
            28.37 + 0.42 * t + 0.38 * sin(pi * t),
            0.32 * sin(pi * t) ** 0.7,
        ),
        "#8a4b31",
    )


def lips(t):
    return 18.9 + 1.45 * (2 * t - 1) ** 2 + 0.38 * t + 0.14 * cos(5 * pi * t)


ribbon(lambda t: (16.6 * t - 8.3, lips(t) - 0.19, 1.24 * sin(pi * t) ** 1.45), "#ae593a")
ribbon(lambda t: (17.2 * t - 8.6, lips(t), 0.33 * sin(pi * t) ** 0.46), "#55241e")
layer.filter(ImageFilter.GaussianBlur(1.2)).save(root / "assets/gen/blender/lib/distemper.png")
