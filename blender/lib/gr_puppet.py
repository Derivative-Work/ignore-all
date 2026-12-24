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
    global lime, skin, hair, tea, ink, brass, steel, line, wool, seam
    global leather, shoe, linen, silk, walnut, worn, glass, oak, repair
    lime = finish("Oil and beeswax", "#9d5022", "#f0bb6b", 0.087, (11, 10, 1), 0.32, height=0.066)
    skin = paint()
    hair = paint(True)
    tea = finish("Sepia", "#462315", "#8a4623", 0.43)
    ink = finish("Indian ink", "#110a12", "#261615", 0.2, rough=0.24, height=0.018)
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


def colour(sh, base, factor, pigment):
    mix = sh.node("MixRGB")
    for i, value in enumerate(
        (factor, base, k.lin(pigment) if isinstance(pigment, str) else pigment)
    ):
        sh.set(mix.inputs[i], value)
    return mix.outputs[0]


def paint(crown=False):
    # All colour, including the eyes, lives below a single satin finish.
    if crown:
        m = finish("Walnut stain", "#301713", "#512918", 0.067, (9, 7, 1.2), 0.53, height=0.055)
    else:
        m = finish("Old distemper", "#d39561", "#efbc82", 0.085, (8, 7, 1), 0.56, height=0.045)
    sh = Shader(m)
    n = sh.tree.nodes
    bs = n["Principled BSDF"]
    pos = sh.node("TexCoord").outputs["Object"]
    color = n["Color Ramp"].outputs[0]
    noise = n["Noise Texture"].outputs[0]
    if crown:
        wear = [((-8, -5, 84.9), 3.55), ((4, 1, 85.9), 4.3)]
    else:
        import subprocess

        subprocess.run(
            [str(k.ROOT / ".venv/bin/python"), "-B", str(k.ROOT / "blender/lib/gr_paint.py")],
            check=True,
        )
        axes = sh.node("SeparateXYZ")
        sh.set(axes.inputs[0], pos)
        uv = sh.node("CombineXYZ")
        for i, j, span, shift in ((0, 0, 80, 0.5), (1, 2, 90, 0)):
            sh.set(uv.inputs[i], sh.math("MULTIPLY_ADD", axes.outputs[j], 1 / span, shift))
        ink = sh.node("TexImage")
        ink.image = bpy.data.images.load(str(LIB.with_name("distemper.png")))
        ink.image.pack()
        sh.set(ink.inputs[0], uv.outputs[0])
        for s in SIDES:
            warmth = sh.fade(sh.math("MULTIPLY", sh.distance(pos, (s * 17, -30, 32)), 0.049))
            color = colour(sh, color, warmth, "#dc8555")
        front = sh.math("LESS_THAN", axes.outputs[1], -6)
        color = colour(sh, color, sh.math("MULTIPLY", front, ink.outputs[1]), ink.outputs[0])
        wear = [((0, -42.2, 31.2), 3.45), ((-1, -35.6, 8.1), 3.15)]

    jitter = sh.node("TexNoise")
    sh.set(jitter.inputs[0], pos)
    sh.set(jitter.inputs["Scale"], 0.55)
    warp = sh.node("VectorMath", operation="ADD")
    sh.set(warp.inputs[0], pos)
    sh.set(warp.inputs[1], jitter.outputs[1])
    v = sh.node("TexVoronoi", feature="DISTANCE_TO_EDGE")
    sh.set(v.inputs[0], warp.outputs[0])
    sh.set(v.inputs["Scale"], 0.33)
    crack = sh.math(
        "MULTIPLY",
        sh.math("LESS_THAN", v.outputs[0], 0.009),
        sh.math("MAXIMUM", 0, sh.math("MULTIPLY_ADD", jitter.outputs[0], 1.68, -0.56)),
    )
    color = colour(sh, color, crack, "#5e351d" if not crown else "#21100d")
    fibres = colour(sh, k.lin("#e5b780"), noise, "#ffebbe")
    if not crown:
        edge = sh.node("Attribute", attribute_name="Polished helix").outputs["Fac"]
        color = colour(
            sh,
            color,
            sh.math("MULTIPLY", edge, sh.math("MULTIPLY_ADD", noise, 2.85, -0.62)),
            fibres,
        )
    for pt, r in wear:
        d = sh.math("MULTIPLY", sh.distance(pos, pt), 1 / r)
        rough = sh.math("MULTIPLY_ADD", noise, 0.48, sh.math("MULTIPLY", jitter.outputs[0], 0.72))
        boundary = sh.math("ADD", d, rough)
        color = colour(sh, color, sh.math("MULTIPLY_ADD", boundary, -4.2, 6.68), "#f9ddae")
        color = colour(sh, color, sh.math("LESS_THAN", boundary, 1.30), fibres)
    sh.set(bs.inputs[0], color)
    sh.set(n["Bump"].inputs["Height"], sh.math("SUBTRACT", noise, crack))
    bs.inputs["Specular IOR Level"].default_value = 0.29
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


# Sawn profile: radius across the grain, depth, then centre along Y.
HEAD = [
    (0, 0.1, 0.1, -14),
    (1.8, 10.6, 13, -16),
    (5, 15.5, 18.5, -15),
    (9, 20.1, 22, -12),
    (16, 23, 25.7, -7),
    (24, 25.7, 28, -4.6),
    (33, 27.8, 31.2, -1.7),
    (42, 28.7, 32.4, 0.3),
    (52, 28.2, 33, 1.4),
    (62, 27.7, 31, 2.2),
    (70, 24, 27, 2.5),
    (76, 18, 21, 2.7),
    (80.3, 9.5, 11.4, 2.8),
    (82, 0.15, 0.15, 2.8),
]
PIN = 90.7


def carved_ear(y, z):
    """Relief in the blank, measured along and across the tilted ear."""
    v = z - 39
    u = y - 2.15 - 0.26795 * v
    if abs(v) > 14 or abs(u) > 11:
        return 0, 0

    def smooth(t):
        t = max(0, min(1, t))
        return t * t * (3 - 2 * t)

    def plane(x):
        return max(0, 1 - abs(x) ** 1.37) ** 1.64

    # Taper to a low lobe. The helix leaves the temple in front,
    # turns over the fork, and dies into the lobe at the back.
    a = (u + 0.39 * cos(v * 0.46)) / (5.37 + 0.112 * v)
    b = (v - 0.3) / 10.05
    rho = (abs(a) ** 2.35 + abs(b) ** 2.35) ** (1 / 2.35)
    if rho > 1.57:
        return 0, 0
    base = smooth((1.39 - rho) * 2.29)
    crest = smooth((a + 0.09 + 0.254 * (v - 3)) * 1.2 + 0.75) * smooth((v + 7.8) / 6.8)
    edge = (rho - 0.905) * 6.4
    rim = plane(edge / 1.57) * crest
    height = (1.82 + 0.064 * v + 0.108 * u) * base
    height += rim * 2.67
    height -= 1.13 * plane((edge - 2.42) / 1.86) * smooth((a - 0.27) * 1.32) * smooth((v + 7) / 6)
    # Concha, triangular fossa and the ascending fork of the antihelix.
    height -= 3.14 * plane(((u + 0.64) / 3.64) ** 2 + ((v + 1.49) / 4.87) ** 2)
    height -= 1.09 * plane(((u - 0.13) / 2.23) ** 2 + ((v - 4.56) / 2.13) ** 2)

    def cut(x, y, X, Y, r):
        dx, dy = X - x, Y - y
        t = max(0, min(1, ((u - x) * dx + (v - y) * dy) / (dx * dx + dy * dy)))
        return plane(sqrt((u - x - t * dx) ** 2 + (v - y - t * dy) ** 2) / r)

    stem = max(
        cut(-0.26, -5.54, 1.87, -3.07, 1.33),
        cut(1.87, -3.07, 2.24, 0.43, 1.53),
        cut(2.24, 0.43, 1.16, 2.42, 1.36),
    )
    fork = max(cut(1.16, 2.42, -2.64, 3.34, 1.13), cut(1.16, 2.42, 2.32, 5.89, 1.31))
    height += max(stem * 1.38, fork * 1.29)
    height += 2.19 * plane(((u + 3.25) / 1.48) ** 2 + ((v + 2.06) / 2.19) ** 2)
    height += 0.87 * plane(((u + 0.17) / 2.85) ** 2 + ((v + 8.09) / 2.88) ** 2)
    height += 0.079 * base * sin(3.6 * u + 0.45 * v + sin(0.71 * v))
    return height, plane(edge / 0.54) * crest


