"""The clerk and his props. Workshop dimensions in mm. Front is -Y."""

from math import sin, cos, pi, tau, exp, sqrt, atan2
from random import Random
import bpy
from mathutils import Matrix, Vector as V
import gr_kit as g
from gr_kit import box, ball, cord, ring, lathe, rod, surface, roundel, solid, Shader
import sr_kit as k

LIB = g.library.with_name("puppet.blend")
ZERO = (0, 0, 0)
SIDES = (-1, 1)
rng = Random(g.seed)


def finish(name, lo, hi, scale=0.25, grain=(1, 1, 1), rough=0.4, metal=0, height=0.09, nap=0):
    m = g.finish("cream", scale, rough, metal, grain, nap)
    m.name = name
    n = m.node_tree.nodes
    n["Bump"].inputs["Distance"].default_value = height * 0.001
    for e, c, a in zip(n["Color Ramp"].color_ramp.elements, (lo, hi), (0.28, 0.73)):
        e.color = k.lin(c)
        e.position = a
    return m


def materials():
    global lime, skin, hair, cut, tea, white, ink, lip, brass, steel, line, wool, seam
    global leather, shoe, linen, silk, walnut, worn, glass, oak, repair
    lime = finish("Oil and beeswax", "#9d5022", "#f0bb6b", 0.087, (11, 10, 1), 0.32, height=0.066)
    skin = paint()
    hair = finish("Chestnut lacquer", "#34130e", "#864124", 0.15, (7, 3, 2), 0.27)
    cut = finish("Gouge", "#2b100b", "#4c2115", 0.4, rough=0.31)
    tea = finish("Sepia", "#462315", "#8a4623", 0.43)
    white = finish("Bone white", "#e3c894", "#fff5dc", 0.38, height=0.03)
    ink = finish("Indian ink", "#110a12", "#261615", 0.2, rough=0.24, height=0.018)
    lip = finish("Carmine", "#7b2020", "#b7442b", 0.24)
    brass = finish("Handled brass", "#72401c", "#e8b86d", 0.65, (1, 1, 4), 0.28, 0.74, 0.062)
    steel = finish("Blued steel", "#28212a", "#85797a", 0.32, (1, 2, 6), 0.32, 0.72)
    line = finish("Linen cord", "#2d1813", "#754b31", 1, rough=0.49)
    wool = finish("Pepper and salt", "#292732", "#949397", 1.49, (1.4, 1, 1.7), 0.72, nap=0.27)
    g.weave(wool, 0.66, 0.000096)
    seam = finish("Piped wool", "#3a3336", "#645861", 1.3, rough=0.67, nap=0.23)
    repair = finish("Mending yarn", "#8c7d69", "#ccba9e", 1.6, rough=0.75, nap=0.25)
    linen = finish("Poplin", "#e4c99e", "#fff3db", 1, rough=0.57)
    g.weave(linen, 0.49, 0.00005)
    silk = finish("Twill", "#171729", "#49476c", 1, (1, 1, 2), 0.39, nap=0.15)
    leather = finish("Horsehide", "#291312", "#74351d", 0.87, rough=0.33)
    shoe = finish("Dubbin", "#170e15", "#462525", 1, rough=0.25)
    walnut = finish("French polish", "#341410", "#944922", 0.024, (1, 14, 8), 0.345)
    worn = finish("Rubbed edges", "#743512", "#db863d", 0.056, (1, 9, 11), 0.36)
    glass = g.crystal(1.505, (1, 0.994, 0.99), 0.033)
    oak = finish("Honey oak", "#934b22", "#e9a54f", 0.051, (1, 10, 14), 0.335)


def paint():
    m = finish("Old distemper", "#dfa76a", "#f6c883", 0.076, (11, 11, 1), 0.39, height=0.038)
    sh = Shader(m)
    n = sh.tree.nodes
    bs = n["Principled BSDF"]
    pos = sh.node("TexCoord").outputs["Object"]

    def colouring(base, factor, colour):
        mix = sh.node("MixRGB")
        for i, value in enumerate((factor, base, k.lin(colour))):
            sh.set(mix.inputs[i], value)
        return mix.outputs[0]

    color = n["Color Ramp"].outputs[0]
    for s in SIDES:
        blush = sh.distance(pos, (s * 29, -40, 49))
        color = colouring(color, sh.fade(sh.math("MULTIPLY", blush, 0.049)), "#d45331")
    noise = n["Noise Texture"].outputs[0]
    for p, r in [((0, -51, 11), 8), ((0, -64, 45), 6.8)]:
        d = sh.math("ADD", sh.math("MULTIPLY", sh.distance(pos, p), 1 / r), noise)
        color = colouring(color, sh.math("LESS_THAN", d, 1.16), "#bb7039")
    jitter = sh.node("TexNoise")
    sh.set(jitter.inputs[0], pos)
    sh.set(jitter.inputs["Scale"], 0.32)
    warp = sh.node("VectorMath", operation="ADD")
    sh.set(warp.inputs[0], pos)
    sh.set(warp.inputs[1], jitter.outputs[1])
    v = sh.node("TexVoronoi", feature="DISTANCE_TO_EDGE")
    sh.set(v.inputs[0], warp.outputs[0])
    sh.set(v.inputs["Scale"], 0.208)
    crack = sh.math(
        "MULTIPLY",
        sh.math("LESS_THAN", v.outputs[0], 0.008),
        sh.math("MAXIMUM", 0, sh.math("SUBTRACT", sh.math("MULTIPLY", jitter.outputs[0], 2), 0.84)),
    )
    sh.set(bs.inputs[0], colouring(color, crack, "#70351b"))
    sh.set(n["Bump"].inputs["Height"], sh.math("SUBTRACT", noise, crack))
    bs.inputs["Coat Weight"].default_value = 0.17
    bs.inputs["Coat Roughness"].default_value = 0.32
    return m


def profile(rows, z):
    """Cubic Hermite, spacing measured along the spindle."""
    i = 0
    while i < len(rows) - 2 and rows[i + 1][0] < z:
        i += 1
    a, b, c, d = [rows[j] for j in (max(i - 1, 0), i, i + 1, min(len(rows) - 1, i + 2))]
    h = c[0] - b[0]
    t = max(0, min(1, (z - b[0]) / h))
    return [
        b[j]
        + (c[j] - b[j]) * t * t * (3 - 2 * t)
        + h
        * t
        * (1 - t)
        * ((1 - t) * (c[j] - a[j]) / (c[0] - a[0]) - t * (d[j] - b[j]) / (d[0] - b[0]))
        for j in range(1, len(b))
    ]


def oval(name, loc, r, m):
    o = ball(name, loc, r, m)
    o.modifiers.new("Polish", "SUBSURF").render_levels = 2
    return o


def linework(name, fn, r, m, steps=40, taper=False):
    o = cord(name, [fn(i / steps) for i in range(steps + 1)], r, m)
    if taper:
        for i, p in enumerate(o.data.splines[0].points):
            p.radius = 0.08 + 0.92 * sin(pi * i / steps) ** 0.56
    return o


