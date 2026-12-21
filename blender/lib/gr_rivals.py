"""Verse three. Local dimensions in millimetres. Each library collection has a metre conversion root."""

import json
from math import sin, cos, pi, tau, exp
from random import Random

import bpy
from mathutils import Vector as V
import gr_kit as g
from gr_kit import ball, box, rod, roundel, cord, ring, surface, lathe, solid, rounded_path, face_frame
import sr_kit as k
from gr_backstage import paint, texture, Patina, lamp, pivot

LIB = g.library.with_name("rivals.blend")
SIGNS = json.loads((k.ROOT / "config/signs.json").read_text())
R = Random(g.seed)
U = R.uniform
S = (-1, 1)
PARTS = {
    "Studio": "studio",
    "Camera": "camera",
    "Screen": "screen",
    "SwitchHand": "switch_hand",
    "Panel": "panel",
    "Desk": "desk",
    "Recorder": "recorder",
    "Pad": "pad",
    "PenHand": "pen_hand",
    "Steps": "steps",
    "Bill": "poster",
    "House": "house",
    "Hat": "hat",
    "Rabbit": "rabbit",
}


def finishes():
    global steel, nickel, blue, ebony, cream, coral, rubber, brass, oil, gold
    g.materials()
    nickel = paint("#dadee4", 0.145, 1)
    steel = texture("#b5b3b5", 0.18, 0.32, (1, 11, 2), 0.000026, 0.84)
    blue = texture("#384056", 0.3, 0.27, (1, 1, 8), 0.000037, 0.86)
    ebony = paint("#231f26", 0.32, 0.31)
    cream = texture("#f4ebdb", 0.33, 0.27, depth=0.000048, metal=0.18)
    coral = paint("#e8491a", 0.24, 0.22)
    rubber = texture("#201b1f", 0.63, 0.61, depth=0.00009)
    brass = texture("#dc9a48", 0.14, 0.27, (1, 1, 6), 0.000047, 0.85)
    gold = texture("#e8a848", 0.09, 0.31, (1, 1, 4), 0.000064, 0.84)
    oil = paint("#392323", 0.54, 0.33)


def light(p, w, c, size, to=None, strip=0):
    o = lamp(V(p) * 0.001, w, c, size * 0.001, None if to is None else V(to) * 0.001, True)
    if strip:
        o.data.shape = "RECTANGLE"
        o.data.size_y = strip * 0.001
    return o


def studio_light():
    light((-560, -300, 3000), 320, "#fffaff", 1550, (0, 0, 900), 320)
    light((240, 1330, 2160), 186, "#ccd7ff", 1900, (0, -400, 1100), 180)
    light((-1680, -1600, 1390), 118, "#fff1de", 460, (-200, 120, 1400), 1460)
    light((1420, -1300, 1470), 122, "#ffdfbd", 370, (0, -270, 1200), 1130)


def screw(p, r=3, front=False, m=None):
    x, y, z = p
    a = U(0, pi)
    o = roundel("Cheese head", p, r, r * 0.44, m or nickel, 0.19 * r)
    d = 0.22 * r
    if front:
        o.rotation_euler.x = pi / 2
        box("Slot", (x, y - d, z), (1.73 * r, 0.08 * r, 0.26 * r), ebony, 0.03 * r).rotation_euler.y = a
    else:
        box("Slot", (x, y, z + d), (1.73 * r, 0.26 * r, 0.08 * r), ebony, 0.03 * r, a)


def disc(p, r, h, m, b=0):
    o = roundel("Ferrule", p, r, h, m, b)
    o.rotation_euler.x = pi / 2
    return o


def path(points, r, m, b=10, name="Conduit"):
    return cord(name, rounded_path(points, b), r, m)


def ribs(p, r, h, m, count=40, width=1.2):
    x, y, z = p
    for i in range(count):
        a = tau * i / count
        box("Knurl", (x + r * cos(a), y + r * sin(a), z), (width, width, h), m, width * 0.22, a)


def worn(c):
    m = texture(c, 0.2, 0.31, depth=0.000055, metal=0.28)
    sh = Patina(m)
    mask = sh.mask(sh.noise(0.041, (1, 2, 1)), 0.582, 9)
    sh.tint("#967b65", mask)
    cut = sh.mask(sh.noise(0.043, (1, 2, 1)), 0.606, 23)
    sh.tint("#c7bdb5", cut)
    sh.set(sh.bs.inputs["Metallic"], sh.l("MULTIPLY_ADD", cut, 0.6, 0.25))
    return m


def lens(x, z, length, r):
    def barrel():
        h = length
        lathe(
            "Objective",
            (0, 0, 0),
            [
                (0, 0),
                (r + 5, 0),
                (r + 5, 9),
                (r, 12),
                (r, 17),
                (0.86 * r, 18),
                (0.86 * r, h - 18),
                (r, h - 16),
                (r, h),
                (r - 4, h),
                (r - 5, h - 9),
                (0, h - 10),
            ],
            ebony,
            80,
        )
        for t, d in [(8, r + 5), (15, r + 1), (23, 0.9 * r), (h - 16, r), (h - 2, r)]:
            roundel("Silver register", (0, 0, t), d, 3, nickel, 0.7)
        ribs((0, 0, (h + 6) / 2), r * 0.87, h - 48, blue, 52, 2.1)
        roundel("Inner shroud", (0, 0, h), r - 3, 2, rubber, 0.6)
        for t in (1, 2, 3):
            ring((0, 0, h + 1), r - 3 - t * 2, 0.9, blue)
        ball("Coated optical glass", (0, 0, h - 5), (r - 9, r - 9, 17), paint("#352640", 0.1, 0.79))
        if r > 48:
            lathe(
                "Sunshade",
                (0, 0, 0),
                [(r, h - 4), (r + 12, h + 40), (r + 12, h + 44), (r + 10, h + 44), (r - 4, h)],
                ebony,
                96,
            )
            ring((0, 0, h + 44), r + 11, 1.4, nickel)

    pivot("Lens", (x, -404, z), barrel).rotation_euler.x = pi / 2


def camera_body():
    grip = worn("#2e2933")
    box("Cast magnesium", (0, 0, 0), (393, 692, 466), cream, 47).modifiers[0].segments = 9
    for y, d, m in [
        (-326, 53, coral),
        (-355, 12, nickel),
        (-361, 10, blue),
        (312, 12, steel),
        (350, 62, blue),
    ]:
        box("Gasket", (0, y, 0), (387, d, 454), m, min(d * 0.39, 20))
    for s in S:
        x = s * 197
        box("Inspection cover", (x, 28, 0), (7, 486, 337), blue, 3)
        box("Removable panel", (x + s * 4, 28, 0), (8, 480, 330), cream, 4)
        for z in (-127, -99):
            box("Coach line", (x + s * 9, 4, z), (4, 551, 38 if z == -127 else 6), coral, 2)
        for i in range(19):
            y = -77 + i * 16
            box("Heat slot", (s * 206, y, 55), (5, 7, 114), ebony, 2)
            box("Vent lip", (s * 209, y + 3, 55), (6, 4, 115), steel, 2)
        for y in (-196, 252):
            for z in (-149, 149):
                rod((x, y, z), (x + s * 11, y, z), 5, nickel)
        path(
            [(s * 103, -195, 202), (s * 103, -195, 297), (s * 103, 121, 297), (s * 103, 121, 202)],
            13,
            grip,
            37,
        )
        for y in (-195, 121):
            roundel("Foot", (s * 103, y, 241), 22, 24, nickel, 5)
        for y in (-129, 53):
            box("Latch", (s * 196, y, 183), (16, 76, 21), steel, 4)
            box("Thumb catch", (s * 205, y, 185), (12, 38, 29), grip, 4)
        disc((s * 132, 409, -142), 44, 65, steel, 5)
        path([(s * 132, 413, -142), (s * 245, 490, -161), (s * 289, 726, -237)], 14, nickel, 61)
        rod((s * 280, 677, -222), (s * 320, 879, -284), 23, grip)
    disc((0, -377, 4), 182, 26, steel, 4)
    disc((0, -394, 4), 174, 14, blue, 5)
    disc((0, -403, 4), 165, 7, steel, 3)
    for i in range(12):
        a = tau * i / 12
        screw((154 * cos(a), -408, 4 + 154 * sin(a)), 4, True)
    disc((0, -420, 4), 31, 37, ebony, 6)
    disc((0, -441, 4), 22, 8, nickel, 2)
    lens(0, 105, 181, 56)
    lens(-95, -46, 106, 43)
    lens(95, -46, 86, 38)
    box("Finder", (0, 282, 249), (231, 281, 194), steel, 24)
    box("Rubber shade", (0, 454, 248), (214, 135, 173), rubber, 11)
    box("Eye glass", (0, 523, 248), (187, 4, 145), blue, 2)
    # Service paint polished through around the grab on the access door.
    path([(-196, -164, 96), (-237, -164, 96), (-237, -164, -53), (-196, -164, -53)], 10, grip, 17)
    for i in range(68):
        y = U(-192, -127)
        z = U(-53, 95)
        ball("Paint loss", (-205, y, z), (0.35, U(0.4, 1.7), U(0.7, 6)), steel)


def camera():
    def carriage():
        camera_body()
        lathe(
            "Hydraulic column",
            (0, 0, -1600),
            [
                (0, 93),
                (181, 93),
                (181, 162),
                (149, 178),
                (112, 202),
                (103, 239),
                (103, 907),
                (119, 927),
                (119, 962),
                (81, 976),
                (81, 1215),
                (131, 1238),
                (131, 1285),
                (0, 1285),
            ],
            steel,
        )
        for z, r, h, m in [
            (223, 124, 68, blue),
            (311, 106, 17, nickel),
            (854, 105, 28, coral),
            (975, 92, 18, blue),
            (1184, 116, 56, ebony),
            (1271, 137, 35, nickel),
        ]:
            roundel("Collar", (0, 0, z - 1600), r, h, m, 4)
        ring((0, 0, -556), 275, 15, ebony)
        for i in range(3):

            def foot():
                rod((0, 0, -542), (262, 0, -556), 13, nickel)
                box("Dolly", (226, 0, -1460), (424, 116, 75), blue, 22)
                for s in S:
                    box("Fork", (391, 36 * s, -1509), (71, 10, 89), nickel, 6)
                rod((391, -32, -1541), (391, 32, -1541), 59, rubber)
                rod((391, -46, -1541), (391, 46, -1541), 21, steel)

            pivot("Truck", (0, 0, 0), foot, i * tau / 3)
        box("Tilt head", (0, 0, -279), (286, 315, 102), blue, 16)
        for i in range(3):
            x = 61 * i - 71
            path(
                [
                    (x, 339, -119),
                    (x, 525, -182),
                    (x - 66, 405, -594),
                    (-114, 129, -781),
                    (-136, 92, -1511),
                    (-263, 289, -1590),
                    (-304, 933, -1590),
                    (-554, 1631, -1590),
                ],
                9 if i else 15,
                rubber,
                149,
            )
        path(
            [
                (-104, 334, -152),
                (-223, 489, -214),
                (-300, 297, -402),
                (-237, 46, -479),
                (-53, 15, -313),
            ],
            10,
            rubber,
            154,
        )

    pivot("Dolly camera", (-655, 350, 1600), carriage, 1.151)