def face():
    polish = []
    # Keep the sampling on the face and refine around the ears alone.
    angles = [tau * i / 376 for i in range(376)]
    angles += [
        tau * (i + j / 4) / 376
        for i in range(376)
        if abs(cos(i * tau / 376)) < 0.51
        for j in (1, 2, 3)
    ]
    levels = [i * 82 / 194 for i in range(195)]
    levels += [(i + j / 3) * 82 / 194 for i in range(56, 130) for j in (1, 2)]
    angles.sort()
    levels.sort()

    # Leave the ears and nose in the blank. Narrow V-cuts mark the
    # temples, eyebrow ledges and the return under the cheek bones.
    def skull(u, v):
        a = angles[round(u * len(angles))]
        z = levels[round(v * (len(levels) - 1))]
        rx, ry, c = profile(HEAD, z)
        sa, ca = sin(a), cos(a)
        x = rx * sa
        y = c - ry * ca
        d = abs(x)
        # Shallow strokes along the sides from a flat chisel.
        scallop = abs(sin(13 * a + 0.29 * sin(z * 0.17 + a * 4))) ** 1.65
        y += 0.137 * ca * scallop
        x -= 0.139 * sa * scallop
        if ca > 0:

            def hill(a, b):
                return exp(-a * a - b * b)

            y += ca**0.6 * (
                1.65 * hill((d - 12) / 8, (z - 42.8) / 4.15)
                - 1.59 * hill((d - 10) / 13, (z - 49 + 0.085 * d) / 3.3)
                - 1.87 * hill((d - 18) / 7.3, (z - 33 - 0.23 * (d - 16)) / 5.4)
                + 0.76 * hill((d - 18) / 6.3, (z - 23 + 0.28 * (d - 17)) / 5.35)
                - 1.22 * hill(d / 10, (z - 18.8) / 3.4)
                + 0.86 * hill(d / 7, (z - 13.8) / 2)
                - 0.94 * hill(d / 7, (z - 8) / 4)
            )
            # Bridge and two small alae, planed at different angles.
            if 26 < z < 51 and d < 10:
                w, h = profile(
                    [
                        (26, 3, 0),
                        (28, 4.9, 3.4),
                        (31, 5.3, 7.8),
                        (33, 4.65, 7.1),
                        (41, 4.25, 3.74),
                        (48, 5.25, 1.13),
                        (51, 5, 0.0),
                    ],
                    z,
                )
                y -= h * max(0, 1 - (d / w) ** 1.56) ** 1.41 + 3.49 * hill(
                    (d - 4.13) / 1.92, (z - 29.9) / 2.12
                )
        relief, rub = carved_ear(y, z) if abs(sa) > 0.8 else (0, 0)
        polish.append(rub)
        return x + (relief if sa > 0 else -relief), y, z

    head = surface("Limewood head", skin, len(angles), len(levels) - 1, skull, True)
    head.data.attributes.new("Polished helix", "FLOAT", "POINT").data.foreach_set("value", polish)

    # Each long scallop is scooped out of the cap. Offset the field at
    # the parting so the short side combs the other way.
    def lock(u, t):
        a = tau * u
        b = atan2(sin(a), cos(a))
        brow = (
            28
            + 35.9 * exp(-((abs(b) / 1.54) ** 5))
            - 4.33 * exp(-(((b - 0.32) / 0.39) ** 2))
            + 4.2 * exp(-(((b - 0.73) / 0.22) ** 2))
            - 13 * exp(-(((abs(b) - 1.27) / 0.114) ** 2))
        )
        brow += 19.7 * exp(-(((abs(b) - 1.79) / 0.293) ** 4))
        z = brow + (82 - brow) * sin(pi * 0.5 * t)
        x, y, c = profile(HEAD, z)
        sweep = sin(1.93 * t)
        ang = a - 0.59 * sweep + 0.066 * sin(3 * a + t) * sweep
        wave = (
            19 * a
            + 0.85 * sin(5 * a + 1.7 * t)
            + 0.44 * sin(10 * a + 4 * t)
            + 0.15 * cos(2 * a - 9 * t)
        )
        gouge = abs(sin(wave)) ** 0.47
        ridge = 1.54 * gouge + 0.5 * abs(sin(wave * 2 - a)) ** 0.7 + 0.58 * sin(12 * a)
        ridge -= 0.92 * exp(-(((b - 0.686) / 0.052) ** 2))
        r = (1.54 + ridge) * min(1, 0.11 + 19 * t) * (1 - t**3)
        return (
            (x + r) * sin(ang),
            c - (y + r) * cos(ang),
            z + t * 2.83 + (0.82 * ridge + 0.68) * sin(pi * t),
        )

    surface("Gouged walnut hair", hair, 512, 80, lock, True, 0.58)
    eyelet((0, 0, PIN - 2.3), 2.94)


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


