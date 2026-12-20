"""Club furniture and stage equipment. Local floor is zero."""

import bpy
from math import cos, pi, sin, tau
from mathutils import Vector
from gr_kit import (
    attach,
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
        box("Upholstered return", arc(end, 1.052, 0.751), (0.086, 0.202, 0.658), red, 0.037, angle)
        face = end + (0.0145 if end else -0.0145)
        for j in range(15):
            for radius in (0.997, 1.108):
                ball("Tack", arc(face, radius, 0.482 + 0.038 * j), (0.006,) * 3, brass)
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
    surface(
        "Tufts",
        red,
        120,
        60,
        lambda u, v: ((u - 0.5) * 0.431, -0.211 + 0.014 * tuft(2 * u, v), 0.75 + 0.22 * v),
        thickness=-0.026,
    )
    for x in (-0.111, 0.111):
        ball("Button", (x, -0.207, 0.86), (0.013,) * 3, velvet)
    for i in range(21):
        for z in (0.749, 0.971):
            ball("Stud", ((i - 10) * 0.02, -0.297, z), (0.005,) * 3, brass)
    return back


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
    cord(
        "Flex",
        [
            (0, 0.082, 0.756),
            (0.03, 0.19, 0.751),
            (0.034, 0.38, 0.751),
            (0.03, 0.44, 0.744),
            (0.03, 0.475, 0.706),
            (0.04, 0.54, 0.376),
            (0.04, 0.53, 0.01),
        ],
        0.0026,
        dark,
    )


def coupe(x, y, z=0.747):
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
            (0.056, 0.135),
            (0.054, 0.135),
            (0.052, 0.122),
            (0.043, 0.11),
            (0.028, 0.099),
            (0, 0.094),
        ],
        glass,
    )
    ball("Black olive", (x, y, z + 0.108), (0.012, 0.009, 0.01), dark)
    rod((x - 0.012, y, z + 0.1), (x + 0.069, y, z + 0.152), 0.001, wood)


def tumbler(x, y, z=0.747):
    lathe(
        "Lowball",
        (x, y, z),
        [(0, 0), (0.036, 0), (0.039, 0.005), (0.043, 0.091), (0.04, 0.092), (0.036, 0.014), (0, 0.014)],
        glass,
        32,
    )
    for i in range(3):
        box("Ice", (x + 0.01 * cos(i * 3), y, z + 0.028 + i * 0.022), (0.027,) * 3, glass, 0.006, i)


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
    rod((0.19, 0.209, 0.766), (0.309, 0.218, 0.761), 0.003, chrome)
    ball("Spoon", (0.313, 0.218, 0.763), (0.022, 0.011, 0.003), chrome)


def table(vip=False):
    pedestal()
    if vip:
        # Tuck the simulated skirt behind the seated owner's knees. Leave the
        # contact patch flat and ease the tuck away on either side of his lap.
        linen = attach(bpy.data.collections["Linen"].objects[0].copy())
        linen.data = linen.data.copy()
        for vertex in linen.data.vertices:
            x, y, z = vertex.co
            across = min(1, max(0, (x - 0.11) / 0.18))
            depth = min(1, max(0, (0.692 - z) / 0.128))
            vertex.co.x *= 1 - 0.735 * across * depth * depth * (3 - 2 * depth)
        coffee()
        tumbler(-0.28, -0.077)
    else:
        place("Linen", (0, 0, 0))
        lamp()
        setting()


