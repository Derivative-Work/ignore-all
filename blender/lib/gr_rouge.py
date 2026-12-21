"""Make the two wax deposits from the sign specification (project Python).
Coordinates are millimetres from the upper left of the silver. The channels
carry dry pigment and the local amount of wax left behind by the stick.
"""

from pathlib import Path
import json
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
DEST = ROOT / "assets/gen/blender/lib"
SPEC = json.loads((ROOT / "config/signs.json").read_text())["mirror_lipstick"]
rng = np.random.default_rng(json.loads((ROOT / "config/seeds.json").read_text())["main"])
U = rng.uniform
S = 3
W, H = 2340 * S, 1040 * S
REDS = ["aa0726", "ec2336", "dc1840", "8c173a", "f45444", "9a0f27", "c80420", "791532", "ed352e"]
# Centre, width, uphill angle, hand, case, ink, break before word n.
FIRST = [
    (512, 160, 890, 7, 2, 0, 6, 2),
    (1390, 112, 777, -5, 5, 1, 4, 0),
    (2039, 182, 506, 13, 1, 2, 0, 2),
    (1115, 352, 1000, 3, 3, 0, 1, 0),
    (349, 527, 584, -8, 0, 1, 3, 2),
    (1817, 520, 889, -4, 6, 0, 5, 0),
    (984, 681, 676, 9, 4, 2, 8, 2),
    (399, 889, 685, 4, 1, 1, 2, 0),
    (1545, 797, 871, -3, 2, 0, 6, 0),
]


def noise(shape, x, y):
    h, w = shape
    seed = rng.normal(size=(max(2, round(h / y)), max(2, round(w / x)))).astype("f")
    return nd.zoom(seed, (h / len(seed), w / seed.shape[1]), order=1)