def digit(points, r, wood, nail, lateral=(1, 0, 0), writing=False):
    # Sweep a section along the three bones. Transport the grain with
    # the bend and cut the nail into the last phalanx.
    rows = [(i, *p) for i, p in enumerate(points)]

    def spine(t):
        return V(profile(rows, max(0, min(t, 3))))

    def frame(t):
        along = (spine(t + 0.014) - spine(t - 0.014)).normalized()
        up = along.cross(V(lateral)).normalized()
        return spine(t), up.cross(along), up

    def size(t):
        return (
            r
            * profile(
                [
                    (0, 1.21),
                    (0.69, 1.04),
                    (0.97, 1.13),
                    (1.29, 0.94),
                    (1.9, 0.91),
                    (2, 0.97),
                    (2.22, 0.86),
                    (2.62, 0.835),
                    (2.84, 0.74),
                    (2.96, 0.48),
                    (3, 0.007),
                ],
                t,
            )[0]
        )

    def finger(u, v):
        t = 3 * v
        org, w, n = frame(t)
        a = tau * u
        h = cos(a)
        if h > 0:
            h -= 0.115 * exp(-(((t - 2.58) / 0.36) ** 4)) * h**2
        pt = org + size(t) * (sin(a) * w + h * n)
        if writing:
            # Seat the three pads around the actual turned barrel.
            along = (pt - TIP).dot(PEN_AXIS)
            radial = pt - TIP - along * PEN_AXIS
            radius = 3.34
            if radial.length < radius:
                pt += radial.normalized() * (radius - radial.length)
        return pt

    o = surface("Phalanges", wood, 32, 72, lambda u, v: finger(-u, v), True)
    attr = o.data.attributes.new("Lime grain", "FLOAT_VECTOR", "POINT")
    for i, pt in enumerate(attr.data):
        a = -tau * (i % 32) / 32
        t = (i // 32) / 24
        pt.vector = (r * sin(a) + points[0][0], r * cos(a), t * 8)

    def plate(u, v):
        t = 2.28 + v * 0.574
        a = 0.102 * (2 * u - 1) * (0.52 + 0.48 * sin(pi * v) ** 0.32)
        return finger(a, t / 3) + frame(t)[2] * 0.039

    surface("Fingernail", nail, 14, 17, lambda u, v: plate(1 - u, v))
    rim = [plate(0, i / 16) for i in range(16, -1, -1)]
    rim.extend(plate(i / 16, 0) for i in range(1, 17))
    rim.extend(plate(1, i / 16) for i in range(1, 17))
    cord("Nail cut", rim, 0.063, tea)
    for t in (0.912, 1.994):
        linework(
            "Knuckle",
            lambda u: finger((u - 0.5) * 0.245, (t + 0.054 * sin(pi * u)) / 3),
            0.081,
            tea,
            20,
            True,
        )


def hand(s):
    hinge(ZERO, 9.3)
    palm = finish("Waxed palm", "#b8743b", "#dfaa70", 0.139, (7, 0.66, 6), 0.49, height=0.056)
    wood = finish(
        "Along the fingers", "#bc7b42", "#e8ae6f", 0.177, (8, 8, 0.83), 0.46, height=0.044
    )
    sh = Shader(wood)
    sh.set(
        sh.tree.nodes["Vector Math"].inputs[0],
        sh.node("Attribute", attribute_name="Lime grain").outputs["Vector"],
    )
    nail = finish("Cut nail", "#d59454", "#f7cb92", 0.24, rough=0.55, height=0.018)

    def back(u, v):
        w, d, h = profile(
            [
                (0, 7.26, 5.51, 1),
                (0.47, 13.6, 7.41, 1.45),
                (0.73, 12.37, 5.79, 1.27),
                (0.87, 11.59, 4.74, 1),
                (0.967, 9.15, 2.1, 1),
                (1, 0.1, 0.1, 1),
            ],
            v,
        )
        a = tau * u
        x = w * sin(a)
        return x, -1 - 21 * v - 0.87 * cos(a), h + d * cos(a) + 0.24 * cos(1.04 * x + pi) * v * v

    surface("Metacarpals", palm, 72, 38, back, True)
    oval("Thenar pad", (-s * 8, -12, -1), (6.5, 8.4, 5.66), palm)
    eyelet((-7 if s < 0 else 0, -9, 14), 2.9)
    if s < 0:
        paths = [
            [
                (8.66, -14.6, 2.3),
                (11.36, -25.8, 5.08),
                (16.5, -28.34, 2.36),
                (20.35, -29.16, -4.17),
            ],
            [(2.88, -17, 2.65), (5.26, -27.6, 2.1), (10.8, -31.6, -4.34), (19.12, -26.33, -7.13)],
            [(-3.18, -17, 1.85), (-1.1, -26.4, 0.9), (3.71, -30.5, -5.96), (8.56, -26.6, -9.18)],
            [(-8.84, -16, 1.29), (-7.14, -24, -0.15), (-3.5, -27.8, -6.26), (0.31, -24, -9.7)],
        ]
        thumb = [
            (9.8, -8.9, 0.65),
            (17.28, -11.27, 0.46),
            (22.7, -16.31, -0.7),
            (24.62, -22.34, -2.29),
        ]
    else:
        paths = []
        for i, dy in enumerate([1.35, 0, 2.61, 5.45]):
            x = i * 5.99 - 9
            paths.append(
                [
                    (x, -17, 2.3),
                    (x - 0.51, -27 + dy * 0.46, 1.4 - 0.28 * i),
                    (x - 0.37, -34 + dy, -5.19),
                    (x + i * 0.29, -34 + dy, -15.43 + 0.17 * i),
                ]
            )
        thumb = [(-10, -9, 1), (-15.2, -15, -1), (-18.48, -20.69, -5), (-19.78, -25.5, -11.2)]
    for pts, r in zip(paths, [2.55, 2.63, 2.42, 2.16]):
        digit(pts, r, wood, nail, writing=s < 0)
    digit(thumb, 3.16, wood, nail, (0.42, 0, s), writing=s < 0)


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
CARD = (20, -121, TABLE + 0.58)
STOCK = (124, 56, 1.16)
POT = (-13, -181, TABLE)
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
        a = 1.66 + tau * i / 3

        def leg(u, v):
            r = 18 + v * 93
            h = 29 - 19.8 * v**2 + 6 * sin(pi * v)
            w = 9 + 5 * v + 4 * v**12
            return (
                r * cos(a) - w * sin(a) * cos(tau * u),
                r * sin(a) + w * cos(a) * cos(tau * u),
                h + 9 * sin(tau * u),
            )

        surface("Cabriole", walnut, 32, 40, leg, True)
        oval("Slipper foot", (107 * cos(a), 107 * sin(a), 9), (16, 16, 9), walnut)
        ring((107 * cos(a), 107 * sin(a), 6), 14.5, 1, brass)
    top = lathe(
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
            (131.64, 230),
            (130.36, 230),
            (126.64, 230),
            (125.36, 230),
            (0, 230),
        ],
        walnut,
        224,
    )
    # The two strings are let flush into the walnut, under the card.
    top.data.materials.append(brass)
    for face in top.data.polygons:
        if face.index // 224 in (11, 13):
            face.material_index = 1
    for z, r in [(216, 132), (223, 143)]:
        ring((0, 0, z), r, 0.76, brass)
    for i in range(48):
        a = rng.uniform(0, tau)
        r = rng.uniform(99, 134)
        # Keep raised traces of polish off the footprint of the stock,
        # foot of the inkwell and the path of the rolling mandarin.
        x, y = r * cos(a) + DESK[0], r * sin(a) + DESK[1]
        if x < 84 and (-151 < y < -91 or (x + 10) ** 2 + (y + 181) ** 2 < 20**2) or y < -250:
            continue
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
    box("Seat rail", (0, 0, 110), (134, 105, 13), walnut, 5)
    box("Seat pad", (0, 0, 119), (130, 101, 13), leather, 6)
    cord(
        "Piping",
        g.rounded_path(
            [(x, y, 119) for x, y in [(-65, -50), (65, -50), (65, 50), (-65, 50)]], 11, True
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
                    (7, 108),
                    (0, 108),
                ],
                walnut,
            )
        rod((s * 54, -42, 44), (s * 54, 42, 44), 4.1, walnut, "Stretcher")
        rod((s * 54, 40, 110), (s * 55, 63, 270), 7, walnut, "Bent stile", 5)
        oval("Cap", (s * 55, 63, 270), (7, 7, 7), worn)
    for z in [193, 246]:
        box("Comb", (0, 41 + 0.15 * (z - 121), z), (111, 9, 23), walnut, 4)
        for s in SIDES:
            oval("Dowel", (s * 54, 36 + 0.15 * (z - 121), z), (2, 2, 2), brass)
    rod((-54, 0, 45), (54, 0, 45), 3.4, walnut, "Stretcher")
    paper = finish("Vellum", "#e5cda3", "#fff2d6", 2.1, (1, 2, 1), 0.7, height=0.19)
    box("Pasteboard", CARD, STOCK, paper, 0.49)