def television():
    box("Cabinet", (0, 0, 0.942), (0.49, 0.255, 0.39), wood, 0.046)
    for y in (-0.098, 0.099):
        cord(
            "Inlay",
            [
                (
                    0.245 * signed(cos(i * tau / 128), 0.22),
                    y,
                    0.942 + 0.195 * signed(sin(i * tau / 128), 0.22),
                )
                for i in range(128)
            ],
            0.002,
            brass,
            True,
        )
    box("Face", (0, 0.124, 0.942), (0.454, 0.024, 0.341), brass, 0.012)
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

    surface("Phosphor", material("ivory", glow=2), 128, 36, tube, True)
    for v, r, m in [(1, 0.011, brass), (0.958, 0.004, dark)]:
        cord("Gasket", [tube(i / 128, v) for i in range(128)], r, m, True)
    for i in range(20):
        box("Vent", (0, -0.132, 0.805 + i * 0.014), (0.39, 0.012, 0.009), wood, 0.003)
    cord(
        "Mains",
        [
            (-0.135, -0.135, 0.82),
            (-0.173, -0.19, 0.751),
            (-0.12, -0.425, 0.75),
            (-0.1, -0.48, 0.68),
            (-0.12, -0.572, 0.404),
            (-0.14, -0.583, 0.018),
            (-0.16, -0.575, 0.004),
            (-0.31, -0.511, 0.004),
            (-0.58, -0.263, 0.004),
            (-0.78, -0.047, 0.004),
            (-0.81, 0.38, 0.004),
            (-0.83, 0.817, 0.004),
        ],
        0.004,
        dark,
    )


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
    cord(
        "Yoke",
        [
            (-0.083, 0, 1.493),
            (-0.083, 0, 1.366),
            (-0.08, 0, 1.356),
            (-0.069, 0, 1.35),
            (0.069, 0, 1.35),
            (0.08, 0, 1.356),
            (0.083, 0, 1.366),
            (0.083, 0, 1.493),
        ],
        0.009,
        chrome,
    )
    for s in (-1, 1):
        rod((s * 0.06, 0, 1.49), (s * 0.095, 0, 1.49), 0.013, chrome)
        rod((s * 0.093, 0, 1.49), (s * 0.1, 0, 1.49), 0.019, chrome)
        box("Wing", (s * 0.1, 0, 1.49), (0.005, 0.008, 0.032), dark, 0.002)
    box("Capsule", (0, 0, 1.49), (0.124, 0.098, 0.198), dark, 0.043).modifiers[0].segments = 10
    for i in range(-22, 23):
        x = i * 0.0023
        y = 0.049 - max(0, abs(x) - 0.021) ** 2 * 14
        rod((x, -y, 1.423), (x, -y, 1.557), 0.00046, chrome)
    for i in range(-28, 29):
        z = 1.49 + i * 0.0021
        cord(
            "Weft",
            [
                (x, -0.0493 + max(0, abs(x) - 0.021) ** 2 * 14, z)
                for x in [j * 0.003 for j in range(-17, 18)]
            ],
            0.00034,
            chrome,
        )
    for i in range(-6, 7):
        z = 1.49 + i * 0.013
        f = 1 - 0.1 * (i / 6) ** 6
        cord(
            "Cast rib",
            [
                (0.065 * f * signed(cos(a), 0.65), 0.055 * f * signed(sin(a), 0.65), z)
                for a in [tau * j / 80 for j in range(80)]
            ],
            0.004,
            chrome,
            True,
        )
    for s in (-1, 1):
        ball("Crown", (0, 0, 1.49 + s * 0.077), (0.061, 0.051, 0.028), chrome)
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


from gr_people import player, reach, joint


