"""Club furniture and stage equipment. Local floor is zero."""

import bpy
from math import cos, pi, sin, tau, exp
from mathutils import Vector
from gr_kit import (
    attach,
    crystal,
    rng,
    ball,
    box,
    brass,
    china,
    chrome,
    cloth,
    cord,
    dark,
    finish,
    glass,
    lathe,
    material,
    mesh,
    place,
    red,
    ring,
    rod,
    roundel,
    shadow,
    silk,
    solid,
    surface,
    tuft,
    velvet,
    walnut_veneer,
    wood,
)


def pedestal(radius=0.444):
    lathe(
        "Cast foot",
        (0, 0, 0),
        [
            (0, 0),
            (0.26, 0),
            (0.274, 0.01),
            (0.274, 0.03),
            (0.26, 0.045),
            (0.2, 0.05),
            (0.105, 0.073),
            (0.08, 0.1),
            (0.07, 0.13),
            (0.048, 0.14),
            (0.048, 0.62),
            (0.08, 0.66),
            (0.15, 0.68),
            (0.15, 0.7),
            (0, 0.7),
        ],
        brass,
    )
    for z, r in [(0.037, 0.268), (0.1, 0.08), (0.135, 0.06), (0.61, 0.05), (0.64, 0.065)]:
        ring((0, 0, z), r, 0.006, wood)
    for i in range(16):
        a = i * pi / 8
        roundel("Reed", (0.048 * cos(a), 0.048 * sin(a), 0.375), 0.005, 0.467, brass, 0.002)
    roundel("Veneer", (0, 0, 0.716), radius, 0.046, wood, 0.013)
    ring((0, 0, 0.709), radius, 0.003, brass)


def booth():
    def arc(u, r, z):
        a = 2.88 * (u - 0.5)
        return r * sin(a), -r * cos(a), z

    def bead(r, z, b, m):
        cord("Welt", [arc(i / 144, r, z) for i in range(145)], b, m)

    def sweep(name, inner, outer, bottom, top, m, start=0, end=1, b=0.01):
        path = [
            arc(start + (end - start) * i / 96, r, 0)[:2]
            for r, steps in [(outer, range(97)), (inner, range(96, -1, -1))]
            for i in steps
        ]
        solid(name, (0, 0, (top + bottom) / 2), path, top - bottom, m, b)

    sweep("Frame", 0.67, 1.12, 0, 0.31, wood)
    sweep("Kick", 0.663, 1.13, 0.025, 0.122, brass)
    sweep("Carcass", 1.04, 1.13, 0.14, 1.03, velvet)
    for i in range(9):
        sweep("Raised panel", 1.123, 1.145, 0.18, 0.98, velvet, (i + 0.02) / 9, (i + 0.98) / 9, 0.009)
    for z in (0.15, 1):
        bead(1.14, z, 0.009, brass)
    for i in range(3):
        sweep("Seat", 0.607, 1.05, 0.24, 0.455, red, i / 3 + 0.001, (i + 1) / 3 - 0.001, 0.035)

        def crown(u, v):
            sag = 0.023 * sin(pi * u) ** 2 * sin(pi * v) ** 2
            return arc(
                (i + 0.012 + 0.976 * u) / 3,
                0.628 + 0.387 * v,
                0.449 + 0.037 * (sin(pi * u) * sin(pi * v)) ** 0.32 - sag,
            )

        surface("Down", red, 80, 36, crown, thickness=0.005)
    for z in (0.27, 0.36, 0.427):
        bead(0.607, z, 0.006, velvet)

    def back(u, v):
        return arc(u, 1.011 + 0.034 * v - 0.044 * tuft(9 * u, 2 * v), 0.435 + 0.57 * v)

    surface("Diamond quilting", red, 432, 96, back, thickness=-0.066)
    for j in (1, 2, 3):
        for i in range(1 if j % 2 else 2, 18, 2):
            ball(
                "Covered button",
                arc(i / 18, 1.006 + 0.034 * j / 4, 0.435 + 0.57 * j / 4),
                (0.018,) * 3,
                velvet,
            )
    # The quilt and the rolled top tuck under a leather end pad.
    for end in (0, 1):
        angle = 2.88 * (end - 0.5)
        # The rounded cheek closes both the seat rail and the quilt in one profile.
        s = 2 * end - 1

        def end_point(r, z, depth):
            x, y, _ = arc(end, r, z)
            return x + s * depth * cos(angle), y + s * depth * sin(angle), z

        contour = [
            (0.653, 0.009),
            (1.157, 0.009),
            (1.157, 1.058),
            (1.13, 1.083),
            (0.987, 1.083),
            (0.951, 1.047),
            (0.951, 0.572),
            (0.938, 0.508),
            (0.888, 0.476),
            (0.65, 0.476),
            (0.6, 0.45),
            (0.6, 0.251),
            (0.65, 0.223),
        ]
        cheek = solid("Upholstered cheek", end_point(0, 0, 0.022), contour, 0.072, velvet, 0.016)
        cheek.rotation_euler = (pi / 2, 0, angle - pi / 2)
        cord(
            "End welt",
            [
                end_point(r, z, 0.056)
                for r, z in (
                    (0.629, 0.268),
                    (0.629, 0.42),
                    (0.65, 0.445),
                    (0.893, 0.445),
                    (0.959, 0.483),
                    (0.979, 0.551),
                    (0.979, 1.025),
                    (0.996, 1.052),
                    (1.114, 1.052),
                    (1.127, 1.036),
                    (1.127, 0.15),
                )
            ],
            0.0052,
            red,
        )
        for j in range(14):
            for r in (0.999, 1.107):
                ball("Tack", end_point(r, 0.531 + 0.038 * j, 0.059), (0.0055,) * 3, brass)
        box("Kick return", end_point(0.905, 0.072, 0.058), (0.009, 0.459, 0.088), brass, 0.004, angle)
    bead(1.063, 1.014, 0.068, red)
    bead(1.094, 1.112, 0.018, brass)
    for i in range(9):
        roundel("Rail socket", arc(i / 8, 1.094, 1.086), 0.012, 0.05, brass, 0.003)
        if i in (0, 8):
            ball("Finial", arc(i / 8, 1.094, 1.112), (0.035,) * 3, brass)