def inkpot():
    loc = POT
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
    lathe(
        "Ink reservoir",
        loc,
        [(0, 4.01), (12.99, 4.01), (12.99, 13), (12, 12.6), (0, 12.6)],
        ink,
        16,
    )
    ring((loc[0], loc[1], TABLE + 24), 8.8, 1.3, brass)
    roundel(
        "Pot lid", (loc[0] + 13, loc[1] - 15, TABLE + 24), 10, 3, brass, 0.78
    ).rotation_euler.y = -0.48


def _ramp(sh, value, lo, hi):
    node = sh.node("MapRange", interpolation_type="SMOOTHERSTEP")
    for slot, n in zip(node.inputs, (value, lo, hi)):
        sh.set(slot, n)
    return node.outputs[0]


def _noise(sh, pos, scale, detail=3):
    node = sh.node("TexNoise")
    sh.set(node.inputs[0], pos)
    sh.set(node.inputs["Scale"], scale)
    sh.set(node.inputs["Detail"], detail)
    return node


def rind(i):
    # All surface coordinates in this library are local millimetres. Slice a
    # 3-D field of glands with the surface so there is no pinching at the poles.
    m = finish(
        "Mandarin oil",
        ("#c54101", "#ce5301", "#c63801", "#cb4701")[i % 4],
        ("#ff7c07", "#fd8a0a", "#fc6906")[i % 3],
        0.094,
        rough=0.43,
        height=0.285,
    )
    sh = Shader(m)
    n = sh.tree.nodes
    bs = n["Principled BSDF"]
    pos = sh.node("TexCoord").outputs["Object"]
    shift = sh.node("VectorMath", operation="ADD")
    sh.set(shift.inputs[0], pos)
    sh.set(shift.inputs[1], (36.7 * i, 11.3 * i, -19.7 * i))
    field = shift.outputs[0]
    sh.set(n["Noise Texture"].inputs[0], field)
    cells = sh.node("TexVoronoi")
    sh.set(cells.inputs[0], field)
    sh.set(cells.inputs["Scale"], 1.16)
    pit = _ramp(sh, cells.outputs["Distance"], 0.439, 0.069)
    cuticle = _noise(sh, field, 1.36).outputs[0]
    fine = _noise(sh, field, 4.7, 2).outputs[0]
    fleck = sh.math("MULTIPLY_ADD", cuticle, 0.34, sh.math("MULTIPLY", 0.16, fine))
    height = sh.math("SUBTRACT", fleck, sh.math("MULTIPLY", 0.52, pit))
    bump = n["Bump"]
    sh.set(bump.inputs["Height"], height)
    sh.set(bump.inputs["Strength"], 0.445)
    # Build the yellow shoulder into the fruit, including the inside of
    # the stalk cup. Tiny cork scars are scattered in groups.
    stalk = sh.distance(pos, (0, 0, 18.3))
    shoulder = sh.math(
        "ADD", stalk, sh.math("MULTIPLY_ADD", n["Noise Texture"].outputs[0], 13, -6.5)
    )
    col = colour(
        sh,
        n["Color Ramp"].outputs[0],
        sh.math("MULTIPLY", 0.51, _ramp(sh, shoulder, 22, 3.5)),
        "#fc9a0d",
    )
    col = colour(sh, col, sh.math("MULTIPLY", 0.52, pit), "#923303")
    stain = _noise(sh, field, 0.34).outputs[0]
    scuff = _ramp(sh, sh.math("MULTIPLY_ADD", fine, 0.22, stain), 0.799, 0.897)
    # A couple of scabbed-over punctures, just a few glands across.
    bruises = {4: (-1.43, -15.87, 13.23), 7: (2.08, 23.13, 8.76)}
    if i in bruises:
        d = sh.distance(pos, bruises[i])
        d = sh.math("MULTIPLY_ADD", cuticle, 2.9, d)
        scuff = sh.math("MAXIMUM", scuff, _ramp(sh, d, 2.73 if i == 7 else 2.36, 1.64))
    col = colour(sh, col, scuff, "#773508")
    col = colour(sh, col, _ramp(sh, stalk, 4.2, 1.9), "#a9570b")
    sh.set(bs.inputs["Base Color"], col)
    sh.set(
        bs.inputs["Roughness"],
        sh.math("MULTIPLY_ADD", pit, 0.115, sh.math("MULTIPLY_ADD", cuticle, -0.218, 0.507)),
    )
    sh.set(bs.inputs["Specular IOR Level"], 0.29)
    sh.set(bs.inputs["Coat Weight"], 0.024)
    sh.set(bs.inputs["Coat Roughness"], 0.46)
    sh.set(bs.inputs["Coat Normal"], bump.outputs[0])
    return m


def _membrane():
    # Pulp beneath a thin film. A second, coarser layer of reticulated white
    # tissue follows the surface across neighbouring sacs. Let it break away
    # in patches, leaving a more transparent window on the middle of a lobe.
    pulp = finish("Satsuma pulp", "#ed5002", "#fc7a04", 2.6, rough=0.45, height=0.076)
    sh = Shader(pulp)
    n = sh.tree.nodes
    bs = n["Principled BSDF"]
    bs.subsurface_method = "RANDOM_WALK"
    for key, value in [
        ("Subsurface Weight", 0.64),
        ("Subsurface Scale", 0.0035),
        ("Subsurface Radius", (1.0, 0.53, 0.248)),
        ("Specular IOR Level", 0.28),
        ("Sheen Weight", 0.074),
        ("Sheen Roughness", 0.54),
    ]:
        sh.set(bs.inputs[key], value)
    vec = sh.node("SeparateXYZ")
    sh.set(vec.inputs[0], sh.node("Attribute", attribute_name="Vesicles").outputs["Vector"])
    juice, edge, fold = vec.outputs
    pos = sh.node("TexCoord").outputs["Object"]
    fleck = n["Noise Texture"].outputs[0]
    warp = _noise(sh, pos, 0.43)
    off = sh.node("VectorMath", operation="MULTIPLY_ADD")
    for s, v in zip(off.inputs, (warp.outputs[1], (3.02, 3.02, 2.12), pos)):
        sh.set(s, v)
    cells = sh.node("TexVoronoi", feature="DISTANCE_TO_EDGE")
    sh.set(cells.inputs[0], off.outputs[0])
    sh.set(cells.inputs["Scale"], 0.194)
    lace = _ramp(sh, cells.outputs["Distance"], 0.084, 0.004)
    islands = _ramp(sh, _noise(sh, pos, 0.145).outputs[0], 0.335, 0.61)
    film = sh.math("MULTIPLY", lace, sh.math("MULTIPLY_ADD", islands, 0.405, 0.061))
    film = sh.math("MULTIPLY_ADD", fleck, 0.112, film)
    colour_sacs = colour(sh, k.lin("#e95402"), juice, "#ff7809")
    col = colour(sh, colour_sacs, film, "#ffda9e")
    col = colour(sh, col, edge, "#fff0be")
    col = colour(sh, col, fold, "#a53904")
    sh.set(bs.inputs[0], col)
    sh.set(
        bs.inputs["Roughness"],
        sh.math("MULTIPLY_ADD", juice, -0.13, sh.math("MULTIPLY_ADD", film, 0.19, 0.49)),
    )
    sh.set(n["Bump"].inputs["Height"], sh.math("MULTIPLY_ADD", lace, 0.29, fleck))
    return pulp