def screen():
    def monitor():
        for y, w, h, d, b, m in [
            (96, 1048, 826, 246, 67, cream),
            (-23, 1053, 812, 36, 16, coral),
            (-48, 1044, 799, 26, 11, nickel),
            (-68, 1009, 761, 38, 18, ebony),
        ]:
            box("Enamel CRT surround", (0, y, 0), (w, d, h), m, b).modifiers[0].segments = 8
        phosphor = paint("#fff5ee")
        sh = g.Shader(phosphor)
        emission = sh.node("Emission")
        sh.set(emission.inputs[0], k.lin("#fff5ee"))
        sh.set(emission.inputs[1], 4.8)
        sh.set(sh.tree.nodes["Material Output"].inputs[0], emission.outputs[0])
        phosphor.cycles.emission_sampling = "NONE"

        def ellipse(a, r):
            def edge(t):
                return (1 if t > 0 else -1) * abs(t) ** 0.34

            return (468 * r * edge(cos(a)), -88 - 40 * (1 - r * r), 345 * r * edge(sin(a)))

        surface("Even phosphor", phosphor, 192, 18, lambda u, v: ellipse(tau * u, v), True)
        for r, d, m in [(1.013, 9, steel), (1.033, 3, nickel)]:
            cord("Bezel", [ellipse(tau * i / 192, r) for i in range(192)], d, m, True)
        for s in S:
            for i in range(17):
                box("Side vent", (524 * s, 17 + 8 * i, 12), (2, 4, 524), rubber, 1)
            for z in (-355, 355):
                screw((473 * s, -87, z), 6, True)
            rod((330 * s, 0, -411), (330 * s, 0, -1543), 40, nickel)
            roundel("Mount", (330 * s, 0, -464), 58, 140, ebony, 6)
            box("Runner", (330 * s, 0, -1570), (130, 760, 60), steel, 19)

    pivot("Studio monitor", (660, -220, 1690), monitor, -0.933)


def studio():
    aggregate = paint("#6c5d59", 0.39, 0.16)
    p = Patina(aggregate)
    v = p.node("TexVoronoi")
    v.feature = "F1"
    p.set(v.inputs[0], p.xyz)
    p.set(v.inputs["Scale"], 0.068)
    p.tint("#c1b4af", p.mask(v.outputs[0], 0.52, 27))
    p.tint("#342a29", p.mask(v.outputs[0], 0.72, 70))
    p.tint("#d9baa0", p.mask(v.outputs[0], 0.14, -42))
    box("Terrazzo", (0, 0, -75), (11200, 8100, 150), aggregate, 4)
    for i in range(-6, 7):
        box("Divider", (i * 872, 0, 0), (5, 8100, 0.6), steel)
    for i in range(-10, 11):
        x = i * 476
        box("Baffle", (x, 1790, 1740), (473, 104, 3480), blue, 9)
        for j in range(7):
            box(
                "Folded aluminium",
                (x + 65 * j - 195, 1710, 1680),
                (25, 123, 3360),
                steel if j == 3 else ebony,
                8,
            )
    for z, h in [(164, 325), (1050, 74), (2160, 205), (2390, 47)]:
        box("Soffit", (0, 1580, z), (9800, 200, h), coral, 9)
        for s in S:
            box("Raceway", (0, 1478, z + s * h / 2), (9800, 40, 16), nickel, 4)
    for x in (-1280, 1190):
        box("Enamel pier", (x, 1510, 1540), (285, 340, 3080), cream, 47)
        for s in S:
            box("Opal inset", (x + s * 68, 1332, 1540), (32, 26, 2790), paint("#ffdfbd", glow=6), 9)


def knuckle(p, r):
    x, y, z = p

    def axle(a, b, d, m):
        rod((x, y + a * r, z), (x, y + b * r, z), d * r, m)

    axle(-0.64, 0.64, 1.02, blue)
    axle(-1.28, 1.28, 0.49, nickel)
    for s in S:
        axle(s * 0.65, s * 1.08, 0.93, brass)
        axle(s * 1.08, s * 1.15, 0.73, ebony)
        axle(s * 1.18, s * 1.31, 0.37, brass)
        box(
            "Split pin", (x, y + s * r * 1.31, z), (r * 0.59, 0.26, r * 0.1), oil, 0.06
        ).rotation_euler.y = U(0, pi)


def finger(points, r):
    joints = list(map(V, points))
    for i, (a, b) in enumerate(zip(joints, joints[1:])):
        d = a - b
        h = d.length
        w = r * (0.83 + 0.09 * i)

        def link():
            box("Flexor", (0, 0, h / 2), (1.34 * w, 1.26 * w, h), blue, 2.2)
            for s in S:
                box("Cheek", (0, s * 0.83 * w, h / 2), (w * 1.23, 0.37 * w, h * 0.86), brass, 1.2)
                box(
                    "Lightening slot",
                    (w * 0.22, s * 1.02 * w, h * 0.49),
                    (w * 0.35, 0.32, h * 0.39),
                    oil,
                    0.15,
                )
            for z in (h * 0.29, h * 0.71):
                box("Tendon keeper", (-0.8 * w, 0, z), (0.56 * w, 1.37 * w, 2.7), nickel, 0.6)

        pivot("Phalanx", b, link).rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    for i, p in enumerate(joints[1:]):
        knuckle(p, r * (0.84 + 0.09 * i))
    ball("Terminal shoe", joints[0], (r * 0.98, r * 0.97, r * 1.23), brass)
    ball("Vulcanised pad", joints[0] + V((-1, 0, -r * 0.55)), (0.91 * r, 0.9 * r, 0.91 * r), rubber)
    for y in (-0.39, 0.39):
        path(
            [p + V((-r * 0.78 * (1 - i / 3), y * r, r * (i / 3))) for i, p in enumerate(joints)],
            0.82,
            nickel,
            6,
            "Piano wire",
        )


def manipulator(pen):
    wrist = V((189, 32, 89))
    fingers = [
        [(0, 0, 0), (9, 0, 29), (37, 0, 57), (85, 0, 75)],
        [(33, 23, 28), (26, 23, 47), (43, 23, 76), (87, 23, 84)],
        [(54, 45, 39), (37, 45, 56), (52, 45, 78), (94, 45, 83)],
        [(76, 67, 45), (59, 67, 54), (68, 67, 72), (104, 67, 76)],
        [(57, -27, 26), (78, -32, 29), (102, -33, 45), (135, -10, 66)],
    ]
    if pen:
        fingers[:3] = [
            [(14, 1, 48), (16, 2, 69), (42, 0, 88), (85, 0, 75)],
            [(26, 12, 34), (35, 20, 46), (51, 22, 73), (87, 23, 84)],
            [(52, 40, 24), (43, 42, 42), (56, 45, 72), (94, 45, 83)],
        ]
        fingers[4] = [(27, -12, 43), (54, -27, 32), (98, -29, 49), (135, -10, 66)]
    for i, points in enumerate(fingers):
        r = (8, 8, 7.6, 6.8, 9.5)[i]
        finger(points, r)
        a = V(points[-1])
        b = wrist + V((-14, (-23, 0, 14, 24, -25)[i], 0))
        rod(a, b, r * 0.87, blue)
        rod(a.lerp(b, 0.22), a.lerp(b, 0.67), r * 1.21, brass)
        for t in (0.25, 0.59, 0.65):
            rod(a.lerp(b, t), a.lerp(b, t + 0.024), r * 1.29, nickel)
        for y in (-2, 2):
            path(
                [
                    a + V((0, y, r)),
                    a.lerp(b, 0.36) + V((0, y, 17)),
                    b + V((11, y, 22)),
                    (219, 30 + y + i * 2, 103),
                ],
                0.98,
                steel,
                10,
                "Extensor",
            )
    path(
        [(97, -3, 69), (135, -8, 59), (165, 10, 69), (188, 31, 79), (169, 54, 71), (116, 74, 68)],
        6,
        blue,
    )
    knuckle(wrist, 19)
    for s in S:
        box("Wrist fork", (209, 32 + 20 * s, 89), (47, 8, 26), brass, 3)
        rod((214, 32 + 14 * s, 89), (214, 32 + 26 * s, 89), 5, nickel)
    for x, d, r, m in [
        (230, 19, 28, blue),
        (243, 10, 29, brass),
        (265, 36, 22, blue),
        (283, 7, 24, nickel),
        (708, 846, 14, nickel),
    ]:
        rod((x - d / 2, 32, 89), (x + d / 2, 32, 89), r, m)
    for x in range(253, 281, 6):
        rod((x, 32, 89), (x + 2, 32, 89), 24, brass)
    for i in range(3):
        path(
            [
                (165, 44 + i * 6, 97),
                (205, 48 + i * 6, 138),
                (241, 37 + i * 6, 158),
                (311, 41 + i * 6, 122),
                (354, 35 + i * 6, 98),
            ],
            2.6,
            rubber,
            28,
            "Cable",
        )


PANEL = V((-180, -693, 910))


def switch_hand():
    pivot("Traveller", PANEL + V((-74, -29, 40)), lambda: manipulator(False))

    def slide():
        for d, h, r, m in [
            (0, 95, 31, blue),
            (-53, 14, 32, brass),
            (-65, 10, 24, ebony),
            (324, 592, 21, steel),
        ]:
            rod((d - h / 2, 0, 0), (d + h / 2, 0, 0), r, m)
        box("Linear slide", (15, 0, 53), (58, 81, 127), blue, 7)
        for y in S:
            rod((15, y * 25, -357), (15, y * 25, 121), 10, nickel)

    pivot("Gantry slide", PANEL + V((788, 3, 129)), slide)

    def yoke():
        box("Bearing block", (0, 0, 0), (128, 114, 68), blue, 8)
        for s in S:
            roundel("Bush", (-19, s * 25, 34), 17, 14, brass, 2)

    pivot("Yoke", PANEL + V((822, 3, -49)), yoke)
    for s in S:
        rod((607 + s * 39, -1060, 860), (607 + s * 39, -414, 860), 12, nickel)
        box("Carriage foot", (607, -737 + s * 320, 431), (181, 58, 855), ebony, 9)


