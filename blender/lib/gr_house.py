"""Wall bays face local -Y."""

from math import cos, pi, sin, tau
from gr_kit import (
    ball,
    crystal,
    rng,
    cloth,
    tassel,
    rope,
    pile,
    red,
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
from gr_props import coupe, tumbler, lamp, napkin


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
    pane = crystal(1.49, (1, 0.992, 0.985), 0.047)
    tree = pane.node_tree
    dust = tree.nodes.new("ShaderNodeTexNoise")
    dust.inputs["Scale"].default_value = 746
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    low, high = ramp.color_ramp.elements
    low.position = 0.627
    low.color = (0.032, 0.032, 0.032, 1)
    high.position = 0.754
    high.color = (0.47, 0.47, 0.47, 1)
    tree.links.new(dust.outputs[0], ramp.inputs[0])
    tree.links.new(ramp.outputs[0], tree.nodes["Principled BSDF"].inputs["Roughness"])
    # Attenuate the reflection at both surfaces without mixing refracted and
    # unrefracted views of the marquee.
    tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.163
    for x, width in [(-1.512, 0.682), (0, 2.283), (1.512, 0.682)]:
        for z, h in ((1.985, 2.147), (3.229, 0.329)):
            box("Plate glass", (x, 0.009, z), (width, 0.008, h), pane, 0.002)
    box("Transom", (0, -0.011, 3.068), (3.682, 0.071, 0.046), wood, 0.006)
    for x in (-0.57, 0, 0.57):
        box("Fanlight muntin", (x, -0.021, 3.255), (0.031, 0.036, 0.357), brass, 0.005)
    curtain_velvet = pile("oxblood", True)
    for x in (-1.148, 1.148):
        box("Mullion", (x, 0, 2.2), (0.065, 0.107, 2.62), wood, 0.01)
        box("Catch", (x, -0.069, 1.124), (0.042, 0.033, 0.132), brass, 0.009)
        rod((x, -0.097, 1.139), (x + 0.089, -0.097, 1.139), 0.012, brass)
    for s in (-1, 1):

        def curtain(u, v):
            width = 0.274 + 1.47 * abs(v - 0.32) ** 2
            return (
                s * (1.94 - width * u),
                -0.212 + 0.054 * sin(33 * u + 3 * v) - 0.11 * u,
                0.695 + 2.86 * v,
            )

        surface("Looped velvet", curtain_velvet, 136, 87, curtain, thickness=0.004)
        cord("Selvedge", [curtain(1, i / 96) for i in range(97)], 0.007, curtain_velvet)
        for dz in (0, 0.026):
            rope(
                "Tieback",
                [
                    (
                        s * (1.846 + 0.17 * cos(tau * j / 80)),
                        -0.268 - 0.126 * sin(tau * j / 80),
                        1.609 + dz - 0.042 * sin(tau * j / 80),
                    )
                    for j in range(81)
                ],
                0.017,
            )
        tassel(s * 1.78, -0.408, 1.579)


def bottle(x, y, z, height, colour):
    r = 0.034 + 0.009 * rng.random()
    profile = [
        (0, 0.012),
        (0.73, 0),
        (0.94, 0.001),
        (1, 0.029),
        (1, 0.605),
        (0.95, 0.656),
        (0.45, 0.742),
        (0.36, 0.789),
        (0.36, 0.917),
        (0.46, 0.92),
        (0.46, 0.956),
        (0.333, 0.96),
        (0.27, 0.95),
        (0.27, 0.785),
        (0.38, 0.717),
        (0.9, 0.604),
        (0.91, 0.042),
        (0, 0.045),
    ]
    lathe("Bottle", (x, y, z), [(r * w, height * v) for w, v in profile], colour, 28)
    lathe("Blank label", (x, y, z), [(r + 0.0005, height * v) for v in (0.157, 0.483)], cloth, 28)
    round_cap = brass if rng.random() < 0.56 else velvet
    rod((x, y, z + height * 0.95), (x, y, z + height), r * 0.46, round_cap)
    ring((x, y, z + height * 0.934), r * 0.46, 0.0018, brass)


def bar_stool(x, y, z):
    lathe(
        "Swivel",
        (x, y, z),
        [
            (0, 0),
            (0.187, 0),
            (0.19, 0.015),
            (0.177, 0.026),
            (0.069, 0.065),
            (0.046, 0.091),
            (0.029, 0.142),
            (0.029, 0.603),
            (0.052, 0.637),
            (0.127, 0.66),
            (0.127, 0.683),
            (0, 0.683),
        ],
        brass,
    )
    ring((x, y, z + 0.268), 0.175, 0.012, brass)
    for i in range(3):
        a = i * tau / 3
        rod((x, y, z + 0.243), (x + 0.175 * cos(a), y + 0.175 * sin(a), z + 0.268), 0.008, brass)
    lathe(
        "Swivel seat",
        (x, y, z + 0.677),
        [
            (0, 0),
            (0.168, 0),
            (0.183, 0.015),
            (0.184, 0.074),
            (0.174, 0.092),
            (0.144, 0.101),
            (0, 0.104),
        ],
        red,
    )
    ring((x, y, z + 0.749), 0.185, 0.004, velvet)


def service():
    box("Station", (-0.24, 0, 0.436), (0.811, 0.519, 0.872), wood, 0.019)
    box("Buffet", (-0.24, 0, 0.892), (0.855, 0.557, 0.043), wood, 0.019)
    for x in (-0.43, -0.05):
        frame(x, 0.47, 0.336, 0.727, -0.27, 0.021, brass)
        rod((x, -0.27, 0.657), (x, -0.319, 0.657), 0.018, brass)
        for i in range(5):
            box(
                "Pressed cloth",
                (x, 0.1, 0.93 + i * 0.028),
                (0.282, 0.211, 0.027),
                cloth,
                0.011,
                i * 0.023,
            )
    for s in (-1, 1):
        for t in (-1, 1):
            rod((0.592 + 0.214 * s, 0.162 * t, 0), (0.592 - 0.214 * s, 0.162 * t, 0.785), 0.016, wood)
        rod((0.592 + 0.213 * s, -0.171, 0.785), (0.592 + 0.213 * s, 0.171, 0.785), 0.015, brass)
    lathe(
        "Tray",
        (0.592, 0, 0.801),
        [(0, 0), (0.253, 0), (0.276, 0.031), (0.269, 0.033), (0.25, 0.006), (0, 0.006)],
        chrome,
    )
    napkin(-0.864, -0.422, 0.24)


def bar():
    box("Counter", (0, 0, 0.506), (2.43, 0.561, 1.012), wood, 0.038)
    box("Slab", (0, 0, 1.035), (2.52, 0.664, 0.068), wood, 0.023)
    for i in range(5):
        x = (i - 2) * 0.47
        frame(x, 0.538, 0.411, 0.765, -0.294, 0.023, brass)
        box("Pad", (x, -0.292, 0.538), (0.363, 0.037, 0.722), velvet, 0.017)
        rod((x, -0.27, 0.187), (x, -0.449, 0.187), 0.017, brass)
    rod((-1.191, -0.45, 0.187), (1.191, -0.45, 0.187), 0.027, brass)
    mirror = material("ivory", metal=1, rough=0.092)
    box("Silvered glass", (0, 0.241, 1.947), (2.448, 0.021, 1.754), mirror, 0.007)
    frame(0, 1.945, 2.458, 1.801, 0.241, 0.045, brass)
    colours = [glass, crystal(1.5, (0.92, 0.435, 0.134)), crystal(1.5, (0.48, 0.097, 0.091))]
    for z in (1.48, 1.9, 2.32):
        box("Shelf", (0, 0.173, z), (2.411, 0.25, 0.047), wood, 0.011)
        rod((-1.19, 0.047, z), (1.19, 0.047, z), 0.013, brass)
        for row in range(2):
            for i in range(19):
                if rng.random() < 0.24:
                    continue
                x = (i - 9) * 0.114 + 0.015 * row + rng.uniform(-0.009, 0.009)
                y = 0.094 + 0.089 * row + rng.uniform(-0.011, 0.011)
                if not row and z == 1.9 and i < 10:
                    tumbler(x, y, z + 0.024, 0)
                else:
                    bottle(x, y, z + 0.024, rng.uniform(0.236, 0.361), rng.choice(colours))
    for x in (-0.938, 0.953):
        for h in range(3):
            box("Linen", (x, -0.101, 1.085 + 0.03 * h), (0.244, 0.209, 0.03), cloth, 0.009, 0.028 * h)
    lathe(
        "Tray",
        (-0.471, -0.075, 1.07),
        [(0, 0), (0.218, 0), (0.238, 0.033), (0.231, 0.034), (0.213, 0.006), (0, 0.006)],
        chrome,
    )
    for i in range(6):
        a = i * tau / 6
        coupe(-0.471 + 0.147 * cos(a), -0.075 + 0.147 * sin(a), 1.076, 0)
    lathe(
        "Shaker",
        (-0.041, -0.083, 1.07),
        [
            (0, 0),
            (0.046, 0),
            (0.049, 0.018),
            (0.064, 0.183),
            (0.062, 0.196),
            (0.066, 0.199),
            (0.066, 0.213),
            (0.032, 0.235),
            (0.027, 0.251),
            (0.031, 0.254),
            (0.031, 0.281),
            (0, 0.283),
        ],
        chrome,
    )
    for z, r in ((1.271, 0.066), (1.325, 0.03)):
        ring((-0.041, -0.083, z), r, 0.0021, brass)
    lathe(
        "Soda siphon",
        (0.213, -0.065, 1.07),
        [
            (0, 0),
            (0.066, 0),
            (0.071, 0.026),
            (0.071, 0.217),
            (0.061, 0.242),
            (0.028, 0.264),
            (0.024, 0.291),
            (0.018, 0.291),
            (0.018, 0.267),
            (0.06, 0.22),
            (0.064, 0.019),
            (0, 0.018),
        ],
        glass,
    )
    for j in range(9):
        ring((0.213, -0.065, 1.103 + j * 0.021), 0.071, 0.0015, chrome)
    rod((0.213, -0.065, 1.342), (0.213, -0.065, 1.412), 0.029, chrome)
    cord(
        "Spout", [(0.213, -0.065, 1.389), (0.302, -0.065, 1.389), (0.323, -0.065, 1.367)], 0.008, chrome
    )
    rod((0.134, -0.065, 1.416), (0.216, -0.065, 1.404), 0.006, brass)
    ring((0.099, -0.224, 1.076), 0.046, 0.004, chrome)
    for j in range(-5, 6):
        d = (0.046**2 - (j * 0.008) ** 2) ** 0.5
        rod(
            (0.099 + j * 0.008, -0.224 - d, 1.077),
            (0.099 + j * 0.008, -0.224 + d, 1.077),
            0.001,
            chrome,
        )
    rod((0.139, -0.224, 1.076), (0.308, -0.224, 1.076), 0.006, chrome)
    import gr_kit as kit

    first = len(kit.current.objects)
    lamp()
    for obj in list(kit.current.objects)[first:]:
        obj.location.x += 0.417
        obj.location.y -= 0.091
        obj.location.z += 0.322
    # The rear booths leave a narrow opening on the raised terrace.
    bar_stool(0.362, -0.719, 0.24)
    bar_stool(0.091, -1.185, 0.24)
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
                    # The perimeter bays stop clear of the continuous cove trough.
                    inset = 0.754 if abs(i) == 3 else 0
                    centre = x - inset * (1 if i > 0 else -1) / 2
                    box("Cornice", (centre + s * (w - inset) / 2, y, h), (r, w + r, r), m, 0.012)
                    box("Return", (centre, y + s * w / 2, h), (w - inset, r, r), m, 0.012)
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
        box("Cove lip", (s * 6.457, 0, 4.354), (0.184, 12, 0.061), navy, 0.017)
        box("Gilt fillet", (s * 6.373, 0, 4.332), (0.034, 12, 0.018), brass, 0.006)
        source = box(
            "Concealed lamps",
            (s * 6.48, 0, 4.395),
            (0.086, 11.88, 0.012),
            material("key", glow=9),
            0.004,
        )
        # The cove throws an unbroken amber wash over the curved plaster return.
        wash = material("brass", rough=0.79, glow=0.262)
        surface(
            "Cove return",
            wash,
            4,
            32,
            lambda u, v: (s * (6.552 - 0.296 * v), 11.95 * (u - 0.5), 4.365 + 0.117 * sin(pi * v / 2)),
        )
        source.visible_camera = False
        source.visible_glossy = False