def _pith():
    m = finish("Spongy albedo", "#c38c4b", "#fff6dd", 2.96, rough=0.84, height=0.26, nap=0.21)
    sh = Shader(m)
    n = sh.tree.nodes
    cells = sh.node("TexVoronoi")
    sh.set(cells.inputs[0], sh.node("TexCoord").outputs["Object"])
    sh.set(cells.inputs["Scale"], 3.07)
    gaps = _ramp(sh, cells.outputs["Distance"], 0.43, 0.136)
    sh.set(n["Bump"].inputs["Height"], sh.math("SUBTRACT", n["Noise Texture"].outputs[0], gaps))
    sh.set(n["Bump"].inputs["Strength"], 0.54)
    sh.set(
        n["Principled BSDF"].inputs[0],
        colour(sh, n["Color Ramp"].outputs[0], sh.math("MULTIPLY", 0.39, gaps), "#995c23"),
    )
    return m


def _segments(peel, h, pith, fibre):
    flesh = _membrane()
    rand = Random(g.seed)
    count = 11

    def seam(j, v):
        a = tau * j / count - 0.169
        return a + 0.046 * sin(4 * a + 0.19) + 0.028 * sin(2 * a) + 0.031 * sin(6 * v + 3 * a)

    for j in range(count):
        # The outer arc flattens just before it turns in to the two radial
        # faces. The two ends close on lone vertices, for random-walk SSS.
        def lobe(x, v, inside=0):
            b = pi * (v - 0.5)
            length = cos(b)
            left, right = seam(j, v), seam(j + 1, v)
            a = (left + right + (right - left) * x * (0.988 - 0.22 * inside)) / 2
            q = abs(x)
            # A staggered fan of tapered vesicles, wider at their growing end.
            u = (
                x * 6.38 * (0.67 + 0.33 * length)
                + 0.18 * sin(29 * v + 4 * x + j)
                + 0.21 * sin(10 * v - 7 * x + j)
                + 0.058 * sin(71 * v + 29 * x)
            )
            row = round(u)
            along = (
                v * (15 + 1.8 * sin(29 * row + j))
                + 0.22 * sin(23 * v + row)
                + 0.48 * sin(7.46 * row + j)
                + 0.135 * sin(14 * x + 26 * v)
            )
            t = along % 1
            sac = max(0, 1 - ((u - row) / (0.36 + 0.38 * t)) ** 2 - (2 * t - 1) ** 2) ** 0.56
            sac *= min(1, length * 2) * (1 - q**8)
            white = (
                0.58 * exp(-(((q - 0.953) / 0.055) ** 2))
                + 0.15 * q * q
                + 0.31 * exp(-(((v - 0.905) / 0.074) ** 2))
            )
            crease = 0.84 * q**44
            if inside:
                sac = 0
                crease = 0.91
            shoulder = (1.62 * q**6 + 0.72 * q**23) * length**1.44
            dent = (
                2.58
                + 0.61 * max(0, -cos(a)) * length**2
                + shoulder
                + length * (0.32 * sin(j * 1.7 + 5 * v) - 0.126 * sac)
            )
            normal = V((sin(a) * length, -cos(a) * length, sin(b)))
            pt = V(peel(a / tau, v)) - dent * normal
            pt.z += 0.18 * sin(b) ** 9
            if inside:
                pt.x *= 1 - 0.949 * inside
                pt.y *= 1 - 0.949 * inside
                # Converge on the straight central pith, without folding
                # the wall back on itself under either indented pole.
                pt.z += ((2 * v - 1) * (h - 6) - pt.z) * inside
            return pt, (sac, white, crease)

        # The hidden sides converge to a narrow inner edge. Use most of the
        # tessellation on the exposed surface. The rear lobes sit under peel.
        front = j in (0, 1, 2, 8, 9, 10)
        n, m = (94, 134) if front else (40, 56)
        path = [(2 * i / n - 1, 0) for i in range(n + 1)]
        path += [(1, t) for t in (0.05, 0.19, 0.42, 0.76, 1)]
        path += [(-1, t) for t in (1, 0.76, 0.42, 0.19, 0.05)]
        stride = len(path)
        verts = [lobe(0, 0)[0]]
        values = [0, 0.3, 0]
        faces = []
        for level in range(1, m):
            base = len(verts)
            for c, (x, inside) in enumerate(path):
                pt, data = lobe(x, level / m, inside)
                verts.append(pt)
                values.extend(data)
                a, b = base + c, base + (c + 1) % stride
                faces.append((0, b, a) if level == 1 else (a - stride, b - stride, b, a))
        pole = len(verts)
        verts.append(lobe(0, 1)[0])
        values.extend((0, 0.3, 0))
        faces.extend((base + c, base + (c + 1) % stride, pole) for c in range(stride))
        o = g.mesh("Membrane over sacs", ZERO, flesh, verts, faces, smooth=True)
        o.data.attributes.new("Vesicles", "FLOAT_VECTOR", "POINT").data.foreach_set(
            "vector", values
        )
        if not front:
            continue
        # Ragged, forked slivers on the membrane. Flatten them against the
        # lobe and taper both ends. Only the free tip lifts off the surface.
        pts = []
        threads = []

        def strand(x, v, dx, dv, width, phase, steps):
            for step in range(steps + 1):
                t = step / steps
                fray = sin(pi * t)
                s = (
                    x
                    + t * dx
                    + fray
                    * (
                        0.044 * sin(11 * t + phase)
                        + 0.025 * sin(28 * t - phase)
                        + rand.uniform(-0.012, 0.012)
                    )
                )
                w = v + t * dv + fray * (0.007 * sin(9 * t + phase) + rand.uniform(-0.003, 0.003))
                s = min(0.99, max(-0.99, s))
                pt = lobe(s, w)[0]
                normal = pt.normalized()
                across = V(
                    (
                        cos((seam(j, w) + seam(j + 1, w)) / 2),
                        sin((seam(j, w) + seam(j + 1, w)) / 2),
                        0,
                    )
                )
                sideways = across * (dv * 52) - normal.cross(across) * (dx * 5)
                sideways.normalize()
                radius = width * rand.uniform(0.59, 1.3) * (0.035 + fray**0.61)
                pt += normal * (0.046 + 0.037 * sin(13 * t + phase) + 0.22 * t**8)
                off = len(pts)
                pts.extend(
                    (pt - sideways * radius, pt + normal * (radius * 0.54), pt + sideways * radius)
                )
                if step:
                    for a in (off, off + 1):
                        threads.append((a - 3, a - 2, a + 1, a))

        for side in SIDES:
            start = rand.uniform(0.31, 0.49)
            strand(
                side * 0.96,
                start,
                -side * 0.031,
                0.926 - start,
                rand.uniform(0.037, 0.076),
                j + side,
                48,
            )
        for _ in range(rand.randint(3, 5)):
            x = rand.choice(SIDES) * rand.uniform(0.37, 0.96)
            v = rand.uniform(0.46, 0.81)
            dx = -x * rand.uniform(0.46, 1.41)
            dv = rand.uniform(-0.112, 0.117)
            phase = rand.uniform(0, tau)
            strand(x, v, dx, dv, rand.uniform(0.095, 0.163), phase, 25)
            for _ in range(rand.randint(1, 3)):
                t = rand.uniform(0.26, 0.87)
                strand(
                    x + t * dx,
                    v + t * dv,
                    dx * rand.uniform(0.17, 0.52),
                    rand.uniform(-0.066, 0.064),
                    rand.uniform(0.039, 0.118),
                    phase + t,
                    13,
                )

        g.mesh("Albedo filaments", ZERO, fibre, pts, threads, smooth=True)

    oval("Core", (0, 0, h - 5.73), (2.51, 2.63, 1.47), pith)


