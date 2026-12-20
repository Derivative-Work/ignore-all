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


def whirl():
    draw.polygon([(0, 0), (900, 0), (900, 265), (0, 1010)], gold)
    draw.polygon([(0, 1320), (900, 685), (900, 1350), (0, 1350)], blue)
    disc(416, 592, 521, paper)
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
    disc(416, 592, 12, gold)


def watch():
    for d in range(6):
        draw.arc((-623 + 41 * d, -686, 810 + 41 * d, 1260), 48, 134, ink, width=24)
    draw.polygon([(0, 240), (318, 0), (900, 0), (0, 713)], ink)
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


def hands():
    disc(450, 675, 375, ink)
    disc(450, 675, 352, gold)
    disc(450, 675, 306, paper)
    disc(450, 675, 292, gold)
    for side in (1, -1):

        def poly(path, colour):
            points = []
            for item in path:
                if len(item) == 2:
                    points.append(item)
                else:
                    x, y = points[-1]
                    a, b, c, d, u, v = item
                    for t in np.linspace(0.05, 1, 20):
                        h = 1 - t
                        points.append(
                            (
                                h**3 * x + 3 * t * h * h * a + 3 * t * t * h * c + t**3 * u,
                                h**3 * y + 3 * t * h * h * b + 3 * t * t * h * d + t**3 * v,
                            )
                        )
            draw.polygon(
                [(450 + side * (x - 450), 675 + side * (y - 552)) for x, y in points], colour
            )

        poly([(-74, 962), (158, 825), (296, 1060), (-12, 1378)], ink)
        poly([(-4, 1099), (187, 976), (63, 1184), (-4, 1248)], blue)
        poly([(75, 904), (176, 842), (307, 1057), (218, 1132)], paper)
        # The wrist opens into the thumb web. Each fingertip is a separate cubic turn.
        poly(
            [
                (151, 888),
                (202, 840, 217, 817, 253, 753),
                (277, 710, 295, 664, 340, 633),
                (425, 582),
                (457, 565, 474, 598, 449, 623),
                (393, 671),
                (364, 702, 346, 770, 419, 748),
                (559, 674),
                (667, 628),
                (710, 608, 731, 652, 693, 677),
                (593, 733),
                (513, 788),
                (636, 747),
                (755, 725),
                (806, 717, 806, 767, 769, 777),
                (650, 810),
                (532, 858),
                (635, 842),
                (735, 845),
                (781, 850, 775, 891, 741, 895),
                (644, 904),
                (523, 933),
                (598, 934),
                (661, 952),
                (691, 961, 685, 996, 653, 996),
                (594, 988),
                (487, 995),
                (392, 1015, 329, 1012, 258, 1067),
            ],
            ink,
        )
        poly(
            [
                (171, 894),
                (249, 825),
                (318, 684),
                (421, 603),
                (355, 691),
                (335, 775),
                (384, 785),
                (306, 887),
                (253, 1007),
            ],
            blue,
        )
        for x, y, u, v in [
            (474, 758, 664, 652),
            (497, 827, 741, 750),
            (484, 902, 716, 869),
            (459, 974, 638, 971),
        ]:
            poly(
                [
                    (x - 56, y + 28),
                    (x, y - 9),
                    ((x + u) / 2, (y + v) / 2 - 25),
                    (u, v - 4),
                    ((x + u) / 2, (y + v) / 2 - 6),
                ],
                blue,
            )
        for x, y, angle in [
            (433, 608, -0.64),
            (682, 656, -0.49),
            (758, 753, -0.24),
            (730, 871, -0.065),
            (650, 975, 0.172),
        ]:
            poly(
                [
                    (x + a * cos(angle) - b * sin(angle), y + b * cos(angle) + a * sin(angle))
                    for a, b in [(-16, -9), (8, -9), (16, -4), (16, 4), (8, 9), (-16, 9)]
                ],
                red,
            )
        poly([(127, 963), (153, 950), (165, 974), (142, 988)], gold)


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
            [
                (450 + 451 * s, 804),
                (450 + 353 * s, 835),
                (450 + 195 * s, 1311),
                (450 + 451 * s, 1382),
            ],
            red,
        )
        draw.line([(450 + 451 * s, 814), (450 + 337 * s, 851)], gold, 28)
    disc(406, 457, 161, gold)
    disc(477, 416, 149, blue)
    for j in range(9):
        disc(154 + 74 * j, 1268 - 0.98 * (j - 4) ** 2, 21, ink)
        disc(154 + 74 * j, 1258 - 0.98 * (j - 4) ** 2, 13, gold)