def chair():
    for s in (-1, 1):
        for t in (-1, 1):
            p = (s * 0.217, t * 0.207, 0)
            roundel("Glide", (*p[:2], 0.006), 0.023, 0.012, brass, 0.003)
            leg = lathe(
                "Spindle",
                p,
                [
                    (0.014, 0.01),
                    (0.018, 0.012),
                    (0.019, 0.04),
                    (0.015, 0.05),
                    (0.021, 0.28),
                    (0.028, 0.32),
                    (0.018, 0.34),
                    (0.028, 0.36),
                    (0.028, 0.44),
                ],
                wood,
                24,
            )
            leg.rotation_euler = (
                Vector((-0.037 * s, -0.027 * t, 0.44)).to_track_quat("Z", "Y").to_euler()
            )
        rod((s * 0.203, -0.2, 0.155), (s * 0.203, 0.2, 0.155), 0.013, wood)
        rod((s * 0.18, -0.18, 0.406), (s * 0.204, -0.26, 0.95), 0.022, wood)
        for z in (0.51, 0.69):
            roundel(
                "Ferrule",
                (s * (0.18 + 0.04 * (z - 0.4)), -0.18 - 0.15 * (z - 0.4), z),
                0.024,
                0.024,
                brass,
                0.004,
            )
    rod((-0.203, 0, 0.155), (0.203, 0, 0.155), 0.015, wood)
    box("Apron", (0, 0, 0.394), (0.45, 0.425, 0.066), wood, 0.027)
    box("Seat", (0, 0, 0.461), (0.5, 0.46, 0.102), red, 0.05)
    for i in range(25):
        ball("Tack", ((i - 12) * 0.017, 0.227, 0.45), (0.006,) * 3, brass)
    for z in (0.439, 0.481):
        cord(
            "Piping",
            [
                (0.245 * signed(cos(i * tau / 96), 0.24), 0.225 * signed(sin(i * tau / 96), 0.24), z)
                for i in range(96)
            ],
            0.0035,
            velvet,
            True,
        )
    back = box("Back", (0, -0.26, 0.86), (0.485, 0.082, 0.27), velvet, 0.04)

    def cushion(u, v):
        a, b = 3 * u, 1.5 * v + 0.25
        # Pull short puckers toward each button hole on the bias.
        depth = tuft(a, b)
        gathered = sum(
            exp(-((a - i) ** 2 + (b - j) ** 2) * 24)
            * sin(26 * (a - i) + 13 * (b - j))
            * sin(19 * (b - j))
            for i, j in buttons
        )
        x = (u - 0.5) * 0.451 * (1 - 0.06 * abs(2 * v - 1) ** 12)
        z = 0.86 + (v - 0.5) * 0.239 * (1 - 0.09 * abs(2 * u - 1) ** 12)
        edge = (max(0, sin(pi * u) * sin(pi * v))) ** 0.29
        return x, -0.212 + edge * (0.015 + 0.032 * depth + 0.008 * gathered), z

    buttons = [(0.5, 0.5), (1.5, 0.5), (2.5, 0.5), (1, 1), (2, 1), (0.5, 1.5), (1.5, 1.5), (2.5, 1.5)]
    surface("Horsehair pad", red, 156, 84, cushion, thickness=-0.014)
    for i, j in buttons:
        x, y, z = cushion(i / 3, (j - 0.25) / 1.5)
        ball("Button", (x, y + 0.007, z), (0.01, 0.009, 0.01), velvet)
    path = []
    for i in range(121):
        t = i / 120
        path.append(cushion(t, 0))
    for i in range(1, 61):
        path.append(cushion(1, i / 60))
    for i in range(1, 121):
        path.append(cushion(1 - i / 120, 1))
    for i in range(1, 60):
        path.append(cushion(0, 1 - i / 60))
    cord("Inset welt", path, 0.0046, velvet, True)
    for i in range(21):
        for z in (0.749, 0.971):
            ball("Stud", ((i - 10) * 0.02, -0.297, z), (0.005,) * 3, brass)
    return back


def bag():
    clasp = finish("gold", 180, 0.28, 0.76)
    hide = finish("plum", 248, 0.42)
    box("Evening bag", (0, 0.03, 0.586), (0.26, 0.108, 0.149), hide, 0.039)
    for s in (-1, 1):
        y = 0.03 + s * 0.023
        cord(
            "Clutch frame",
            [(-0.12, y, 0.603), (-0.094, y, 0.66), (0.094, y, 0.66), (0.12, y, 0.603)],
            0.004,
            clasp,
        )
        ball("Catch", (0.008 * s, y, 0.671), (0.009,) * 3, clasp)
    for j in range(59):
        angle = pi * j / 58
        ring(
            (0.093 * cos(angle), 0.03 + 0.022 * sin(angle), 0.664 + 0.102 * sin(angle)),
            0.0043,
            0.0012,
            clasp,
        ).rotation_euler = (pi / 2, j * 0.1, pi / 2 * (j % 2))


def signed(x, p):
    return (-1 if x < 0 else 1) * abs(x) ** p


def lamp():
    lathe(
        "Lamp standard",
        (0, 0, 0.747),
        [
            (0, 0),
            (0.092, 0),
            (0.095, 0.009),
            (0.091, 0.017),
            (0.075, 0.02),
            (0.058, 0.026),
            (0.029, 0.04),
            (0.017, 0.06),
            (0.011, 0.166),
            (0.02, 0.18),
            (0.023, 0.204),
            (0.016, 0.217),
            (0.018, 0.25),
            (0, 0.25),
        ],
        brass,
    )
    for z, r in [(0.762, 0.09), (0.775, 0.06), (0.949, 0.023), (1.008, 0.154), (1.18, 0.082)]:
        ring((0, 0, z), r, 0.0035, brass)

    def pleat(u, v):
        r = 0.151 - 0.072 * v + 0.006 * cos(64 * tau * u)
        return r * cos(tau * u), r * sin(tau * u), 1.008 + 0.172 * v

    surface("Silk", silk, 256, 4, pleat, True, 0.001)
    rod((0, 0, 0.96), (0, 0, 1.19), 0.005, brass)
    for i in range(3):
        rod((0, 0, 1.174), (0.08 * cos(i * tau / 3), 0.08 * sin(i * tau / 3), 1.174), 0.002, brass)
    ball("Acorn", (0, 0, 1.195), (0.014, 0.014, 0.02), brass)
    rod((0.02, 0, 0.966), (0.021, 0, 0.955), 0.002, brass)
    for i in range(22):
        ball("Chain", (0.021, 0, 0.955 - i * 0.004), (0.0022,) * 3, brass)
    rod((0, 0, 0.699), (0, 0, 0.754), 0.003, dark, "Flex through tabletop")


def pour(name, base, interior, level, liquid):
    """Follow the inner wall into the glass by 0.2 mm. Curve up the last millimetre."""
    bottom = interior[0][1] - 0.0002
    profile = [(0, bottom), (interior[0][0] - 0.0004, bottom)]
    for (r, z), (next_r, next_z) in zip(interior, interior[1:]):
        profile.append((r + 0.0002, z))
        if level <= next_z:
            slope = (next_r - r) / (next_z - z)
            radius = r + (level - z) * slope + 0.0002
            break
    else:
        raise ValueError("Liquid above the rim")
    profile.extend(
        [
            (radius - 0.0005 * slope, level - 0.0005),
            (radius, level),
            (radius - 0.00028, level - 0.00035),
            (radius - 0.00068, level - 0.00061),
            (radius - 0.00135, level - 0.00072),
            (radius - 0.0022, level - 0.00075),
            (0, level - 0.00075),
        ]
    )
    return lathe(name, base, profile, liquid, 112)


def coupe(x, y, z=0.747, level=0.119):
    lathe(
        "Champagne coupe",
        (x, y, z),
        [
            (0, 0),
            (0.034, 0),
            (0.035, 0.003),
            (0.011, 0.006),
            (0.004, 0.014),
            (0.003, 0.084),
            (0.009, 0.09),
            (0.028, 0.096),
            (0.045, 0.108),
            (0.054, 0.122),
            (0.056, 0.1345),
            (0.0558, 0.1353),
            (0.055, 0.1357),
            (0.0543, 0.1353),
            (0.054, 0.1345),
            (0.052, 0.122),
            (0.043, 0.11),
            (0.028, 0.099),
            (0, 0.094),
        ],
        glass,
        112,
    )
    # Fine burnished rim just below the rolled lip.
    ring((x, y, z + 0.1325), 0.05572, 0.00047, brass)
    if not level:
        return
    pour(
        "Aperitif",
        (x, y, z),
        [(0.0006, 0.094), (0.028, 0.099), (0.043, 0.11), (0.052, 0.122), (0.054, 0.1345)],
        level,
        crystal(1.334, (1, 0.965, 0.853), 0.012),
    )
    ball("Black olive", (x, y, z + 0.108), (0.012, 0.009, 0.01), dark)
    rod((x - 0.012, y, z + 0.1), (x + 0.069, y, z + 0.152), 0.001, wood)