def vibes():
    rig = player(8, False)
    for row, y in enumerate((-0.43, -0.66)):
        z = 0.885 + row * 0.045
        for offset in (-0.068, 0.068):
            rod((-0.588, y + offset, z), (0.588, y + offset, z), 0.004, shadow, "Cord")
        for i in range(24):
            x = (i - 11.5) * 0.047
            if row and i % 7 in (2, 6):
                continue
            length = 0.56 - 0.015 * i
            box("Key", (x, y, z), (0.044, 0.245 - 0.004 * i, 0.016), shadow, 0.003)
            lathe(
                "Resonator",
                (x, y, z - 0.035),
                [
                    (0, -length),
                    (0.02, -length),
                    (0.02, 0),
                    (0.018, 0),
                    (0.018, -length + 0.004),
                    (0, -length + 0.004),
                ],
                shadow,
                20,
            )
        box("Rail", (0, y, 0.827), (1.22, 0.055, 0.048), shadow, 0.008)
    for s in (-1, 1):
        box("Cheek", (s * 0.589, -0.55, 0.855), (0.042, 0.49, 0.123), shadow, 0.008)
        for y in (-0.36, -0.74):
            x = s * 0.565
            rod((x, y, 0.07), (x, y, 0.82), 0.016, shadow)
            rod((x - 0.015, y, 0.046), (x + 0.015, y, 0.046), 0.046, shadow, "Caster")
        palm = reach(rig, s, (s * 0.243, -0.355, 1.06), 40)
        tip = Vector((s * 0.127, -0.62, 0.965))
        rod(palm - (tip - palm) * 0.22, tip, 0.006, shadow)
        ball("Yarn", tip, (0.026,) * 3, shadow)
    rod((-0.565, -0.36, 0.19), (0.565, -0.36, 0.19), 0.014, shadow)
    rod((0, -0.37, 0.06), (0, -0.37, 0.83), 0.008, shadow)
    box("Pedal", (0, -0.3, 0.052), (0.19, 0.19, 0.018), shadow, 0.007)


def percussion(kit=False):
    # Use the vendored drum and tripod geometry in a player-local frame.
    import gb
    import lib

    lib.gb = gb
    import stage_props as stage

    rig = player(36 if kit else 45, True)
    builder = stage.Props(
        dict.fromkeys(("black", "shell", "head", "chrome", "hw", "rubber", "bronze"), shadow)
    )
    builder.tripod(0, 0, 0, 0.44, 0.17)
    builder.cyl((0, 0, 0.46), 0.155, 0.055, "black")
    if kit:
        for x in (-0.09, 0.35):
            builder.rod((x, -0.695, 0.173), (x, -0.577, 0.01), 0.009, "hw")
        stage.drum(builder, (0.13, -0.738, 0.24), 0.238, 0.315, (0, 1, 0))
        stage.drum(builder, (-0.16, -0.49, 0.654), 0.163, 0.126, (0, 0, 1))
        builder.tripod(-0.16, -0.49, 0, 0.6, 0.18)
        for x, z, r in ((-0.38, 0.936, 0.136), (0.38, 1.053, 0.214)):
            builder.tripod(x, -0.55, 0, z + 0.045, 0.17)
            stage.cymbal(builder, (x, -0.55, z), r, tilt=0.12)
            if x < 0:
                stage.cymbal(builder, (x, -0.55, z - 0.027), r, tilt=0.12)
    else:
        builder.tripod(0, -0.485, 0, 0.76, 0.2)
        builder.rod((-0.14, -0.485, 0.74), (0.14, -0.485, 0.74), 0.02, "hw")
    for s in (-1, 1):
        if kit:
            palm = reach(rig, s, (s * 0.235, -0.397, 0.878), 42)
            tip = Vector((-0.065 if s > 0 else -0.218, -0.513, 0.727))
            neck = palm + 0.58 * (tip - palm)
            rod(palm - 0.2 * (tip - palm), neck, 0.009, shadow)
            for j in range(-13, 14):
                rod(neck, tip + Vector((j * 0.003, 0, 0)), 0.0006, shadow)
        else:
            stage.drum(builder, (s * 0.125, -0.485, 0.728), 0.1 + s * 0.013, 0.2, (0, 0, 1))
            reach(rig, s, (s * 0.123, -0.464, 0.861), 4)
    attach(bpy.data.objects.new("Traps" if kit else "Bongos", builder.to_mesh("Hardware")))


