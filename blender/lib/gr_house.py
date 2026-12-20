"""Wall bays face local -Y."""

from math import cos, pi, sin, tau
from gr_kit import (
    ball,
    box,
    brass,
    chrome,
    cord,
    finish,
    glass,
    lathe,
    material,
    ring,
    rod,
    silk,
    surface,
    tuft,
    velvet,
    wood,
)
from gr_props import coupe, tumbler


def frame(x, z, w, h, y, r, m):
    for s in (-1, 1):
        box("Stile", (x + s * w / 2, y, z), (r, r, h + r), m, 0.22 * r)
        box("Rail", (x, y, z + s * h / 2), (w, r, r), m, 0.22 * r)


def bay():
    blue = finish("midnight", 130, 0.63, 0, (1, 1, 3), 0.18)
    surface(
        "Quilt",
        blue,
        152,
        232,
        lambda u, v: (1.56 * (u - 0.5), -0.047 - 0.031 * tuft(4 * u, 6 * v), 1.069 + 2.23 * v),
        thickness=0.025,
    )
    for z, w, h in ((2.19, 1.56, 2.23), (0.56, 1.56, 0.443), (3.796, 1.56, 0.29)):
        for d, r, m in ((0, 0.024, brass), (0.06, 0.058, wood), (0.14, 0.014, brass)):
            frame(0, z, w + d, h + d, -0.066, r, m)
    for z, r, m in (
        (0.112, 0.214, wood),
        (0.232, 0.028, brass),
        (0.904, 0.09, wood),
        (0.96, 0.024, brass),
        (4.03, 0.12, wood),
    ):
        box("Dado", (0, -0.047, z), (2, 0.098, r), m, 0.012)


def sconce():
    box("Plate", (0, 0, 0), (0.147, 0.043, 0.51), brass, 0.021)
    cord(
        "Scroll",
        [
            (0, -0.019, -0.173),
            (0, -0.09, -0.216),
            (0, -0.15, -0.202),
            (0, -0.172, -0.156),
            (0, -0.172, -0.11),
        ],
        0.019,
        brass,
    )
    lathe(
        "Socket",
        (0, -0.172, -0.3),
        [(0, 0), (0.02, 0.027), (0.029, 0.114), (0.052, 0.123), (0.073, 0.16), (0.071, 0.188)],
        brass,
    )
    ball("Opal", (0, -0.172, 0.038), (0.113, 0.113, 0.193), material("key", glow=3))
    for z in (0.023, 0.053):
        ring((0, -0.172, z), 0.113, 0.004, brass)


def door():
    frame(0, 1.236, 1.727, 2.472, -0.013, 0.092, wood)
    for s in (-1, 1):
        x = 0.409 * s
        box("Leaf", (x, 0, 1.22), (0.816, 0.084, 2.44), wood, 0.013)
        for z, h in ((0.51, 0.69), (1.63, 1.18)):
            frame(x, z, 0.621, h, -0.05, 0.032, brass)
            frame(x, z, 0.548, h - 0.08, -0.057, 0.047, wood)
        rod((x, -0.047, 1.78), (x, -0.07, 1.78), 0.179, finish("midnight", 44, 0.24))
        ring((x, -0.074, 1.78), 0.187, 0.018, brass).rotation_euler.x = pi / 2
        box("Push", (0.097 * s, -0.084, 1.12), (0.111, 0.016, 0.396), brass, 0.007)
        box("Closer", (x, -0.088, 2.365), (0.32, 0.078, 0.086), brass, 0.013)
        cord(
            "Arm",
            [(x, -0.117, 2.397), (x - 0.19 * s, -0.241, 2.421), (x - 0.3 * s, -0.08, 2.471)],
            0.009,
            brass,
        )