PITCH = 64
ROWS = 4
COLS = 8


def toggle_position(row, col):
    return PANEL + V(((col - 3.5) * PITCH, (row - 1.5) * 62, 10))


def panel():
    x, y, z = PANEL
    box("Console", (x, y, z - 482), (589, 338, 902), cream, 27)
    for h, d, m in [(-56, 25, coral), (-39, 10, nickel), (-23, 22, ebony), (-12, 8, steel)]:
        box("Skirt", (x, y, z + h), (612, 338, d), m, 4)
    top = texture("#8b8b94", 0.26, 0.37, (1, 15, 3), 0.000031, 0.74)
    plate = texture("#c5b8a8", 0.25, 0.34, (1, 7, 1), 0.000033, 0.67)
    scratch = paint("#c6bdbc", 0.46, 0.72)
    for i in S:
        box("Grip", (x + 289 * i, y, z - 2), (19, 333, 21), coral, 6)
        for j in S:
            path(
                [
                    (x + 266 * i, y + 119 * j, z - 5),
                    (x + 266 * i, y + 119 * j, z + 34),
                    (x + 266 * i, y + 147 * j, z + 34),
                    (x + 266 * i, y + 147 * j, z - 5),
                ],
                4,
                nickel,
                9,
            )
    for row in range(ROWS):
        a, b, c = toggle_position(row, 0)
        box("Brushed steel", (x, b - 9, z - 4), (550, 61.3, 8), top, 1.8)
        for s in S:
            for j in S:
                screw((x + 260 * s, b - 8 + j * 21, z + 0.7))
        for col in range(COLS):
            x1, y1, z1 = toggle_position(row, col)
            p = (x1, y1, z)
            roundel("Shakeproof washer", (x1, y1, z + 0.9), 13, 1.8, blue, 0.4)
            solid(
                "Retaining nut",
                (x1, y1, z + 3.5),
                [(11 * cos(i * tau / 6), 11 * sin(i * tau / 6)) for i in range(6)],
                4,
                nickel,
                0.61,
            )
            lathe("Socket", p, [(9, 5), (9, 11), (8, 12), (6, 12), (5, 9)], steel)
            ring((x1, y1, z + 10), 9, 0.53, nickel)
            ball("Bearing", (x1, y1, z1), (7, 7, 6), ebony)

            def lever():
                lathe(
                    "Bat",
                    (0, 0, 0),
                    [(3, 0), (3, 11), (4.3, 19), (4.6, 24), (4, 26), (2, 27), (0, 27)],
                    nickel,
                )
                lathe(
                    "Bakelite sleeve",
                    (0, 0, 0),
                    [(4, 14), (5, 14), (5.7, 23), (5.5, 25), (5, 26), (4, 26)],
                    ebony,
                )

            pivot(f"Throw {row} {col}", (x1, y1, z1), lever).rotation_euler.y = 0.56 * (-1) ** row
            box("Blank", (x1, y1 - 26, z + 0.46), (46, 15, 0.92), plate, 0.4)
            cord(
                "Engraving",
                [
                    (x1 + u, y1 - 26 + v, z + 0.94)
                    for u, v in rounded_path([(-18, -5), (18, -5), (18, 5), (-18, 5)], 2, True)
                ],
                0.23,
                oil,
                True,
            )
            for s in S:
                roundel("Rivet", (x1 + s * 20.6, y1 - 26, z + 1), 1.18, 0.87, nickel, 0.41)
            for j in range(R.choice((3, 6, 13, 24, 29))):
                a = U(-0.75, 0.72) + R.choice([0, pi])
                d = U(12, 23)
                cord(
                    "Scuff",
                    [
                        (x1 + (d + t) * cos(a), y1 + (d + t) * sin(a) + 0.2 * sin(t), z + 0.03)
                        for t in range(R.randint(3, 8))
                    ],
                    U(0.048, 0.167),
                    R.choice([blue, scratch]),
                )
    for s in S:
        box("Base strip", (x, y + 144 * s, z - 4), (551, 22, 8), blue, 2)
        for i in range(-23, 24):
            box("Cooling slot", (x + i * 11, y + s * 144, z), (5, 14, 0.6), rubber, 0.3)


DECK = V((-165, 0, 112))
PAD = V((170, -14, 124))


def desk():
    box("Formica", (0, 0, -40), (1790, 801, 80), cream, 22)
    for z, d, m in [(-67, 12, steel), (-26, 17, coral), (-12, 6, nickel)]:
        box("Desk fascia", (0, -399, z), (1742, 11, d), m, 4)
    box("Copy stand", (210, -15, 49), (305, 345, 98), ebony, 13)
    box("Trim", (210, -15, 92), (302, 344, 18), steel, 5)
    box("Blotter", (210, -15, 106), (299, 342, 12), texture("#663532", 0.88, 0.7), 4)
    for i in range(3):
        path(
            [
                (-246 + i * 43, 100, 51),
                (-232 + i * 45, 246, 29),
                (-303 + i * 23, 306, 5),
                (-36, 319 + i * 16, 4),
                (139 + i * 19, 411, -14),
            ],
            4,
            rubber,
            79,
        )


def reel():
    # Two stamped flanges with three swept, radiused cutouts. Each
    # annular patch connects a window boundary to its 120-degree sector.
    flange = texture("#d4d3da", 0.35, 0.26, (1, 6, 1), 0.000023, 0.89)
    for z in (6, 15):
        for i in range(3):
            inner = rounded_path([(-30, 32), (28, 32), (44, 75), (-41, 75)], 8, True)
            # Interpolate along the sides as well as rounding the corners.
            shape = []
            for a, b in zip(inner, inner[1:] + inner[:1]):
                n = max(1, int(abs(a.x - b.x) * 0.64), int(abs(a.y - b.y)))
                for j in range(n):
                    shape.append(a.lerp(b, j / n))

            def flange_point(u, v):
                angle, r = shape[round(u * len(shape))]
                angle /= 51
                # Extend each ray from the window centre to a sector edge.
                r0 = 51
                k1 = min(
                    1.04719755 / max(0.001, abs(angle)),
                    (37 if r < r0 else 36) / max(0.001, abs(r - r0)),
                )
                k2 = 1 + (k1 - 1) * v
                a = angle * k2 + tau * i / 3
                d = r0 + (r - r0) * k2
                return d * cos(a), d * sin(a), z

            o = surface("Pressed flange", flange, len(shape), 3, flange_point, True, 1.32)
            o.data.shade_flat()
            k.bevel(o, 0.36)
            o.modifiers.new("Normals", "WEIGHTED_NORMAL")
        ring((0, 0, z), 86.6, 0.79, nickel)
        for r in (22, 79, 82):
            ring((0, 0, z + 0.14), r, 0.29, steel)
    roundel("Bare arbor", (0, 0, 10), 28, 9, steel, 1)
    roundel("Bearing", (0, 0, 16), 16, 3, blue, 0.9)
    roundel("Trident", (0, 0, 19), 7, 6, nickel, 1)
    for i in range(3):
        a = i * tau / 3
        box("Dog", (9 * cos(a), 9 * sin(a), 19), (9, 4, 5), nickel, 1, a)
        screw((18 * cos(a), 18 * sin(a), 15.48), 1.74)
    for i in range(2):
        a = i * pi + 0.23
        box("Arbor slot", (24 * cos(a), 24 * sin(a), 15.16), (5.6, 2, 0.39), rubber, 0.16, a)


def knob(x, y, r):
    for h, d, t, m in [
        (1, 2, r + 3, nickel),
        (4, 4, r + 1, ebony),
        (12, 15, r, ebony),
        (20, 2, r - 2, steel),
        (21, 1, r - 4, nickel),
    ]:
        roundel("Potentiometer", (x, y, h), t, d, m, 0.45)
    ribs((x, y, 12), r, 12, blue, 36, 0.94)
    box("Index", (x, y + r * 0.61, 21.6), (1.35, r * 0.59, 0.45), oil, 0.2)