def write(page, x, y, width, angle, hand, case, ink, br, age=0):
    # Re-cut each baseline. Even repetitions by one hand aren't rubber stamps.
    text = SPEC["lines"][case]
    if br:
        words = text.split()
        text = " ".join(words[:br]) + "\n" + " ".join(words[br:])
    path = ROOT / "remotion/public/fonts" / SPEC["fonts"][hand]
    size = round(
        width * S * 200 / max(ImageFont.truetype(path, 200).getlength(s) for s in text.splitlines())
    )
    font = ImageFont.truetype(path, size)
    draw = ImageDraw.Draw(Image.new("L", (1, 1)))
    stroke = max(1, round(size * ([0.019, 0.001, 0.005, 0.004, 0.017, 0.012, 0.009][hand])))
    fmt = dict(
        font=font,
        spacing=round(-size * [0.39, 0.18, 0.28, 0.28, 0.015, 0.07, 0.32][hand]),
        align="center",
        stroke_width=stroke,
    )
    left, top, right, base = draw.multiline_textbbox((0, 0), text, **fmt)
    mask = Image.new("L", (round(right - left) + 66, round(base - top) + 70))
    ImageDraw.Draw(mask).multiline_text((33 - left, 35 - top), text, fill=255, **fmt)
    a = np.asarray(mask, dtype="f") / 255
    h, w = a.shape
    v, u = np.indices((h, w), dtype="f")
    across = noise(a.shape, 67, 239)
    v += (
        4.7 * np.sin(u / 133 + U(0, 6))
        + 6 * np.sin(u / 327)
        + 2.1 * across
        + 0.92 * noise(a.shape, 5, 6)
    )
    u += 3.5 * noise(a.shape, 43, 157) + 0.65 * noise(a.shape, 4, 6) + U(-0.11, 0.11) * (v - h / 2)
    a = nd.map_coordinates(a, (v, u), order=1)
    # Local tangent of the glyph. Drag broken filaments along the nib's travel,
    # including around the bowls and up verticals.
    gy, gx = np.gradient(nd.gaussian_filter(a, 4))
    mag = np.hypot(gx, gy) + 0.0001
    dx, dy = gy / mag, -gx / mag
    fleck = rng.normal(size=a.shape).astype("f")
    v, u = np.indices(a.shape, dtype="f")
    grain = (
        sum(nd.map_coordinates(fleck, (v + dy * j, u + dx * j), order=1) for j in range(-8, 9)) / 3
    )

    # The stick rolls over as the pen changes direction. A local mixture of
    # tangents finds ends and bends even in connected script. Use the very
    # same draws as the first layout so no subsequent hand or line moves.
    def blur(x):
        return nd.gaussian_filter(x, 4.6)

    straight = np.hypot(blur(dx * dx - dy * dy), blur(2 * dx * dy))
    turn = np.clip((0.805 - straight) * 2.18, 0, 1)
    press = noise(a.shape, 48, 33)
    jumps = noise(a.shape, 9, 12)
    edge = 1 - nd.gaussian_filter(a, 2.65)
    pressure = 0.735 + 0.225 * press + across * 0.117 + 0.34 * turn
    deposit = pressure + 0.209 * grain + 0.068 * fleck - 0.56 * edge
    skips = jumps + 0.34 * grain + edge * 0.986 - 0.42 * turn
    drag = np.clip((deposit - 0.27) * 1.98, 0.03, 1)
    # Threadlike gaps and dry crumbling margins, with a little wax displaced
    # to the outside of a tight turn.
    fringe = np.maximum(0, nd.maximum_filter(a, 5) - a)
    a = a * drag * np.clip((1.844 - skips) * 2.58, 0, 1)
    a += fringe * np.clip((grain + turn * 0.79 - 0.691) * 0.63, 0, 0.71)
    if age:
        # A sleeve picks up the old wax in a shallow arc and leaves streaks
        # where it turns back.
        v += 0.000037 * (u - w * 0.48) ** 2
        brushed = nd.uniform_filter1d(a, 136, axis=1)
        shear = nd.map_coordinates(brushed, (v, u - 53), order=1)
        wipe = np.clip(noise(a.shape, 237, 48) * 0.47 + 0.74, 0, 1)
        a = a * (1 - wipe * 0.84) + shear * wipe * np.clip(
            0.86 + 0.74 * noise(a.shape, 106, 2), 0.04, 1.8
        )
    rgba = np.zeros((h, w, 4), dtype="uint8")
    tint = np.array(list(bytes.fromhex(REDS[ink])))
    gain = np.clip(1.116 - 0.21 * deposit + 0.162 * grain + 0.12 * edge, 0.58, 1.31)
    rgba[:, :, :3] = np.minimum(255, tint * gain[:, :, None])
    rgba[:, :, 3] = np.clip(a * (199 if age else 255), 0, 255)
    patch = Image.fromarray(rgba).rotate(angle, Image.Resampling.BICUBIC, expand=True)
    page.alpha_composite(patch, (round(x * S - patch.width / 2), round(y * S - patch.height / 2)))


def main():
    page = Image.new("RGBA", (W, H))
    for args in FIRST:
        write(page, *args)
    page.save(DEST / "rouge16.png", compress_level=2)
    page.putalpha(page.getchannel("A").point(lambda a: a * 0.54))
    for layer in range(3):
        for j in range(6):
            for i in range(3):
                x = 365 + i * 801 + U(-112, 112)
                y = 47 + j * 186 + U(-41, 41)
                write(
                    page,
                    x,
                    y,
                    U(678, 1050),
                    U(-18, 19),
                    int(rng.integers(7)),
                    int(rng.integers(3)),
                    int(rng.integers(9)),
                    0,
                    layer < 2,
                )
    for j in range(11):
        write(
            page,
            [382, 1168, 1961][j % 3] + U(-71, 71),
            [88, 311, 536, 791][j // 3] + U(-59, 59),
            U(716, 951),
            U(-20, 21),
            [4, 1, 2, 0, 3, 6, 5][j % 7],
            j % 3,
            (j + 2) % 9,
            2 if j in (1, 3, 5, 8) else 0,
        )
    for args in [
        (88, 425, 415, 72, 1, 1, 4, 0),
        (1373, 530, 1030, 9, 3, 0, 1, 0),
        (674, 552, 951, -14, 2, 0, 6, 0),
        (2074, 590, 689, 26, 4, 2, 7, 0),
        (1612, 904, 1280, 2, 1, 2, 0, 0),
        (1858, 205, 847, -4, 0, 0, 8, 0),
    ]:
        write(page, *args)
    page.save(DEST / "rouge34.png", compress_level=2)


if __name__ == "__main__":
    main()