def bass():
    rig = player(18, False)
    # Width stations through the lower bout, waist and shoulders.
    widths = [
        (0.02, 0.16),
        (0.18, 0.186),
        (0.293, 0.277),
        (0.314, 0.396),
        (0.291, 0.526),
        (0.237, 0.601),
        (0.243, 0.634),
        (0.186, 0.669),
        (0.163, 0.74),
        (0.171, 0.817),
        (0.214, 0.863),
        (0.201, 0.892),
        (0.25, 0.966),
        (0.236, 1.086),
        (0.154, 1.19),
        (0.046, 1.257),
    ]
    path = []
    for s in (1, -1):
        for w, z in widths[::s]:
            path.append((s * w + 0.136 * z, z))
    body = solid("Bouts", (-0.106, -0.402, 0), path, 0.19, shadow, 0.022)
    body.rotation_euler.x = pi / 2
    for s in (-1, 1):
        # Closed cutter follows the reverse curves of the soundhole.
        outline = [
            (s * (0.139 + 0.03 * sin(7 * t - 3.5)) + 0.016 * (t - 0.5) + d, 0.528 + 0.223 * t)
            for d in (0.007, -0.007)
            for t in [i / 32 for i in (range(33) if d > 0 else range(32, -1, -1))]
        ]
        cutter = solid("Soundhole", (0, -0.4, 0), outline, 0.31, shadow)
        cutter.rotation_euler.x = pi / 2
        cutter.hide_render = True
        mod = body.modifiers.new("F cut", "BOOLEAN")
        mod.object = cutter
        mod.operation = "DIFFERENCE"
    rod((-0.1, -0.39, 0), (-0.08, -0.39, 0.23), 0.009, shadow)
    rod((0.045, -0.439, 1.1), (0.168, -0.439, 1.967), 0.037, shadow)
    rod((0.011, -0.502, 0.904), (0.168, -0.473, 1.954), 0.038, shadow, top=0.022)
    ball("Scroll", (0.171, -0.44, 1.97), (0.043, 0.048, 0.056), shadow)
    box("Bridge", (-0.019, -0.525, 0.636), (0.152, 0.075, 0.025), shadow, 0.006)
    rod((-0.081, -0.515, 0.211), (-0.036, -0.54, 0.475), 0.022, shadow, top=0.05)
    for i in range(4):
        x = (i - 1.5) * 0.016
        cord(
            "String",
            [(x - 0.036, -0.55, 0.462), (x - 0.019, -0.566, 0.636), (x + 0.15, -0.495, 1.88)],
            0.0017,
            shadow,
        )
        s = (-1) ** i
        z = 1.787 + 0.043 * i
        rod((0.14, -0.44, z), (0.146 + s * 0.071, -0.44, z), 0.007, shadow)
        ball("Key", (0.146 + s * 0.071, -0.44, z), (0.015, 0.012, 0.022), shadow)
    reach(rig, 1, (0.113, -0.487, 1.529), 32, (-1, -0.3, 0))
    palm = reach(rig, -1, (-0.274, -0.477, 1.102), 36)
    rod(palm, (0.397, -0.636, 0.892), 0.006, shadow)
    cord("Hair", [palm, (-0.202, -0.54, 1.047), (0.397, -0.636, 0.892)], 0.003, shadow)


def trumpet():
    rig = player(6, False)
    mouth = joint(rig, "Head") + Vector((0, -0.139, 0.004))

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
        [(0.009 + 0.062 * (i / 40) ** 8, 0.428 * i / 40) for i in range(41)],
        shadow,
    )
    bell.rotation_euler.x = pi / 2
    rod(horn(0.024, -0.476, -0.022), horn(0.024, -0.576, -0.022), 0.015, shadow, top=0.044)
    for i in range(3):
        y = -0.192 - i * 0.028
        rod(horn(0, y, -0.142), horn(0, y, 0.018), 0.012, shadow)
        rod(horn(0, y, 0.018), horn(0, y, 0.043), 0.005, shadow)
        rod(horn(0, y, 0.043), horn(0, y, 0.048), 0.011, shadow)
    reach(rig, -1, horn(-0.036, -0.22, 0.037), 27, (1, -0.2, 0))
    reach(rig, 1, horn(0.043, -0.235, -0.08), 32, (-1, -0.3, 0))