def recorder():
    def build():
        hide = texture("#492b2c", 0.58, 0.59, depth=0.00019)
        for z, d, w, h, m, b in [
            (-58, 108, 424, 366, hide, 19),
            (-18, 8, 426, 367, nickel, 4),
            (-9, 13, 421, 362, cream, 6),
            (-4, 8, 409, 350, steel, 4),
        ]:
            box("Luggage", (0, 0, z), (w, h, d), m, b)
        for s in S:
            for t in S:
                screw((191 * s, 163 * t, 1))
            box("Hasp", (126 * s, -184, -21), (41, 8, 36), nickel, 3)
            box("Catch", (126 * s, -189, -20), (28, 8, 14), blue, 2)
            box("Keeper", (64 * s, -187, -54), (25, 13, 22), nickel, 4)
            for i in range(9):
                box("Air slot", (s * 182, -130 + i * 5, 0), (22, 2, 1), rubber, 0.48)
            roundel("Turntable", (96 * s, 70, 1), 90, 2, cream, 0.8)
            ring((96 * s, 70, 2), 90, 1.2, nickel)
            pivot("Reel " + str(s), (96 * s, 70, 1), reel, 0.14 + s * 0.43)
        path(
            [(-64, -189, -54), (-61, -231, -54), (61, -231, -54), (64, -189, -54)],
            7,
            hide,
            19,
            "Carry strap",
        )
        box("Handle", (0, -231, -54), (93, 17, 22), hide, 7)
        for y in (-81, -79):
            box("Divider", (0, y, 1), (406, 1.4, 2), nickel, 0.52)
        box("Control bank", (0, -125, 2), (157, 82, 5), blue, 4)
        for j in range(6):
            x = (j - 2.5) * 23
            box("Transport recess", (x, -138, 5), (22, 44, 3), rubber, 1)
            box(
                "Piano key", (x, -138, 11), (20, 41, 12), cream if j != 0 else ebony, 2.2
            ).rotation_euler.x = -0.132
            for i in range(3):
                box("Key flute", (x, -150 + i * 3, 18.77 - i * 0.39), (15, 1.2, 1), steel, 0.37)
        for x in (-148, -106, 148):
            knob(x, -119, 15)
        box("Meter", (108, -118, 5), (53, 39, 10), ebony, 4)
        box("Dial", (108, -118, 10), (47, 31, 1), paint("#ffe0ac", 0.65, glow=0.7), 0.45)
        for j in range(31):
            a = (j - 15) * 0.041
            box(
                "Graduation",
                (108 + 30 * sin(a), -135 + 30 * cos(a), 10.65),
                (0.62, 4 if j % 5 == 0 else 2, 0.38),
                oil,
                0.12,
                -a,
            )
        rod((108, -132, 11), (89, -109, 11), 0.51, ebony)
        roundel("Stop", (89, -112, 11), 1, 2, brass)
        box("Escutcheon", (108, -130, 12), (39, 7, 3), ebony, 1)
        for x in (-123, 124):
            for y in (-151, -148):
                box("Grille edge", (x, y, 1), (72, 1.5, 1.3), nickel, 0.6)
        box("Head block", (0, -45, 3), (287, 56, 6), ebony, 4)
        box("Head plate", (0, -45, 8.5), (259, 46, 5), cream, 2)
        for x in (-117, 117):
            for y in (-61, -30):
                screw((x, y, 11.5), 2.3)
        for x in (-98, -61, 51, 105):
            lathe(
                "Guide",
                (x, -43, 11),
                [(0, 0), (9, 0), (9, 3), (6, 4), (6, 12), (9, 13), (9, 15), (0, 15)],
                nickel,
            )
            screw((x, -43, 26), 2)
        for x in (-36, -7, 22):
            box("Head shell", (x, -36, 19), (23, 27, 16), blue, 3)
            box("Laminations", (x, -47, 19), (17, 10, 14), steel, 3)
            box("Gap", (x, -52, 19), (0.62, 1, 11), rubber, 0.22)
            screw((x, -32, 27), 2.5)
            for j in S:
                box("Core", (x + 6 * j, -44, 27), (3, 9, 1), brass, 0.4)
        box("Pinch arm", (83, -51, 12), (44, 10, 3), nickel, 1, -0.52)
        roundel("Pinch roller", (76, -54, 21), 12, 15, rubber, 1.3)
        roundel("Cap", (76, -54, 29), 8, 2, nickel, 0.5)
        screw((76, -54, 30), 3)
        roundel("Capstan", (71, -36, 23), 3, 24, nickel, 0.6)
        for x in (-154, 154):
            for i in range(2):
                roundel("Input", (x + 18 * i, -51, 2), 8, 5, nickel, 1)
                roundel("Jack", (x + 18 * i, -51, 5), 4, 2, rubber, 0.7)
        for x in range(-6, 7):
            box("Vent", (x * 10, -100, 5), (5, 19, 2), rubber, 0.9)

    pivot("Quarter inch", DECK, build)


def leaf(x, y):
    curl = max(0, (abs(x) - 52) / 38) ** 3
    corner = max(0, (x - y - 147) / 61) ** 3
    return (
        x,
        y,
        0.1 + curl * (2.1 + 1.35 * sin(y * 0.064)) + corner * 14 + 3.6 * max(0, (y - 83) / 35) ** 2,
    )


def shorthand(r, x, y, w):
    # Joined hooks, backtracks and shallow cuts. There is no alphabet.
    a = r.uniform(-1, 1)
    freq = r.uniform(0.66, 2.24)
    sweep = r.choice(S)
    return [
        leaf(
            x + w * t + 2.8 * sin(t * freq * tau + 0.8) * sin(pi * t),
            y
            + 2.3 * sin(t * freq * pi + a)
            + sweep * (t**3 * 2.6 - 1)
            + 1.6 * cos(3 * t * pi + a)
            + 1.4 * sin(12 * t) * t,
        )
        for t in [i / 56 for i in range(57)]
    ]


def new_line():
    r = Random(g.seed)
    return [shorthand(r, x, -28, w) for x, w in [(-74, 12), (-58, 19), (-35, 8), (-23, 16)]] + [
        [leaf(-60 + 36 * i / 56, -34 + 0.41 * sin(i / 23)) for i in range(57)]
    ]


def pad():
    def build():
        stock = texture("#d1c6b4", 1.67, 0.73, depth=0.000039)
        edge = texture("#d9bf9c", 0.35, 0.77, (1, 1, 18), 0.000047)
        ink = paint("#4c393d", 0.7)
        ruling = paint("#926f66", 0.83)
        box("Pressboard", (0, 0, -11), (183, 239, 2), coral, 0.64)
        box("Block", (0, 0, -6.2), (179, 234, 8), edge, 1.2)
        for i in range(8):

            def page(u, v):
                x, y, z = leaf((u - 0.5) * (179 + 0.64 * sin(i)), (v - 0.5) * 234)
                return x + 0.9 * sin(i), y + 0.8 * cos(i), z * (0.11 + i * 0.116) - 2.25 + i * 0.28

            surface("Turned pages", stock, 32, 40, page, thickness=0.17)
        surface(
            "Top leaf",
            stock,
            84,
            96,
            lambda u, v: leaf((u - 0.5) * 180, (v - 0.5) * 234),
            thickness=0.19,
        )
        for x in (-0.61, 0.61):
            cord("Centre rule", [leaf(x, i) for i in range(-117, 118, 2)], 0.19, coral)
        for i in range(19):
            cord("Steno rule", [leaf(x, 91 - i * 11) for x in range(-90, 91, 2)], 0.161, ruling)
        for i in range(18):
            x = -81 + i * 9.5
            roundel("Punch", leaf(x, 108), 2.16, 0.21, oil, 0.09)
        cord(
            "Spiral",
            [
                (-81 + 9.5 * t, 116 - 8 * cos(t * tau), -3 + 11 * sin(t * tau))
                for t in [j / 48 for j in range(17 * 48 + 22)]
            ],
            0.78,
            nickel,
        )
        for i in range(11):
            for x in (-77, 9):
                stop = x + U(47, 70)
                if i in (4, 7) and x > 0:
                    continue
                while x < stop - 6:
                    w = min(stop - x, U(8, 21))
                    cord("Graphite", shorthand(R, x, 95 - i * 11, w), U(0.27, 0.51), ink)
                    x += w + U(2.8, 6.1)
        for i, line in enumerate(new_line()):
            cord(f"Minute {i}", line, 0.43 if i < 4 else 0.52, ink)

    pivot("Notebook", PAD, build)


def pencil():
    cedar = texture("#c78a57", 1.2, 0.62, (3, 3, 0.1), 0.000042)
    lead = paint("#261b21", 0.48, 0.24)
    lathe("Point", (0, 0, 0), [(0.17, 0), (0.39, 0.31), (0.94, 4), (1, 7)], lead, 24)
    lathe("Knife cut", (0, 0, 0), [(0.89, 3.7), (1.13, 4), (3.95, 16), (3.98, 19)], cedar, 12)
    solid(
        "Lacquer",
        (0, 0, 47),
        [(4.51 * cos(i * pi / 3), 4.51 * sin(i * pi / 3)) for i in range(6)],
        62,
        texture("#ffb11b", 0.6, 0.32, depth=0.000032),
        0.39,
    )
    for i in range(24):
        a = R.randrange(6) * pi / 3
        z = U(17, 75)
        cord(
            "Chipped edge",
            [(4.38 * cos(a), 4.38 * sin(a), z + d) for d in (0, U(0.6, 3.9))],
            U(0.09, 0.25),
            cedar,
        )
    roundel("Crimp", (0, 0, 80), 4.56, 10, brass, 0.44)
    for z in (76, 77, 78, 82, 84):
        ring((0, 0, z), 4.54, 0.23, nickel)
    roundel("Eraser", (0, 0, 86), 4.27, 6, texture("#a7483b", 1.4, 0.86), 1.43)


def pen_hand():
    def grip():
        manipulator(True)
        pivot("Stub", (-4, 12, 0), pencil).rotation_euler = (0.25, 0.541, 0)

    pivot("Writer", PAD + V((-69, -28, 6)), grip)


def limestone(c):
    m = texture(c, 0.043, 0.63, (1, 1, 1.2), 0.0014)
    p = Patina(m)
    p.tint("#473133", p.mask(p.noise(0.003, (3, 1, 0.33)), 0.55, 3))
    q = p.noise(0.102)
    p.tint("#37252a", p.mask(q, 0.67, 12))
    p.relief(p.noise(0.012, (1, 1, 1.7)), 0.006)
    p.relief(q, 0.0015)
    return m


def lantern(x, y, z, iron):
    amber = paint("#ffe0a3", glow=12)
    lathe(
        "Lamp shoe",
        (x, y, z),
        [(0, 0), (86, 0), (93, 11), (81, 25), (44, 39), (32, 97), (76, 115), (111, 122), (113, 134)],
        iron,
    )
    o = roundel("Frosted lantern", (x, y, z + 290), 108, 312, amber, 4, 151)
    o.visible_shadow = False
    for i in range(8):
        a = i * pi / 4
        rod(
            (x + 108 * cos(a), y + 108 * sin(a), z + 128),
            (x + 154 * cos(a), y + 154 * sin(a), z + 447),
            8,
            iron,
        )
    for h, r, d, m in [
        (144, 114, 11, brass),
        (429, 154, 12, brass),
        (451, 172, 28, iron),
        (468, 186, 12, brass),
    ]:
        roundel("Rail", (x, y, z + h), r, d, m, 3)
    lathe(
        "Hipped cap",
        (x, y, z + 469),
        [(190, 0), (192, 10), (148, 16), (95, 41), (51, 90), (32, 123), (15, 128), (3, 161)],
        iron,
        8,
    ).data.shade_flat()


