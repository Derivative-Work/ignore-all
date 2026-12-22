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


# Leave the lower left cards and the one tucked at right uncovered.
FRESH = [
    (597, 125, 1110, 6, 2, 0, 1, 0),
    (1749, 102, 1078, -3, 1, 2, 8, 0),
    (536, 307, 975, -4, 0, 1, 4, 0),
    (1618, 272, 1136, 4, 6, 0, 2, 0),
    (1170, 498, 2110, 2, 3, 0, 1, 0),
    (517, 691, 671, 8, 4, 2, 8, 2),
    (1227, 724, 680, -8, 1, 1, 4, 2),
    (1936, 687, 715, 9, 2, 0, 1, 2),
    (838, 921, 948, -6, 5, 0, 4, 0),
    (1821, 913, 973, 5, 2, 1, 8, 0),
]


def noise(shape, x, y):
    h, w = shape
    seed = rng.normal(size=(max(2, round(h / y)), max(2, round(w / x)))).astype("f")
    return nd.zoom(seed, (h / len(seed), w / seed.shape[1]), order=1)


def write(page, x, y, width, angle, hand, case, ink, br, age=0, fresh=False):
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
    if fresh and hand in (5, 6):
        stroke += 3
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
        + 0.34 * noise(a.shape, 5, 6)
    )
    u += 3.5 * noise(a.shape, 43, 157) + 0.28 * noise(a.shape, 4, 6) + U(-0.11, 0.11) * (v - h / 2)
    a = nd.map_coordinates(a, (v, u), order=1)
    # Local tangent of the glyph. Comb fine ridges along the nib's travel,
    # including around the bowls and up verticals.
    gy, gx = np.gradient(nd.gaussian_filter(a, 4))
    mag = np.hypot(gx, gy) + 0.0001
    dx, dy = gy / mag, -gx / mag
    fleck = rng.normal(size=a.shape).astype("f")
    v, u = np.indices(a.shape, dtype="f")
    grain = (
        sum(nd.map_coordinates(fleck, (v + dy * j, u + dx * j), order=1) for j in range(-8, 9)) / 3
    )

    # In a broad downstroke the gradient fades towards its axis. Suppress
    # repeated samples of the same speck where there is no clear tangent.
    grain *= 0.22 + 0.78 * np.hypot(dx, dy)

    # The stick rolls over as the pen changes direction. A local mixture of
    # tangents finds ends and bends even in connected script. Use the very
    # same draws as the first layout so no subsequent hand or line moves.
    def blur(x):
        return nd.gaussian_filter(x, 4.6)

    straight = np.hypot(blur(dx * dx - dy * dy), blur(2 * dx * dy))
    turn = np.clip((0.805 - straight) * 2.18, 0, 1)
    press = noise(a.shape, 48, 33)
    ridges = noise(a.shape, 9, 12)
    edge = 1 - nd.gaussian_filter(a, 2.65)
    # A narrowing tip leaves a thinner film. On a curve there's wax
    # displaced outwards as the hand rolls the stick round the bend.
    width = nd.gaussian_filter(a, 6)
    point = np.clip((0.48 - width) * 2.6, 0, 1)
    curl = turn * (1 - point)
    deposit = (
        0.83
        + 0.105 * press
        + 0.058 * across
        + 0.23 * curl
        + 0.095 * grain
        + 0.033 * fleck
        + 0.063 * ridges
        - 0.19 * point
        - 0.21 * edge
    )
    film = np.clip(deposit, 0.76 - 0.22 * point - 0.11 * edge, 1)
    lip = np.maximum(0, nd.maximum_filter(a, 3) - a)
    a = a * film + lip * curl * 0.38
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
    gain = np.clip(1.13 - 0.16 * deposit + 0.075 * grain + 0.075 * edge, 0.81, 1.19)
    rgba[:, :, :3] = np.minimum(255, tint * gain[:, :, None])
    rgba[:, :, 3] = np.clip(a * (199 if age else 255), 0, 255)
    patch = Image.fromarray(rgba).rotate(angle, Image.Resampling.BICUBIC, expand=True)
    page.alpha_composite(patch, (round(x * S - patch.width / 2), round(y * S - patch.height / 2)))


def main():
    page = Image.new("RGBA", (W, H))
    for args in FIRST:
        write(page, *args)
    page.save(DEST / "rouge16.png", compress_level=2)
    # The original nine hands survive under the new inscriptions, picked
    # up and streaked by a sleeve. Do not add any more background text.
    page = Image.new("RGBA", (W, H))
    for args in FIRST:
        write(page, *args, age=1)
    page.putalpha(page.getchannel("A").point(lambda a: a * 0.48))
    for args in FRESH:
        write(page, *args, fresh=True)
    page.save(DEST / "rouge34.png", compress_level=2)


if __name__ == "__main__":
    main()