def tumbler(x, y, z=0.747, level=0.055):
    lathe(
        "Lowball",
        (x, y, z),
        [
            (0, 0),
            (0.036, 0),
            (0.0389, 0.003),
            (0.039, 0.005),
            (0.0390465, 0.006),
            (0.043, 0.091),
            (0.0426, 0.092),
            (0.0416, 0.09235),
            (0.0404, 0.0919),
            (0.04, 0.091),
            (0.03606, 0.0152),
            (0.036, 0.014),
            (0.035, 0.014),
            (0, 0.014),
        ],
        glass,
        112,
    )
    ring((x, y, z + 0.0896), 0.04291, 0.00047, brass)
    if not level:
        return
    pour(
        "Whisky",
        (x, y, z),
        [(0.036, 0.014), (0.04, 0.091)],
        level,
        crystal(1.347, (1, 0.608, 0.212), 0.012),
    )
    ice = crystal(1.31, rough=0.009)
    for dx, dy, h, a in (
        (-0.011, -0.012, -0.017, 0.24),
        (0.012, 0.009, -0.011, -0.33),
        (-0.01, 0.013, 0.004, 0.18),
    ):
        cube = box("Ice", (x + dx, y + dy, z + level + h), (0.022, 0.021, 0.022), ice, 0.0036, a)
        cube.rotation_euler.y = a * 0.71


def setting():
    coupe(-0.235, -0.11)
    tumbler(0.216, 0.04)
    lathe(
        "Salt dish",
        (0.16, -0.21, 0.747),
        [(0, 0), (0.042, 0), (0.064, 0.015), (0.065, 0.021), (0.06, 0.02), (0.04, 0.006), (0, 0.006)],
        china,
    )
    for i in range(7):
        ball(
            "Olive",
            (0.16 + 0.033 * cos(i * 2.4), -0.21 + 0.033 * sin(i * 2.4), 0.764),
            (0.013, 0.011, 0.01),
            dark,
        )
    x, y = -0.105, -0.249
    roundel("Ashtray", (x, y, 0.755), 0.068, 0.016, glass, 0.005)
    for j in range(4):
        cord(
            "Notched lip",
            [
                (x + 0.06 * cos(a), y + 0.06 * sin(a), 0.771)
                for a in [j * pi / 2 + 0.14 + i * 0.065 for i in range(21)]
            ],
            0.009,
            glass,
        )
    rod((x + 0.012, y, 0.767), (x + 0.076, y, 0.776), 0.004, cloth)
    rod((x + 0.012, y, 0.767), (x + 0.006, y, 0.766), 0.004, dark)
    ash = finish("chrome", 440, 0.94)
    for i in range(18):
        ball(
            "Ash",
            (
                x + 0.004 + rng.uniform(-0.004, 0.002),
                y + rng.uniform(-0.003, 0.003),
                0.765 + rng.random() * 0.004,
            ),
            (0.0017,) * 3,
            ash,
        )
    rod((x + 0.061, y, 0.774), (x + 0.076, y, 0.776), 0.0042, finish("brass", 180, 0.76))
    for z, m in [(0.7485, red), (0.751, cloth), (0.7535, red)]:
        box("Matchbook", (-0.278, 0.04, z), (0.048, 0.072, 0.0025), m, 0.001, 0.32)
    for i in range(3):
        box(
            "Fold",
            (0.163, 0.21, 0.749 + i * 0.004),
            (0.203, 0.118, 0.004),
            cloth,
            0.002,
            0.34 + i * 0.035,
        )


def coffee():
    p = (0.257, 0.158, 0.747)
    lathe(
        "Saucer",
        p,
        [(0, 0), (0.05, 0), (0.084, 0.013), (0.086, 0.016), (0.08, 0.016), (0.05, 0.006), (0, 0.006)],
        china,
    )
    lathe(
        "Cup",
        p,
        [
            (0, 0.006),
            (0.03, 0.006),
            (0.043, 0.028),
            (0.047, 0.081),
            (0.044, 0.082),
            (0.04, 0.028),
            (0, 0.014),
        ],
        china,
    )
    ring((0.257, 0.158, 0.761), 0.084, 0.001, brass)
    ring((0.257, 0.158, 0.826), 0.046, 0.001, brass)
    roundel("Coffee", (0.257, 0.158, 0.811), 0.043, 0.004, dark)
    ring((0.302, 0.158, 0.794), 0.025, 0.005, china).rotation_euler.x = pi / 2
    rod((0.19, 0.102, 0.766), (0.309, 0.104, 0.761), 0.003, chrome)
    ball("Spoon", (0.313, 0.104, 0.763), (0.022, 0.011, 0.003), chrome)


def bud_vase(x, y):
    lathe(
        "Fluted bud vase",
        (x, y, 0.747),
        [
            (0, 0),
            (0.034, 0),
            (0.035, 0.011),
            (0.027, 0.067),
            (0.012, 0.103),
            (0.012, 0.141),
            (0.016, 0.148),
            (0.012, 0.15),
            (0.009, 0.144),
            (0.009, 0.103),
            (0.023, 0.067),
            (0.02791, 0.014),
            (0.028, 0.013),
            (0.027, 0.013),
            (0, 0.013),
        ],
        glass,
        112,
    )
    pour(
        "Rose water", (x, y, 0.747), [(0.028, 0.013), (0.023, 0.067)], 0.053, crystal(1.333, rough=0.01)
    )
    ring((x, y, 0.896), 0.014, 0.0015, brass)
    cord("Rose stem", [(x, y, 0.761), (x, y, 0.901), (x - 0.021, y, 0.963)], 0.0024, wood)
    plum = material("plum")
    for s in (-1, 1):
        surface(
            "Leaf",
            plum,
            14,
            6,
            lambda u, v: (
                x - 0.013 + s * u * 0.048,
                y + (v - 0.5) * 0.031 * sin(pi * u),
                0.918 + 0.034 * u + 0.007 * sin(pi * v) * sin(pi * u),
            ),
            thickness=0.0004,
        )
    for i in range(19):

        def petal(u, v):
            a = i * 2.4 + 1.68 * (u - 0.5)
            r = 0.004 + 0.00089 * i + (0.008 + i * 0.0008) * v * v
            return (
                x - 0.021 + r * cos(a),
                y + r * sin(a),
                0.947
                + (0.054 - 0.0008 * i) * v
                - 0.014 * v * (u - 0.5) ** 2
                + 0.002 * sin(7 * u + i) * v,
            )

        surface("Garden rose", red, 13, 9, petal, thickness=0.00055)


def napkin(x, y, z=0.747, size=1):
    """A discarded dinner square, doubled loosely across one diagonal."""

    def fold(u, v):
        # A turned edge connects two layers. The top one slides off to one side.
        bend = min(1, max(0, (u - 0.482) / 0.036))
        along = min(u, 1 - u) * 2
        width = 0.184 - 0.054 * bend
        t = v + 0.08 * sin(3 * along + v)
        dx = (
            -0.088
            + width * along
            + 0.054 * bend
            + 0.017 * t
            - 0.028 * t * t
            + 0.009 * sin(6 * t + 3 * along)
        )
        dy = 0.143 * (t - 0.54) + 0.014 * sin(5 * along + v) + bend * (0.039 - 0.056 * v)
        ridge = 0.027 * exp(-(((along - 0.57 - 0.14 * sin(4 * v)) / 0.146) ** 2)) * sin(2.35 * v + 0.41)
        ridge += (
            0.014
            * exp(-(((along - 0.24 + 0.08 * cos(6 * v)) / 0.073) ** 2))
            * (0.57 + 0.43 * cos(7 * v))
        )
        ridge += 0.013 * exp(-(((v - 0.29 + 0.18 * sin(along * 4)) / 0.085) ** 2)) * along
        ridge += 0.009 * exp(-(((v - 0.82) / 0.124) ** 2)) * (0.5 + 0.5 * sin(12 * along))
        height = 0.001 + 0.002 * (1 + sin(11 * along + 7 * v)) + ridge
        height += bend * (
            0.006
            + 0.011 * along
            + 0.008 * sin(9 * v + along) ** 2 * along
            + 0.01 * ((1 - v) ** 4 + v**5)
        )
        height *= 0.44 + 0.56 * sin(2.38 * along + 0.15)
        return (x + size * dx, y + size * dy, z + size * height)

    linen = surface("Discarded linen", cloth, 88, 48, fold, thickness=0.00075)
    linen.modifiers.new("Laundered edges", "SUBSURF").render_levels = 1
    for side in (0, 1):
        cord("Narrow hem", [fold(i / 88, side) for i in range(89)], 0.00068 * size, cloth)
        cord("Narrow hem", [fold(side, i / 48) for i in range(49)], 0.00068 * size, cloth)