def stage_door(masonry, iron):
    oak = texture("#452329", 0.008, 0.37, (23, 7, 1), 0.00037)
    paintwork = texture("#591d26", 0.005, 0.38, (19, 5, 1), 0.00038)
    box("Double door", (0, -52, 1200), (1300, 110, 2400), oak, 8)
    for s in S:
        for z, h in [(528, 610), (1540, 1210)]:
            x = s * 313
            box("Raised field", (x, -115, z), (411, 26, h - 88), paintwork, 10)
            for y, w, d, m in [(-113, 445, 54, oak), (-139, 483, 13, brass), (-136, 405, 14, oak)]:
                face_frame(x, y, z, w, h + w - 475, d, m)
        box("Scuffed kick", (312 * s, -114, 121), (576, 11, 201), brass, 3)
        box("Backplate", (85 * s, -131, 1091), (85, 24, 416), brass, 6)
        path(
            [(85 * s, -127, 965), (85 * s, -209, 965), (85 * s, -209, 1227), (85 * s, -127, 1227)],
            19,
            gold,
            44,
        )
        for z in (34, 207):
            for x in (52, 302, 571):
                screw((x * s, -122, z), 6, True)
        for j in range(7):
            box("Rustication", (s * 761, -106, 176 + j * 352), (228, 237, 344), masonry, 15)
    for x in (0, -621, 621):
        box("Astragal", (x, -119, 1195), (29, 36, 2380), iron, 5)
    for z, w, h, d in [(2468, 1860, 116, 301), (2560, 1970, 64, 385), (2616, 2030, 50, 441)]:
        box("Entablature", (0, -d / 2, z), (w, d, h), masonry, 12)
    for j in range(19):
        box("Dentil", ((j - 9) * 92, -311, 2475), (52, 64, 84), masonry, 4)
    box("Lamp bracket", (0, -244, 2688), (105, 576, 74), iron, 9)
    lantern(0, -516, 2725, iron)
    box("Stone threshold", (0, -191, 28), (1420, 491, 57), masonry, 12)


def balustrade(iron):
    def post(x, z, d):
        y = -2810
        box("Picket", (x, y, z + 428), (d, d, 874), iron, 3)
        for h, r in [(52, 1.84), (90, 1.22), (736, 1.26), (794, 1.43)]:
            box("Ferrule", (x, y, z + h), (r * d, r * d, 24), iron, 5)
        if d > 30:
            box("Socket", (x, y, z + 24), (105, 105, 48), iron, 6)
            roundel("Stop", (x, y, z + 845), 48, 20, brass, 4)

    for i in range(24):
        for j in (0, 1):
            post(-900 - 306 * (i + (j + 0.5) / 2), -190 * (i + 1), 41 if i % 3 == 0 and not j else 19)
    for i in range(25):
        post(-825 + i * 166, 0, 41 if i % 4 == 0 else 19)
    for z, d, m in [(843, 29, iron), (862, 14, brass), (656, 13, iron), (163, 14, iron)]:
        path(
            [(-8168, -2810, z - 4608), (-779, -2810, z), (3270, -2810, z), (3520, -2810, z + 133)],
            d,
            m,
            113,
            "Raked rail",
        )


def stair(i, mat):
    x, z = -900 - 306 * (i - 1), -190 * i

    # Dished nosing and two lanes worn into each step.
    def tread(u, v):
        y = -3000 + 3000 * v
        wear = exp(-(((v - 0.34) / 0.16) ** 2)) + 0.83 * exp(-(((v - 0.67) / 0.12) ** 2))
        chip = sum(h * exp(-(((v - b) / w) ** 2)) for h, b, w in damage)
        return (
            x - 345 + 349 * u + (6 * wear + chip) * (1 - u) ** 6,
            y,
            z - (1 - u) ** 2 * (16 * wear + chip * 0.59) + 1.3 * sin(v * 39 + i) * sin(2.2 * u + 0.57),
        )

    damage = [(U(3, 23), U(0.03, 0.97), U(0.003, 0.022)) for j in range(17)]
    o = surface("Worn nosing", mat, 8, 187, tread, thickness=68)
    k.bevel(o, 8)
    box("Riser", (x - 151, -1490, z - 144), (305, 2980, 196), mat, 9)
    box("Kerb", (x - 150, -2985, z - 20), (304, 159, 310), mat, 14)
    for j in range(8):
        y = U(-2720, -150)
        x1 = x + U(-296, -3)
        if j < 4:
            y = U(-116, -36)
        ball("Grit", (x1, y, z + 2), (U(2, 11), U(3, 9), U(3, 8)), oil)


def steps():
    iron = texture("#271e25", 0.06, 0.39, (1, 1, 3), 0.00039, 0.61)
    stone = [limestone(c) for c in ("#aa8068", "#947360", "#b79b84", "#95796a", "#9f8272")]
    mat = stone[2]
    box("Pointing", (0, 235, 90), (23000, 451, 12000), stone[1])
    blocks = g.Masonry()
    for j in range(-16, 18):
        for i in range(-9, 13):
            blocks.add(
                (i * 997 + j % 2 * 490, U(126, 133), 322 * j + 161), (989, 266, 315), R.choice(stone)
            )
    blocks.build("Dressed sandstone", 9, 3)
    for x in (-7830, -4510, -1035, 3330, 7170):
        z0 = min(0, (x + 985) * 0.62)
        for z, w, h, d in [
            (z0 - 40, 612, 712, 304),
            (z0 + 379, 518, 129, 238),
            (z0 + 480, 466, 78, 211),
            (z0 + 545, 534, 51, 263),
            (3991, 552, 138, 268),
            (4101, 685, 76, 325),
        ]:
            box("Pier", (x, -d / 2, z), (w, d, h), mat, 17)
        h = 3910 - z0 - 561
        box("Pilaster", (x, -62, 3910 - h / 2), (461, 206, h), stone[0], 17)
        for i in range(-3, 4):
            rod((x + i * 59, -153, z0 + 570), (x + i * 59, -153, 3923), 27, mat)
    for h, w in [(3460, 140), (3559, 172), (4150, 427), (4310, 551)]:
        box("String course", (0, -w / 2, h), (19500, w, 113), mat, 12)
    for i in range(24):
        stair(i + 1, R.choice(stone))
    for i in range(5):
        for j in range(4):
            box("Flag", (-452 + i * 905, -373 - j * 748, -79), (899, 739, 158), R.choice(stone), 6)
    box("Landing core", (1309, -1493, -2208), (4431, 2968, 4107), stone[3], 7)
    balustrade(iron)
    pivot("Performers entrance", (1734, 0, 0), lambda: stage_door(mat, iron))
    for x, y, z in [(-3195, -2651, -1520), (3038, -2666, 0)]:
        lathe(
            "Cast standard",
            (x, y, z),
            [
                (164, 0),
                (166, 56),
                (149, 78),
                (113, 116),
                (100, 308),
                (88, 459),
                (56, 532),
                (47, 570),
                (39, 1880),
                (72, 1923),
                (71, 1956),
                (44, 1968),
                (44, 2020),
            ],
            iron,
        )
        for t, r in [(76, 149), (470, 93), (542, 62), (601, 53), (1861, 48), (1950, 76)]:
            roundel("Collar", (x, y, z + t), r, 18, brass, 4)
        lantern(x, y, z + 2017, iron)
    for x in (-3760, 3768):
        rod((x, -175, -3230), (x, -175, 5500), 59, iron)
        for z in range(-2400, 4950, 934):
            roundel("Bell", (x, -175, z), 72, 68, iron, 6)
            box("Cramp", (x, -69, z), (46, 131, 31), iron, 2)
    # Further flight and lit windows beyond the stage door.
    for i in range(19):
        box("Upper stair", (3730 + i * 304, -1470, i * 190 - 169), (330, 3040, 339), stone[3], 8)
    for i in range(8):
        x = -1720 + i * 1674
        box("Neighbour", (x, -6320, 1230), (1675, 2630, 13970), stone[3], 31)
        for j in range(4):
            z = 820 + j * 2340
            box("Sill", (x, -4970, z - 794), (1130, 300, 108), mat, 16)
            box(
                "Window",
                (x, -4954, z),
                (885, 120, 1450),
                paint("#ffbe77", glow=R.choice([0, 0.08, 2.7])),
                5,
            )
            for dx in (-444, 0, 444):
                box("Sash", (x + dx, -4873, z), (46, 46, 1540), iron, 3)
            for dz in (-748, 748, 154):
                box("Transom", (x, -4879, z + dz), (941, 48, 44), iron, 3)


def hill_light():
    for p, w in [((-3195, -2651, 775), 121), ((3038, -2666, 2310), 71), ((1734, -516, 3018), 114)]:
        light(p, w, "#ffbf77", 218)
    light((987, -1146, 2411), 41, "#ffe1b6", 743, (0, 0, 1550))
    light((-4621, -5344, 4172), 174, "#e9c8df", 3456, (-3540, -1422, -2347))
    light((-3232, -394, 1284), 27, "#ffb066", 680, (-4252, -1628, -2341))


def poster():
    paper = texture("#f5daac", 0.59, 0.89, depth=0.00017)
    p = Patina(paper)
    p.tint("#b47c49", p.mask(p.noise(0.007, (1.3, 1, 0.9)), 0.52, 2.25))
    p.tint("#754531", p.mask(p.noise(0.18), 0.701, 17))
    p.relief(p.noise(0.009, (4, 1, 0.96)), 0.00071)
    image = bpy.data.images.load(str(LIB.with_name("rivals_print.png")))
    image.pack()
    plate = p.node("TexImage", image=image)
    p.set(plate.inputs[0], p.node("TexCoord").outputs["UV"])
    ink = p.node("SeparateXYZ")
    p.set(ink.inputs[0], plate.outputs[0])
    p.tint("#090507", ink.outputs[0])
    p.set(p.bs.inputs["Specular IOR Level"], 0.075)

    def sheet(u, v, lift=0):
        x = (u - 0.5) * 1160
        z = (v - 0.5) * 1020
        # Diagonal peel at the top right, plus two old folds and buckled edges.
        d = max(0, (x + z - 843) / 247)
        curl = lift * d**2
        edge = (2 * max(abs(u - 0.5), abs(v - 0.5))) ** 7
        crease = sum(exp(-((a / 8) ** 2)) for a in [x + 5, z + 26])
        y = -21 - 3 * crease - 1.3 * cos(0.04 * x + 0.007 * z) * sin(0.02 * z)
        y -= edge * (4 * sin(0.11 * z + 0.04 * x) + 1.6 * cos(0.23 * x - 0.04 * z))
        return (
            x - 107 * curl * d + 1.9 * sin(v * 71) * edge,
            y - 151 * curl,
            1550 + z - 94 * curl * d + 1.4 * sin(u * 52) * edge,
        )

    n = 180
    o = surface("Broadside", paper, n, n, lambda u, v: sheet(u, v, 0.045), thickness=0.57)
    uv = o.data.uv_layers.new(name="Plate")
    for loop in o.data.loops:
        j, i = divmod(loop.vertex_index, n + 1)
        uv.data[loop.index].uv = i / n, j / n
    o.shape_key_add(name="Bed")
    loose = o.shape_key_add(name="Lift")
    for j in range(n + 1):
        for i in range(n + 1):
            loose.data[j * (n + 1) + i].co = sheet(i / n, j / n, 1)
    paste = texture("#dec8a4", 0.055, 0.24, (1, 1, 3), 0.00022)
    scraps = texture("#ac774e", 0.31, 0.82, depth=0.00027)
    fibre = texture("#e8cca6", 0.39, 0.88, depth=0.00036)
    for s in S:
        for side in (0, 1):

            def strip(u, v):
                q = (u - 0.5) * 2
                edge = sin(u * 37) + 0.8 * cos(u * 68) + 0.3 * sin(321 * u) + 0.33 * sin(541 * u)
                w = -28 + v * (42 + edge * 7)
                if side:
                    return (s * (580 + w), -10 + 1.4 * edge, 1550 + 518 * q)
                return (581 * q, -10.5 + edge, 1550 + s * (510 + w))

            surface("Paste", paste, 512, 3, strip)
            for i in range(6):
                start = U(-0.57, 0.91)
                length = U(40, 216)
                pull = U(9, 63)

                def tear(u, v):
                    q = start * (515 if side else 580) - length * u
                    a = pull * sin(u * pi) ** 0.55
                    d = -45 + v * (53 + a * (0.84 + 0.12 * sin(u * 16)) + 0.067 * q + U(-5, 6))
                    y = -12.3 - U(0, 1) - 2.1 * v**4
                    if side:
                        return (s * (580 + d), y, 1550 + q)
                    return (q, y, 1550 + s * (510 + d))

                surface("Older bill", R.choice([scraps, fibre]), 94, 3, tear, thickness=0.25)
    for i in range(23):
        x = U(-578, 570)
        d = U(16, 93)
        ball("Wheatpaste", (x, -8, 1047 - d / 2), (U(1.8, 5.6), 3, d / 2), paste)