def _torn_peel(peel, zest, pith, fibre):
    # One rind torn open across the equator but still attached at the back.
    # b is latitude on the unpeeled fruit. The free edges spring out at
    # different angles. Keep the underside in its original seat in the bowl.
    rand = Random(g.seed)

    def notch(x, w):
        return exp(-(abs(x / w) ** 1.6))

    verts = []
    fringe = bpy.data.curves.new("Broken pith", "CURVE")
    fringe.dimensions = "3D"
    fringe.bevel_depth = 0.06
    fringe.bevel_resolution = 0
    fringe.use_fill_caps = True
    fringe.materials.append(fibre)
    g.attach(bpy.data.objects.new("Broken pith", fringe))

    indices = {}
    faces = []
    slots = []
    n = 576
    steps = 39
    lip = 9
    rows = 2 * steps + lip

    def vertex(p):
        # Join the two halves at the back and close each pole.
        key = tuple(round(c, 4) for c in p)
        if key not in indices:
            indices[key] = len(verts)
            verts.append(p)
        return indices[key]

    for upper in (False, True):
        strips = []
        for j in range(n):
            a = (j / n - 0.5) * tau
            front = max(0, min(1, (cos(a) + 0.70) * 2.38))
            side = abs(sin(a))
            if upper:
                # A short tongue over the crown and two longer curled ears.
                b = (
                    1.235
                    - 0.72 * side**2.28
                    + 0.086 * sin(4 * a + 1.1)
                    + 0.033 * cos(9 * a)
                    + 0.047 * notch(a - 0.28, 0.14)
                    + 0.56 * notch(a + 1.13, 0.134)
                    + 0.47 * notch(a - 1.38, 0.112)
                    - 0.23 * notch(a - 0.92, 0.21)
                )
                tip = min(1.377, b)
                flare = front * (1.59 + side * 2.72 + 1.29 * sin(4 * a + 1.2))
            else:
                b = (
                    -0.037
                    + 0.13 * side**2
                    + 0.14 * sin(3 * a - 0.57)
                    + 0.036 * cos(11 * a + 1)
                    - 0.41 * notch(a + 0.94, 0.094)
                    - 0.48 * notch(a - 0.55, 0.162)
                    - 0.29 * notch(a - 1.56, 0.089)
                )
                tip = b
                flare = front * (1.44 + 1.36 * side + 1.37 * sin(4 * a + 2.05))
            tip = front * tip + (1 - front) * 0.14
            tip += (
                front
                * (0.53 if upper else 0.89)
                * (
                    0.026 * sin(36 * a + upper)
                    + 0.018 * cos(65 * a - 1.2)
                    + 0.014 * sin(132 * a + upper)
                    + rand.uniform(-0.015, 0.015)
                )
            )
            pole = pi / 2 if upper else -pi / 2
            outer = []
            inner = []
            for step in range(steps + 1):
                b = pole + (tip - pole) * (step / steps)
                norm = V((sin(a) * cos(b), -cos(a) * cos(b), sin(b)))
                p = V(peel(a / tau, b / pi + 0.5))
                if upper:
                    p += norm * (flare * cos(b) ** 1.32)
                    p.z += front * (4.23 - 0.83 * sin(3 * a)) * sin(2 * b) * cos(b) ** 0.27
                else:
                    p += norm * (flare * max(0, (b + 1.31) / 1.51) ** 3.45)

                thick = 2.14 + (0.108 * cos(a * 13 + b * 2) + 0.064 * sin(a * 37 + b * 8)) * cos(b)
                inner.append(p - norm * thick)
                outer.append(p)
            # Close the cross section, with a thin orange flavedo and the
            # much deeper white sponge. Splinters run in the tear direction.
            strip = outer
            free = V((-sin(a) * sin(b), cos(a) * sin(b), cos(b))) * (-1 if upper else 1)
            high = 0.34 + 0.25 * sin(49 * a) + 0.13 * cos(89 * a) + rand.uniform(-0.15, 0.26)
            for cut in range(1, lip):
                t = cut / lip
                tuft = high + rand.uniform(-0.19, 0.21)
                root = outer[-1].lerp(inner[-1], t) + free * (front * tuft * sin(pi * t))
                strip.append(root)
                if cut >= 4 and front > 0.5 and rand.random() < 0.13:
                    delta = (
                        free + V((cos(a), sin(a), 0)) * rand.uniform(-0.93, 0.93)
                    ) * rand.uniform(0.35, 1.27)
                    radius = rand.uniform(0.035, 0.087) / fringe.bevel_depth
                    sliver = fringe.splines.new("POLY")
                    sliver.points.add(5)
                    for c, pt in enumerate(sliver.points):
                        u = c / 5
                        pt.co = (*(root + u * delta + norm * (0.14 * sin(4.8 * u))), 1)
                        pt.radius = radius * (0.08 + 0.92 * sin(pi * u) ** 0.56)
            strip.extend(reversed(inner))
            strips.append((front, strip))
        for j, (front, strip) in enumerate(strips):
            other, nxt = strips[(j + 1) % n]
            for row in range(rows):
                if not (front or other) and steps <= row < steps + lip:
                    continue
                face = tuple(
                    dict.fromkeys(
                        vertex(p) for p in (strip[row], nxt[row], nxt[row + 1], strip[row + 1])
                    )
                )
                faces.append(face[::-1] if upper else face)
                slots.append(int(row >= steps + 2))
    shell = g.mesh("Split rind", ZERO, zest, verts, faces, smooth=True)
    shell.data.materials.append(pith)
    shell.data.polygons.foreach_set("material_index", slots)