midnight, scarlet, steel, ivory, gun = "#10132c", "#e51d24", "#97a2be", "#fff1d4", "#40405a"


def chrome_hand():
    draw.polygon([(0, 120), (900, 383), (900, 855), (0, 677)], scarlet)
    for j in range(4):
        draw.line([(0, 678 + 17 * j), (900, 877 + 17 * j)], steel, width=6)
    draw.polygon([(0, 1040), (900, 787), (900, 1350), (0, 1350)], steel)
    draw.polygon([(0, 1084), (900, 831), (900, 1350), (0, 1350)], gun)
    for i in range(5):
        x, y = 113 + 166 * i, 1184 - i * 46
        for radius, col in [(69, midnight), (59, ivory), (47, steel), (34, midnight)]:
            disc(x, y, radius, col)
        u, v = x + (24 if i == 1 else -12), y - (98 if i == 1 else 174)
        draw.line([(x, y), (u, v)], midnight, width=42)
        draw.line([(x - 3, y), (u - 3, v)], ivory, width=14)
        disc(u, v, 46, midnight)
        disc(u - 3, v - 5, 37, scarlet if i == 1 else steel)
        disc(u - 15, v - 18, 12, ivory)

    # Brushed knuckle plates in perspective, index reaching down.
    def plate(a, b, r, t):
        x, y = a
        u, v = b
        angle = np.arctan2(v - y, u - x)
        for w, c in [(1, midnight), (0.91, steel), (0.65, gun), (0.43, ivory), (0.25, midnight)]:
            nx, ny = -sin(angle), cos(angle)
            draw.polygon(
                [
                    (xx + d * nx, yy + d * ny)
                    for xx, yy, d in [(x, y, -r * w), (u, v, -t * w), (u, v, t * w), (x, y, r * w)]
                ],
                c,
            )
        for x, y, R in [(x, y, r), (u, v, t)]:
            for q, c in [(1, midnight), (0.83, steel), (0.64, gun), (0.47, midnight), (0.23, ivory)]:
                disc(x, y, R * q, c)

    plate((820, -23), (664, 349), 188, 132)
    plate((686, 280), (426, 493), 155, 176)
    for i in range(3):
        x, y = 618 - 90 * i, 514 + 55 * i
        plate((x, y), (x + 2, y + 143), 59, 48)
        plate((x + 2, y + 143), (x + 90, y + 71), 43, 35)
    plate((620, 352), (382, 282), 93, 53)
    plate((382, 282), (179, 374), 51, 32)
    plate((347, 477), (214, 661), 77, 58)
    plate((214, 661), (264, 854), 56, 44)
    plate((264, 854), (301, 972), 43, 30)


def race_clock():
    for i in range(20):
        y = 359 + 43 * i
        draw.line(
            [(-15, y + 88), (656, y - 168)], ivory if i % 3 == 0 else midnight, width=9 + i % 3 * 8
        )
    for x, y, a in [(427, 318, -0.32), (672, 337, 0.5)]:
        for size, span, y0 in [(34, 119, 0), (62, 42, -64)]:
            draw.polygon(
                [
                    (
                        x + i * size * cos(a) - (j * span + y0) * sin(a),
                        y + i * size * sin(a) + (j * span + y0) * cos(a),
                    )
                    for i, j in [(-1, -0.5), (1, -0.5), (1, 0.5), (-1, 0.5)]
                ],
                midnight,
            )
    for x, y, r, c in [
        (538, 751, 371, midnight),
        (510, 697, 362, steel),
        (507, 687, 348, ivory),
        (507, 687, 333, midnight),
        (507, 687, 315, ivory),
        (507, 687, 277, midnight),
    ]:
        disc(x, y, r, c)
    for j in range(60):
        a = j * tau / 60
        draw.line(
            [(507 + d * cos(a), 687 + d * sin(a)) for d in [307, 258 if j % 5 else 208]],
            steel if j % 5 else scarlet,
            8 if j % 5 else 18,
        )
    for r, c in [(81, steel), (68, midnight), (10, ivory)]:
        disc(507, 569, r, c)
    draw.line([(507, 569), (484, 519)], ivory, 9)
    draw.polygon([(331, 837), (472, 683), (718, 467), (542, 697)], scarlet)
    disc(507, 687, 36, ivory)
    disc(507, 687, 21, scarlet)