def folded_linen(x, y, z, width, depth, count, angle=0):
    """Double returns give each pressed towel two soft noses and three leaves."""
    for layer in range(count):
        offset = 0.006 * sin(2.41 * layer)
        yaw = angle + 0.049 * sin(layer * 3.72)

        def press(u, v):
            # Stroke across the three leaves, alternating the fold direction.
            t = u * 3
            leaf = min(2, int(t))
            s = t - leaf
            along = s if leaf != 1 else 1 - s
            lift = leaf
            if leaf > 0:
                lift -= 0.5 * max(0, 1 - s * 14) ** 2
            if leaf < 2:
                lift += 0.5 * max(0, 1 - (1 - s) * 14) ** 2
            dx = width * (along - 0.5) + offset + 0.005 * sin(v * 4 + layer)
            dy = depth * (v - 0.5) * (1 - 0.022 * t) + 0.003 * sin(5 * u + layer) + offset
            wave = 0.002 * sin(11 * v + 2 * along) + 0.0015 * cos(14 * along + 5 * v)
            edge = (2 * v - 1) ** 8
            heaped = 3 * layer + lift
            h = 0.0013 + heaped * (0.00205 + 0.00094 * edge)
            h += min(1, heaped / 5) * wave + 0.0005 * edge * sin(7 * s + layer)
            return x + dx * cos(yaw) - dy * sin(yaw), y + dx * sin(yaw) + dy * cos(yaw), z + h

        towel = surface("Pressed linen", cloth, 84, 18, press, thickness=0.00182)
        towel.modifiers.new("Turned cloth", "SUBSURF").render_levels = 1
        for edge in (0, 1):
            cord("Selvedge", [press(i / 84, edge) for i in range(85)], 0.00087, cloth)


def table(vip=False, setting_name="Drinks"):
    pedestal()
    if vip:
        place("Lap", (0, 0, 0))
        coffee()
        tumbler(-0.28, -0.077)
    else:
        linen = {"Coffee": "Bistro", "Cleared": "Damask", "Party": "Bistro"}.get(setting_name, "Linen")
        place(linen, (0, 0, 0))
        lamp()
        if setting_name == "Coffee":
            coffee()
            bud_vase(-0.174, 0.141)
            folded_linen(0.206, -0.139, 0.747, 0.167, 0.102, 1, -0.35)
        elif setting_name == "Cleared":
            napkin(0.143, -0.235)
            ring((-0.22, 0.055, 0.7474), 0.036, 0.00063, material("brass", rough=0.73))
        elif setting_name == "Party":
            for i in range(6):
                angle = i * tau / 6 + 0.083 * sin(i * 4)
                radius = 0.284 + 0.047 * cos(i * 3)
                if i in (1, 4):
                    tumbler(radius * cos(angle), radius * sin(angle), level=0.042 + i * 0.006)
                else:
                    coupe(radius * cos(angle), radius * sin(angle), level=0.115 + 0.0018 * i)
            bud_vase(-0.106, -0.133)
            napkin(0.005, 0.165, size=0.54)
        else:
            setting()
            bud_vase(-0.163, 0.176)