TABLE = 831
BRIM = TABLE + 161


def velvet(c):
    m = texture(c, 0.36, 0.73, (3, 2, 0.72), 0.00019, 0, 0.21)
    p = Patina(m)
    p.tint("#34202a", p.mask(p.noise(0.016, (1, 0.9, 0.24)), 0.5, 1.4))
    p.set(p.bs.inputs["Sheen Tint"], k.lin("#d98b8d"))
    return m


def house():
    plum = velvet("#520e36")
    wood = texture("#4a2022", 0.004, 0.36, (1, 27, 21), 0.00019)
    for j in range(-6, 15):
        box("Oak deck", (0, 155 * j, -39), (8400, 154, 78), wood, 2)

    # Velvet under its own weight, gathered into irregular pinch pleats.
    def curtain(u, v):
        t = tau * 19 * u
        p = (
            t
            + 0.59 * sin(0.356 * t + v)
            + 0.29 * sin(0.8 * v + 0.21 * t)
            + 0.51 * cos(0.7 * t + 1.2 * v)
        )
        breakage = exp(-32 * v)
        y = (98 + 32 * sin(0.14 * t) + 20 * cos(0.62 * t)) * (
            sin(p) + 0.31 * cos(p * 2 + 0.6) + 0.13 * sin(3 * p)
        )
        y += breakage * (38 * cos(106 * v + 0.65 * t) - 31)
        return (u * 5280 - 2640, 1033 + y, 4 + 4772 * v + 3 * breakage * sin(t * 0.71))

    surface("Velvet grand drape", plum, 684, 80, curtain, thickness=5)
    for s in S:
        x = 771 * s
        for i in range(8):
            rod((x + i * s * 30, 544, 0), (x + i * s * 30, 544, 3600), 21, gold)
        for z, d, h in [(205, 322, 410), (424, 376, 51), (489, 295, 67), (524, 282, 31)]:
            box("Gilt dado", (x + 105 * s, 561, z), (d, 325, h), gold, 11)

        def wing(u, v):
            a = u * tau * 6
            f = a + 0.42 * sin(a * 0.38) + 0.21 * cos(5 * v + 0.3 * a)
            return (
                s * (338 + u * 670 + 164 * sin(v * 4.4)),
                460 + 53 * cos(f) + 18 * sin(f * 2 + 0.7),
                v * 3570 + 4,
            )

        surface("Side masking", plum, 165, 56, wing, thickness=4)
        for dx in range(3):
            cord(
                "Guard",
                ([V(wing(0, i / 179)) + V((s * (7 + 8 * dx), -17, 0)) for i in range(180)]),
                3,
                gold,
            )
        # Two bullion ropes sweep up into the wings. The tied ends hang free.
        for j in range(2):
            a0 = 1.35 * s + j
            for i in range(3):

                def lay(t):
                    a = t * 32 * pi + i * tau / 3 + a0
                    return V(
                        (
                            s * (485 + 501 * t + 3.9 * sin(a)),
                            375 + 100 * t * t + 4 * cos(a),
                            1150 + 36 * j + 307 * t * t - 64 * t + 4 * sin(a),
                        )
                    )

                cord("Gilt plait", [lay(n / 400) for n in range(401)], 4.3, gold)
        x, y, z = s * 488, 375, 1155
        cord(
            "Tassel cord",
            [(x, y, z + 39), (x - 12 * s, y - 19, z), (x - 23 * s, y - 25, z - 84)],
            6,
            gold,
        )
        x -= 23 * s
        y -= 25
        lathe(
            "Tassel mould",
            (x, y, z - 143),
            [(9, 0), (32, 4), (31, 10), (16, 21), (13, 30), (22, 45), (23, 54), (4, 66)],
            gold,
        )
        for h, r in ((8, 31), (21, 17), (34, 16), (54, 23)):
            ring((x, y, z - 143 + h), r, 2.6, brass)
        for i in range(64):
            a = i * 2.4
            d = U(12, 30)
            h = U(95, 116)
            cord(
                "Tassel fall",
                [
                    (
                        x + d * (1 + 0.45 * t) * cos(a + 0.08 * sin(t * 7)),
                        y + d * (1 + 0.45 * t) * sin(a),
                        z - 139 - t * h,
                    )
                    for t in [j / 8 for j in range(9)]
                ],
                2.25,
                brass if i % 4 == 0 else gold,
            )
    lathe(
        "Pedestal",
        (0, 0, 0),
        [
            (0, 4),
            (134, 4),
            (141, 19),
            (134, 34),
            (87, 49),
            (54, 70),
            (30, 194),
            (31, 623),
            (52, 679),
            (52, 722),
            (26, 740),
            (26, 781),
            (114, 801),
            (0, 810),
        ],
        wood,
        80,
    )
    for z, r in ((27, 137), (79, 57), (181, 36), (618, 39), (717, 59), (742, 43)):
        roundel("Gilding", (0, 0, z), r, 9, gold, 3)
    roundel("Table", (0, 0, 808), 278, 35, wood, 8)
    damask = velvet("#881a36")

    def cascade(a, v):
        t = 15 * a
        p = t + 0.47 * sin(7 * a + v) + 0.32 * sin(4 * a + 0.5) + 0.21 * sin(17 * a)
        fold = sin(p) + 0.31 * sin(2 * p + 0.21) + 0.11 * cos(3 * p)
        r = 292 + (6 + v * 24) * v**0.56 * fold - 17 * v + 5 * sin(7 * a) * v
        z = TABLE - 8 - 155 * v + v**3 * (6 * sin(4 * a + 0.9) - 4 * cos(p * 0.93) * sin(a * 2))
        return V((r * cos(a), r * sin(a), z))

    def cloth(u, v):
        a = u * tau
        if v < 0.5:
            r = 584 * v
            return (
                r * cos(a),
                r * sin(a),
                TABLE
                - 8 * (v * 2) ** 46
                + (0.14 * sin(9 * a) + 0.84 * cos(11 * a + 0.44)) * (2 * v) ** 4,
            )
        return cascade(a, 2 * v - 1)

    surface("Baize", damask, 436, 68, cloth, True, 2)
    for v in (0.83, 0.86, 0.97, 1):
        cord(
            "Braid",
            [
                cascade(tau * i / 640, v) + V((2 * cos(tau * i / 640), 2 * sin(tau * i / 640), 0))
                for i in range(640)
            ],
            1.6,
            gold,
            True,
        )
    # Bunched and twisted bullion, each pair independently cut.
    for i in range(358):
        a = tau * i / 358
        h = U(46, 56)
        p = cascade(a, 1)
        for sign in S:

            def strand(t):
                b = 4 * pi * t + i
                return p + V(
                    (
                        cos(b) * sign * 0.72 + cos(a) * 2 * t,
                        sin(b) * sign * 0.72 + sin(a) * 2 * t,
                        -h * t,
                    )
                )

            o = cord("Bullion", [strand(j / 21) for j in range(22)], 1.26, gold)
            o.data.bevel_resolution = 0