def eyelet(p, r=3.2):
    x, y, z = p
    rod((x, y, z - 10), (x, y, z - r), 0.89, steel, "Eye shank")
    ring(p, r, 0.91, brass).rotation_euler.x = pi / 2
    roundel("Bush", (x, y, z - 4.9), 2.4, 0.95, steel, 0.24)


HEAD = [
    (0, 1, 1, -17),
    (2, 17, 15, -21),
    (7, 28, 28, -19),
    (15, 37, 37, -14),
    (27, 44, 44, -9),
    (44, 49, 49, -5),
    (61, 51, 51, -1),
    (84, 52, 52, 1),
    (99, 48, 48, 1),
    (111, 40, 40, 2),
    (122, 23, 24, 3),
    (126, 0.2, 0.2, 2),
]


def front(x, z):
    rx, ry, cy = profile(HEAD, z)
    return cy - ry * sqrt(max(0, 1 - (x / rx) ** 2))


def face():
    def skull(u, v):
        z = v * 126
        x, y, c = profile(HEAD, z)
        return x * sin(tau * u), c - y * cos(tau * u), z

    surface("Limewood head", skin, 192, 132, skull, True)

    # Raised, round-ended brush strokes on the actual turned surface.
    def brush(name, x, z, w, h, m, lift):
        def pt(u, v):
            a = tau * u
            px = x + v * w * cos(a)
            pz = z + v * h * sin(a)
            return px, front(px, pz) - lift - 0.28 * (1 - v * v), pz

        surface(name, m, 84, 12, pt, True)

    for s in SIDES:
        oval("Ear", (s * 50, 0, 54), (9, 7.3, 14.5), lime)
        oval("Concha", (s * 52, -5.3, 54), (5, 2.8, 9.9), tea)
        oval("Carved ear", (s * 51, -6.7, 53), (4, 2.6, 8), lime)

        def lid(t, upper):
            x = s * (21 + 12 * t)
            z = 60 + 0.75 * t + (7.6 if upper else -5.4) * (1 - t * t) ** 0.84
            return x, front(x, z) - 0.65, z

        def sclera(u, v):
            x, _, z = lid(2 * u - 1, False)
            z += (lid(2 * u - 1, True)[2] - z) * v
            return x, front(x, z) - 0.28, z

        surface("Ivory enamel", white, 62, 16, sclera)
        x = s * 20
        brush("Iris", x, 60.9, 6.7, 6.6, tea, 0.48)
        brush("Pupil", x, 60.7, 4.95, 5.5, ink, 0.61)
        brush("Painted light", x - 1.75, 63.35, 1.47, 1.39, white, 0.82)
        linework("Upper lid", lambda t: lid(2 * t - 1, True), 1.07, cut, taper=True)
        linework("Lower lid", lambda t: lid(2 * t - 1, False), 0.43, tea, taper=True)

        def brow(t):
            x = s * (9 + 25 * t)
            z = 78 - 4 * t + 3.3 * sin(pi * t) + (0.9 if s < 0 else 0)
            return x, front(x, z) - 0.61, z

        linework("Painted brow", brow, 1.82, hair, taper=True)

    def nose(u, v):
        z = 37 + 32 * v
        w, h = profile(
            [(37, 1, 1), (40, 6.2, 7.4), (45, 7.7, 11), (50, 6, 9), (60, 4.5, 2), (69, 2, 0)], z
        )
        x = w * (2 * u - 1)
        return x, front(x, z) - h * sin(pi * u) ** 0.52 + 0.12, z

    surface("Snub nose", skin, 56, 54, nose)
    for s in SIDES:
        oval("Nostril", (s * 3.42, -59.36, 40.55), (1.35, 1.1, 0.63), tea)

    def smile(t):
        x = 25 * t - 12.5
        z = 25.7 + 3.8 * (2 * t - 1) ** 2 + 1.2 * t
        return x, front(x, z) - 0.7, z

    brush("Lower lip", 0, 25.4, 7.1, 2.58, lip, 0.32)
    linework("Smile", smile, 1.05, cut, taper=True)
    linework("Jaw cut", lambda t: skull(0.23 + 0.54 * t, 0.14 + 0.18 * (2 * t - 1) ** 2), 0.43, tea)

    # Comb-over cut into the cap. Flutes converge at a crown off centre.
    def lock(a, t, depth=0):
        b = atan2(sin(a), cos(a))
        hairline = (
            34
            + 62 * exp(-((abs(b) / 1.47) ** 4))
            - 9 * exp(-(((b - 0.39) / 0.36) ** 2))
            + 6 * exp(-(((b - 0.78) / 0.17) ** 2))
        )
        hairline -= 18 * exp(-(((abs(b) - 1.28) / 0.14) ** 2))
        z = hairline + (126 - hairline) * sin(1.569 * t)
        x, y, c = profile(HEAD, z)
        ang = a - 0.85 * sin(t * 2.1) + 0.25 * t
        ridge = 1.2 * sin(13 * a + sin(3 * a)) + 0.38 * cos(71 * a)
        r = (3.6 + ridge + depth) * min(1, 0.18 + 18 * t) * (1 - t**4)
        return (x + r) * sin(ang), c - (y + r) * cos(ang), z + 5 * t + 1.8 * sin(pi * t)

    surface("Parted hair", hair, 360, 64, lambda u, v: lock(tau * u, v), True, 1.75)
    for j in range(56):
        a = tau * (j + 0.24 * sin(j * 3.6)) / 56
        linework(
            "Veiner",
            lambda t: lock(a, 0.017 + t * (0.54 + 0.28 * sin(j * 18) ** 2), 0.05),
            0.29 + 0.13 * sin(j * 12),
            cut,
            32,
            True,
        )
    eyelet((0, 0, 135.7))


def hinge(p, r):
    x, y, z = p
    oval("Knuckle", p, (r,) * 3, lime)
    for s in SIDES:
        rod((x + s * (r - 1), y, z), (x + s * (r + 0.25), y, z), r * 0.39, steel, "Pin washer")
        rod((x + s * r, y, z), (x + s * (r + 0.66), y, z), r * 0.25, brass, "Peened pin")
        box(
            "Screw cut", (x + s * (r + 0.65), y, z), (0.24, 0.4, r * 0.39), ink, 0.08
        ).rotation_euler.x = 0.4 * s + r


def button(x, y, z, r):
    rod((x, y, z), (x, y - 2, z), r, hair, "Horn")
    ring((x, y - 2, z), r * 0.88, 0.48, brass).rotation_euler.x = pi / 2
    for s in SIDES:
        for t in SIDES:
            oval("Thread hole", (x + s * r * 0.25, y - 2, z + t * r * 0.25), (0.77, 0.4, 0.77), ink)
        cord(
            "Button thread",
            [(x + s * r * 0.25, y - 2.55, z + t * r * 0.25) for t in SIDES],
            0.32,
            repair,
        )


