"""Stage cloth, fly hardware and deck."""

from math import cos, pi, sin, tau, exp
from mathutils import Vector
from gr_kit import (
    ball,
    box,
    brass,
    carpet,
    cord,
    dark,
    finish,
    fringe,
    lathe,
    ring,
    rng,
    rod,
    roundel,
    screw,
    silk,
    solid,
    surface,
    velvet,
    wood,
)


def drape(x, y, width, bottom, count, m):
    phase = rng.uniform(0, tau)

    def fold(u, v):
        a = tau * u * count
        t = 1 - v
        p = (
            a
            + 0.53 * sin(0.39 * a + phase)
            + 0.35 * cos(0.147 * a)
            + t * (1.19 * sin(0.19 * a + phase) + 0.32 * sin(7 * v + 0.34 * a))
        )
        d = 0.068 + 0.064 * t + 0.028 * cos(0.37 * a)
        pleat = sin(p) + 0.25 * sin(2 * p + 0.6) + 0.12 * sin(3 * p + phase) + v**7 * 0.33 * sin(4 * p)
        breakage = exp(-v * 27)
        # Cloth outside the riser continues to the house floor.
        hem = bottom * min(1, max(0, (2.96 - abs(x + width * (u - 0.5))) / 0.19))
        return (
            x + width * (u - 0.5) + 0.02 * sin(p) * v**5,
            y + d * pleat - 0.039 * breakage * (1 + 0.5 * sin(p)),
            hem + (4.39 - hem) * v + 0.018 * breakage * (1 + sin(0.69 * a)),
        )

    surface("Pinch pleats", m, count * 36, 92, fold, thickness=0.006)
    rod((x - width / 2, y, 4.435), (x + width / 2, y, 4.435), 0.024, brass)
    for i in range(count):
        p = fold((i + 0.5) / count, 1)
        ring((p[0], y, 4.43), 0.047, 0.007, brass).rotation_euler.y = pi / 2
        rod((p[0], y, 4.39), p, 0.009, brass)
    for height in (0.023, 0.132):
        line = [
            Vector(fold(i / (count * 24), height / (4.39 - bottom)))
            + Vector((0, -0.066 if height > 0.04 else -0.011, 0))
            for i in range(count * 24 + 1)
        ]
        if height > 0.04:
            fringe(line, 0.126)
        else:
            cord("Weighted seam", line, 0.009, m)


def wings():
    for s in (-1, 1):
        drape(4.89 * s, 3.64, 3.98, 0, 12, velvet)
        for j in range(3):
            x = s * (2.94 + j * 0.115)
            y = 3.47 - j * 0.07
            box("Gesso", (x, y, 2.21), (0.116, 0.17, 4.42), brass, 0.027)
            for k in range(-2, 3):
                roundel("Flute", (x + k * 0.018, y - 0.084, 2.17), 0.008, 3.8, brass, 0.004)
            for z in (0.16, 0.24, 3.68, 3.79, 4.04):
                box("Impost", (x, y, z), (0.149, 0.221, 0.074), brass, 0.014)


def valance():
    for i in range(7):
        x = (i - 3) * 0.935
        drop = 0.275 + 0.046 * cos(i * 2)

        def swag(u, v):
            sag = sin(pi * u) ** 0.8
            return (
                x + (u - 0.5) * 0.965,
                3.37 - 0.102 * sag + 0.044 * sin(31 * v + 1.8 * sag) + 0.016 * sin(34 * u + i),
                3.978 + 0.49 * v - drop * sag * (1 - v),
            )

        surface("Swag", velvet, 100, 64, swag, thickness=0.006)
        path = [Vector(swag(j / 56, 0)) + Vector((0, -0.029, 0)) for j in range(57)]
        fringe(path, 0.081)
        cord("Rope", [(p.x, p.y - 0.015, p.z + 0.045) for p in path], 0.012, brass)
        for p in path[:1] + path[-1:]:
            lathe(
                "Tassel",
                p,
                [
                    (0.044, -0.235),
                    (0.032, -0.129),
                    (0.016, -0.096),
                    (0.03, -0.08),
                    (0.032, -0.05),
                    (0.012, -0.036),
                    (0.014, 0.02),
                ],
                brass,
            )
    for j in range(-10, 11):
        a = j * 0.123
        length = 0.75 - 0.031 * abs(j) - 0.13 * (j % 2)
        ray = solid(
            "Ray",
            (0, 3.09, 3.66),
            [
                (-0.009, 0.112),
                (0.009, 0.112),
                (0.026, length * 0.85),
                (0, length),
                (-0.026, length * 0.85),
            ],
            0.039,
            brass,
            0.005,
        )
        ray.rotation_euler = (pi / 2, a, 0)
    ball("Boss", (0, 3.053, 3.66), (0.184, 0.053, 0.184), brass)
    for r in (0.113, 0.166, 0.19):
        ring((0, 3.025, 3.66), r, 0.009, brass).rotation_euler.x = pi / 2
    for i in range(24):
        ball(
            "Pearl",
            (0.14 * cos(i * pi / 12), 3.013, 3.66 + 0.14 * sin(i * pi / 12)),
            (0.012,) * 3,
            brass,
        )