def hat():
    plush = texture("#19151c", 0.82, 0.54, (1.4, 1, 0.27), 0.000076, 0.08, 0.25)
    p = Patina(plush)
    p.tint("#62525a", p.mask(p.noise(0.026, (1.7, 1, 0.44)), 0.56, 2.2))
    p.set(p.bs.inputs["Sheen Tint"], k.lin("#97818a"))
    p.set(p.bs.inputs["Sheen Weight"], p.l("MULTIPLY", 0.46, p.noise(0.043, (1, 1, 0.23))))
    silk = texture("#3e0e1e", 0.37, 0.37, (1, 2, 1), 0.000033, 0, 0.16)
    band = texture("#372935", 0.85, 0.39, (1, 1, 6), 0.000053, 0.06)
    leather = texture("#311f1b", 0.34, 0.41, depth=0.000082)
    trim = paint("#120e11", 0.32, 0.15)

    def shell(a, v):
        r = 99 + 6 * (1 - v) ** 3 - 7 * sin(v * pi)
        dent = (
            exp(-(((cos(a) + 0.46) / 0.33) ** 2) - ((v - 0.29 - 0.15 * cos(a)) / 0.16) ** 2)
            if sin(a) < 0
            else 0
        )
        r -= 20 * dent
        return V((0.945 * r * cos(a), 1.087 * r * sin(a), TABLE + v * 161))

    felt = surface("Silk plush", plush, 192, 68, lambda u, v: shell(tau * u, v), True, 2.3)
    coat(felt, 108000, plush, plush_flow)
    for v in (0, 0.014, 0.022):
        cord("Crown binding", [shell(tau * i / 192, v) for i in range(192)], 1.68, trim, True)

    def brim(a, v):
        w = 0.945 * 99 + 57 * v
        h = 1.087 * 99 + 58 * v
        return V(
            (w * cos(a), h * sin(a), BRIM - v * v * (18 * cos(a) ** 4 - 4 * sin(a) ** 2) + 3.6 * v**5)
        )

    surface("Turned brim", plush, 208, 27, lambda u, v: brim(tau * u, v), True, 4.4)
    for v in (0.953, 0.99, 1):
        cord(
            "Bound edge",
            [brim(tau * i / 208, v) - V((0, 0, 1.4)) for i in range(208)],
            2.65 if v == 1 else 1.22,
            band,
            True,
        )
    for name, m, t, b in [
        ("Ribbed silk band", band, 0.759, 0.96),
        ("Sweatband", leather, 0.72, 1.006),
        ("Lining", silk, 0.01, 0.721),
    ]:

        def face(u, v):
            a = tau * u
            q = shell(a, t + v * (b - t))
            dr = (
                1.9
                if m == band
                else -4.6
                if m == leather
                else -8.1 + 1.65 * sin(22 * a + 3 * v) * (1 - v**4)
            )
            return (q.x + dr * cos(a), q.y + dr * sin(a), q.z)

        surface(name, m, 192, 22, face, True, 1.1)
        for v in (0.015, 0.98):
            cord("Welting", [face(i / 192, v) for i in range(192)], 0.93, trim, True)
    # A continuous folded welt encloses both raw edges of the gathered lining.
    cord(
        "Lining seam",
        [shell(a, 0.721) - V((6 * cos(a), 6 * sin(a), 0)) for a in (tau * j / 192 for j in range(192))],
        2.43,
        leather,
        True,
    )
    roundel("Crown pad", (0, 0, TABLE + 2), 100, 4, silk, 2)
    for i in range(115):
        a = tau * i / 115
        cord(
            "Pick stitch",
            [(88.8 * cos(a + t), 103.3 * sin(a + t), BRIM + 0.7) for t in (0, 0.032)],
            0.32,
            brass,
        )

    def bow():
        for s in S:

            def point(u, v):
                return (
                    s * (6 + 31 * u),
                    4 * u * u - 6 * sin(u * pi) + 3.6 * sin(v * 3 * pi + u),
                    (v - 0.5) * (22 + 11 * u) + s * 4 * u,
                )

            surface("Ribbon", band, 26, 24, point, thickness=1.2)
        box("Keeper", (0, -2, 0), (16, 12, 30), band, 4)

    pivot("Side bow", (65, -72, BRIM - 23), bow, 0.71)
    paint_thread = paint("#937670", 0.58)
    for v in (0.785, 0.906):
        for i in range(46):
            a = pi + pi * i / 46
            cord(
                "Basting",
                [shell(a + t, v) + V((2.46 * cos(a + t), 2.46 * sin(a + t), 0)) for t in (0, 0.033)],
                0.24,
                paint_thread,
            )


def stage_lights():
    o = light((-665, -495, 2220), 143, "#fffcf8", 112)
    o.data.type = "SPOT"
    o.data.spot_size = 0.49
    o.data.spot_blend = 0.61
    o.rotation_euler = (V((0, 0, 1)) - o.location).to_track_quat("-Z", "Y").to_euler()
    light((206, 365, 1418), 29, "#ffd8b4", 211, (0, 0, 1060), 134)
    light((440, -810, 1362), 5, "#fff5f2", 570, (0, 0, 1050), 237)
    light((-550, -364, 984), 2.3, "#ffe6ce", 144, (0, 0, 906), 294)
    light((-641, -929, 1406), 4, "#ffe1bd", 275, (0, 0, 957), 480)
    for s in S:
        light((s * 459, 519, 50), 9, "#ff9871", 311, (s * 435, 991, 1371))
    for s in S:
        light((s * 660, -217, 1423), 11, "#ffcd87", 351, (s * 821, 471, 946))
    light((-121, 594, 681), 1.7, "#ffb6a4", 211, (80, 1041, 1154))


def locks(name, points, radii, mat):
    import numpy as np

    count, n = len(points), len(points[0])
    data = bpy.data.hair_curves.new(name)
    data.add_curves([n] * count)
    data.attributes["position"].data.foreach_set("vector", np.asarray(points, dtype="f").ravel())
    attr = data.attributes.new("radius", "FLOAT", "POINT")
    attr.data.foreach_set("value", np.broadcast_to(radii, (count, n)).astype("f").ravel())
    data.materials.append(mat)
    return g.attach(bpy.data.objects.new(name, data))


def coat(o, count, mat, flow):
    """Distribute by triangle area. Groom along the skin with short raised guard hairs."""
    import numpy as np

    rand = np.random.default_rng(R.getrandbits(52))
    data = o.data
    data.calc_loop_triangles()

    def array(items, field, dtype):
        a = np.empty((len(items), 3), dtype=dtype)
        items.foreach_get(field, a.ravel())
        return a

    v = array(data.vertices, "co", "f")
    tri = array(data.loop_triangles, "vertices", "i")
    a, b, c = v[tri].transpose(1, 0, 2)
    area = np.linalg.norm(np.cross(b - a, c - a), axis=1)
    index = rand.choice(len(tri), count, p=area / area.sum())
    uv = rand.uniform(size=(count, 2)).astype("f")
    above = uv.sum(1) > 1
    uv[above] = 1 - uv[above]
    bary = np.column_stack((uv, 1 - uv.sum(1)))

    def sample(values):
        return (bary[:, :, None] * values[tri[index]]).sum(1)

    roots = sample(v)
    normals = sample(array(data.vertices, "normal", "f"))

    def unit(p):
        return p / np.maximum(0.00001, np.linalg.norm(p, axis=1)[:, None])

    normals = unit(normals)
    along, length, rise = flow(*roots.T)
    along = np.asarray(along, dtype="f").T
    along += 0.14 * rand.normal(size=(count, 3))
    along = unit(along - normals * np.sum(along * normals, axis=1)[:, None])
    guards = rand.random(count) < 0.053
    scale = (1 + 0.53 * guards) * rand.uniform(0.72, 1.21, count)
    sweep = along * (scale * length)[:, None]
    loft = normals * ((scale + guards * 0.24) * rise)[:, None]
    points = np.stack(
        [
            roots + sweep * t + loft * (1.52 * t - 0.52 * t * t) - 0.17 * normals
            for t in (0, 0.29, 0.68, 1)
        ],
        1,
    )
    radius = rand.uniform(0.051, 0.092, (count, 1)) * (1 - 0.23 * guards[:, None])
    locks("Groom " + o.name, points, radius * np.array([0.84, 1, 0.69, 0.07]), mat)


def plush_flow(x, y, z):
    import numpy as np

    return (x * 0.0009, np.cos(x * 0.05) * 0.25, np.ones_like(z)), 1.36, 0.41


def interpolate(rows, t):
    # Catmull-Rom through transverse sections, with clamped ends.
    t = max(0, min(0.999999, t)) * (len(rows) - 1)
    j = int(t)
    u = t - j
    a, b, c, d = (rows[max(0, min(len(rows) - 1, j + i))] for i in (-1, 0, 1, 2))
    return [
        y + 0.5 * u * ((z - x) + u * ((2 * x - 5 * y + 4 * z - w) + u * (-x + 3 * y - 3 * z + w)))
        for x, y, z, w in zip(a, b, c, d)
    ]


# Face points towards -Y. Nasal bones rise into the forehead, the lower jaw
# tucks under the cheek arches and the occiput tapers towards the nape.
SKULL = [
    (-111, 0.4, 112, 113),
    (-109, 10, 102, 121),
    (-104, 18, 94, 130),
    (-94, 22, 90, 140),
    (-80, 22, 94, 149),
    (-66, 31, 87, 161),
    (-53, 37, 79, 169),
    (-39, 41, 75, 175),
    (-19, 43, 80, 179),
    (0, 41, 94, 179),
    (17, 35, 97, 172),
    (30, 24, 115, 161),
    (37, 0.2, 138, 139),
]


def head_point(u, v):
    y, r, lo, hi = interpolate(SKULL, v)
    a = tau * u
    z = lo + (hi - lo) * (0.5 + 0.5 * sin(a))
    x = r * cos(a)
    orbit = exp(-(((y + 53) / 14) ** 2) - ((z - 141) / 11) ** 2)
    brow = exp(-(((y + 52) / 19) ** 2) - ((z - 153) / 6) ** 2)
    cheek = exp(-(((y + 38) / 26) ** 2) - ((z - 117) / 17) ** 2)
    pads = exp(-(((y + 99) / 13) ** 2) - ((z - 109) / 9) ** 2)
    x += cos(a) * (7.6 * cheek - 4.55 * orbit + 5.3 * brow + 7.1 * pads)
    y += 3.7 * exp(-((x / 2.3) ** 2) - ((y + 110) / 8) ** 2 - ((z - 107) / 7) ** 2)
    # Cleave the very short coat on either side of the philtrum.
    y -= 3.4 * exp(-(((abs(x) - 9) / 6) ** 2) - ((y + 108) / 9) ** 2 - ((z - 108) / 8) ** 2)
    return x, y, z