def coat():
    rows = [
        (-6, 52, 30),
        (1, 54, 32),
        (30, 50, 33),
        (54, 48, 32),
        (93, 54, 34),
        (116, 58, 31),
        (124, 53, 29),
        (133, 30, 23),
        (138, 17, 18),
    ]

    def tuck(z):
        return 0.85 * exp(-((z - 1.4) ** 2)) - exp(-z * z)

    def tailoring(x, z):
        d = abs(x)
        return (
            1.7 * tuck((z - 11 - 0.23 * x) / 3)
            + 1.35 * tuck((z - 17 + 0.09 * x) / 3.5)
            + 2.2
            * exp(-(((d - 40) / 16) ** 2))
            * (tuck((z - 55 - 0.7 * d) / 4) + 0.84 * tuck((z - 76 - 0.35 * d) / 3.2))
            + 0.71 * sin(x * 0.39 + z * 0.055) * exp(-(((z - 14) / 31) ** 2))
        )

    def panel(u, v):
        z = -6 + 144 * v
        w, d = profile(rows, z)
        a = tau * u
        x = w * sin(a)
        return x, -cos(a) * (d + tailoring(x, z)), z

    surface("Fitted jacket", wool, 112, 100, panel, True, 2)

    def y(x, z):
        w, d = profile(rows, z)
        return -sqrt(max(0, 1 - (x / w) ** 2)) * (d + tailoring(x, z))

    def edge(x, z, lift=0):
        return x, y(x, z) - lift, z

    for s in SIDES:
        linework("Side seam", lambda t: panel(0.5 + 0.29 * s + 0.014 * sin(t * pi), t), 0.47, seam)
        linework("Front dart", lambda t: edge(s * (24 + 3 * t), 24 + 54 * t), 0.29, seam)
    linework("Hem", lambda t: panel(t, 0.012), 0.65, seam, 128)
    linework("Centre seam", lambda t: panel(0.5, t), 0.53, seam)
    linework("Button stand", lambda t: edge(2 - 12 * t**2, 69 * t, 0.46), 0.93, seam)

    def patch(name, path, lift, m, piping=True):
        # ruled fronts with a soft roll at the inner edge
        def pt(u, v):
            x, z = profile(path, path[0][0] + (path[-1][0] - path[0][0]) * v)
            return edge(
                x * (1 - u) + z * u,
                path[0][0] + (path[-1][0] - path[0][0]) * v,
                lift + 1.3 * sin(pi * u),
            )

        surface(name, m, 18, 48, pt, thickness=1.22)
        if piping:
            linework("Pressed edge", lambda t: pt(1, t), 0.48, seam)
            for j in range(21):
                linework("Pick stitch", lambda t: pt(0.94, (j + 0.45 * t) / 21), 0.19, repair, 2)

    patch("Shirt", [(73, -1, 1), (103, -15, 15), (133, -20, 20)], 2.5, linen, False)
    patch("Silk tie", [(71, -4, 4), (98, -6, 6), (122, -3, 3)], 5.6, silk, False)
    oval("Four in hand", (0, -36, 120), (7, 5.6, 8), silk)
    lathe(
        "Neck bearing",
        ZERO,
        [(13, 132), (13, 137), (15, 141), (15, 147), (10, 152), (0, 152)],
        lime,
    )
    ring((0, 0, 144), 14.8, 0.87, brass)
    lathe("Shirt band", ZERO, [(23, 129), (21, 141), (19, 143), (14, 142)], linen)
    for s in SIDES:
        patch(
            "Lapel",
            [
                (68, -7, -6),
                (101, s * 7, s * 34),
                (112, s * 15, s * 43),
                (116, s * 17, s * 31),
                (124, s * 19, s * 30),
                (130, s * 21, s * 22),
            ],
            6,
            wool,
        )
        patch(
            "Notch",
            [
                (110, s * 22, s * 23),
                (119, s * 19, s * 39),
                (128, s * 19, s * 35),
                (136, s * 17, s * 21),
            ],
            8,
            wool,
        )
        patch(
            "Collar point",
            [(104, s * 16, s * 17), (121, s * 4, s * 21), (135, s * 15, s * 19)],
            9,
            linen,
            False,
        )
        patch(
            "Pocket flap",
            [(26, s * 24, s * 36), (29, s * 19, s * 42), (38, s * 18, s * 42)],
            2.3,
            wool,
            False,
        )
        linework("Pocket welt", lambda t: edge(s * (18 + 24 * t), 38, 2.7), 0.85, seam)
    for z in (20, 42, 64):
        button(2, y(2, z) - 1.1, z, 5)
    linework("Breast welt", lambda t: edge(26 + 17 * t, 83 + 3 * t, 1.5), 1.48, wool)


def cloth_limb(name, length, r1, r2, side):
    # Creases curl around each cut sleeve above the exposed wooden ball.
    def part(a, t):
        z = length * t
        d = r1 + (r2 - r1) * t
        pinch = 0
        for at, skew, depth in ((0.62, 0.05, 1.3), (0.74, -0.035, 1.56), (0.835, 0.06, 1.9)):
            dz = (t - at + skew * cos(a + 0.6 * side) + 0.023 * sin(2 * a + at * 9)) / 0.023
            pinch += depth * (0.78 * exp(-((dz - 1.35) ** 2)) - exp(-(dz**2)))
        d += (
            pinch * (0.72 + 0.38 * sin(a))
            + 1.5 * sin(3 * a + side * t) * sin(pi * t)
            + 0.54 * cos(7 * a + 2 * t)
        )
        if name == "Forearm":
            # Ease the last fold into the band and keep the poplin inside the wool.
            turnback = min(1.0, max(0.0, (t - 0.761) / 0.051))
            d = d * (1 - turnback) + 12.87 * turnback
        return d * cos(a), d * 0.94 * sin(a), z

    end = 0.82 if name == "Forearm" else 0.885
    surface(name, wool, 64, 74, lambda u, v: part(u * tau, 0.075 + v * (end - 0.075)), True, 1.4)
    for t in (0.08, end - 0.009):
        linework("Bound seam", lambda u: part(u * tau, t), 0.58, seam, 72)
    linework(
        "Outseam", lambda t: part(1.88 + 0.18 * side * t, 0.083 + (end - 0.095) * t), 0.48, seam
    )
    if name == "Forearm":
        for z in (47, 55, 63):
            x, y, _ = part(pi if side < 0 else 0, z / length)
            oval("Cuff button", (x + side * 0.57, y, z), (1.77, 2.4, 2.4), hair)
            for j in SIDES:
                oval(
                    "Horn button drill", (x + side * 2.26, y + 0.64 * j, z), (0.24, 0.42, 0.42), ink
                )
    if side < 0 and name == "Sleeve":
        for j in range(13):
            linework(
                "Darn",
                lambda t: part(
                    pi + 0.36 * (t * 2 - 1) - 0.46, 0.65 + j * 0.014 + 0.004 * sin(t * 31)
                ),
                0.53,
                repair,
                28,
            )
        for j in range(11):
            linework(
                "Weft",
                lambda t: part(pi - 0.46 + 0.066 * (j - 5) + 0.012 * sin(t * 37), 0.64 + 0.185 * t),
                0.39,
                seam,
                26,
            )