def _scar(i, h):
    # Irregular cork flanges around a desiccated stub. The solo fruit's
    # support mesh also drives its roll, so leave those vertices untouched.
    dry = finish("Cork", "#472311", "#965425", 2.1, (2, 2, 1), 0.71, height=0.12)
    ring = oval("Stalk button", (0, 0, h - 3.28), (3.77, 3.4, 1.03), dry)
    stem = rod((0, 0, h - 3), (cos(i), sin(i), h + 0.7 * sin(i)), 1.29, dry, "Snapped stem", 0.94)
    oval("Blossom scar", (0, 0, 3.55 - h), (1.6, 1.74, 0.8), dry)
    if i == 8:
        return
    for p in ring.data.vertices:
        x, y, z = p.co
        a = atan2(y, x)
        lobes = 0.81 + 0.106 * sin(5 * a + i) + 0.067 * cos(3 * a - i) + 0.053 * sin(11 * a)
        p.co = (x * lobes, y * lobes, z * (0.78 + 0.12 * cos(6 * a)) + 0.14 * sin(7 * a + i))
    for p in stem.data.vertices:
        a = atan2(p.co.y, p.co.x)
        p.co.x *= 0.78 + 0.11 * cos(7 * a + i)
        p.co.y *= 0.71 + 0.13 * sin(9 * a)
        if p.co.z > 0:
            p.co.z *= 0.43 + 0.23 * sin(3 * a + i) + 0.09 * sin(11 * a)
    k.bevel(stem, 0.081)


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
        pith = _pith()
        fibre = finish("Albedo threads", "#d3a66f", "#ffedc7", 3.81, rough=0.73, height=0.085)
        _segments(peel, h, pith, fibre)
        _torn_peel(peel, m, pith, fibre)
    else:
        surface("Mandarin", m, 128, 78, peel, True)
    _scar(i, h)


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
        # Individual seat heights measured against the fluted bowl and
        # neighbouring skins, including the lifted flap on fruit six.
        dz = (-1.5, -3.1, -0.6, 1.1, 2.0, 1.3, 6.15, 8.45)[i]
        o = mount("Clementine", before, V(p) + V((0, 0, dz)))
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


NAIL_XY = [(-521, 43), (-521, -59), (446, 61), (485, 4), (456, -53)]
PLANK_Y = -162
THICK = 36


def plank():
    import subprocess

    subprocess.run(
        [str(k.ROOT / ".venv/bin/python"), "-B", str(k.ROOT / "blender/lib/gr_stencil.py")],
        check=True,
    )
    m = finish("Sawn pine", "#a05e34", "#d39d68", 0.023, (1, 21, 20), 0.64, height=0.53)
    sh = Shader(m)
    bs = sh.tree.nodes["Principled BSDF"]
    coord = sh.node("TexCoord").outputs["Object"]
    uv = sh.node("VectorMath", operation="MULTIPLY_ADD")
    sh.set(uv.inputs[0], coord)
    sh.set(uv.inputs[1], (1 / 1080, 1 / 220, 0))
    sh.set(uv.inputs[2], (0.5, 0.5, 0))

    def grain_map(file):
        tex = sh.node("TexImage")
        tex.image = bpy.data.images.load(str(LIB.with_name(file + ".png")))
        if file != "pine":
            tex.image.colorspace_settings.name = "Non-Color"
        tex.image.pack()
        tex.extension = "EXTEND"
        sh.set(tex.inputs[0], uv.outputs[0])
        return tex.outputs[0]

    z = sh.node("SeparateXYZ")
    sh.set(z.inputs[0], coord)
    face = sh.math("GREATER_THAN", z.outputs[2], 17)
    inked = colour(sh, grain_map("pine"), grain_map("stencil"), k.col("oxblood"))
    sh.set(bs.inputs[0], colour(sh, sh.tree.nodes["Color Ramp"].outputs[0], face, inked))
    sh.set(sh.tree.nodes["Bump"].inputs["Height"], grain_map("sawn"))
    sh.set(sh.tree.nodes["Bump"].inputs["Strength"], 0.52)
    end = finish("Sawn ends", "#683819", "#b27848", 0.43, (1, 1, 1.8), 0.78, height=1.17)
    rough = Random(g.seed)
    path = [
        (-540, -104),
        (-533, -109),
        (-497, -110),
        (-408, -109),
        (-399, -106),
        (-361, -109),
        (362, -110),
        (371, -107),
        (420, -109),
        (535, -109),
    ]
    path.extend((539 - rough.random() ** 2 * 3.5, y) for y in range(-106, 101, 3))
    path.extend([(534, 103), (479, 110), (93, 109), (71, 107), (-10, 109), (-536, 110)])
    path.extend((-539 + rough.random() ** 2 * 3.1, y) for y in range(106, -103, -2))
    blank = solid("Stencilled plank", (0, 0, 18), path, THICK, m, 0.64)
    blank.data.materials.append(end)
    for polygon in list(blank.data.polygons)[2:]:
        if abs(polygon.center.x) > 535:
            polygon.material_index = 1
    grain = finish("Bruised fibre", "#713a1d", "#9e6032", 0.11, (1, 14, 9), 0.6)
    for s in SIDES:
        for i in range(27):
            x = s * rough.uniform(536, 539)
            y = rough.uniform(-101, 101)
            length = rough.uniform(3, 35)
            z = rough.uniform(1, 35)
            linework(
                "Splinter",
                lambda t: (x + s * t * 4, y + 0.55 * sin(pi * t), z + 0.64 * t),
                rough.uniform(0.17, 0.66),
                end,
                6,
                True,
            )
            if i % 3 == 1:
                linework(
                    "End check",
                    lambda t: (x - s * length * t, y + 0.31 * sin(6 * t), 36.07),
                    rough.uniform(0.11, 0.63),
                    grain,
                    9,
                    True,
                )
    # Cut the shank passages before easing their edges. The old nail
    # holes get residual bruising, with no decals over the live bores.
    bpy.context.view_layer.objects.active = blank
    for x, y in NAIL_XY:
        tool = box("Drift", (x, y, 18), (8.25, 6.65, 45), steel, 0, 0.17)
        cut = blank.modifiers.new("Cut nail hole", "BOOLEAN")
        cut.object = tool
        cut.operation = "DIFFERENCE"
        cut.solver = "EXACT"
        blank.modifiers.move(len(blank.modifiers) - 1, 0)
        bpy.ops.object.modifier_apply(modifier=cut.name)
        bpy.data.objects.remove(tool, do_unlink=True)
    for x, y in [(-499, -42), (382, -81), (-411, 66), (514, 44)]:
        oval("Bruise", (x, y, 36), (6.5, 5.2, 0.49), grain)
        box("Cut hole", (x, y, 36.5), (6.3, 4.4, 0.31), ink, 0.13, 0.17)
        linework("Split", lambda t: (x - 28 * t, y + 1.6 * sin(t * 6), 36.06), 0.49, tea, 10, True)


def nail(i):
    bend = (0.039, -0.033, 0.028, -0.041, 0.025)[i]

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


# The face origin and the haft axis are shared with the strike and fist.
HAFT_Z = 64
GRASP = V((245, 94, HAFT_Z + 26))