def deck():
    def front(x):
        return 2.48 + 0.52 * (x / 2.85) ** 2

    edge = [(x, front(x)) for x in [2.85 * i / 60 for i in range(-60, 61)]] + [
        (2.85, 5.8),
        (-2.85, 5.8),
    ]
    solid("Apron", (0, 0, 0.208), edge, 0.416, velvet, 0.013)
    for h in (0.059, 0.387, 0.428):
        cord("Nosing", [(x, y, h) for x, y in edge[:-2]], 0.019, brass)
    oak = finish("walnut", 8, 0.29, 0, (17, 0.68, 4))
    for i in range(38):
        x = -2.775 + i * 0.15
        begin = front(x)
        seam = begin + rng.uniform(1.2, 2.25)
        for a, b in ((begin, seam), (seam, 5.8)):
            plank = box("Board", (x, (a + b) / 2, 0.433), (0.148, b - a - 0.002, 0.034), oak, 0.002)
            plank.rotation_euler.z = pi if i % 2 else 0
            for y in (a + 0.028, b - 0.028):
                for dx in (-0.043, 0.043):
                    screw((x + dx, y, 0.45), dark)
    box("Riser", (0, 4.92, 0.535), (5.52, 1.45, 0.17), wood, 0.02)
    box("Runner", (0, 4.92, 0.62), (5.52, 1.45, 0.02), carpet, 0.007)
    box("Lip", (0, 4.188, 0.603), (5.5, 0.03, 0.031), brass, 0.009)
    for i in range(-12, 13):
        x = i * 0.22
        y = front(x) - 0.043
        roundel("Socket", (x, y, 0.41), 0.043, 0.063, brass, 0.009)
        ball("Lamp", (x, y + 0.005, 0.475), (0.034,) * 3, silk)
        surface(
            "Reflector",
            brass,
            24,
            12,
            lambda u, v: (
                x + 0.052 * cos(pi * u) * cos(v * 1.43),
                y - 0.052 * sin(pi * u) * 1.0 * cos(v * 1.43),
                0.443 + 0.047 * sin(v * 1.43),
            ),
            thickness=0.004,
        )
    for s in (-1, 1):
        box("Frame", (-1.53 + s * 0.41, 3.43, 0.452), (0.019, 0.84, 0.004), brass, 0.001)
        box("Frame", (-1.53, 3.43 + s * 0.41, 0.452), (0.84, 0.019, 0.004), brass, 0.001)
        box("Hinge", (-1.53 + s * 0.274, 3.84, 0.455), (0.106, 0.067, 0.008), brass, 0.003)
        rod((-1.59 + s * 0.274, 3.84, 0.463), (-1.47 + s * 0.274, 3.84, 0.463), 0.007, brass)
        for dx in (-0.035, 0.035):
            for dy in (-0.021, 0.021):
                screw((-1.53 + s * 0.274 + dx, 3.84 + dy, 0.46), brass)
    box("Recess", (-1.53, 3.092, 0.451), (0.103, 0.102, 0.003), dark, 0.001)
    rod((-1.549, 3.133, 0.459), (-1.511, 3.133, 0.459), 0.009, brass)
    ring((-1.53, 3.092, 0.457), 0.041, 0.005, brass)
    for x in (-0.15, 0.34, 0.72):
        box(
            "Gaffer",
            (x, 3.33 + 0.102 * sin((x + 0.24) / 0.011 * 0.13), 0.459),
            (0.043, 0.124, 0.003),
            dark,
            0.001,
        )