def shoe_last(s):
    hinge(ZERO, 10)

    def upper(u, v):
        a = u * tau
        z = -20 + v * 26
        w, b, h = profile(
            [
                (-20, 17, 35, -15),
                (-15, 18, 36, -15),
                (-9, 17, 33, -14),
                (-4, 15, 24, -8),
                (2, 13, 16, -1),
                (6, 10, 11, 0),
            ],
            z,
        )
        return w * cos(a) * (1 - 0.13 * sin(a)), b * sin(a) + h, z

    surface("Oxford", shoe, 88, 40, upper, True, 1.4)
    for t in (0, 0.116):
        linework("Welt", lambda u: upper(u, t), 1.13, leather, 88)
    oval("Sole", (0, -15, -20), (17.8, 36, 2.4), ink)
    box("Stacked heel", (0, 6, -21), (25, 22, 4), leather, 1.8)
    for i in range(4):
        for cross in SIDES:
            linework(
                "Lace",
                lambda t: upper(
                    0.75 + (t - 0.5) * 0.145, 0.44 + i * 0.116 + 0.083 * cross * (t - 0.5)
                ),
                0.74,
                line,
                18,
            )


def pen():
    lathe(
        "Ebony holder",
        ZERO,
        [
            (1.9, 12),
            (2.6, 14),
            (3.2, 23),
            (2.8, 37),
            (3.1, 47),
            (2.2, 72),
            (1.2, 95),
            (0.8, 97),
            (0, 97.5),
        ],
        ink,
        72,
    )
    for z in (14, 16, 19, 91):
        ring((0, 0, z), 2.72 if z < 30 else 1.58, 0.38, brass)

    def nib(u, v):
        a = (u - 0.5) * 2.8
        w = profile([(0, 0.1), (4, 1.1), (8, 2.5), (11, 2.23), (15, 2)], v * 15)[0]
        return w * sin(a), -w * cos(a) * 0.65, v * 15

    surface("Split nib", brass, 24, 36, nib, thickness=0.22)
    oval("Vent", (0, -1.56, 8.1), (0.61, 0.23, 0.95), ink)
    linework("Slit", lambda t: nib(0.5, t * 0.54), 0.12, ink)


def digit(points, r):
    pts = g.rounded_path(points, 5, False, 10)
    cord("Carved finger", pts, r, lime)
    for p in (pts[0], pts[-1]):
        oval("Round end", p, (r,) * 3, lime)
    d = (pts[-1] - pts[-2]).normalized()
    rod(pts[-1] - 3.8 * d, pts[-1] - 3.48 * d, r + 0.06, tea, "Knuckle line")


def hand(s):
    hinge(ZERO, 9.3)
    oval("Palm", (0, -12, 1), (14, 14, 8.9), lime)
    eyelet((0, -9, 14), 2.9)
    if s < 0:
        for i in range(4):
            x = 9.3 - i * 6.15
            digit(
                [
                    (x, -16, 3),
                    (x + 1, -26 + i * 1.1, 4 - i),
                    (x + 4, -30 + i * 1.52, -0.5 - i),
                    (x + 6, -27 + i, -6 - i * 0.78),
                ],
                3.13 - i * 0.09,
            )
        digit([(10, -8, 1), (18, -12, 0), (22, -17, -2), (22, -24, -2)], 3.9)
    else:
        for i in range(4):
            x = i * 6.32 - 9.4
            digit(
                [
                    (x, -15, 3),
                    (x, -29 + i, -1),
                    (x + 1, -34 + i * 1.6, -8),
                    (x, -32 + i * 1.6, -13),
                ],
                3.1 - i * 0.085,
            )
        digit([(-10, -9, 1), (-17, -15, -2), (-18, -22, -9)], 3.9)


TIP = V((34, -36, -24))
PEN_AXIS = V((-16, 14, 24)).normalized()


def mount(name, before, p=ZERO, rot=None):
    parts = list(g.current.objects)[before:]
    root = g.attach(bpy.data.objects.new(name, None))
    root.location = p
    if rot is not None:
        root.rotation_euler = rot.to_euler()
    for o in parts:
        if not o.parent:
            o.parent = root
    return root


# Line anchors measured from the centre pin of the cross.
HOOKS = {
    "Head": (0, 0, -12),
    "L sleeve": (-116, -6, -11),
    "R sleeve": (116, -6, -11),
    "L wrist": (-121, -154, -14),
    "R wrist": (125, -154, -14),
}


def bar():
    box("Balance", (0, 0, 2), (259, 18, 17), oak, 2.4)
    box("Hand rail", (0, -154, 1), (278, 17, 15), worn, 2.1)
    box("Spine", (0, -43, 16), (18, 264, 16), oak, 2.4)
    for y in (0, -154):
        box("Fishplate", (0, y, 24), (23, 19, 1.4), brass, 0.65)
        roundel("Pivot nut", (0, y, 26.3), 5.1, 4, steel, 0.86)
        box("Kerf", (0, y, 28.26), (7, 0.9, 0.36), ink, 0.14, 0.55)
    for x, y, z in HOOKS.values():
        ring((x, y, z), 4.6, 1.22, steel).rotation_euler.x = pi / 2
        rod((x, y, z + 4), (x, y, 12), 1.23, brass, "Screw")
        for dx in (-2, 0, 2):
            cord(
                "Lashing",
                g.rounded_path(
                    [(x + dx, y + i * 10, h) for i, h in [(-1, -6), (1, -6), (1, 12), (-1, 12)]],
                    2,
                    True,
                ),
                0.97,
                line,
                True,
            )
        oval("Stop knot", (x, y, z - 4.8), (1.72, 1.62, 2.53), line)
    rod((0, 11, 17), (0, 84, 17), 13, leather, "Hand grip")
    for j in range(20):
        ring(
            (0, 13 + j * 3.62, 17), 12.6, 1.42, leather if j not in (0, 19) else brass
        ).rotation_euler.x = pi / 2
    for j in range(31):
        x = rng.uniform(-113, 111)
        z = rng.uniform(-3, 9)
        linework(
            "Edge wear",
            lambda t: (x + t * 6, -9.03, z + t * 0.48),
            rng.uniform(0.09, 0.39),
            worn,
            6,
            True,
        )
    cord("Fly purchase", [(0, 0, 155), (0, 0, 2500)], 1.14, line)
    for x in (-98, 98):
        ring((x, 0, 16), 4.4, 1, steel).rotation_euler.x = pi / 2
        cord("Fly line", [(x, 0, 19), (0, 0, 156)], 0.82, line)


TABLE = 230
DESK = (100, -156, 0)
BOWL = (154, -158, TABLE)
SIDE = (210, -8, 0)