def eye(s, coat_mat):
    from mathutils import Matrix

    axis = V((0.89 * s, -0.42, 0.15)).normalized()
    across = V((-axis.y, axis.x, 0)).normalized()
    up = axis.cross(across)
    base = V((32.65 * s, -53, 141))
    rim = paint("#995851", 0.46)
    lid = paint("#e6bbaf", 0.47)
    red = paint("#ad4743", 0.195, 0.07)
    blood = paint("#7a1926", 0.24)
    iris = paint("#e68d76", 0.31)
    pupil = paint("#540e19", 0.135, 0.13)
    bs = pupil.node_tree.nodes["Principled BSDF"]
    bs.inputs["Coat Weight"].default_value = 0.52
    bs.inputs["Coat Roughness"].default_value = 0.078

    def curve(a):
        return V(
            (
                10.42 * cos(a),
                6.84 * sin(a) * (1 - 0.025 * cos(2 * a)) + 0.94 * s * cos(a),
                2.16 - 1.49 * cos(2 * a),
            )
        )

    def eyeball():
        ball("Globe", (0, 0, -2.4), (9.86, 7.2, 8.3), blood)
        lathe(
            "Ruby iris",
            (0, 0, 0),
            [(8.24, 1.9), (7.6, 3.44), (6.4, 4.81), (4.1, 5.97), (0, 6.22)],
            red,
            72,
        )
        for j in range(116):
            a = tau * j / 116
            r = U(5.55, 7.62)
            cord(
                "Iris fibre",
                [
                    (d * cos(a), d * sin(a), 6.01 - (d - 4.1) * 0.512 - max(0, d - 6.4) * 0.67)
                    for d in (4.42, r)
                ],
                U(0.029, 0.098),
                R.choice([iris, blood]),
            )
        ball("Fundus", (0, 0, 5.72), (5.16, 5.01, 0.77), pupil)
        for t in (0, 1):
            cord(
                "Lid edge",
                [curve(tau * i / 96) + V((0, 0, t * 0.43)) for i in range(96)],
                1.33 - t * 0.86,
                lid if not t else rim,
                True,
            )

        def eyelid(u, v):
            a = tau * u
            q = curve(a)
            return q + V((v * 4.3 * cos(a), v * 4.5 * sin(a), 1.49 * sin(v * pi) - v * 4.36))

        lid_skin = surface("Orbital ridge", coat_mat, 96, 9, eyelid, True)
        lid_skin.data.flip_normals()
        lid_skin.data.update()
        import numpy as np

        coat(
            lid_skin, 4600, coat_mat, lambda x, y, z: ((x * 0.11, y * 0.17, np.zeros_like(z)), 2, 0.79)
        )
        lash = paint("#b89885", 0.66)
        for i in range(34):
            a = U(0.27, 2.84)
            q = curve(a)
            h = U(1, 4)
            cord(
                "Lash",
                [q + V((t * cos(a), h * t * t, 1.3 + t * h)) for t in (0, 0.28, 0.65, 1)],
                0.064,
                lash,
            )

    pivot("Eye", base, eyeball).rotation_euler = Matrix((across, up, axis)).transposed().to_euler()


def muzzle():
    skin = texture("#e69f97", 1.3, 0.61, depth=0.000032)
    lining = paint("#b36660", 0.62)
    coat_white = paint("#fff6ef", 0.48)
    cleft = paint("#804745", 0.59)
    nostril = paint("#5a2724", 0.76)

    def nose():
        # The two slits taper into the cleft between the mobile lips.
        def tip(q):
            return V(
                (s * (0.17 + 8.6 * q), -112.9 + 2.17 * q * q, 113.1 + 5.4 * q + 0.65 * sin(q * tau))
            )

        for s in S:

            def ala(u, v):
                ridge = sin(pi * u) ** 0.75
                d = v * 2 - 1
                return tip(u) + V((-0.78 * d * s, 0.31 * d * d - 1.08 * ridge, 1.36 * d * ridge))

            def slit(u, v):
                d = sin(pi * u) ** 0.83
                return tip(u) + V((0, -1.12 * d - 0.084, (2 * v - 1) * (0.38 + u) * d))

            surface("Ala", lining, 38, 14, ala, thickness=0.32)
            surface("Nostril", nostril, 38, 8, slit)

            def bridge(u, v):
                p = tip(u)
                return p + V(
                    (
                        -s * 0.22 * v,
                        -0.86 * sin(pi * u) + 6 * v**1.1 + 0.92 + 1.4 * u**2,
                        0.97 * sin(pi * u) + v * (6.6 - 3.4 * u),
                    )
                )

            surface("Bridge", skin, 40, 20, bridge, thickness=0.39)
        path([(0, -110.4, 105), (0, -112.3, 109), (0, -113.4, 113)], 0.27, cleft)

    pivot("Nares", (0, 0, 0), nose)
    for s in S:
        path(
            [(0, -109.6, 104), (3 * s, -109, 102), (8 * s, -106, 100), (12 * s, -104, 98)],
            0.36,
            cleft,
            3,
        )
        paths = []
        for i in range(25):
            a = i / 24
            x, y, z = U(13, 17), U(-104, -91), 101 + 16 * a + U(-2, 2)
            dx = U(53, 84)
            dy = U(-20, 24)
            dz = (a - 0.45) * 54 + U(-7, 7)
            paths.append(
                [
                    (s * (x + dx * t), y - 21 * t * (1 - t) + dy * t * t, z + dz * t - 10 * t * t)
                    for t in [j / 11 for j in range(12)]
                ]
            )
        locks(
            "Vibrissae " + str(s),
            paths,
            [0.108 * (1 - j / 12) ** 0.88 for j in range(12)],
            paint("#fff6ef", 0.42),
        )
        locks(
            "Brow bristles",
            [
                [
                    (
                        s * (33 + (13 + 5 * sin(i * 1.7)) * t),
                        -48 + i - (11 + 5 * cos(i * 2)) * t,
                        151 + (0.31 + i * 0.31) * 8 * t + 5 * sin(t * pi),
                    )
                    for t in (0, 0.3, 0.6, 0.9, 1)
                ]
                for i in range(6)
            ],
            [0.081, 0.073, 0.063, 0.035, 0.012],
            coat_white,
        )


def rabbit():
    white = paint("#f7eee8", 0.71)
    fur = paint("#faf6f4", 0.63)

    def animal():
        o = surface("Cheeks", white, 136, 116, head_point, True)
        o.data.flip_normals()
        o.data.update()
        coat(o, 269000, fur, brow_flow)
        body = surface("Breast", white, 104, 82, trunk, True)
        coat(body, 202000, fur, body_flow)
        for s in S:
            eye(s, white)
        muzzle()
        for s in S:
            ear = pivot("Listening " + str(s), (18 * s, -3, 159), lambda: pinna(s, white, fur))
            ear.rotation_mode = "ZXY"
            ear.rotation_euler = (
                -0.23 if s == 1 else -0.071,
                s * (0.255 if s == 1 else 0.194),
                s * 0.48,
            )

    pivot("Watchful", (0, 0, BRIM - 16), animal, -0.518)


def brow_flow(x, y, z):
    import numpy as np

    one = np.ones_like(y)
    short = np.exp(-(((y + 52) / 14) ** 2) - ((z - 141) / 13) ** 2)
    grow = np.clip((y + 105) * 0.015, 0, 1)
    # Taper the guard hairs at the orbital margin, including at the inner canthus.
    d = ((y + 53) / 14) ** 2 + ((z - 141) / 10) ** 2
    edge = np.clip((d - 0.73) * 1.2, 0.05, 1)
    curl = np.tanh((z - 132) / 14) * 0.45
    return (
        (x * 0.016, one, curl + 0.17),
        (1 - short * 0.77) * (3.3 + 5.25 * grow) * edge,
        (1.35 + 2.3 * grow) * (1 - 0.66 * short) * edge,
    )


def body_flow(x, y, z):
    import numpy as np

    return (x * 0.007, 0.81 + 0.27 * np.cos(z * 0.078), -np.ones_like(z)), 12, 4.9


def trunk(u, v):
    z, cy, r, d = interpolate(
        [
            (-156, 5, 4, 12),
            (-138, 10, 67, 74),
            (-75, 11, 73, 76),
            (-12, 12, 67, 73),
            (32, 7, 63, 76),
            (64, 8, 52, 67),
            (90, 9, 41, 53),
            (123, -3, 39, 43),
            (146, -6, 30, 31),
            (153, -9, 2, 3),
        ],
        v,
    )
    a = tau * u
    x = r * cos(a)
    y = cy + d * sin(a)
    shoulder = exp(-(((z - 36) / 33) ** 2) - ((abs(x) - 42) / 13) ** 2)
    y -= 11 * shoulder * (sin(a) < 0) + 7 * exp(-(((z - 35) / 18) ** 2) - ((y + 58) / 21) ** 2)
    x += 5 * cos(a) * shoulder
    return x, y, z


def pinna(s, white, fur):
    import numpy as np

    rose = texture("#dd8581", 0.5, 0.64, depth=0.000038)
    capillary = paint("#bd5a68", 0.63)
    p = Patina(rose)
    p.set(p.bs.inputs["Emission Color"], k.lin("#ff7770"))
    p.set(p.bs.inputs["Emission Strength"], 0.34)
    p.tint("#fff4dc", p.mask(p.noise(0.039), 0.53, 1.7))

    def inner(q, t):
        z, w = interpolate(
            [(0, 7), (13, 10), (36, 16), (68, 18.9), (100, 17), (122, 12), (131, 7), (134, 0.08)], t
        )
        a = z / 134
        d = w * (0.46 + 0.13 * sin(a * pi))
        return V((q * w + 2.9 * s * sin(pi * a), d * (0.45 - 1.19 * q * q) + a * a * 13, z))

    def shape(u, v):
        # Open, hollow concha with a rolled helix, continuous into the back.
        a = u * tau
        q = cos(a)
        p = inner(q, v)
        w = inner(1, v).x - inner(0, v).x
        if sin(a) < 0:
            p.y += 0.54 * w * (-sin(a)) ** 0.55
        return p

    o = surface("Pinna", white, 96, 106, shape, True)
    o.data.flip_normals()
    o.data.update()

    def flow(x, y, z):
        return (x * 0.054, y * 0.041, np.ones_like(z)), 2.86, 0.97

    coat(o, 31000, fur, flow)

    def channel(q, t):
        w = 0.73 * (sin(t * pi) ** 0.25)
        a = 0.10 + 0.81 * t
        return inner(q * w, a) - V((0, 0.68, 0))

    surface("Translucent pinna", rose, 50, 65, lambda u, v: channel(2 * u - 1, v))
    for k1 in range(3):

        def mid(t):
            return (
                (k1 - 1) * (0.25 + 0.38 * sin(t * 3.4))
                + 0.091 * sin(11 * t + k1)
                + 0.047 * sin(31 * t + 2 * k1)
            )

        def vein(q, t):
            return channel(q, t) - V((0, 0.19, 0))

        def fork(start, end, w):
            side = R.choice(S)
            cord(
                "Venule",
                [
                    vein(mid(start) + side * w * sin(u * pi / 2), start + u * (end - start))
                    for u in [j / 13 for j in range(14)]
                ],
                0.075,
                capillary,
            )

        for j in range(4):
            a = U(0.13, 0.69)
            fork(a, a + U(0.1, 0.18), U(0.15, 0.37))
        cord(
            "Vessel",
            [vein(mid(t), t) for t in [j / 80 for j in range(4, 75)]],
            0.18 if k1 == 1 else 0.097,
            capillary,
        )
    for q in S:
        cord("Helix", [inner(q * 0.91, j / 86) - V((0, 0.14, 0)) for j in range(6, 81)], 0.87, white)