def thunder():
    for side in (1, -1):
        for i in range(8):
            draw.polygon(
                [
                    (450 + side * x, y)
                    for x, y in [
                        (2 + 52 * i, 0),
                        (136 + 54 * i, 0),
                        (385 + 18 * i, 938),
                        (216 + 35 * i, 1350),
                        (141 + 38 * i, 1350),
                        (277 + 21 * i, 946),
                    ]
                ],
                scarlet if i % 2 else "#7d1028",
            )
        draw.line([(450 + side * 286, 930), (450 + side * 466, 857)], steel, 38)
        draw.line([(450 + side * 286, 916), (450 + side * 466, 843)], ivory, 10)
    draw.ellipse((88, 1187, 809, 1295), steel)
    bolt = [(531, 89), (737, 89), (496, 486), (705, 458), (239, 1221), (400, 705), (196, 733)]
    for d, c in [(35, scarlet), (14, steel), (0, ivory)]:
        draw.polygon([(x + d, y + d) for x, y in bolt], c)
    draw.polygon([(448, 562), (581, 512), (358, 910)], steel)


def pointing():
    for j, c in enumerate([steel, scarlet, ivory]):

        def path(coords, fill):
            pts = [(x + 72 * j, y + 344 * j - 0.17 * x) for x, y in coords]
            draw.polygon(pts, fill)
            draw.line(pts + pts[:1], midnight, 11, joint="curve")

        path(
            [
                (-204, 268),
                (76, 261),
                (191, 154),
                (618, 154),
                (651, 171),
                (652, 201),
                (632, 217),
                (379, 232),
                (435, 270),
                (441, 309),
                (415, 332),
                (426, 371),
                (404, 391),
                (403, 428),
                (377, 453),
                (341, 453),
                (324, 487),
                (299, 501),
                (207, 498),
                (84, 456),
                (-196, 455),
            ],
            c,
        )
        path(
            [
                (121, 279),
                (233, 212),
                (360, 231),
                (408, 271),
                (371, 298),
                (319, 282),
                (247, 276),
                (209, 324),
            ],
            c,
        )
        for x, y in [(405, 331), (392, 393), (343, 451)]:
            path([(x, y), (x - 109, y - 12), (x - 135, y - 36), (x - 106, y - 23)], midnight)
        path([(8, 225), (98, 227), (100, 481), (0, 483)], gun)
        path([(15, 239), (58, 241), (45, 471), (4, 471)], steel)


if __name__ == "__main__":
    folder = ROOT / "assets/gen/blender/lib"
    folder.mkdir(parents=True, exist_ok=True)
    y, x = np.indices((H, W))
    for i, (design, tint) in enumerate(
        zip(
            [whirl, hands, watch, curtain, chrome_hand, race_clock, thunder, pointing],
            [paper, red, blue, ink, midnight, scarlet, midnight, midnight],
        )
    ):
        image = Image.new("RGB", (W, H), tint)
        draw = ImageDraw.Draw(image)
        design()
        draw.rectangle((9, 9, W - 10, H - 10), outline=paper if i < 4 else steel, width=24)
        array = np.array(image, dtype=float)
        # Misregister a second red impression, keeping the original warm
        # underprint intact. Removing red from the gold would leave green.
        red_plate = array[:, :, 0]
        red_plate[:] = np.maximum(red_plate, np.roll(red_plate, 2, axis=1))
        screen = np.sin(0.85 * x + 0.36 * y) * np.sin(0.85 * y - 0.36 * x)
        array *= (1 + 0.139 * screen + rng.normal(0, 0.066, (H, W)))[:, :, None]
        Image.fromarray(array.clip(0, 255).astype("uint8")).save(folder / f"litho{i}.png")