def furniture():
    # Miniature writing pedestal. Undercut edge with a thin brass stringing.
    before = len(g.current.objects)
    lathe(
        "Tripod hub",
        ZERO,
        [
            (0, 5),
            (28, 5),
            (32, 12),
            (30, 19),
            (20, 24),
            (16, 34),
            (15, 46),
            (20, 52),
            (21, 57),
            (18, 63),
            (13, 75),
            (12, 90),
            (18, 166),
            (23, 175),
            (22, 181),
            (19, 188),
            (25, 197),
            (58, 208),
            (58, 214),
            (0, 215),
        ],
        walnut,
        96,
    )
    for z, r in [(25, 21), (58, 20), (179, 22), (188, 20)]:
        ring((0, 0, z), r, 1.8, brass)
    for i in range(3):
        a = 2.35 + tau * i / 3

        def leg(u, v):
            r = 18 + v * 93
            h = 29 - 21 * v**2 + 6 * sin(pi * v)
            w = 9 + 5 * v + 4 * v**12
            return (
                r * cos(a) - w * sin(a) * cos(tau * u),
                r * sin(a) + w * cos(a) * cos(tau * u),
                h + 9 * sin(tau * u),
            )

        surface("Cabriole", walnut, 32, 40, leg, True)
        oval("Slipper foot", (107 * cos(a), 107 * sin(a), 9), (16, 16, 9), walnut)
        ring((107 * cos(a), 107 * sin(a), 6), 14.5, 1, brass)
    lathe(
        "Burr walnut",
        ZERO,
        [
            (0, 208),
            (118, 208),
            (128, 210),
            (130, 213),
            (130, 216),
            (137, 217),
            (142, 221),
            (143, 224),
            (142.4, 226),
            (140, 229),
            (135, 230),
            (0, 230),
        ],
        walnut,
        224,
    )
    for z, r in [(216, 132), (223, 143), (229.7, 131), (229.7, 126)]:
        ring((0, 0, z), r, 0.76, brass)
    for i in range(48):
        a = rng.uniform(0, tau)
        r = rng.uniform(99, 136)
        linework(
            "Polish scratch",
            lambda t: (r * cos(a) + t * 7, r * sin(a) + t * 1.8, 230),
            0.14,
            worn,
            4,
            True,
        )
    mount("Writing table", before, DESK)
    # Bentwood back, pegged apron and turned stretchers.
    box("Seat rail", (0, 0, 122), (134, 105, 13), walnut, 5)
    box("Seat pad", (0, 0, 131), (130, 101, 13), leather, 6)
    cord(
        "Piping",
        g.rounded_path(
            [(x, y, 131) for x, y in [(-65, -50), (65, -50), (65, 50), (-65, 50)]], 11, True
        ),
        0.95,
        worn,
        True,
    )
    for s in SIDES:
        for j in SIDES:
            lathe(
                "Chair leg",
                (s * 54, j * 42, 0),
                [
                    (0, 0),
                    (6, 0),
                    (7, 3),
                    (6, 9),
                    (5, 18),
                    (6, 36),
                    (8, 42),
                    (8, 47),
                    (6, 49),
                    (5, 78),
                    (7, 90),
                    (8, 94),
                    (7, 101),
                    (7, 119),
                    (0, 119),
                ],
                walnut,
            )
        rod((s * 54, -42, 44), (s * 54, 42, 44), 4.1, walnut, "Stretcher")
        rod((s * 54, 40, 121), (s * 55, 63, 270), 7, walnut, "Bent stile", 5)
        oval("Cap", (s * 55, 63, 270), (7, 7, 7), worn)
    for z in [193, 246]:
        box("Comb", (0, 41 + 0.15 * (z - 121), z), (111, 9, 23), walnut, 4)
        for s in SIDES:
            oval("Dowel", (s * 54, 36 + 0.15 * (z - 121), z), (2, 2, 2), brass)
    rod((-54, 0, 45), (54, 0, 45), 3.4, walnut, "Stretcher")
    paper = finish("Vellum", "#e5cda3", "#fff2d6", 2.1, (1, 2, 1), 0.7, height=0.19)
    box("Pasteboard", (12, -150, TABLE + 0.58), (83, 61, 1.16), paper, 0.49)


def inkpot():
    loc = (66, -207, TABLE)
    lathe(
        "Cut ink pot",
        loc,
        [
            (0, 0),
            (13, 0),
            (16, 2),
            (16, 15),
            (14, 18),
            (8, 21),
            (9, 26),
            (7, 27),
            (6, 26),
            (6, 20),
            (13, 15),
            (13, 4),
            (0, 4),
        ],
        glass,
        16,
    )
    lathe("Ink reservoir", loc, [(0, 3.98), (13.1, 3.98), (13.1, 13), (12, 12.6), (0, 12.6)], ink)
    ring((66, -207, TABLE + 24), 8.8, 1.3, brass)
    roundel("Pot lid", (66, -188, TABLE + 24), 10, 3, brass, 0.78).rotation_euler.x = 0.48


def rind(i):
    m = finish(
        "Zest",
        ("#c14203", "#db5600", "#c73b00", "#d74801")[i % 4],
        ("#ff8b08", "#ff9b0e", "#ff7107")[i % 3],
        0.12,
        (1, 1, 1),
        0.33,
        height=0.43,
    )
    sh = Shader(m)
    cells = sh.node("TexVoronoi")
    sh.set(cells.inputs[0], sh.node("TexCoord").outputs["Object"])
    sh.set(cells.inputs["Scale"], 0.84)
    d = sh.math("MINIMUM", 1, sh.math("MULTIPLY", 2.3, cells.outputs[0]))
    pore = sh.math("ADD", d, sh.tree.nodes["Noise Texture"].outputs[0])
    bump = sh.tree.nodes["Bump"]
    sh.set(bump.inputs["Height"], pore)
    sh.set(bump.inputs["Strength"], 0.57)
    b = sh.tree.nodes["Principled BSDF"]
    sh.set(b.inputs["Coat Weight"], 0.11)
    sh.set(b.inputs["Coat Roughness"], 0.29)
    return m


def fruit(i, peeled=False):
    r = 24.1 + 1.32 * sin(i * 4.76)
    h = r * (0.826 + 0.055 * cos(4 * i))
    m = rind(i)

    def peel(u, v):
        a = tau * u
        b = pi * (v - 0.5)
        d = (
            r
            * cos(b)
            * (
                1
                + 0.024 * sin(3 * a + i)
                + 0.011 * sin(7 * a - 2 * i)
                + 0.015 * cos(2 * a + i)
                + 0.008 * sin(a * 10 + b)
            )
        )
        z = h * sin(b) - 3.6 * exp(-((d / 5.4) ** 2)) * sin(b) + 0.63 * cos(a + i) * cos(b)
        return d * sin(a), -d * cos(a) * (1 + 0.039 * cos(i)), z

    if peeled:
        pith = finish("Pith", "#ffd494", "#fff3c5", 1.48, rough=0.68, height=0.45)
        pulp = finish("Juice sacs", "#e96909", "#ffbe43", 1.31, (1, 1, 0.64), 0.27, height=0.32)
        for j in range(10):

            def wedge(u, v):
                a = (j + 0.5) * tau / 10
                b = (v - 0.5) * pi
                d = cos(b) * (12 + 10.2 * cos(tau * u))
                w = cos(b) * 5.7 * sin(tau * u)
                return d * sin(a) + w * cos(a), -d * cos(a) + w * sin(a), (h - 1.75) * sin(b)

            surface("Segment", pulp, 36, 52, wedge, True)
            for l in (-1, 1):
                linework(
                    "Membrane",
                    lambda t: wedge(l * (0.154 + 0.006 * sin(t * 39 + j)), t),
                    0.36,
                    pith,
                )

        def flap(u, v):
            top = 0.413 + 0.041 * sin(u * 11 + 1) + 0.024 * cos(19 * u) + 0.334 * (1 - cos(tau * u))
            return peel(u, v * min(1, top))

        part = surface("Broken skin", m, 160, 62, flap, True, 1.72)
        part.data.materials.append(pith)
        part.modifiers[0].material_offset = 1
        part.modifiers[0].material_offset_rim = 1
        linework("Ragged edge", lambda t: flap(t, 1), 0.58, pith, 140)
        for j in range(24):
            u = rng.uniform(-0.19, 0.19)
            linework(
                "Albedo",
                lambda t: (
                    V(peel(u + 0.005 * sin(t * 8 + j), 0.56 + t * (0.12 + 0.18 * sin(j) ** 2)))
                    * 0.926
                ),
                0.19,
                pith,
                20,
            )
    else:
        surface("Mandarin", m, 128, 78, peel, True)
        # A small, dried disc with a broken stalk, no calyx blades.
        oval("Stalk button", (0, 0, h - 3.28), (3.77, 3.4, 1.03), tea)
        rod((0, 0, h - 3), (cos(i), sin(i), h + 0.7 * sin(i)), 1.29, walnut, "Snapped stem", 0.94)
        oval("Blossom scar", (0, 0, 3.55 - h), (1.6, 1.74, 0.8), tea)