def claw_hammer():
    # Rounded poll and ground face, forged eye and bright dressed bevels.
    iron = finish("Forged iron", "#211e21", "#685954", 0.17, (1, 1, 3), 0.38, 0.74, 0.13)
    grind = finish("Draw filed steel", "#70655c", "#d8c9b1", 0.37, (1, 2, 9), 0.275, 0.86, 0.051)
    handle = finish("Hickory", "#64301a", "#e1a359", 0.036, (0.52, 10, 12), 0.34, height=0.13)
    lathe(
        "Crowned face",
        ZERO,
        [
            (0, 0),
            (4, 0.046),
            (8, 0.19),
            (12, 0.43),
            (14, 0.65),
            (15.5, 2),
            (15.65, 3.4),
            (15.5, 12),
            (15, 13),
            (13.5, 14),
            (0, 14),
        ],
        grind,
        96,
    )
    lathe(
        "Bell neck",
        ZERO,
        [
            (0, 13),
            (14.9, 13),
            (14.2, 14),
            (11.4, 17),
            (9.45, 21),
            (9.2, 25),
            (9.7, 30),
            (11.2, 34),
            (14.6, 39),
            (15, 43),
            (0, 43),
        ],
        iron,
        80,
    )
    ring((0, 0, 12.4), 15.07, 0.46, grind)

    # A forged drift tapers across the cheeks toward the root of the claw.
    def section(u, v):
        z = 35 + v * 54
        rx, ry, c = profile(
            [
                (35, 10.5, 10.6, 0),
                (43, 16.5, 12, -0.8),
                (52, 20.5, 13, -1),
                (65, 22.6, 13.8, 0),
                (75, 21, 13.4, -1),
                (83, 17, 13, -3.7),
                (89, 12, 12.5, -5),
            ],
            z,
        )

        def rounded(t):
            return (1 if t >= 0 else -1) * abs(t) ** 0.46

        return c + rx * rounded(cos(tau * u)), ry * rounded(sin(tau * u)), z

    surface("Forged eye", iron, 96, 64, section, True)
    # Two swept prongs share the root. Their inside edges open into a V.
    for side in SIDES:

        def horn(u, v):
            a = 1.88 * v
            x = -6 + 42 * (1 - cos(a))
            z = 81 + 54 * sin(a)
            gap = 0.02 + 4.55 * max(0, (v - 0.42) / 0.58) ** 1.3
            width = 13.1 + 2.6 * v
            b = tau * u

            def soft(t):
                return (1 if t >= 0 else -1) * abs(t) ** 0.36

            h = (13.3 * (1 - v) ** 1.22 + 1.18) * soft(cos(b))
            return (
                x + cos(a) * h,
                side * (width + gap) / 2 + (width - gap) * 0.5 * soft(sin(b)),
                z - sin(a) * h,
            )

        tine = surface("Claw", iron, 56, 80, horn, True)
        tine.data.materials.append(grind)
        for face in tine.data.polygons:
            if face.index // 56 >= 76 or (
                face.index // 56 > 41 and abs((face.index % 56) - 28) < 6
            ):
                face.material_index = 1
        # Cap the narrow pulling tips.
        import bmesh

        bm = bmesh.new()
        bm.from_mesh(tine.data)
        bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=56)
        bm.to_mesh(tine.data)
        bm.free()
    # One-piece oval handle. The throat narrows below the eye,
    # straightens through the palm and swells at the butt.
    rows = [
        (-23.7, 0, 0),
        (-23, 8.25, 11),
        (-19, 9, 12),
        (20, 10.6, 13.6),
        (31, 10.8, 14.5),
        (62, 8.3, 11.8),
        (109, 7.9, 10.5),
        (168, 9.35, 11.65),
        (200, 10, 12),
        (292, 10, 12),
        (317, 12, 15),
        (327, 13.55, 17.7),
        (331, 13.1, 17),
        (333, 10, 13),
        (334, 0, 0),
    ]

    def haft(u, v):
        x = -23.7 + 357.7 * v
        w, h = profile(rows, x)
        return (
            x,
            w * cos(tau * u),
            HAFT_Z + h * sin(tau * u) + 1.85 * sin(pi * min(1, max(0, (x - 40) / 149))) ** 2,
        )

    surface("Hickory haft", handle, 80, 190, haft, True)
    for i in range(35):
        a = rng.random()
        t = rng.uniform(0.19, 0.93)
        linework(
            "Haft scar",
            lambda u: haft(a + 0.003 * sin(4 * u), t + 0.032 * u),
            0.16,
            worn if i % 3 else walnut,
            8,
            True,
        )
    box("Wedge", (-23.48, 0, HAFT_Z), (1.5, 14, 2.8), grind, 0.54)


def rolled_sleeve():
    # The elbow end continues past the frame. A turned cuff over the forearm.
    chambray = finish("Cotton drill", "#49445a", "#9992a0", 0.76, (2, 1, 4), 0.72, nap=0.11)
    g.weave(chambray, 1.12, 0.00013)
    for layer, (start, end, r) in enumerate(((169, 1030, 50), (144, 203, 48), (167, 212, 53))):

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

        surface("Rolled sleeve", chambray, 72, 125, shirt, True, 3.6)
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
            angles = (
                ((0.77, 1.84, 2.57) if j == 3 else (0.96, 2.01, 2.86))
                if grip
                else (0.07 + j * 0.041, 0.2, 0.08)
            )
            for l, bend in enumerate(angles):
                figlib.aim(
                    rig,
                    prefix + "Hand" + finger + str(l + 1),
                    (0.023 * s * (j - 1), -cos(bend), -sin(bend)),
                )
        for l, vec in enumerate(
            [(-s * 0.66, -0.86, -0.83), (-0.02, -1, -0.86), (0.79, -0.8, -0.13)]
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
        # Fit the pads to the oval, leaving room for the skin subdivision.
        if grip:
            for vert in bm.verts:
                extend = max(0, min(1, (vert.co.x - 10) / 11)) * max(
                    0, min(1, (-vert.co.y - 48) / 35)
                )
                vert.co.y -= 15 * extend
                vert.co.z -= 3 * extend
                x, y, z = vert.co + GRASP
                h = z - HAFT_Z
                d = ((y / 10.5) ** 2 + (h / 12.55) ** 2) ** 0.5
                if d < 1.14:
                    vert.co.y = y * 1.14 / max(0.001, d) - GRASP.y
                    vert.co.z = h * 1.14 / max(0.001, d) - 26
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
    for j in range(len(NAIL_XY)):
        result.append(g.group("Spike %d" % j))
        nail(j)
    result.extend(forearms())
    return result


def build():
    import subprocess

    subprocess.run(
        [str(k.ROOT / ".venv/bin/python"), "-B", str(k.ROOT / "blender/lib/gr_pen.py")], check=True
    )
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
        return (0, -4, 44), 178, (-0.48, -1, 0.1)
    if view == "p_hands":
        hand(-1)
        before = len(g.current.objects)
        pen()
        mount("Holder", before, TIP, PEN_AXIS.to_track_quat("Z", "Y").to_matrix())
        return (10, -21, 4), 120, (-0.27, -1, 0.48)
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