def window():
    frame(0, 2.185, 3.82, 2.626, 0, 0.133, wood)
    frame(0, 2.185, 3.69, 2.51, -0.063, 0.037, brass)
    box("Sill", (0, -0.11, 0.864), (4, 0.297, 0.081), wood, 0.017)
    for x in (-1.148, 1.148):
        box("Mullion", (x, 0, 2.2), (0.065, 0.107, 2.62), wood, 0.01)
        box("Catch", (x, -0.069, 1.124), (0.042, 0.033, 0.132), brass, 0.009)
        rod((x, -0.097, 1.139), (x + 0.089, -0.097, 1.139), 0.012, brass)
    for s in (-1, 1):

        def curtain(u, v):
            width = 0.215 + 1.54 * abs(v - 0.32) ** 2
            return (
                s * (1.94 - width * u),
                -0.212 + 0.054 * sin(33 * u + 3 * v) - 0.11 * u,
                0.695 + 2.86 * v,
            )

        surface("Looped velvet", velvet, 144, 64, curtain, thickness=0.007)
        lathe(
            "Knot",
            (s * 1.761, -0.363, 1.569),
            [(0.049, -0.248), (0.023, -0.097), (0.039, -0.06), (0.012, 0)],
            brass,
        )
        cord(
            "Tie",
            [
                (s * 1.951, -0.22, 1.686),
                (s * 1.846, -0.382, 1.569),
                (s * 1.73, -0.379, 1.57),
                (s * 1.695, -0.233, 1.603),
            ],
            0.021,
            brass,
        )


def bar():
    box("Counter", (0, 0, 0.506), (2.43, 0.561, 1.012), wood, 0.038)
    box("Slab", (0, 0, 1.035), (2.52, 0.664, 0.068), wood, 0.023)
    for i in range(5):
        x = (i - 2) * 0.47
        frame(x, 0.538, 0.411, 0.765, -0.294, 0.023, brass)
        box("Pad", (x, -0.292, 0.538), (0.363, 0.037, 0.722), velvet, 0.017)
        rod((x, -0.27, 0.187), (x, -0.449, 0.187), 0.017, brass)
    rod((-1.191, -0.45, 0.187), (1.191, -0.45, 0.187), 0.027, brass)
    for z in (1.48, 1.9, 2.32):
        box("Shelf", (0, 0.173, z), (2.411, 0.25, 0.047), wood, 0.011)
        rod((-1.19, 0.047, z), (1.19, 0.047, z), 0.013, brass)
        for i in range(14):
            (tumbler if z == 1.9 else coupe)((i - 6.5) * 0.158, 0.168, z + 0.024)
    for x in (-1.14, 1.14):
        box("Bracket", (x, 0.241, 1.776), (0.055, 0.077, 1.5), brass, 0.009)
    lathe(
        "Pail",
        (0.64, -0.108, 1.069),
        [(0, 0), (0.086, 0), (0.114, 0.218), (0.108, 0.22), (0.078, 0.013), (0, 0.013)],
        chrome,
    )
    ring((0.64, -0.108, 1.252), 0.117, 0.005, brass).rotation_euler.x = pi / 2
    for i in range(9):
        box(
            "Ice",
            (0.64 + 0.067 * cos(i * 2.4), -0.108 + 0.067 * sin(i * 2.4), 1.268 + 0.015 * sin(i)),
            (0.048,) * 3,
            glass,
            0.009,
            i,
        )


def ceiling():
    navy = finish("midnight", 53)
    box("Plaster", (0, 0, 4.56), (14, 12, 0.12), navy)
    for i in range(-3, 4):
        for j in range(-3, 3):
            x, y = i * 2, j * 2 + 1
            for w, h, r, m in (
                (1.98, 4.432, 0.13, navy),
                (1.799, 4.454, 0.058, brass),
                (1.71, 4.47, 0.043, navy),
            ):
                for s in (-1, 1):
                    box("Cornice", (x + s * w / 2, y, h), (r, w + r, r), m, 0.012)
                    box("Return", (x, y + s * w / 2, h), (w, r, r), m, 0.012)
            if (i + j) % 3 == 0:
                ring((x, y, 4.466), 0.088, 0.014, brass)
                ball("Downlight", (x, y, 4.474), (0.083, 0.083, 0.019), silk)
    for i in range(26):
        a = tau * i / 26
        ball(
            "Petal", (0.272 * cos(a), -0.99 + 0.272 * sin(a), 4.456), (0.182, 0.048, 0.047), brass
        ).rotation_euler.z = a
    ball("Centre", (0, -0.99, 4.44), (0.129, 0.129, 0.039), silk)
    for r in (0.14, 0.46, 0.509):
        ring((0, -0.99, 4.445), r, 0.019, brass)
    for s in (-1, 1):
        for x, z, w in ((6.74, 4.23, 0.42), (6.64, 4.3, 0.21), (6.57, 4.367, 0.085)):
            box("Cove", (s * x, 0, z), (w, 12, 0.082), navy, 0.022)
        box("Strip", (s * 6.516, 0, 4.378), (0.018, 12, 0.021), silk, 0.007)