def bowl():
    # Smooth rolled rim, thumbprints in the press and a recessed foot.
    section = [
        (0, 3),
        (34, 3),
        (38, 0),
        (44, 0),
        (46, 1),
        (47, 4),
        (44, 7),
        (47, 9),
        (54, 13),
        (61, 19),
        (67, 26),
        (72, 35),
        (76, 45),
        (78, 55),
        (78, 57),
        (79, 58),
        (79, 60),
        (78, 61),
        (76, 61.3),
        (74.6, 60),
        (74.2, 56),
        (72, 45),
        (68, 36),
        (63, 28),
        (57, 22),
        (51, 18),
        (41, 14),
        (30, 12),
        (0, 12),
    ]

    def cut_glass(u, v):
        j = round(v * (len(section) - 1))
        r, z = section[j]
        a = u * tau
        if 7 < j < 14:
            r += 0.85 * (0.5 + 0.5 * cos(24 * a)) ** 2 * sin((j - 7) * pi / 7)
        return r * cos(a), r * sin(a), z

    o = surface("Pressed glass", glass, 288, len(section) - 1, cut_glass, True)
    o.modifiers.new("Fire polish", "SUBSURF").render_levels = 1
    for i in range(8):
        before = len(g.current.objects)
        fruit(i, i == 6)
        if i < 4:
            a = i * pi / 2 + 0.12
            p = (34.8 * cos(a), 34.8 * sin(a), 36.7)
        elif i < 7:
            a = (i - 6) * tau / 3 - 1.57
            p = (29.2 * cos(a), 29.2 * sin(a), 73.8)
        else:
            p = (-1.5, 2, 106.5)
        o = mount("Clementine", before, p)
        o.rotation_euler = (
            (0.32 * sin(i * 8) + 0.31, -0.48 * cos(i * 5), i * 1.47)
            if i != 6
            else (0.17, -0.13, -0.21)
        )


def armature():
    data = bpy.data.armatures.new("String puppet")
    rig = g.attach(bpy.data.objects.new("Clerk", data))
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    names = ["Coat", "Head", "Control"]
    for side in "LR":
        names.extend(
            side + " " + joint for joint in ["sleeve", "forearm", "wrist", "thigh", "shin", "shoe"]
        )
    # All roots have common local axes. The solver supplies absolute rigid transforms.
    for name in names:
        bone = data.edit_bones.new(name)
        bone.head = ZERO
        bone.tail = (0, 12, 0)
    bpy.ops.object.mode_set(mode="OBJECT")

    def bind(name, builder, *args):
        start = len(g.current.objects)
        builder(*args)
        for o in list(g.current.objects)[start:]:
            o.parent = rig
            o.parent_type = "BONE"
            o.parent_bone = name
            o.location.y -= 12

    bind("Coat", coat)
    bind("Head", face)
    bind("Control", bar)
    for s, side in zip(SIDES, "LR"):

        def sleeve():
            hinge(ZERO, 16)
            cloth_limb("Sleeve", 84, 18, 15, s)

        def forearm():
            hinge(ZERO, 13)
            cloth_limb("Forearm", 83, 14, 11.7, s)
            lathe("Cuff", ZERO, [(10.5, 67), (11.5, 69), (11.5, 75), (9, 76)], linen)
            ring((0, 0, 74), 11.4, 0.36, linen)

        def trouser():
            hinge(ZERO, 16.3)
            cloth_limb("Trouser", 117, 22, 18, s)

        def shin():
            hinge(ZERO, 16.1)
            cloth_limb("Trouser leg", 110, 17, 15, s)
            lathe("Sock", ZERO, [(12, 89), (12, 104), (9, 107)], silk)

        bind("Coat", eyelet, (s * 64, 0, 135))
        bind(side + " sleeve", sleeve)
        bind(side + " forearm", forearm)
        bind(side + " wrist", hand, s)
        bind(side + " thigh", trouser)
        bind(side + " shin", shin)
        bind(side + " shoe", shoe_last, s)
    for name in HOOKS:
        cord("Silk " + name, [ZERO] * 49, 0.52, line)
    return rig


NAIL_XY = [(-477, 43), (-448, -59), (446, 61), (475, -31)]
PLANK_Y = -191
THICK = 36


