"""Original four-ink window cards. Run by build_street with the project Python."""

import json
from math import sin, cos, tau, pi
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
rng = np.random.default_rng(json.loads((ROOT / "config/seeds.json").read_text())["main"])
W, H = 900, 1350
ink, blue, red, gold, paper = "#160f2b", "#323b94", "#d6202a", "#ffac37", "#fff0c9"


def disc(x, y, r, colour):
    draw.ellipse((x - r, y - r, x + r, y + r), colour)


def flash(x, y, r, c):
    draw.polygon(
        [
            (
                x + r * cos(i * pi / 4) * (0.18 if i % 2 else 0.63),
                y + r * sin(i * pi / 4) * (0.16 if i % 2 else 1),
            )
            for i in range(8)
        ],
        c,
    )


def rays(x, y, n, c):
    for i in range(n):
        draw.polygon(
            [(x, y)]
            + [(x + 2000 * cos(a), y + 2000 * sin(a)) for a in (tau * i / n, tau * (i + 0.37) / n)],
            c,
        )


def whirl():
    rays(416, 592, 18, gold)
    for i in range(2):
        line = []
        for j in range(960):
            t = j / 959
            r = 10 + 549 * t**1.35
            a = 27 * t + i * pi
            line.append((416 + r * cos(a), 592 + r * sin(a)))
        for j in reversed(range(960)):
            t = j / 959
            r = 10 + 549 * t**1.35
            a = 27 * t + i * pi + 1.67
            line.append((416 + r * cos(a), 592 + r * sin(a)))
        draw.polygon(line, ink if i == 0 else red)
    disc(416, 592, 34, ink)
    flash(425, 590, 93, paper)
    for x, y, r in [(693, 156, 81), (177, 889, 86), (803, 971, 146), (243, 1154, 49)]:
        flash(x, y, r, blue)
        flash(x + 4, y + 5, r * 0.77, paper)


def watch():
    rays(498, 765, 22, ink)
    for i in range(18):
        x = 598 + 235 * sin(i * 0.14)
        y = 443 - 35 * i
        draw.ellipse((x - 21, y - 28, x + 21, y + 28), outline=gold, width=8)
    disc(580, 444, 73, gold)
    disc(580, 444, 55, ink)
    draw.polygon([(487, 496), (564, 372), (628, 416), (585, 535)], gold)
    for x, y, r, c in [
        (464, 840, 341, ink),
        (446, 798, 338, red),
        (438, 779, 333, gold),
        (438, 779, 312, ink),
        (438, 779, 302, paper),
        (438, 779, 283, red),
        (438, 779, 274, paper),
    ]:
        disc(x, y, r, c)
    for j in range(60):
        a = j * tau / 60 + 0.4
        draw.line(
            [(438 + d * cos(a), 779 + d * sin(a)) for d in [256, 210 if j % 5 == 0 else 239]],
            ink,
            16 if j % 5 == 0 else 5,
        )
    for a, r in [(-0.75, 231), (-2.9, 172)]:
        draw.polygon(
            [
                (438 + d * cos(a) - w * sin(a), 779 + d * sin(a) + w * cos(a))
                for d, w in [(-56, 0), (34, -13), (r * 0.74, -25), (r, 0), (r * 0.74, 25), (34, 13)]
            ],
            ink,
        )
    disc(438, 779, 22, red)
    for x, y, r in [(124, 503, 79), (236, 232, 124), (711, 1123, 147), (629, 1160, 45)]:
        flash(x, y, r, paper)


def hands():
    disc(450, 670, 332, ink)
    disc(450, 670, 303, red)
    disc(450, 670, 287, gold)
    for s in (-1, 1):

        def poly(coords, c):
            draw.polygon([(450 + s * (x - 450), 675 + s * (y - 520)) for x, y in coords], c)

        poly([(0, 846), (204, 797), (381, 1173), (282, 1350), (0, 1350)], ink)
        poly([(0, 912), (174, 839), (320, 1148), (277, 1184)], blue)
        poly([(80, 824), (210, 765), (362, 1059), (214, 1127)], paper)
        # Cut-paper palm, turned thumb, four tapering fingers.
        poly(
            [
                (119, 809),
                (209, 661),
                (292, 518),
                (446, 491),
                (480, 509),
                (458, 531),
                (359, 565),
                (306, 676),
                (393, 665),
                (631, 593),
                (733, 608),
                (741, 623),
                (626, 632),
                (523, 689),
                (696, 659),
                (782, 684),
                (771, 701),
                (676, 697),
                (525, 750),
                (641, 731),
                (736, 758),
                (717, 776),
                (627, 762),
                (517, 811),
                (644, 813),
                (670, 831),
                (647, 845),
                (569, 841),
                (412, 906),
                (321, 917),
                (221, 989),
            ],
            ink,
        )
        poly([(137, 798), (308, 534), (442, 505), (350, 551), (270, 718), (202, 868)], blue)
        poly([(288, 817), (494, 719), (358, 817), (268, 882)], blue)
        poly([(204, 922), (216, 914), (227, 931), (213, 940)], red)
    flash(450, 675, 89, paper)


def curtain():
    draw.polygon([(394, 0), (512, 0), (876, 1281), (22, 1281)], blue)
    draw.ellipse((58, 1114, 842, 1323), gold)
    draw.ellipse((107, 1126, 794, 1291), paper)
    for s in (-1, 1):
        for j in reversed(range(8)):
            edge = 140 + 42 * j
            path = [
                (450 + s * (450 - edge * (1 - t) ** 1.72 - 80 * t - 35 * sin(t * 3.7)), t * 859)
                for t in np.linspace(0, 1, 92)
            ]
            draw.polygon(
                [(450 + 451 * s, 0)] + path + [(450 + 451 * s, 950)], red if j % 2 else "#700f26"
            )
        draw.polygon(
            [(450 + 451 * s, 804), (450 + 353 * s, 835), (450 + 195 * s, 1311), (450 + 451 * s, 1382)],
            red,
        )
        draw.line([(450 + 451 * s, 814), (450 + 337 * s, 851)], gold, 28)
    for x, y, r in [(414, 518, 150), (516, 619, 46), (475, 335, 60), (367, 765, 63)]:
        flash(x, y, r, gold)


if __name__ == "__main__":
    folder = ROOT / "assets/gen/blender/lib"
    folder.mkdir(parents=True, exist_ok=True)
    y, x = np.indices((H, W))
    for i, (design, tint) in enumerate(zip([whirl, hands, watch, curtain], [paper, red, blue, ink])):
        image = Image.new("RGB", (W, H), tint)
        draw = ImageDraw.Draw(image)
        design()
        draw.rectangle((9, 9, W - 10, H - 10), outline=paper, width=24)
        array = np.array(image, dtype=float)
        # Misregister a second red impression, keeping the original warm
        # underprint intact. Removing red from the gold would leave green.
        red_plate = array[:, :, 0]
        red_plate[:] = np.maximum(red_plate, np.roll(red_plate, 2, axis=1))
        screen = np.sin(0.85 * x + 0.36 * y) * np.sin(0.85 * y - 0.36 * x)
        array *= (1 + 0.139 * screen + rng.normal(0, 0.066, (H, W)))[:, :, None]
        Image.fromarray(array.clip(0, 255).astype("uint8")).save(folder / f"litho{i}.png")