def television():
    bezel = finish("brass", 45, 0.315, 0.85, (1, 7, 26))
    bezel.node_tree.nodes["Bump"].inputs["Distance"].default_value = 0.00013
    cabinet = box("Cabinet", (0, 0, 0.942), (0.49, 0.255, 0.39), walnut_veneer(), 0.046)
    cabinet.modifiers["bevel"].segments = 22
    cabinet.data.shade_smooth()
    for y in (-0.089, 0.089):
        # Match the straight runs and quadrant radii of the millwork.
        path = []
        for i, (cx, cz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            for j in range(41):
                a = (i + j / 40) * pi / 2
                path.append((cx * 0.199 + 0.0455 * cos(a), y, 0.942 + cz * 0.149 + 0.0455 * sin(a)))
        cord("Inlay", path, 0.0019, brass, True)
    fascia = box("Face", (0, 0.124, 0.942), (0.454, 0.024, 0.341), bezel, 0.012)
    fascia.modifiers["bevel"].segments = 14
    fascia.data.shade_smooth()
    box("Speaker", (0.181, 0.137, 0.942), (0.066, 0.007, 0.288), cloth, 0.003)
    for i in range(16):
        box("Flute", (0.151 + i * 0.004, 0.142, 0.942), (0.002, 0.004, 0.283), wood, 0.0009)
    for z in (0.881, 1.006):
        for y, r, m in [(0.15, 0.031, brass), (0.165, 0.025, dark), (0.18, 0.02, brass)]:
            rod((0.181, y - 0.009, z), (0.181, y + 0.009, z), r, m)
        for i in range(24):
            x = 0.181 + 0.025 * cos(i * pi / 12)
            h = z + 0.025 * sin(i * pi / 12)
            rod((x, 0.156, h), (x, 0.175, h), 0.0016, brass)
        box("Pointer", (0.181, 0.19, z + 0.009), (0.003, 0.002, 0.018), dark, 0.0006)

    def tube(u, v):
        return (
            -0.037 + 0.176 * v * signed(cos(tau * u), 0.36),
            0.17 - 0.03 * v * v,
            0.946 + 0.139 * v * signed(sin(tau * u), 0.36),
        )

    surface("Phosphor", material("ivory", glow=2), 320, 36, tube, True)
    for v, r, m in [(1, 0.011, bezel), (0.958, 0.004, dark)]:
        cord("Gasket", [tube(i / 320, v) for i in range(320)], r, m, True).data.bevel_resolution = 6
    for i in range(20):
        box("Vent", (0, -0.132, 0.805 + i * 0.014), (0.39, 0.012, 0.009), wood, 0.003)
    # A slack lead over the rounded edge, then a long sweep along the floor.
    from mathutils.geometry import interpolate_bezier

    path = [
        (-0.135, -0.135, 0.82),
        (-0.117, -0.148, 0.789),
        (-0.112, -0.173, 0.7515),
        (-0.108, -0.216, 0.7515),
        (-0.101, -0.29, 0.7515),
        (-0.134, -0.347, 0.7515),
        (-0.123, -0.41, 0.7515),
        (-0.109, -0.436, 0.751),
        (-0.103, -0.467, 0.733),
        (-0.104, -0.482, 0.686),
        (-0.114, -0.526, 0.553),
        (-0.194, -0.56, 0.219),
        (-0.163, -0.608, 0.075),
        (-0.154, -0.623, 0.034),
        (-0.178, -0.644, 0.004),
        (-0.229, -0.632, 0.004),
        (-0.421, -0.588, 0.004),
        (-0.513, -0.339, 0.004),
        (-0.694, -0.213, 0.004),
        (-0.96, -0.028, 0.004),
        (-0.761, 0.393, 0.004),
        (-0.853, 0.827, 0.004),
    ]
    lead = []
    for i in range(0, len(path) - 1, 3):
        lead.extend(interpolate_bezier(*(Vector(p) for p in path[i : i + 4]), 32)[:-1])
    cord("Mains", lead, 0.004, dark)


def microphone():
    lathe(
        "Weighted casting",
        (0, 0, 0),
        [
            (0, 0),
            (0.15, 0),
            (0.156, 0.012),
            (0.155, 0.024),
            (0.146, 0.033),
            (0.115, 0.041),
            (0.058, 0.045),
            (0.04, 0.053),
            (0.03, 0.076),
            (0.023, 0.079),
            (0.023, 0.13),
            (0.014, 0.134),
            (0.014, 0.81),
            (0.011, 0.83),
            (0.011, 1.33),
            (0, 1.33),
        ],
        chrome,
        80,
    )
    ring((0, 0, 0.008), 0.154, 0.006, dark)
    # Bridge the compression nut and the underside of the yoke with a swivel.
    roundel("Swivel", (0, 0, 1.34), 0.013, 0.024, chrome, 0.002)
    ring((0, 0, 1.335), 0.013, 0.0015, dark)
    roundel("Flange", (0, 0, 1.345), 0.019, 0.008, chrome, 0.002)
    for z in (0.123, 0.81, 1.31):
        roundel("Compression nut", (0, 0, z), 0.021, 0.046, chrome, 0.004)
        for i in range(8):
            ring((0, 0, z - 0.014 + 0.004 * i), 0.021, 0.0011, chrome)
    yoke = [(-0.083, 0, 1.493)]
    for s in (-1, 1):
        for i in range(25):
            a = pi * (i if s < 0 else 24 - i) / 48
            yoke.append((s * (0.055 + 0.028 * cos(a)), 0, 1.378 - 0.028 * sin(a)))
    cord("Cast yoke", yoke + [(0.083, 0, 1.493)], 0.009, chrome).data.bevel_resolution = 7
    for s in (-1, 1):
        rod((s * 0.06, 0, 1.49), (s * 0.095, 0, 1.49), 0.013, chrome)
        rod((s * 0.093, 0, 1.49), (s * 0.1, 0, 1.49), 0.019, chrome)
        box("Wing", (s * 0.1, 0, 1.49), (0.005, 0.008, 0.032), dark, 0.002)

    def screen(angle, z, offset=0):
        f = 1 - 0.081 * ((z - 1.49) / 0.083) ** 6 + offset
        return (0.061 * f * signed(cos(angle), 0.65), 0.051 * f * signed(sin(angle), 0.65), z)

    surface("Black felt", dark, 104, 22, lambda u, v: screen(tau * u, 1.408 + 0.164 * v, -0.022), True)
    for i in range(160):
        cord("Warp", [screen(i * tau / 160, 1.41 + 0.008 * j) for j in range(21)], 0.00041, chrome)
    for i in range(-37, 38):
        cord(
            "Weft",
            [screen(j * tau / 144, 1.49 + 0.0021 * i, 0.006) for j in range(144)],
            0.00034,
            chrome,
            True,
        )
    for i in range(-6, 7):
        z = 1.49 + i * 0.013
        f = 1 - 0.1 * (i / 6) ** 6
        cord(
            "Cast rib",
            [
                (0.065 * f * signed(cos(a), 0.65), 0.055 * f * signed(sin(a), 0.65), z)
                for a in [tau * j / 288 for j in range(288)]
            ],
            0.004,
            chrome,
            True,
        ).data.bevel_resolution = 6
    for s in (-1, 1):
        crown = ball("Crown", (0, 0, 1.49 + s * 0.077), (0.061, 0.051, 0.028), chrome)
        crown.modifiers.new("Crown polish", "SUBSURF").render_levels = 2
        box("Spine", (0, s * 0.055, 1.49), (0.012, 0.008, 0.155), chrome, 0.004)
    box("Switch", (0, 0.062, 1.46), (0.019, 0.009, 0.03), dark, 0.004)
    box("Slide", (0, 0.068, 1.466), (0.013, 0.006, 0.011), chrome, 0.002)
    path = [
        (0.022, 0, 1.4),
        (0.032, 0.021, 1.35),
        (0.024, 0.029, 1.3),
        (0.011, 0.015, 1.25),
        (0.011, 0.015, 0.12),
        (0.04, 0.056, 0.05),
        (0.08, 0.15, 0.005),
    ]
    path.extend((0.08 + 0.011 * i, 0.15 + 0.102 * sin(i * 0.13), 0.005) for i in range(100))
    path.extend([(1.30, 0.235, 0.005), (1.41, 0.49, 0.005), (1.49, 0.84, 0.005), (1.52, 1.03, 0.005)])
    cord("Braided lead", path, 0.004, finish("ink", 470))
    for z in (0.22, 0.72, 1.18):
        ring((0.003, 0.004, z), 0.019, 0.0025, dark)


def stool():
    lathe(
        "Dished saddle",
        (0, 0, 0.65),
        [
            (0, 0),
            (0.184, 0),
            (0.21, 0.008),
            (0.222, 0.025),
            (0.224, 0.068),
            (0.22, 0.082),
            (0.211, 0.091),
            (0.192, 0.093),
            (0.152, 0.085),
            (0.1, 0.078),
            (0, 0.076),
        ],
        wood,
        96,
    )
    ring((0, 0, 0.68), 0.224, 0.0025, brass)
    ring((0, 0, 0.672), 0.222, 0.002, dark)
    for i in range(4):
        a = i * pi / 2 + pi / 4

        def point(z, offset=0):
            r = 0.25 - 0.163 * z
            return r * cos(a + offset), r * sin(a + offset), z

        leg = lathe(
            "Turned ash",
            point(0),
            [
                (0.019, 0),
                (0.024, 0.005),
                (0.024, 0.026),
                (0.018, 0.04),
                (0.022, 0.22),
                (0.032, 0.239),
                (0.032, 0.28),
                (0.02, 0.3),
                (0.027, 0.51),
                (0.035, 0.53),
                (0.02, 0.55),
                (0.033, 0.58),
                (0.035, 0.68),
            ],
            wood,
        )
        leg.rotation_euler = (Vector(point(0.65)) - Vector(point(0))).to_track_quat("Z", "Y").to_euler()
        roundel("Shoe", point(0.013), 0.0245, 0.026, brass, 0.003)
        for z in (0.254, 0.556):
            rod(point(z), point(z, pi / 2), 0.014, brass if z < 0.3 else wood)


def side_table():
    pedestal(0.345)
    ring((0, 0, 0.738), 0.334, 0.005, brass)
    ring((0, 0, 0.739), 0.319, 0.002, brass)


from gr_people import player, reach, joint, roll_palm


def stick_grip(rig, s, palm, tip):
    """The brush or mallet passes through the crook of the index finger."""
    import figlib

    shaft = palm - tip
    if shaft.x * s < 0:
        shaft = -shaft
    roll_palm(rig, s, shaft)
    prefix = "LeftHand" if s > 0 else "RightHand"
    # Curl around the shank in the plane perpendicular to the handle.
    across = shaft.normalized()
    down = Vector((0, -1, 0)).cross(across).normalized() * -s
    for finger in ("Index", "Middle", "Ring", "Pinky"):
        for n, bend in enumerate((0.83, 1.94, 2.94), 1):
            figlib.aim(rig, prefix + finger + str(n), Vector((0, -cos(bend), 0)) + down * sin(bend))
    for n in range(1, 4):
        figlib.aim(rig, prefix + "Thumb" + str(n), down * 0.68 + Vector((0, -1, 0)))
    return palm + down * 0.02


def vibes():
    rig = player(8, False)
    import figlib

    figlib.aim(rig, "Spine", (-0.13, -0.095, 1))
    for row, y in enumerate((-0.43, -0.66)):
        z = 0.885 + row * 0.067
        for offset in (-0.068, 0.068):
            rod((-0.54, y + offset, z), (0.54, y + offset, z), 0.004, shadow, "Cord")
        for i in range(24):
            x = (i - 11.5) * 0.043
            if row and i % 7 in (2, 6):
                continue
            length = (0.54 if not row else 0.34) - 0.011 * i
            box("Key", (x, y, z), (0.041, 0.245 - 0.004 * i, 0.013), shadow, 0.003)
            lathe(
                "Resonator",
                (x, y, z - 0.035),
                [
                    (0, -length),
                    (0.014, -length),
                    (0.014, 0),
                    (0.012, 0),
                    (0.012, -length + 0.004),
                    (0, -length + 0.004),
                ],
                shadow,
                20,
            )
        box("Rail", (0, y, 0.827), (1.117, 0.055, 0.048), shadow, 0.008)
    for s in (-1, 1):
        box("Cheek", (s * 0.54, -0.55, 0.855), (0.042, 0.49, 0.123), shadow, 0.008)
        for y in (-0.36, -0.74):
            x = s * 0.522
            rod((x, y, 0.07), (x, y, 0.82), 0.016, shadow)
            rod((x - 0.015, y, 0.046), (x + 0.015, y, 0.046), 0.046, shadow, "Caster")
        palm = reach(rig, s, (s * 0.368, -0.332, 1.18 + s * 0.049), 0)
        tip = Vector((s * 0.534, -0.423, 1.061 + s * 0.039))
        palm = stick_grip(rig, s, palm, tip)
        rod(palm - (tip - palm) * 0.22, tip, 0.006, shadow)
        ball("Yarn", tip, (0.026,) * 3, shadow)
    rod((-0.522, -0.36, 0.19), (0.522, -0.36, 0.19), 0.014, shadow)
    rod((0, -0.37, 0.06), (0, -0.37, 0.83), 0.008, shadow)
    box("Pedal", (0, -0.3, 0.052), (0.19, 0.19, 0.018), shadow, 0.007)


def bongo(builder, side):
    """Open bell, rolled hide and four tuning hooks on each stave shell."""
    x, y, z = side * 0.116, -0.485, 1.021
    r = 0.098 + side * 0.011
    builder.cyl((x, y, z - 0.085), r * 0.69, 0.158, "shell", r2=r, caps=False, segs=64)
    builder.cyl((x, y, z - 0.005), r + 0.002, 0.01, "head", segs=64)
    for depth, radius in ((0.018, r + 0.006), (0.162, r * 0.74)):
        builder.cyl((x, y, z - depth), radius, 0.014, "chrome", caps=False, segs=64)
    for i in range(4):
        a = pi * i / 2 + 0.26

        def hook(d, h):
            return x + d * cos(a), y + d * sin(a), z - h

        builder.rod(hook(r + 0.006, 0.018), hook(r * 0.76, 0.168), 0.004, "chrome")
        builder.cyl(hook(r * 0.77, 0.155), 0.008, 0.025, "chrome", segs=8)


def club_drum(builder, centre, radius, depth, axis):
    """Keep circular hoops round against the backlight, even in a close view."""
    from mathutils import Matrix

    c, ax = Vector(centre), Vector(axis)
    builder.cyl(c, radius, depth, "shell", axis=ax, caps=False, segs=112)
    for sign in (-1, 1):
        lip = c + ax * (sign * depth / 2)
        builder.cyl(lip, radius, 0.004, "head", axis=ax, segs=112)
        builder.cyl(
            lip - ax * (sign * 0.006), radius + 0.007, 0.022, "chrome", axis=ax, caps=False, segs=112
        )
    for i in range(10):
        radial = Matrix.Rotation(tau * i / 10, 3, ax) @ ax.orthogonal().normalized()
        p = c + radial * (radius + 0.012)
        builder.rod(p - ax * depth * 0.46, p + ax * depth * 0.46, 0.005, "chrome")


def percussion(kit=False):
    # Use the vendored drum and tripod geometry in a player-local frame.
    import gb
    import lib

    lib.gb = gb
    import stage_props as stage

    rig = player(36 if kit else 1, kit)
    import figlib

    figlib.aim(rig, "Spine", (-0.08, -0.19, 1) if kit else (0.033, -0.146, 1))
    if not kit:
        from mathutils import Matrix

        turn = 1.519
        origin = Vector((-0.479, -0.386, 0))
        head = joint(rig, "Head")
        bun = ball(
            "Pinned bun",
            origin + Matrix.Rotation(turn, 3, "Z") @ (head + Vector((0, 0.072, 0.059))),
            (0.057, 0.058, 0.067),
            shadow,
        )
        bun.rotation_euler.y = 0.58
        bun.modifiers.new("Chignon", "SUBSURF").render_levels = 2
        gown = lathe(
            "Bias skirt",
            origin,
            [(0.21, 0.047), (0.208, 0.127), (0.205, 0.475), (0.204, 0.822), (0.147, 0.96)],
            shadow,
        )
        gown.scale.x = 0.875
    builder = stage.Props(
        dict.fromkeys(("black", "shell", "head", "chrome", "hw", "rubber", "bronze"), shadow)
    )
    if kit:
        builder.tripod(0, 0, 0, 0.48, 0.175)
        builder.cyl((0, 0, 0.496), 0.155, 0.064, "black")
        kick_x = -0.254
        for x in (kick_x - 0.202, kick_x + 0.202):
            builder.rod((x, -0.76, 0.151), (x, -0.601, 0.01), 0.009, "hw")
        club_drum(builder, (kick_x, -0.787, 0.246), 0.238, 0.308, (0, 1, 0))
        box("Treadle", (kick_x, -0.481, 0.011), (0.079, 0.26, 0.014), shadow, 0.004)
        for dx in (-0.047, 0.047):
            rod((kick_x + dx, -0.607, 0.006), (kick_x + dx, -0.607, 0.133), 0.007, shadow)
        rod((kick_x - 0.055, -0.607, 0.133), (kick_x + 0.055, -0.607, 0.133), 0.009, shadow)
        rod((kick_x, -0.607, 0.133), (kick_x, -0.598, 0.267), 0.005, shadow)
        ball("Felt beater", (kick_x, -0.605, 0.267), (0.025, 0.026, 0.025), shadow)
        club_drum(builder, (0, -0.433, 0.712), 0.157, 0.133, (0, 0, 1))
        builder.tripod(0, -0.433, 0, 0.644, 0.158)
        for x, z, r in ((0.463, 0.901, 0.132), (-0.451, 1.232, 0.158)):
            builder.tripod(x, -0.455, 0, z + 0.045, 0.156)
            stage.cymbal(builder, (x, -0.455, z), r, tilt=0.12)
            if x > 0:
                stage.cymbal(builder, (x, -0.455, z - 0.027), r, tilt=0.12)
    else:
        builder.tripod(0, -0.485, 0, 0.914, 0.2)
        builder.rod((-0.064, -0.485, 0.912), (0.064, -0.485, 0.912), 0.02, "hw")
    for s in (-1, 1):
        if kit:
            palm = reach(rig, s, (s * 0.302, -0.394, 1.007), 0)
            tip = Vector((0.406, -0.514, 1.13) if s > 0 else (-0.079, -0.45, 0.821))
            palm = stick_grip(rig, s, palm, tip)
            neck = palm + 0.58 * (tip - palm)
            rod(palm - 0.2 * (tip - palm), neck, 0.009, shadow)
            fan = (tip - neck).cross(Vector((0, 1, 0))).normalized()
            for j in range(-13, 14):
                rod(neck, tip + 0.00345 * j * fan, 0.0011, shadow)
        else:
            bongo(builder, s)
            goal = Vector((0.047, -0.45, 1.167) if s > 0 else (-0.149, -0.504, 1.0418))
            reach(
                rig,
                s,
                Matrix.Rotation(-turn, 3, "Z") @ (goal - origin),
                0,
                (-0.32 if s > 0 else 0.29, -1, -0.108),
            )
            roll_palm(rig, s, (s, 0, 0))
            prefix = "LeftHand" if s > 0 else "RightHand"
            # A loose wrist, the pads of the lower hand striking together.
            for i, finger in enumerate(("Index", "Middle", "Ring", "Pinky")):
                for segment, dip in enumerate((0.04, 0.18, 0.33), 1):
                    figlib.aim(
                        rig,
                        prefix + finger + str(segment),
                        (
                            (-0.32 if s > 0 else 0.29) - 0.035 * s * (i - 1),
                            -1,
                            -dip - (0.16 if s > 0 else 0.135),
                        ),
                    )
            figlib.aim(rig, prefix + "Thumb1", (-s * 0.51, -1, -0.08))
            figlib.aim(rig, prefix + "Thumb2", (-s * 0.22, -1, -0.08))
    if not kit:
        rig.rotation_euler.z = turn
        rig.location += origin
    attach(bpy.data.objects.new("Traps" if kit else "Bongos", builder.to_mesh("Hardware")))


def soundboard(rim, centre):
    """Triangulate the outline and two f-holes before doming the spruce."""
    from math import atan2
    from mathutils.geometry import delaunay_2d_cdt
    from mathutils.kdtree import KDTree

    points = [Vector(p) for p in rim]
    boundaries = [list(range(len(rim)))]
    edge = KDTree(len(rim))
    for i, (x, z) in enumerate(rim):
        edge.insert((x, z, 0), i)
    edge.balance()

    for side in (-1, 1):

        def spine(t):
            z = 0.53 + 0.206 * t
            return Vector((centre(z) + side * (0.122 + 0.026 * sin(7 * t - 3.5)), z))

        start = len(points)
        for sign in (1, -1):
            for j in range(41):
                t = 0.5 + sign * (j - 20) * 0.02247
                width = 0.006 + 0.002 * sin(pi * t) + 0.006 * exp(-(((t - 0.5) / 0.028) ** 2))
                tangent = (spine(t + 0.001) - spine(t - 0.001)).normalized()
                points.append(spine(t) + sign * width * Vector((tangent.y, -tangent.x)))
            eye = spine((sign + 1) / 2)
            for j in range(32):
                a = atan2(-tangent.x, tangent.y) - 1.05 + 5.24 * j / 31
                points.append(eye + Vector((0.014 * sign * cos(a), 0.014 * sign * sin(a))))
        boundaries.append(list(range(start, len(points))))
    # Interior sample points keep the crown smooth even beside the violin corners.
    for j in range(77):
        z = 0.13 + j * 0.0147
        for i in range(-23, 24):
            points.append(Vector((centre(z) + i * 0.0146, z)))
    positions, _, faces, _, _, regions = delaunay_2d_cdt(points, [], boundaries, 1, 0.000001)
    triangles = [f for f, region in zip(faces, regions) if list(region) == [0]]
    if not triangles:
        raise ValueError("Missing bass top")
    used = sorted(set(i for f in triangles for i in f))
    index = {old: i for i, old in enumerate(used)}
    verts = []
    for i in used:
        x, z = positions[i]
        distance = edge.find((x, z, 0))[2]
        verts.append((x, -0.318 - 0.046 * (1 - exp(-distance / 0.102)), z))
    plate = mesh(
        "Carved spruce",
        (0, 0, 0),
        shadow,
        verts,
        [[index[j] for j in f] for f in triangles],
        smooth=True,
    )
    plate.modifiers.new("Quarter inch spruce", "SOLIDIFY").thickness = 0.006


def pegbox(centre):
    """The scroll winds in the plane of the ribs. Opposed eyes end the two flutes."""
    from math import sqrt

    def cheeks(u, v):
        a = tau * u
        z = 1.576 + 0.211 * v
        return (
            centre(z) + (0.026 - 0.012 * v) * cos(a),
            -0.309 + 0.072 * v * v + (0.036 - 0.019 * v) * sin(a),
            z,
        )

    surface("Pegbox", shadow, 48, 44, cheeks, True, 0.005)
    for i in range(4):
        z = 1.602 + i * 0.041
        y = -0.309 + 0.072 * ((z - 1.576) / 0.206) ** 2
        side = (-1) ** i
        p = (centre(z) + side * 0.077, y, z)
        rod((centre(z), y, z), p, 0.0055, shadow)
        ball("Tuning key", p, (0.014, 0.009, 0.018), shadow)
    # The crest reverses toward the fingerboard before winding into the eye.
    z0, y0 = 1.803, -0.264

    def spiral(t, side):
        a = -1.15 + t * 10.38
        r = 0.046 * (1 - 0.93 * t)
        z = z0 + r * sin(a)
        x = centre(z) + side * (0.011 + 0.018 * sqrt(t))
        return x, y0 + r * cos(a), z

    scroll = []
    for side in (-1, 1):
        scroll.append(cord("Scroll flute", [spiral(i / 152, side) for i in range(153)], 0.005, shadow))
        scroll.append(
            surface(
                "Ear",
                shadow,
                152,
                8,
                lambda u, v: Vector(spiral(u, side)).lerp(Vector(spiral(u, 0)), v),
                thickness=0.005,
            )
        )
    scroll.append(rod((centre(z0) - 0.032, y0, z0), (centre(z0) + 0.032, y0, z0), 0.012, shadow))
    return scroll


def bass():
    from mathutils import Matrix
    from mathutils.geometry import interpolate_bezier
    import figlib

    rig = player(18, False)
    figlib.aim(rig, "Spine", (0, -0.096, 1))
    # Player faces along the fingerboard from house left.
    turn = 1.088
    origin = Vector((-0.358, -0.141, 0))

    import gr_kit

    pivot = Matrix.Translation((0.237, -0.224, 0))
    rotation = Matrix.Rotation(-0.165, 4, "Z")
    instrument = pivot @ rotation @ pivot.inverted()
    to_player = Matrix.Rotation(-turn, 3, "Z")

    def local(p):
        return to_player @ (instrument @ Vector(p) - origin)

    def direction(x, y, z):
        return to_player @ (rotation.to_3x3() @ Vector((x, y, z)))

    reach(rig, 1, local((0.234, -0.343, 1.451)), 0, direction(0.04, -1, 0.04))
    roll_palm(rig, 1, (0, 0, -1))
    for finger in ("Index", "Middle", "Ring", "Pinky"):
        for i, dy in enumerate((-0.82, -0.11, 0.65), 1):
            figlib.aim(rig, "LeftHand" + finger + str(i), direction(-1, dy, -0.13))
    for i in range(1, 4):
        figlib.aim(rig, "LeftHandThumb" + str(i), direction(-1, 0.17, 0.01))
    reach(rig, -1, local((0.141, -0.422, 1.057)), 19, direction(1, -0.18, -0.25))
    finger_tip(rig, "RightHandIndex", local((0.185, -0.407, 1.086)))
    rig.rotation_euler.z = turn
    rig.location += origin
    parts = gr_kit.current.objects
    # One treble-side outline, copied in reverse around the centre seam.
    stations = [
        (0, 0.125),
        (0.21, 0.125),
        (0.34, 0.23),
        (0.34, 0.409),
        (0.34, 0.542),
        (0.265, 0.579),
        (0.264, 0.638),
        (0.176, 0.594),
        (0.139, 0.842),
        (0.234, 0.853),
        (0.208, 0.89),
        (0.279, 0.955),
        (0.245, 1.045),
        (0.22, 1.154),
        (0.057, 1.187),
        (0.027, 1.245),
    ]
    half = []
    for i in range(0, len(stations) - 1, 3):
        half.extend(interpolate_bezier(*(Vector((x, z, 0)) for x, z in stations[i : i + 4]), 22)[:-1])
    half.append(Vector((0.027, 1.245, 0)))
    outline = [(s * p.x, p.y) for s in (1, -1) for p in half[::s] if s == 1 or p.y > 0.125]

    def centre(z):
        return 0.237 - 0.043 * z

    rim = [(centre(z) + x, z) for x, z in outline]
    soundboard(rim, centre)

    # The back inclines into the neck block. In three-quarter view a
    # square-ended rib would project beyond the heel on the far side.
    def setback(z):
        return 0.059 * max(0, (z - 1.11) / 0.135) ** 2

    def rib(u, v):
        x, z = rim[round(u * len(rim)) % len(rim)]
        return x, -0.318 + (0.173 - setback(z)) * v, z

    for y in (-0.32, -0.145):
        cord(
            "Purfling",
            [(centre(z) + x, y - (setback(z) if y > -0.2 else 0), z) for x, z in outline],
            0.006,
            shadow,
            True,
        )
    surface(
        "Maple ribs",
        shadow,
        len(outline),
        2,
        rib,
        True,
        0.007,
    )
    back = solid("Back", (0, -0.145, 0), [(centre(z) + x, z) for x, z in outline], 0.009, shadow, 0.002)
    # Triangulate before bending the back over the block.
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(back.data)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    for vert in bm.verts:
        vert.co.z += setback(vert.co.y)
    bm.to_mesh(back.data)
    bm.free()
    back.rotation_euler.x = pi / 2
    rod((0.237, -0.224, 0), (0.225, -0.224, 0.18), 0.009, shadow)

    # Carved heel flares into the upper block without a shelf at the joint.
    def heel(u, v):
        z = 1.214 + 0.132 * v
        return (
            centre(z) + (0.032 - 0.005 * v) * cos(tau * u),
            -0.24 - 0.076 * v + (0.08 - 0.052 * v) * sin(tau * u),
            z,
        )

    surface("Heel", shadow, 56, 35, heel, True, 0.006)

    def board(u, v):
        z = 0.968 + 0.652 * v
        return (
            centre(z) + (u - 0.5) * (0.094 - 0.046 * v),
            -0.399 + 0.058 * v + 0.009 * (2 * u - 1) ** 2,
            z,
        )

    surface("Fingerboard", shadow, 28, 45, board, thickness=0.029)
    rod((centre(1.245), -0.30, 1.245), (centre(1.627), -0.301, 1.627), 0.032, shadow, top=0.023)
    scroll = pegbox(centre)
    bpy.context.view_layer.update()
    pivot = Matrix.Translation((centre(1.76), -0.24, 1.76))
    for part in scroll:
        part.matrix_world = (
            pivot @ Matrix.Rotation(-0.40, 4, "Z") @ pivot.inverted() @ part.matrix_world
        )
    box("Bridge", (0.195, -0.391, 0.629), (0.142, 0.085, 0.026), shadow, 0.008)
    rod((0.222, -0.339, 0.16), (0.21, -0.412, 0.479), 0.018, shadow, top=0.047)
    for i in range(4):
        d = (i - 1.5) * 0.016
        cord(
            "Gut",
            [
                (0.21 + d, -0.418, 0.47),
                (0.195 + d, -0.436, 0.629),
                (centre(1.61) + d * 0.65, -0.345, 1.61),
            ],
            0.0014,
            shadow,
        )
    bpy.context.view_layer.update()
    for part in parts:
        part.matrix_world = instrument @ part.matrix_world


def finger_tip(rig, prefix, target):
    """Solve a three-joint finger, keeping the knuckle above the piston."""
    import figlib

    names = [prefix + str(j) for j in (1, 2, 3)]
    joints = [joint(rig, b) for b in names]
    joints.append(rig.matrix_world @ rig.pose.bones[figlib.P + names[-1]].tail)
    lengths = [(b - a).length for a, b in zip(joints, joints[1:])]
    root = joints[0]
    joints[1] = root + Vector((0.034, 0, 0.018))
    joints[2] = target + Vector((0, 0, 0.023))
    for _ in range(10):
        joints[-1] = target
        for i in (2, 1, 0):
            joints[i] = joints[i + 1] + (joints[i] - joints[i + 1]).normalized() * lengths[i]
        joints[0] = root
        for i in range(3):
            joints[i + 1] = joints[i] + (joints[i + 1] - joints[i]).normalized() * lengths[i]
    for i, name in enumerate(names):
        figlib.aim(rig, name, joints[i + 1] - joints[i])
    print(prefix, "tip error", (target - joints[-1]).length)


def trumpet():
    rig = player(6, False)
    import figlib

    figlib.aim(rig, "Spine", (0.08, 0.08, 1))
    mouth = joint(rig, "Head") + Vector((-0.004, -0.125, -0.041))

    def horn(x, y, z):
        return mouth + Vector((x, y, z))

    rod(mouth, horn(0, -0.34, 0), 0.009, shadow)
    rod(mouth, horn(0, -0.023, 0), 0.017, shadow, top=0.009)
    cord(
        "Return",
        [
            horn(0, -0.34 - 0.061 * sin(i * pi / 24), -0.061 + 0.061 * cos(i * pi / 24))
            for i in range(25)
        ]
        + [horn(0, -0.085, -0.122)],
        0.009,
        shadow,
    )
    cord(
        "Crook",
        [horn(0.024, -0.197, -0.122)]
        + [
            horn(0.024, -0.085 + 0.05 * sin(i * pi / 24), -0.072 - 0.05 * cos(i * pi / 24))
            for i in range(25)
        ],
        0.009,
        shadow,
    )
    bell = lathe(
        "Bell",
        horn(0.024, -0.085, -0.022),
        [(0.009 + 0.062 * (i / 40) ** 8, 0.484 * i / 40) for i in range(41)],
        shadow,
    )
    bell.rotation_euler.x = pi / 2
    rod(horn(0.024, -0.541, -0.022), horn(0.024, -0.623, -0.022), 0.015, shadow, top=0.044)
    for i in range(3):
        y = -0.23 - i * 0.027
        rod(horn(0, y, -0.142), horn(0, y, 0.027), 0.012, shadow)
        rod(horn(0, y, 0.018), horn(0, y, 0.043), 0.005, shadow)
        rod(horn(0, y, 0.043), horn(0, y, 0.048), 0.011, shadow)
    # Hook opens toward the valve buttons.
    cord(
        "Finger hook",
        [
            horn(0, -0.311 - 0.011 * cos(a), 0.06 + 0.011 * sin(a))
            for a in [-pi / 2 + j * 0.145 for j in range(31)]
        ],
        0.0027,
        shadow,
    )
    rod(horn(0, -0.311, 0), horn(0, -0.311, 0.049), 0.003, shadow)
    reach(rig, -1, horn(-0.046, -0.272, 0.079), 0, (1, -0.07, 0.138))
    roll_palm(rig, -1, (0, -1, 0))
    for i, finger in enumerate(("Index", "Middle", "Ring", "Pinky")):
        target = horn(0, -0.23 - i * 0.027, 0.044 if i < 3 else 0.05)
        finger_tip(rig, "RightHand" + finger, target)
    for i in (1, 2, 3):
        figlib.aim(rig, "RightHandThumb" + str(i), (0.68, -0.45, -1))
    reach(rig, 1, horn(0.061, -0.258, -0.072), 0, (-0.22, -1, 0.04))
    roll_palm(rig, 1, (0, 0, -1))
    for finger in ("Index", "Middle", "Ring", "Pinky"):
        for i, dy in enumerate((-0.75, 0.1, 1.37), 1):
            figlib.aim(rig, "LeftHand" + finger + str(i), (-1, dy, -0.045))
    for i in (1, 2, 3):
        figlib.aim(rig, "LeftHandThumb" + str(i), (-1, -0.12, 0.19))