def plank():
    import subprocess

    subprocess.run(
        [str(k.ROOT / ".venv/bin/python"), "-B", str(k.ROOT / "blender/lib/gr_stencil.py")],
        check=True,
    )
    m = finish("Sawn pine", "#98512a", "#eec387", 0.013, (1, 17, 8), 0.59, height=0.74)
    sh = Shader(m)
    bs = sh.tree.nodes["Principled BSDF"]
    tex = sh.node("TexImage")
    tex.image = bpy.data.images.load(str(LIB.with_name("stencil.png")))
    tex.image.colorspace_settings.name = "Non-Color"
    tex.image.pack()
    tex.extension = "CLIP"
    coord = sh.node("TexCoord").outputs["Object"]
    uv = sh.node("VectorMath", operation="MULTIPLY_ADD")
    sh.set(uv.inputs[0], coord)
    sh.set(uv.inputs[1], (1 / 1080, 1 / 220, 0))
    sh.set(uv.inputs[2], (0.5, 0.5, 0))
    sh.set(tex.inputs[0], uv.outputs[0])
    z = sh.node("SeparateXYZ")
    sh.set(z.inputs[0], coord)
    mix = sh.node("MixRGB")
    sh.set(
        mix.inputs[0],
        sh.math("MULTIPLY", tex.outputs[0], sh.math("GREATER_THAN", z.outputs[2], 17)),
    )
    sh.set(mix.inputs[1], sh.tree.nodes["Color Ramp"].outputs[0])
    sh.set(mix.inputs[2], k.col("oxblood"))
    sh.set(bs.inputs[0], mix.outputs[0])
    # Small splinters along the sawn edges.
    path = [
        (-540, -104),
        (-534, -109),
        (-497, -110),
        (-408, -109),
        (-399, -106),
        (-361, -109),
        (362, -110),
        (371, -107),
        (420, -109),
        (539, -109),
        (540, -67),
        (537, -63),
        (540, -58),
        (540, 91),
        (534, 103),
        (479, 110),
        (93, 109),
        (71, 107),
        (-10, 109),
        (-536, 110),
        (-540, 94),
    ]
    solid("Stencilled plank", (0, 0, 18), path, THICK, m, 1.38)
    grain = finish("Latewood", "#6f331a", "#ae7240", 0.1, (1, 16, 9), 0.6)
    pale = finish("Ragged cut", "#af6f3a", "#f4cd95", 0.12, rough=0.61)
    for x, y, w in [(-389, -22, 19), (398, 33, 14), (251, -95, 11), (-171, 88, 9), (-512, 69, 6)]:
        oval("Knot", (x, y, 36), (w, 0.54 * w, 0.36), grain)
        for i in range(1, 9):

            def swirl(t):
                a = tau * t
                r = w * (0.36 + i * 0.143 + 0.081 * sin(3 * a + i * 0.29))
                return x + r * cos(a), y + 0.53 * r * sin(a) + 0.12 * r * cos(a), 36.3

            linework("Growth ring", swirl, 0.18 + i * 0.043, pale if i < 5 else grain)
    for i in range(191):
        x = rng.uniform(-531, 520)
        y = rng.uniform(-106, 105)
        size = min(533 - x, rng.uniform(5, 91))
        if abs(y) < 81 and abs(x) < 347:
            continue
        linework(
            "Check",
            lambda t: (x + size * t, y + 1.1 * t + 0.3 * sin(4 * t), 36.06),
            rng.uniform(0.1, 0.61),
            rng.choice((grain, pale)),
            7,
            True,
        )
    for j in range(96):
        x = -527 + j * 11 + rng.uniform(-2, 2)
        h = rng.uniform(6, 81)
        linework(
            "Saw kerf",
            lambda t: (x + 13 * t - 4 * t * t, -108 + h * t, 36.04),
            rng.uniform(0.13, 0.39),
            pale,
            8,
            True,
        )
    for x, y in NAIL_XY + [(-499, -42), (382, -81), (-411, 66), (514, 44)]:
        oval("Bruise", (x, y, 36), (6.5, 5.2, 0.49), grain)
        box("Cut hole", (x, y, 36.5), (6.3, 4.4, 0.31), ink, 0.13, 0.17)
        linework("Split", lambda t: (x - 28 * t, y + 1.6 * sin(t * 6), 36.06), 0.49, tea, 10, True)


def nail(i):
    bend = (0.18, -0.052, 0.108, 0.004)[i]

    def point(u, v):
        x, y = [(-1, -1), (1, -1), (1, 1), (-1, 1)][round(u * 4) % 4]
        return bend * 65 * (1 - v) ** 2 + x * (0.5 + v * 2.92), y * (0.38 + v * 1.98), -74 * (1 - v)

    o = surface("Cut shank", steel, 4, 16, point, True)
    for f in o.data.polygons:
        f.use_smooth = False
    k.bevel(o, 0.33)
    solid(
        "Hammered head",
        ZERO,
        [(-7, -5), (-4, -6), (6, -5), (7, 2), (5, 5), (-6, 5)],
        4,
        steel,
        0.86,
    )
    for j in range(3):
        oval("Strike scar", (rng.uniform(-5, 5), rng.uniform(-3, 3), 2), (0.97, 0.63, 0.08), brass)


def claw_hammer():
    # Face at local zero. Shank follows X through the eye.
    iron = finish("Forged iron", "#27222a", "#796a65", 0.21, (1, 1, 4), 0.32, 0.72, 0.34)
    handle = finish("Hickory", "#71331b", "#d99751", 0.042, (1, 8, 11), 0.37, height=0.32)
    lathe(
        "Striking face",
        ZERO,
        [
            (0, 0),
            (13, 0),
            (15, 1.8),
            (15, 13),
            (14, 16),
            (10, 23),
            (10, 31),
            (16, 43),
            (17, 54),
            (0, 54),
        ],
        iron,
        84,
    )
    box("Cheek", (0, 0, 62), (47, 34, 56), iron, 6.2)
    for s in SIDES:

        def claw(u, v):
            a = u * tau
            return (
                -16 - 68 * v + cos(a) * 9 * (1 - v),
                s * (8 + 3 * v) + sin(a) * (8.4 - 3 * v),
                70 + 37 * v - 21 * v**3 + cos(a) * 6,
            )

        surface("Split claw", iron, 40, 56, claw, True, 1)
    rows = [
        (-25, 12, 15),
        (0, 13, 17),
        (37, 11, 15),
        (99, 10, 14),
        (185, 13, 17),
        (240, 15, 18),
        (286, 15, 17),
        (317, 18, 21),
        (328, 17, 20),
        (333, 1, 1),
    ]

    def haft(u, v):
        x = -25 + 358 * v
        w, h = profile(rows, x)
        return x, w * cos(tau * u), 63 + h * sin(tau * u) + 3 * sin(5 * v)

    surface("Worn haft", handle, 72, 94, haft, True)
    for i in range(35):
        a = rng.random()
        t = rng.uniform(0.17, 0.95)
        linework(
            "Gouge",
            lambda u: haft(a + 0.007 * sin(4 * u), t + 0.05 * u),
            0.44,
            worn if i % 3 else walnut,
            8,
            True,
        )
    for j in range(4):
        ring((29 + j * 3.2, 0, 65), 14.4, 1.91, line).rotation_euler.y = pi / 2
    box("Wedge", (-25, 0, 63), (2.2, 18, 4.4), steel, 1.2)


def rolled_sleeve():
    # The elbow end continues past the frame. A turned cuff over the forearm.
    chambray = finish("Cotton drill", "#49445a", "#9992a0", 0.76, (2, 1, 4), 0.72, nap=0.11)
    g.weave(chambray, 1.12, 0.00013)
    for layer, (start, end, r) in enumerate(((169, 721, 50), (144, 203, 48), (167, 212, 53))):

        def shirt(u, v):
            a = tau * u
            y = start + v * (end - start) + 5 * sin(2 * a + layer) + 3 * cos(3 * a)
            d = (
                r
                + 2 * cos(5 * a + 0.032 * y)
                + 2.7 * sin(7 * a - 0.07 * y)
                + 5 * min(1, (y - 144) / 190)
            )
            d += 4 * sin(y * 0.16 + sin(a * 3)) * exp(-(((y - 233) / 86) ** 2))
            if layer:
                d += 4 * cos(tau * v + 0.34)
            return d * cos(a), y, d * sin(a)

        surface("Rolled sleeve", chambray, 72, 80, shirt, True, 3.6)
        linework("Cuff seam", lambda t: shirt(t, 0.07), 0.63, repair, 96)


def forearms():
    import bmesh
    import figlib
    from gr_people import player, joint, roll_palm

    reference = g.group("Fitting")
    rig = player(44, False, True)
    body = next(
        o for o in reference.all_objects if o.name.startswith("Human.") and o.name[6].isdigit()
    )
    for mod in list(body.modifiers):
        print("Body modifier", mod.name, mod.type)
        if mod.type == "MASK" and "helper" not in mod.name.lower():
            body.modifiers.remove(mod)
    result = []
    flesh = finish("Stagehand", "#b97752", "#d18d65", 0.046, (1, 1, 2), 0.5, height=0.18)
    for s, prefix in zip(SIDES, ("Right", "Left")):
        grip = s == 1
        figlib.arm(rig, s, (s * 0.35, -0.8, -0.46), (0, -1, 0), (0, -1, 0))
        roll_palm(rig, s, (s, 0, 0))
        for j, finger in enumerate(("Index", "Middle", "Ring", "Pinky")):
            angles = (0.96, 2.01, 2.86) if grip else (0.07 + j * 0.041, 0.2, 0.08)
            for l, bend in enumerate(angles):
                figlib.aim(
                    rig,
                    prefix + "Hand" + finger + str(l + 1),
                    (0.023 * s * (j - 1), -cos(bend), -sin(bend)),
                )
        for l, vec in enumerate(
            [(-s * 0.43, -1, -0.64), (0.27 * s, -1, -0.38), (0.62 * s, -0.78, 0.1)]
            if grip
            else [(-s * 0.63, -1, -0.1), (-s * 0.22, -1, -0.1), (0, -1, 0)]
        ):
            figlib.aim(rig, prefix + "HandThumb" + str(l + 1), vec)
        wrist = joint(rig, prefix + "Hand")
        source = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
        # Preserve the figure library topology through the fingers. Cut inside
        # the doubled cloth so the open edge is never seen.
        bm = bmesh.new()
        bm.from_mesh(source.data)
        bm.transform(Matrix.Scale(1000, 4) @ Matrix.Translation(-wrist) @ source.matrix_world)
        bad = [
            v
            for v in bm.verts
            if v.co.y > 222 or v.co.y < -241 or abs(v.co.x) > 101 or abs(v.co.z) > 91
        ]
        bmesh.ops.delete(bm, geom=bad, context="VERTS")
        print("Forearm span", min(v.co.y for v in bm.verts), max(v.co.y for v in bm.verts))
        data = bpy.data.meshes.new(prefix + " arm")
        bm.to_mesh(data)
        bm.free()
        data.materials.append(flesh)
        result.append(g.group("Grip" if grip else "Brace"))
        o = g.attach(bpy.data.objects.new(prefix + " hand", data))
        k.smooth(o)
        o.modifiers.new("Skin", "SUBSURF").render_levels = 2
        print(
            prefix,
            len(data.vertices),
            "wrist space",
            [
                tuple(round(i, 1) for i in ((joint(rig, prefix + "Hand" + f) - wrist) * 1000))
                for f in ("Index1", "Index2", "Index3", "Pinky1", "Thumb3")
            ],
        )
        rolled_sleeve()
    bpy.context.scene.collection.children.unlink(reference)
    return result


def stage_props():
    result = []
    for name, builder in [("Plank", plank), ("Hammer", claw_hammer)]:
        result.append(g.group(name))
        builder()
    for j in range(4):
        result.append(g.group("Spike %d" % j))
        nail(j)
    result.extend(forearms())
    return result


def build():
    groups = []
    for name, builder in [
        ("Marionette", armature),
        ("Secretary", furniture),
        ("Reservoir", inkpot),
        ("Fruit dish", bowl),
        ("Roll", lambda: fruit(8)),
        ("Nib", pen),
    ]:
        groups.append(g.group(name))
        builder()
    # The library itself opens on the seated pose.
    import verse1

    verse1.pose("8", 1)
    groups.extend(stage_props())
    return groups


def study_model(view):
    if view == "p_face":
        face()
        return (0, -4, 64), 245, (-0.48, -1, 0.1)
    if view == "p_hands":
        hand(-1)
        before = len(g.current.objects)
        pen()
        mount("Holder", before, TIP, PEN_AXIS.to_track_quat("Z", "Y").to_matrix())
        return (10, -21, 4), 125, (-0.27, -1, 0.48)
    if view == "p_suit":
        coat()
        for s in SIDES:
            before = len(g.current.objects)
            hinge(ZERO, 16)
            cloth_limb("Sleeve", 84, 18, 15, s)
            mount(
                "Arm",
                before,
                (s * 59, 0, 115),
                V((s * 0.27, -0.14, -1)).to_track_quat("Z", "Y").to_matrix(),
            )
        return (0, 0, 68), 284, (-0.38, -1, 0.04)
    if view == "p_bar":
        bar()
        for x, y, z in HOOKS.values():
            cord("Thread", [(x, y, z - 4), (x * 0.81, y, -128)], 0.55, line)
        return (0, -53, -4), 343, (0.42, -1, 0.48)
    if view == "p_tangerines":
        bowl()
        return (0, 0, 59), 248, (-0.24, -1, 0.42)
    if view == "p_desk":
        furniture()
        inkpot()
        return (75, -95, 172), 575, (-0.45, -1, 0.53)
    if view == "p_board":
        plank()
        for j, (x, y) in enumerate(NAIL_XY):
            start = len(g.current.objects)
            nail(j)
            mount("Nail", start, (x, y, 46 + j * 6))
        return (0, 0, 27), 1210, (0.16, -1, 1.68)
    if view == "p_hammer":
        claw_hammer()
        return (130, 0, 50), 455, (0.19, -1, 0.36)
    raise KeyError(view)


def study(view, opts):
    group = g.group("Study")
    target, width, eye = study_model(view)
    g.current = None
    scene = bpy.context.scene
    r = scene.render
    r.engine = "CYCLES"
    r.resolution_x = int(opts.get("size", 640))
    r.resolution_y = r.resolution_x * 9 // 16
    r.resolution_percentage = 100
    c = scene.cycles
    c.samples = int(opts.get("spp", 6))
    c.seed = g.seed
    c.use_denoising = True
    c.max_bounces = 12
    c.transmission_bounces = 10
    c.sample_clamp_indirect = 3
    scene.world = bpy.data.worlds.new("Muslin")
    scene.world.color = (0.22, 0.173, 0.16)
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = -1.62
    root = k.empty("Millimetres", ZERO)
    root.scale = (0.001,) * 3
    for o in group.objects:
        if not o.parent:
            o.parent = root
    target = V(target) * 0.001
    width *= 0.001
    for xyz, energy, size in [((-0.65, -1, 1), 73, 0.54), ((0.7, 0.41, 0.7), 36, 0.43)]:
        d = bpy.data.lights.new("Reflector", "AREA")
        d.energy = energy * width**2
        d.size = size * width
        lamp = g.attach(bpy.data.objects.new("Reflector", d))
        lamp.location = target + width * V(xyz)
        lamp.rotation_euler = (target - lamp.location).to_track_quat("-Z", "Y").to_euler()
    k.camera(view, target + V(eye).normalized() * width * 2, target, 69)
    r.filepath = str(k.ROOT / "scratch/v1" / (opts.get("pass", "") + view + ".png"))
    bpy.ops.render.render(write_still=True)
