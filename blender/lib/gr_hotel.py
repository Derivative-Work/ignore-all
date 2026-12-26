"""Hotel and inserts. All stock sizes in mm. Guest looks north (+Y)."""

import json
from math import asin, atan2, ceil, cos, exp, hypot, pi, sin, sqrt, tau
from random import Random

import bpy
import gr_kit as g
import sr_kit as k
from gr_backstage import Patina, paint, pivot, texture
from gr_kit import (
    ball,
    box,
    cord,
    face_frame,
    lathe,
    mesh,
    ring,
    rod,
    rounded_path,
    roundel,
    solid,
    surface,
)
from gr_rivals import disc, path
from mathutils import Matrix
from mathutils import Vector as V

R = Random(g.seed)
U = R.uniform
S = (-1, 1)
LIB = g.library.with_name("hotel.blend")
SIGNS = json.loads((k.ROOT / "config/signs.json").read_text())
ZERO = (0, 0, 0)
TABLE = (-5700, -1750, 765)
PARTS = {}


def finish(c, scale, rough, grain=(1, 1, 1), depth=0.00006, metal=0, discolour=None):
    m = texture(c, scale, rough, grain, depth, metal)
    sh = Patina(m)
    n = sh.noise(scale * 0.091, grain)
    sh.set(sh.bs.inputs["Roughness"], sh.l("MULTIPLY_ADD", n, 0.32, rough - 0.16))
    if discolour:
        sh.tint(discolour, sh.mask(n, 0.54, 5))
    return m


def finishes():
    global wood, post, leather, gold, brass, steel, dark, ink
    global paper, ivory, wine, black, lacquer, cloth, globe
    g.materials()
    wood = finish("#743423", 0.024, 0.29, (0.34, 5, 6), 0.00009, 0, "#471a14")
    post = finish("#56251c", 0.016, 0.32, (6, 5, 0.4), 0.00012, 0, "#8f5030")
    leather = finish("#5b2025", 0.73, 0.48, discolour="#7a3a28")
    gold = finish("#f5b950", 0.13, 0.23, (1, 1, 6), 0.000028, 0.89, "#aa6328")
    brass = finish("#c88c44", 0.071, 0.34, (1, 1, 4), 0.000043, 0.82, "#7d4732")
    steel = finish("#c4c3ce", 0.29, 0.22, (1, 4, 1), 0.00002, 0.91, "#95868a")
    dark = paint("#2a1217", 0.47)
    ink = paint("#171326", 0.25)
    black = paint("#19141d", 0.31, 0.23)
    paper = texture("#ecd5ad", 0.47, 0.77, depth=0.00004)
    ivory = paint("#ffedd6", 0.31)
    wine = finish("#8a1f2b", 0.39, 0.53, discolour="#672135")
    lacquer = paint("#4a0d16", 0.19, 0.21)
    cloth = finish("#37273c", 0.57, 0.67, discolour="#59425b")
    g.weave(cloth, 0.56, 0.000062)
    globe = paint("#ffca84", 0.43, 0, 5)


def rect(w, d, r, z=0):
    return rounded_path(
        [(x * w / 2, y * d / 2, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], r, True
    )


def slab(p, w, d, h, r, m, b=0, name="Rounded stock"):
    return solid(name, p, [(v.x, v.y) for v in rect(w, d, r)], h, m, b)


def stud(x, y, z, r=3, front=True, m=None):
    a = U(-pi, pi)
    if front:
        disc((x, y, z), r, 0.44 * r, m or brass, 0.14 * r)
        box(
            "Slotted head", (x, y - 0.22 * r, z), (1.58 * r, 0.06 * r, 0.22 * r), dark, 0.024 * r
        ).rotation_euler.y = a
    else:
        roundel("Screw", (x, y, z), r, 0.44 * r, m or brass, 0.14 * r)
        box("Slot", (x, y, z + 0.22 * r), (1.58 * r, 0.22 * r, 0.06 * r), dark, 0.024 * r, a)


def uv_sheet(name, m, n, h, point, t, flip=False):
    o = surface(name, m, n, h, point, False, t)
    uv = o.data.uv_layers.new()
    for loop in o.data.loops:
        j, i = divmod(loop.vertex_index, n + 1)
        uv.data[loop.index].uv = (1 - i / n if flip else i / n, j / h)
    return o


def print_stock(label):
    m = texture("#fff2de", 0.86, 0.79, depth=0.000049)
    sh = Patina(m)
    image = bpy.data.images.load(str(LIB.with_name("hotel_" + label + ".png")), check_existing=True)
    image.pack()
    sample = sh.node("TexImage", image=image)
    if label == "receipt":
        # The tip advances first. On the face curling towards the viewer
        # print from the nip down to the free end, retaining left and right.
        flip = sh.node("VectorMath", operation="MULTIPLY_ADD")
        sh.set(flip.inputs[0], sh.node("TexCoord").outputs["UV"])
        sh.set(flip.inputs[1], (1, -1, 1))
        sh.set(flip.inputs[2], (0, 1, 0))
        sh.set(sample.inputs[0], flip.outputs[0])
    sh.set(sh.base, sample.outputs[0])
    sh.tint("#b69164", sh.mask(sh.noise(0.13), 0.64, 1.5))
    return m


def scuffs(p, w, d, count, length, m):
    x, y, z = p
    for i in range(count):
        a = U(-0.13, 0.13)
        l = U(0.11, 1) * length
        x0 = x + U(-0.5, 0.5) * w
        y0 = y + U(-0.5, 0.5) * d
        cord(
            "Rub",
            [(x0 + l * t, y0 + a * t * l + 0.13 * sin(5 * t), z) for t in (-0.5, -0.3, 0.1, 0.5)],
            U(0.04, 0.21),
            m,
        )


# Tangent integration keeps the free edge a leaf's width from the sewn hinge.
NU, NV = 84, 42


def page(u, v):
    z = 30.5 + 5.7 * sin(pi * u) - 1.4 * exp(-u * 21)
    return (202 * u, (v - 0.5) * 264, z + u * (0.49 * sin(16 * v + 4 * u) + 0.21 * sin(39 * v + 7 * u)))


def leaf(t, reverse):
    for j in range(NV + 1):
        v = j / NV
        x = z = 0
        flex = sin(pi * t)
        for i in range(NU + 1):
            u = i / NU
            _, y, h = page(u, v)
            a = pi * t + flex * (0.9 - 1.75 * u + 0.43 * (v - 0.5) + 0.42 * cos(pi * t) * (u - 0.22))
            if i:
                x += 202 / NU * cos(a)
                z += 202 / NU * sin(a)
            # Separate recto and verso along the rotating normal, including
            # when the page is upright and the z offset vanishes.
            offset = -0.12 if reverse else 0.12
            yield (x - offset * sin(a), y, h + z + 0.67 + 4.5 * flex + offset * cos(a))


def turn(t):
    for rev in (0, 1):
        m = bpy.data.objects["Leaf" + str(rev)].data
        m.vertices.foreach_set("co", [b for p in leaf(t, rev) for b in p])
        m.update()


def ledger():
    buff = finish("#b3764d", 0.32, 0.62, discolour="#644128")
    slab((0, 0, 8), 443, 293, 7, 11, cloth, 1.9, "Buckram case")
    slab((0, 0, 7.75), 86, 294, 8, 5, leather, 1.6, "Goatskin spine")
    for s in S:
        for y in S:
            x0, y0 = s * 221, y * 146
            pts = [(x0 - s * x, y0 - y * d) for x, d in ((0, 54), (54, 0), (8, 0), (2, 2), (0, 8))]
            solid("Turned corner", (0, 0, 8), pts if s * y < 0 else pts[::-1], 8.6, leather, 1)
            rod((x0 - s * 53, y0 - y * 3, 12), (x0 - s * 3, y0 - y * 53, 12), 0.7, brass)
            for i in range(21):
                a = U(3, 36)
                b = U(1, 5)
                cord(
                    "Worn turn-in",
                    [(x0 - s * (a + d), y0 - y * b, 12.28) for d in (0, U(0.5, 5))],
                    U(0.11, 0.54),
                    buff,
                )
        for i in range(32):
            slab(
                (s * 105.5, 0, 12.45 + i * 0.502),
                U(197, 199),
                U(264, 269),
                0.49,
                2,
                paper if i % 6 else buff,
                0.13,
                "Signatures",
            )
        for i in range(4):
            box("Raised band", (0, s * (111 + i * 6), 8), (81, 2.9, 9), gold if i % 2 else brass, 0.88)
    for i in (0, 3):

        def shape(u, v, i=i):
            x, y, z = page(u, v)
            return ((-1 if i == 0 else 1) * (x + 0.25), y, z)

        uv_sheet("Laid paper", print_stock("leaf" + str(i)), NU, NV, shape, 0.17, i == 0)
    for i in (0, 1):
        coords = list(leaf(0, i))
        uv_sheet(
            "Leaf" + str(i),
            print_stock("leaf" + str(i + 1)),
            NU,
            NV,
            lambda u, v, coords=coords: coords[round(v * NV) * (NU + 1) + round(u * NU)],
            0.08,
            i == 1,
        )

    def marker(u, v):
        return (
            22 + 34 * v + 11 * u + 3 * sin(v * 5),
            -121 - 86 * v,
            29.4 - 22.9 / (1 + exp(-38 * (v - 0.375))) + 0.54 * sin(v * 9 + 0.4 * u),
        )

    surface("Silk marker", wine, 8, 54, marker, False, 0.48)
    for u in (0.1, 0.9):
        cord("Woven selvedge", [marker(u, i / 50) for i in range(51)], 0.23, gold)


PARTS["Ledger"] = (ledger, TABLE)


def library_lamp(x, y, z=0):
    import gr_props

    gr_props.silk = globe
    pivot("Reading lamp", (x, y, z - 747), gr_props.lamp).scale = (1000,) * 3


def pad(x, y, w, d):
    slab((x, y, 1.75), w, d, 3.5, 17, leather, 1.2, "Cordovan writing pad")
    for a, m in ((10, brass), (15, dark), (24, brass)):
        cord("Tooling", [(x + p.x, y + p.y, 3.55) for p in rect(w - a, d - a, 15)], 0.49, m, True)
    for s in S:
        box("Pocket", (x + s * (w * 0.5 - 28), y, 3.7), (29, d - 26, 0.75), wine, 0.35)
        for i in range(int((d - 43) / 6)):
            box(
                "Waxed thread",
                (x + s * (w * 0.5 - 39), y - d * 0.5 + 23 + i * 6, 4.09),
                (0.6, 3.8, 0.22),
                paper,
            )
    scuffs((x, y, 3.5), w * 0.78, d * 0.88, 49, 36, brass)


def study():
    import gr_props

    slab((0, 0, -27), 1480, 790, 54, 48, wood, 11, "Writing table")
    cord("Stringing", rect(1440, 751, 41), 1.3, brass, True)
    for s in S:
        box("Apron", (s * 626, 0, -100), (114, 690, 130), post, 6)
        for t in S:
            p = (s * 625, t * 305, -765)
            lathe(
                "Turned leg",
                p,
                [
                    (0, 0),
                    (35, 0),
                    (34, 37),
                    (28, 48),
                    (50, 552),
                    (53, 561),
                    (42, 595),
                    (63, 622),
                    (60, 689),
                ],
                post,
            )
            roundel("Shoe", (*p[:2], -740), 36, 47, brass, 4, 33)
    pivot("Writing chair", (8, -566, -765), gr_props.chair, -0.18).scale = (1000,) * 3
    pad(0, 0, 638, 423)
    library_lamp(-357, 225)
    p = (291, 146, 4.5)
    slab((291, 146, 7), 106, 86, 6, 12, ink, 2)
    lathe(
        "Fluted glass",
        p,
        [
            (0, 6),
            (33, 6),
            (36, 10),
            (37, 39),
            (32, 44),
            (19, 50),
            (19, 58),
            (13, 58),
            (13, 47),
            (31, 36),
            (31, 14),
            (0, 14),
        ],
        g.glass,
        12,
    )
    roundel("Blue black", (291, 146, 29), 31, 23, ink, 3)
    ring((291, 146, 59), 19, 2.6, gold)
    disc((315, 146, 67), 4, 23, brass, 1)
    roundel("Cap", (334, 146, 63), 22, 7, brass, 1).rotation_euler.y = -0.29
    rod((239, 51, 12), (274, -114, 12), 7.4, ink, top=4)
    for i in range(3):
        rod((240 + i * 0.8, 46 - i * 4, 12), (240.4 + i * 0.8, 44 - i * 4, 12), 7.8, gold)
    rod((274, -114, 12), (277, -131, 12), 4, gold, top=0.6)


PARTS["Study"] = (study, TABLE)

TELLER = (30000, 0, 0)
PATCH = (40000, 0, 0)
BAR = (50000, 0, 0)


def veined():
    m = texture("#bfa994", 0.035, 0.29, depth=0.000032)
    sh = Patina(m)
    q = sh.noise(0.004, (1, 2, 1))
    for v in (0.39, 0.56, 0.62):
        sh.tint("#906f61", sh.l("MULTIPLY", sh.band(q, v, 0.015), sh.noise(0.048)))
        sh.tint("#fce2bf", sh.band(q, v - 0.012, 0.002))
    wear = sh.l("MULTIPLY", sh.band(sh.x, 0, 306), sh.band(sh.y, -66, 345))
    sh.set(sh.bs.inputs["Roughness"], sh.l("MULTIPLY_ADD", wear, 0.33, 0.21))
    sh.tint("#e3cdb4", sh.l("MULTIPLY", wear, 0.78))
    return m


def drawer():
    tray = finish("#613121", 0.09, 0.4, (0.5, 3, 5), discolour="#ad7454")
    slab((0, 0, 13), 396, 305, 21, 8, tray, 4, "Cash drawer")
    for s in S:
        box("Tongue", (s * 192, 0, 37), (13, 294, 47), wood, 2)
        box("Runner", (s * 198, 0, 31), (3, 255, 11), steel, 0.9)
        box("Dovetail", (0, s * 149, 33), (390, 12, 51), wood, 2)
    slab((0, -156, 36), 428, 20, 71, 6, wood, 4, "Drawer face")
    face_frame(0, -166, 36, 399, 48, 3, brass)
    for s in S:
        disc((s * 54, -169, 36), 16, 8, brass, 1.8)
        stud(s * 54, -174, 46, 2)
    path([(-54, -171, 36), (-54, -208, 36), (54, -208, 36), (54, -171, 36)], 7, gold, 19, "Bail")
    disc((138, -168, 36), 12, 5, brass, 1)
    disc((138, -171, 38), 3, 1, dark)
    box("Keyway", (138, -171, 34), (3, 1, 9), dark, 0.4)
    for j in range(2):
        for i in range(5):
            p = V(((i - 2) * 73, -95 + j * 76, 24))
            lathe(
                "Scooped coin cup",
                p,
                [
                    (0, 0),
                    (24, 0),
                    (32, 9),
                    (35, 31),
                    (34, 34),
                    (31, 34),
                    (30, 31),
                    (27, 13),
                    (22, 7),
                    (16, 5),
                    (0, 5),
                ],
                brass,
                40,
            )
            ring(p + V((0, 0, 33)), 33, 1.4, gold)
            for a in range(R.randint(1, 7)):
                x, y = U(-8, 8), U(-7, 7)
                q = p + V((x * 0.35, y * 0.35, 6.52 + 2.89 * a))
                m = steel if (i + j) % 2 else gold
                roundel("Blank coin", q, 12, 2.35, m, 0.48)
                ring(q + V((0, 0, 1.14)), 10.8, 0.4, m)
    box("Partition", (0, 20, 38), (370, 7, 39), tray, 2)
    for i in range(3):
        x = (i - 1) * 121
        box("Divider", (x - 60, 80, 41), (5, 119, 38), wood, 1.2)
        for j in range(12):
            box("Unmarked slips", (x, 79, 24 + j * 1.15), (108, 99, 1.15), paper, 0.49, U(-0.036, 0.036))
        path([(x, 139, 53), (x, 125, 68), (x, 45, 41), (x, 42, 37)], 3, steel)


def teller():
    slab((0, 0, -38), 2860, 1080, 76, 32, veined(), 12, "Marble counter")
    scuffs((0, -230, 0.01), 359, 380, 110, 97, paper)
    for x in (-750, 750):
        box("Join", (x, 0, 0), (2, 1061, 1), dark)
    box("Opposite wall", (0, 605, 46), (4500, 44, 1824), post, 5)
    for j in range(-5, 6):
        face_frame(j * 352, 570, 36, 308, 880, 26, brass)
    # Open carcass, including clearance for the drawer face and the cash cups.
    box("Till housing", (0, 320, 101), (465, 401, 22), wood, 6)
    box("Rear stop", (0, 508, 46), (465, 22, 92), wood, 5)
    for s in S:
        box("Drawer guide", (s * 223, 320, 45), (18, 401, 90), wood, 3)
        box("Jamb", (s * 220, 116, 44), (10, 12, 88), brass, 2)
    box("Lintel", (0, 116, 84), (440, 12, 10), brass, 2)
    pivot("Pay out", (0, 267, 0), drawer)
    for s in S:
        for x in (254, 775):
            p = (s * x, 107, 0)
            lathe(
                "Window mullion",
                p,
                [
                    (0, 0),
                    (35, 0),
                    (39, 7),
                    (38, 17),
                    (26, 24),
                    (26, 49),
                    (19, 61),
                    (19, 706),
                    (31, 721),
                    (34, 761),
                ],
                brass,
            )
            for z, r in ((14, 37), (26, 26), (44, 26), (66, 20), (209, 20), (231, 20), (627, 20)):
                ring((s * x, 107, z), r, 3, gold)
        for z in (24, 179, 561):
            box("Transom", (s * 644, 107, z), (756, 41, 20), brass, 4)
            box("Bead", (s * 644, 85, z), (756, 6, 7), gold, 2)
        for i in range(15):
            x = s * (301 + i * 49)
            rod((x, 107, 16), (x, 107, 804), 6, brass)
            for z in (38, 168, 198, 547):
                roundel("Socket", (x, 107, z), 10, 18, gold, 2)
            for z in (102, 256, 470):
                ring((x + s * 24.5, 105, z), 24, 3, gold).rotation_euler.x = pi / 2
        for i in range(5):
            x = s * (24 + i * 48)
            z = 159 + sqrt(231**2 - x * x)
            rod((x, 107, z), (x, 107, 804), 7, brass)
            ball("Boss", (x, 107, z + 8), (11, 11, 14), gold)
    for r in (224, 235):
        cord(
            "Pass window",
            [(-r, 107, 0)]
            + [(r * sin(i * pi / 70), 107, 159 + r * cos(i * pi / 70)) for i in range(-35, 36)]
            + [(r, 107, 0)],
            7,
            gold,
        )

    # Stamp, felt pad, chained fountain pen on the public side.
    def stamp():
        slab(ZERO, 151, 98, 15, 10, black, 3)
        slab((0, 0, 8), 145, 92, 6, 8, brass, 1.5)
        slab((0, 0, 11), 136, 85, 4, 7, cloth, 1)
        slab((0, 0, 14), 76, 41, 7, 3, wine, 1)
        slab((0, 0, 24), 89, 49, 15, 5, wood, 2)
        lathe(
            "Handle",
            (0, 0, 29),
            [(0, 0), (23, 0), (21, 5), (13, 9), (11, 42), (19, 59), (21, 74), (17, 82), (0, 85)],
            lacquer,
        )
        ring((0, 0, 37), 15, 2, brass)

    pivot("Stamp pad", (352, -122, 8), stamp, 0.31)
    p = V((-345, -125, 0))
    lathe("Swivel base", p, [(0, 0), (51, 0), (53, 6), (46, 14), (29, 16), (11, 24), (0, 24)], black)
    ring(p + V((0, 0, 12)), 47, 2.5, gold)
    q = p + V((-56, 7, 170))
    rod(p + V((0, 0, 18)), q, 11, ink, top=6)
    rod(p + V((0, 0, 21)), p + V((-18, 2, 69)), 14, gold, top=10)
    last = None
    for i in range(75):
        t = i / 74
        b = q + V((-79 * t - 49 * sin(pi * t), 29 * t, -161 * t - 32 * sin(pi * t)))
        ball("Ball chain", b, (1.95,) * 3, steel)
        if last is not None:
            rod(last, b, 0.71, steel)
        last = b
    roundel("Anchor", (-480, -96, 5), 14, 10, brass, 2)
    rod(b, (-480, -96, 9), 1.7, gold)


PARTS["Teller"] = (teller, TELLER)

CIRCUITS = [(-147, 2), (-63, 1), (21, 3), (105, 2), (147, 1)]


def patch():
    bakelite = finish("#29232a", 0.72, 0.35, discolour="#44302e")
    braid = [finish(c, 0.7, 0.54, (2, 2, 1)) for c in ("#a31b24", "#d99840", "#612429")]
    texture_gum = texture("#d2b388", 0.32)
    lens = paint("#743a23", 0.2, 0.32)
    box("Cabinet", (0, 112, 158), (782, 184, 594), wood, 16)
    # Leave the working sockets open all the way to the rear of the panel.
    edge = -363
    for x, j in CIRCUITS:
        z = 55 + 77 * j
        box("Panel", ((edge + x - 7) / 2, 6, 219), (x - 7 - edge, 20, 433), bakelite)
        for lo, hi in ((2.5, z - 7), (z + 7, 435.5)):
            box("Panel", (x, 6, (lo + hi) / 2), (14, 20, hi - lo), bakelite)
        edge = x + 7
    box("Panel", ((edge + 363) / 2, 6, 219), (363 - edge, 20, 433), bakelite)
    slab((0, -103, -32), 794, 333, 64, 22, wood, 10)
    slab((0, -115, 0.5), 725, 221, 7, 14, bakelite, 2)
    for s in S:
        box("Jamb", (s * 378, 8, 198), (55, 60, 473), post, 9)
        box("Fillet", (s * 369, -22, 204), (5, 6, 451), brass, 2)
    for j in range(5):
        z = 55 + 77 * j
        box("Slip tray", (0, -7, z - 23), (698, 7, 17), brass, 1.8)
        box("Designation", (0, -11, z - 23), (684, 1, 11), paper, 0.3)
        for u in range(7):
            x0 = U(-328, 317)
            box("Faded gum", (x0, -11.53, z - 23), (U(3, 18), 0.12, 10.8), texture_gum, 0.04)
        for s in S:
            stud(344 * s, -11, z - 23, 2.6)
            stud(344 * s, -5, z + 14)
        for i in range(16):
            x = (i - 7.5) * 42
            lathe(
                "Jack flange", (x, -4, z), [(6.3, 0), (13, 0), (13, 3), (12, 4), (6.3, 4)], black, 32
            ).rotation_euler.x = pi / 2
            lathe(
                "Jack", (x, -8, z), [(12, 0), (12, 3), (10, 5), (8, 5), (6, 3), (6, -3)], brass, 24
            ).rotation_euler.x = pi / 2
            if (x, j) not in CIRCUITS:
                disc((x, -8, z), 6, 1, ink)
            disc((x, -8, z + 25), 9, 9, brass, 1.5)
            m = lens
            if (x, j) in CIRCUITS:
                m = lens.copy()
                m.name = "Signal" + str(CIRCUITS.index((x, j)))
                bs = m.node_tree.nodes["Principled BSDF"]
                bs.inputs["Emission Color"].default_value = k.lin("#ffab43")
                m.cycles.emission_sampling = "NONE"
            ball("Bullseye", (x, -13, z + 25), (6.2, 4, 6.2), m)
            if R.random() < 0.31:
                cord(
                    "Plug rub",
                    [(x + U(-3, 3), -4.04, z - 14), (x + U(-3, 3), -4.04, z - 11)],
                    0.39,
                    brass,
                )
    for i in range(16):
        x = (i - 7.5) * 42
        for y in (-164, -204):
            slab((x, y, 6), 33, 37, 3, 5, steel, 1)
            slab((x, y, 8), 11, 28, 3, 4, black, 1)
            rod((x, y, 7), (x, y + 5, 22), 2.6, steel)
            roundel("Bakelite key", (x, y + 5, 25), 7, 10, wine if y == -164 else ivory, 3)
        roundel("Grommet", (x, -71, 6), 14, 5, brass, 1)
        roundel("Cord well", (x, -71, 8), 9, 3, black, 1)

        def plug(i=i):
            lathe(
                "Hand grip",
                ZERO,
                [(0, -52), (6, -52), (7, -48), (7, -37), (9, -35), (9, -7), (10, -4), (9, 0), (0, 0)],
                black,
                32,
            )
            for z in (-46, -43, -40, -12, -8, -3):
                ring((0, 0, z), 7 if z < -20 else 9, 0.79, brass if z == -3 else bakelite)
            roundel("Collar", (0, 0, -18), 9.32, 11, braid[i % 3], 1)
            lathe(
                "Tip and sleeve",
                ZERO,
                [(7, 0), (7, 3), (5, 4), (5, 24), (3, 26), (5, 30), (4, 34), (0, 36)],
                gold,
                32,
            )
            for z in (16, 23):
                roundel("Insulator", (0, 0, z), 5.12, 2, black, 0.32)

        idx = next((j for j, p in enumerate(CIRCUITS) if p[0] == x), None)
        pivot("Resting plug" if idx is None else f"Plug{idx}", (x, -71, 63), plug)
        if idx is not None:
            cord("Line" + str(idx), [(x, -71, 9.55 + i * 0.035) for i in range(41)], 3.9, braid[i % 3])
            lathe(
                "Counterweight" + str(idx),
                (x, -71, -384),
                [(4, -37), (11, -37), (12, -34), (12, 34), (11, 37), (4, 37), (4, -37)],
                brass,
            )
            rod((x, -71, -550), (x, -71, -64.1), 3.8, braid[i % 3])
    for s in S:
        for y in (-208, -29):
            stud(350 * s, y, 4, 4, False)


PARTS["Patch"] = (patch, PATCH)


def tab_ink(base, index):
    m = base.copy()
    sh = Patina(m)
    image = bpy.data.images.load(str(LIB.with_name(f"hotel_tab{index}.png")), check_existing=True)
    if not image.packed_file:
        image.pack()
    ink = sh.node("TexImage", image=image, extension="EXTEND")
    overlay = sh.node("MixRGB", blend_type="MULTIPLY")
    sh.set(overlay.inputs[0], 1)
    sh.set(overlay.inputs[1], sh.base.links[0].from_socket)
    sh.set(overlay.inputs[2], ink.outputs[0])
    sh.set(sh.base, overlay.outputs[0])
    return m


def impale(name, mat, point, x0, y0, w, d, radius):
    # Carry the original print UVs right to an octagonal tear in the paper.
    # The square of four cells around the needle has no faces.
    def knots(start, size, count):
        return sorted(
            [-radius, 0, radius]
            + [
                start + size * i / count
                for i in range(count + 1)
                if abs(start + size * i / count) > radius + 0.42
            ]
        )

    xs = knots(x0, w, 24)
    ys = knots(y0, d, 20)
    cols = len(xs)
    verts, faces, uv = [], [], []
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            factor = 0.707107 if abs(x) == abs(y) == radius else 1
            u, v = (factor * x - x0) / w, (factor * y - y0) / d
            uv.append((u, v))
            verts.append(point(u, v))
            idx = len(verts) - 1
            if i and j and not (0 <= x <= radius and 0 <= y <= radius):
                faces.append((idx - cols - 1, idx - cols, idx, idx - 1))
    o = mesh(name, ZERO, mat, verts, faces, smooth=True)
    layer = o.data.uv_layers.new()
    for loop in o.data.loops:
        layer.data[loop.index].uv = uv[loop.vertex_index]
    o.modifiers.new("Backing", "SOLIDIFY").thickness = 0.42
    return o


def open_checks(stock):
    # The outer two are impaled through the unused counterfoils. The top
    # check conceals the tails. All three sag onto the stack at the front.
    for i, (start, width, front, depth, angle, z) in enumerate(
        [
            (-47, 94, -114, 119, -0.131, 304),
            (-143, 157, -93, 117, -0.26, 300),
            (-13, 156, -90, 115, -0.013, 292),
        ]
    ):
        torn = [U(-1.45, 1.45) for _ in range(37)]

        def point(
            u, v, start=start, width=width, front=front, depth=depth, angle=angle, z=z, i=i, torn=torn
        ):
            x = start + width * u
            y = front + depth * v + torn[round(u * 36)] * (1 - v) ** 50
            drop = 0.43 * (x * sin(angle) + y * cos(angle)) - 0.00066 * x * x
            dogear = (max(0, u - v - 0.79) * 5) ** 2 * (5 if i != 1 else -6)
            lift = 1.41 * sin(6 * u + i) * cos(v * 5) + 0.8 * cos(10 * v + u * 4) + dogear
            return (x * cos(angle) - y * sin(angle), x * sin(angle) + y * cos(angle), z + drop + lift)

        o = impale("Open check " + str(i), stock[i], point, start, front, width, depth, 3.93)
        for loop in o.data.uv_layers.active.data:
            x = start + width * loop.uv.x
            loop.uv.x = (x - (-47, -143, 50)[i]) / (94, 93, 93)[i]


def spike():
    import gr_house

    barwood = finish("#763221", 0.019, 0.31, (0.18, 11, 5), 0.00009, 0, "#a05435")
    box("Bar", (0, 0, -36), (2410, 704, 72), barwood, 19)
    for y in (-314, 314):
        box("Stringing", (0, y, 0), (2400, 3, 1), brass, 0.35)
    for z in (0, 345):
        box("Back bar", (0, 973, z - 27), (2900, 397, 54), wood, 12)
        box("Gallery", (0, 779, z - 14), (2900, 15, 17), brass, 4)
        amber = paint("#762614", 0.15, 0.29)

        def stock(amber=amber):
            for i in range(-8, 9):
                gr_house.bottle(
                    i * 0.108, U(-0.04, 0.04), 0, U(0.204, 0.32), R.choice([amber, ink, lacquer])
                )

        pivot("Back stock", (0, 945, z), stock).scale = (1000,) * 3
    box("Dado", (0, 1203, 287), (3010, 57, 1408), post, 8)
    for x, y in [(-127, -53), (132, 64), (-165, -69), (63, -110), (-96, 155)]:
        r = U(31, 44)
        for j in range(5):
            a = U(0, tau)
            arc = U(0.48, 3.2)
            w = r + U(-2, 2)
            cord(
                "Water stain",
                [(x + w * cos(a + arc * i / 40), y + w * sin(a + arc * i / 40), 0) for i in range(41)],
                U(0.14, 0.84),
                brass if j < 2 else dark,
            )
    scuffs((0, -83, 0.01), 646, 363, 112, 44, brass)
    towelling = finish("#dbc19c", 0.56, 0.77, discolour="#a67755")
    g.weave(towelling, 0.83, 0.00021)

    def towel(u, v, j):
        x = 145 + u * 156 + 22 * v + 6 * sin(3 * v + j * 0.1) + 4 * sin(11 * v)
        y = -191 + 291 * v - 36 * u + 3 * sin(9 * u + j * 0.1)
        z = (
            9
            + j * 7.5
            + 3 * sin(8 * u + v)
            + 1.7 * sin(21 * u + v * 4)
            + 5 * exp(-(((u + 0.2 * v - 0.74) * 19) ** 2))
        )
        return x, y, z

    for j in range(4):
        o = surface("Folded towel", towelling, 68, 32, lambda u, v, j=j: towel(u, v, j), False, 3)
        o.data.materials.append(wine)
        for face in o.data.polygons:
            if face.index % 68 in (4, 6, 7, 60, 61, 63):
                face.material_index = 1
        for v in (0, 1):
            cord("Rolled hem", [towel(i / 60, v, j) for i in range(61)], 2.25, towelling)
    lathe(
        "Cast iron foot",
        ZERO,
        [
            (0, 0),
            (71, 0),
            (78, 3),
            (81, 8),
            (80, 14),
            (75, 18),
            (69, 19),
            (67, 23),
            (61, 25),
            (29, 32),
            (21, 36),
            (0, 36),
        ],
        black,
        88,
    )
    for z, r in [(6, 81), (16, 77), (24, 64), (32, 26)]:
        ring((0, 0, z), r, 1.1, brass)
    lathe(
        "Check spindle",
        ZERO,
        [(0, 35), (18, 35), (17, 41), (8, 45), (4, 50), (3.2, 302), (0.09, 337)],
        steel,
    )
    stocks = [
        finish(c, 0.34, 0.71, discolour="#b88452")
        for c in ("#e1bc8b", "#f7e2bc", "#ecd1ad", "#fff1d5", "#e4bdac")
    ]
    checks = [[tab_ink(base, i) for i in range(3)] for base in stocks]
    for j in range(165):
        w = U(81, 102)
        d = U(132, 164)
        z = 51 + 1.327 * j + 14 * (j / 164) ** 6
        a = U(-pi, pi)
        kx, ky = U(-14, 14), U(-31, 31)
        curl = U(-1, 1)
        t = U(1, 22)
        tear = [U(-1.8, 1.8) for i in range(25)]

        def slip(u, v, w=w, d=d, kx=kx, ky=ky, tear=tear, t=t, curl=curl, j=j, a=a, z=z):
            x = (u - 0.5) * w + kx
            y = (v - 0.5) * d + ky + (tear[round(u * 24)] if v == 0 else 0)
            # A common sag field keeps successive slips ordered even when
            # the tears and local creases point in different directions.
            X = x * cos(a) - y * sin(a)
            Y = x * sin(a) + y * cos(a)
            r = (X * X + Y * Y) / 5200
            bend = 0.18 * sin(t + 9 * u + 3 * v) + 0.11 * curl
            sag = r * (0.44 * sin(j * 0.136) - 2.85)
            pitch = 0.51 * min(Y, 0) * (j / 164) ** 3
            return X, Y, z + bend + sag + pitch

        impale("Torn chit", R.choice(checks)[(167 - j) % 3], slip, kx - w / 2, ky - d / 2, w, d, 4.65)

    open_checks([checks[3][0], checks[2][1], checks[1][2]])


PARTS["Spike"] = (spike, BAR)

SLOTS = (1040, 1460, 0)
CART = (1040, 1050, 0)
DESK = (-1190, 0, 1020)
BOARD = (-2910, -2910, 0)
PITCH = 254
ROWS = 6
COLS = 6


def envelope(w, d, m):
    # The folded seams face up on the shelf. The flap is slightly proud.
    slab(ZERO, w, d, 2.6, 3, m, 0.66, "Envelope")
    for s in S:
        solid(
            "Side fold",
            (0, 0, 1.37),
            [(s * w * 0.5, -d * 0.48), (s * w * 0.5, d * 0.48), (s * 6, 0)],
            0.27,
            m,
            0.1,
        )
    solid(
        "Pocket",
        (0, 0, 1.65),
        [(-w * 0.49, -d * 0.5), (w * 0.49, -d * 0.5), (12, d * 0.05), (-12, d * 0.05)],
        0.43,
        m,
        0.14,
    )
    solid(
        "Gummed flap",
        (0, 0, 2.14),
        [(-w * 0.5, d * 0.5), (-7, -d * 0.16), (7, -d * 0.16), (w * 0.5, d * 0.5)],
        0.46,
        m,
        0.17,
    )
    cord(
        "Crease",
        [
            (-w * 0.49, d * 0.49, 2.22),
            (-7, -d * 0.16, 2.22),
            (7, -d * 0.16, 2.22),
            (w * 0.49, d * 0.49, 2.22),
        ],
        0.42,
        paper,
    )


def slots():
    oak = finish("#9a532c", 0.046, 0.38, (0.51, 6, 4), 0.000125, 0, "#57281b")
    rub = finish("#b57641", 0.031, 0.46)
    kraft = texture("#c48e51", 0.2)
    shades = [paper, paint("#fff2df", 0.77), texture("#c8bcbe", 0.42), paint("#ffdfb9", 0.62)]
    box("Pigeonhole back", (0, 291, 1596), (1610, 44, 1282), dark, 8)
    for s in S:
        box("Outer case", (s * 797, 130, 1597), (65, 365, 1309), post, 9)
        for x in (779, 797, 815):
            box("Reeding", (s * x, -52, 1597), (9, 11, 1273), oak, 4)
        if s < 0:
            continue
        for z in (950, 2221):
            for dz, w, d, h, m in [
                (0, 1648, 377, 39, wood),
                (24, 1692, 412, 16, brass),
                (42, 1704, 425, 22, post),
            ]:
                box("Cornice", (0, 129, z + (1 if z > 1000 else -1) * dz), (w, d, h), m, 5)
    for i in range(COLS + 1):
        x = (i - 3) * PITCH
        box("Divider", (x, 134, 1588), (17, 321, 1234), post, 2.8)
        for j in range(ROWS):
            stud(x, -27, 1054 + 206 * j, 3.5)
    for j in range(ROWS):
        z = 982 + 206 * j
        box("Shelf", (0, 124, z), (1536, 302, 20), wood, 3)
        for i in range(COLS):
            x = (i - 2.5) * PITCH
            box("Bullnose", (x, -28, z), (237, 11, 21), oak, 4)
            scuffs((x, 8, z + 10.1), 145, 43, 9, 49, rub)
            for n in range(6):
                x0 = x + U(-102, 77)
                rod((x0, -32, z + 9), (x0 + U(4, 24), -32, z + 9), U(0.43, 1.15), rub)
            # Blank brass card slides with rolled lips and rivets.
            box("Slide", (x, -35, z), (89, 4, 20), brass, 2)
            box("Insert", (x, -37.3, z), (65, 1, 13), paper, 0.3)
            for s in S:
                stud(x + s * 39, -38, z, 2.3)
                box("Lip", (x, -38, z + 8 * s), (71, 3, 3), gold, 0.8)
            parcel = (i + 3 * j) % 7 == 0

            def packet():
                slab(ZERO, 178, 144, 81, 7, kraft, 4, "Brown paper")
                for a in S:
                    for b in S:
                        cord(
                            "Dog fold",
                            [(a * 86, -72, b * 38), (a * 45, -72, 1), (a * 34, -72, 1)],
                            1.21,
                            oak,
                        )
                for a, b in [(90, 0), (0, 74)]:
                    cord(
                        "Twine",
                        rounded_path(
                            [(a * t, b * t, 42 * u) for t, u in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
                            7,
                            True,
                        ),
                        1.45,
                        paper,
                        True,
                    )

            lift = 0
            if parcel:
                pivot(f"Mail {i} {j} 0", (x, 77, z + 54.9), packet, U(-0.016, 0.016))
                lift = 87.85
            a = U(0.19, 0.48) if not parcel else 0.0
            if (i, j) == (2, 2):
                a = 0.37
            count = 5 if (i, j) == (2, 2) else R.randint(2, 5)
            # Give each stack a common bearing plane. A stop under the rear
            # edge supports the incline without poking through the first flap.
            depth = U(111, 129)
            y = 59
            height = z + 12.4 + lift + depth * 0.5 * sin(a)
            if not parcel:
                top = height + 29 * sin(a) / cos(a) - 1.6
                box("Sorting rest", (x, y + 39, (top + z + 10) / 2), (134, 20, top - z - 10), post, 2)
            for n in range(1, count + 1):
                w = U(162, 198)
                m = R.choice(shades)
                o = pivot(
                    f"Mail {i} {j} {n}",
                    (x + U(-6, 6), y, height),
                    lambda w=w, d=depth, m=m: envelope(w, d, m),
                )
                o.rotation_euler.x = a
                height += 4.34 / cos(a)
    for x in (-661, -214, 214, 661):
        box("Bracket", (x, 216, 802), (84, 112, 246), post, 5)
        rod((x, 192, 717), (x, -14, 893), 32, wood)
    for o in g.current.objects:
        if o.name.startswith("Mail "):
            o["home"] = list(o.location)
            o["tilt"] = list(o.rotation_euler)


PARTS["Slots"] = (slots, SLOTS)


def board():
    from gr_street import typecase

    spec = SIGNS["booking_board"]
    heading = spec["heading"]
    venues = spec["venues"]
    act = spec["act"]
    sorts = typecase({**spec, "lines": [heading, act] + venues}, ivory)
    height = sorts["T"][2]

    def span(ch):
        return sorts[ch][1] if ch != " " else height * 0.48

    def width(line):
        return sum(span(c) for c in line) + 0.083 * (len(line) - 1)

    def compose(line, x, z, sx, sy):
        for c in line:
            if c != " ":
                o = g.attach(bpy.data.objects.new("Press-in sort", sorts[c][0]))
                o.location = (x + span(c) * sx / 2, -14, z - sy * height / 2)
                o.rotation_euler = (pi / 2, 0, 0)
                o.scale = (sx, sy, 119)
            x += sx * (span(c) + 0.083)

    # Both columns set from one case. The widest venue determines the body size.
    cap = min(48 / height, 957 / max(width(v) for v in venues), 528 / width(act))
    for i, line in enumerate(venues):
        z = 1480 - i * 94
        compose(line, -794, z, cap, cap)
        compose(act, 252, z, cap, cap)
    large = min(69 / height, 1280 / width(heading))
    compose(heading, -large * width(heading) * 0.5, 1633, large, large)
    felt = texture("#17121c", 0.48, 0.89, pile=0.09)
    nap = texture("#090711", 0.34, 0.92)
    box("Felt bed", (0, 21, 1270), (1700, 40, 904), nap, 5)
    for i in range(96):
        box("Groove", (0, -5, 825.5 + i * 9.4), (1693, 12, 8.35), felt, 2.8)
    for z in (1549, 1558):
        box("Hairline", (0, -15, z), (1586, 6, 3), brass, 1)
    box("Column rule", (205, -14, 1198), (3, 5, 629), brass, 1.5)
    for d, w, m, y in [(87, 43, post, 14), (54, 17, gold, -18), (30, 13, brass, -27), (7, 8, gold, -13)]:
        face_frame(0, y, 1270, 1691 + d, 896 + d, w, m, w, 0.23 * w)
    for s in S:
        x = s * 886
        for z in (782, 1758):
            box("Mitre plate", (x, -19, z), (41, 20, 41), brass, 4)
            for j in S:
                stud(x + j * 10, -30, z + j * 10, 3.8, True, gold)
        p = (s * 663, 30, 0)
        slab((p[0], 30, 28), 106, 481, 36, 44, black, 12, "Sled foot")
        for y in (-163, 224):
            roundel("Rubber glide", (p[0], y, 6), 37, 11, dark, 3)
        lathe(
            "Stand",
            p,
            [
                (0, 41),
                (51, 41),
                (52, 54),
                (42, 63),
                (39, 79),
                (33, 92),
                (26, 103),
                (25, 627),
                (37, 638),
                (35, 701),
                (52, 728),
                (54, 761),
                (50, 771),
                (0, 771),
            ],
            brass,
        )
        for z, r in [(60, 43), (96, 32), (114, 27), (617, 26), (647, 37), (693, 37), (748, 54)]:
            ring((p[0], 30, z), r, 3.1, gold)
        for a in range(8):
            q = tau * a / 8
            rod(
                (p[0] + 25 * cos(q), 30 + 25 * sin(q), 126),
                (p[0] + 25 * cos(q), 30 + 25 * sin(q), 604),
                2,
                gold,
            )
        disc((p[0], -8, 666), 13, 9, gold, 1.5)
        stud(p[0], -13, 666, 7)
    rod((-663, 30, 202), (663, 30, 202), 14, brass)
    for s in S:
        rod((s * 604, 30, 202), (s * 655, 30, 202), 22, gold)


PARTS["Board"] = (board, BOARD)

# The north wall carries the two cases. The writing room opens off the west
# side. A pair of glazed doors faces it across the terrazzo.
HALL_END = -5600
HALF = 1920
BAY = 3510
HEIGHT = 3570
BAYS = 8


def terrazzo():
    m = texture("#ab826b", 0.072, 0.29, depth=0.000081)
    sh = Patina(m)
    grit = sh.noise(0.19)
    sh.tint("#543235", sh.mask(grit, 0.58, 13))
    sh.tint("#f3cfa6", sh.mask(grit, 0.64, 48))
    worn = sh.band(sh.x, 0, 1330)
    age = sh.l("MULTIPLY", worn, sh.noise(0.002, (1, 0.27, 1)))
    sh.tint("#e2c8ac", age)
    sh.set(sh.bs.inputs["Roughness"], sh.l("MULTIPLY_ADD", age, 0.43, 0.19))
    return m


def runner(y, length, width):
    # Woven nested medallions with a worn band down the middle.
    m = texture("#812033", 0.32, 0.76, pile=0.06)
    g.weave(m, 1.46, 0.00033)
    sh = Patina(m)

    def motif(a, b):
        phase = sh.l("MULTIPLY_ADD", a, pi / 264, b)
        return sh.l("SINE", phase)

    for i in (0, 1):
        a, b = motif(sh.x, i * pi / 2), motif(sh.y, i * pi / 2)
        v = sh.l("ADD", sh.l("MULTIPLY", a, a), sh.l("MULTIPLY", b, b))
        sh.tint("#a34e4b", sh.band(v, 0.63, 0.07))
        sh.tint("#b78a58", sh.band(v, 0.52, 0.04))
        sh.tint("#60182b", sh.band(v, 0.2, 0.26))
        sh.tint("#be804e", sh.band(v, 0.072, 0.039))
    wear = sh.l("MULTIPLY", sh.band(sh.x, 0, 651), sh.noise(0.005, (1, 0.234, 1)))
    sh.tint("#ce986f", wear)
    slab((0, y, 4), width, length, 8, 16, m, 2, "Worn worsted")
    for s in S:
        for d, w, m in [
            (8, 13, leather),
            (19, 5, paper),
            (38, 14, brass),
            (53, 4, paper),
            (91, 8, leather),
            (103, 4, brass),
        ]:
            box("Woven border", (s * (width / 2 - d), y, 8), (w, length - 24, 1), m, 0.41)
        for j in range(round(length / 94)):
            x = s * (width / 2 - 71)
            y0 = y - length / 2 + 47 + 94 * j
            cord(
                "Braid",
                [(x + 15 * sin(a * tau / 18), y0 + 47 * cos(a * tau / 18), 8.6) for a in range(18)],
                1.9,
                paper,
                True,
            ).data.bevel_resolution = 0


def wallpaper():
    m = finish("#ae7751", 0.048, 0.75, (3, 1, 0.34), 0.00015, 0, "#d09d72")
    sh = Patina(m)
    rib = sh.l("SINE", sh.l("MULTIPLY", sh.x, tau / 79))
    sh.tint("#67333a", sh.mask(rib, 0.87, 2))
    sh.tint("#daac7a", sh.mask(rib, 0.96, 12))
    mark = sh.noise(0.002, (0.39, 1, 1))
    sh.tint("#794637", sh.l("MULTIPLY", mark, sh.band(sh.z, -372, 503)))
    return m


def wainscot(x, w):
    box("Wainscot", (x, -30, 442), (w, 65, 884), post, 2)
    n = max(1, round(w / 784))
    for i in range(n):
        u = x - w * 0.5 + (i + 0.5) * w / n
        face_frame(u, -71, 464, w / n - 96, 557, 27, wood)
        face_frame(u, -74, 464, w / n - 136, 517, 7, brass)
    for z, h, d, m in [
        (77, 149, 111, post),
        (143, 13, 120, brass),
        (806, 43, 89, wood),
        (854, 54, 119, post),
        (883, 9, 125, brass),
        (903, 33, 146, wood),
    ]:
        box("Dado", (x, -d * 0.5, z), (w, d, h), m, min(9, h * 0.24))


def sconce(x, z, on):
    disc((x, -25, z - 133), 87, 45, post, 6)
    disc((x, -51, z - 133), 69, 19, brass, 5)
    path([(x, -45, z - 133), (x, -204, z - 133), (x, -204, z - 86)], 14, gold, 37)
    p = V((x, -204, z))
    lathe("Torchère", p, [(0, -144), (24, -131), (44, -94), (66, -81), (69, -58), (0, -58)], brass)
    lathe(
        "Opaline",
        p,
        [
            (12, -69),
            (54, -63),
            (75, -48),
            (83, -33),
            (81, -15),
            (73, 0),
            (73, 6),
            (87, 15),
            (94, 39),
            (89, 57),
            (75, 70),
            (74, 75),
            (91, 85),
            (95, 106),
            (85, 131),
            (63, 147),
            (0, 158),
        ],
        globe if on else paper,
    )
    for h, r in [(-74, 69), (-60, 67), (4, 75), (74, 77)]:
        ring(p + V((0, 0, h)), r, 4, gold)
    ball("Cap", p + V((0, 0, 156)), (17, 17, 17), brass)


def bay_wall(w, cover, on=None):
    box("Plaster", (0, 78, 1780), (w, 148, 3570), cover, 3)
    wainscot(0, w)
    for i in range(1, round(w / 536)):
        x = -w * 0.5 + i * w / round(w / 536)
        box("Paper seam", (x, 3, 2013), (2.8, 5, 2180), paper, 0.71)
    for z, h, d, m in [
        (3111, 17, 38, brass),
        (3144, 52, 56, wood),
        (3225, 110, 86, post),
        (3305, 51, 114, brass),
        (3394, 136, 203, post),
        (3472, 37, 252, wood),
        (3517, 55, 307, post),
    ]:
        box("Crown", (0, -d / 2, z), (w, d, h), m, h * 0.15)
    if on is not None:
        sconce(0, 2050, on)


def door():
    # Facing south. Slabs sit proud of the paper, with a raised centre
    # and two beads around the sunk field of each panel.
    for s in S:
        x = 518 * s
        box("Casing", (x, -115, 1212), (103, 124, 2424), post, 12)
        for d in (-35, 0, 35):
            box("Flute", (x + d, -179, 1212), (10, 17, 2424), brass if d else wood, 4)
        box("Plinth", (x, -132, 185), (134, 157, 370), wood, 8)
        for z in (340, 1210, 2050):
            roundel("Hinge", (-465, -174, z), 12, 122, brass, 4)
    for z, w, d, h, m in [
        (2401, 1124, 147, 108, post),
        (2457, 1230, 174, 34, gold),
        (2499, 1260, 205, 55, wood),
        (14, 923, 273, 28, brass),
    ]:
        box("Head and saddle", (0, -97, z), (w, d, h), m, 6)
    box("Door", (0, -115, 1199), (922, 94, 2348), post, 8)
    for z, h in [(650, 547), (1557, 938), (2164, 133)]:
        face_frame(0, -175, z, 738, h, 38, wood)
        face_frame(0, -176, z, 685, h - 53, 11, brass)
        box("Field", (0, -169, z), (638, 41, h - 98), post, 18)
    box("Kick plate", (0, -166, 158), (892, 8, 221), brass, 3)
    slab((0, -197, 1703), 216, 103, 12, 41, gold, 4, "Blank number plate").rotation_euler.x = pi / 2
    for s in S:
        stud(s * 83, -204, 1703, 6)
        for z in (65, 249):
            stud(s * 420, -172, z, 5)
    for i in range(17):
        x = U(-377, 304)
        z = U(79, 206)
        rod((x, -170, z), (x + U(13, 93), -170, z + U(-7, 6)), U(0.32, 1.32), dark)
    box("Lock", (352, -191, 1014), (93, 21, 243), brass, 7)
    for z in (914, 1115):
        stud(352, -204, z, 5)
    disc((352, -208, 976), 21, 16, steel, 2)
    disc((352, -205, 1052), 39, 22, gold, 5)
    rod((352, -211, 1052), (352, -255, 1052), 15, brass)
    ball("Knob", (352, -260, 1052), (37, 32, 37), gold)


def ceiling_lamp(x, y, on):
    p = V((x, y, HEIGHT))
    for z, r, h, m in [
        (-29, 416, 58, wood),
        (-60, 382, 27, brass),
        (-89, 330, 42, post),
        (-120, 309, 24, gold),
        (-208, 241, 157, globe if on else paper),
        (-292, 256, 18, brass),
        (-312, 204, 32, ivory),
        (-333, 61, 22, gold),
    ]:
        roundel("Ceiling rose", p + V((0, 0, z)), r, h, m, 7)
    for j in range(12):
        a = tau * j / 12
        rod(
            (x + 246 * cos(a), y + 246 * sin(a), HEIGHT - 294),
            (x + 246 * cos(a), y + 246 * sin(a), HEIGHT - 120),
            6,
            brass,
        )


def lobby():
    cover = wallpaper()
    floor_mat = terrazzo()
    box("Terrazzo", (0, -1770, -43), (8440, 7710, 86), floor_mat, 7)
    for x in range(-4, 5):
        box("Divider strip", (x * 917, -1774, 0), (5, 7704, 1), brass)
    for y in range(-5, 2):
        box("Divider strip", (0, y * 917, 0.1), (8360, 5, 1), brass)
    box("Ceiling", (0, -1750, HEIGHT + 48), (8440, 7820, 96), cloth)
    for x in (-3, -1, 1, 3):
        pivot(
            "North wall",
            (x * 1050, 2010, 0),
            lambda x=x: bay_wall(2100, cover, True if abs(x) == 3 else None),
        )
    for s in S:
        x = s * 4200
        for y, w in [(-4500, 2220), (435, 3140)]:
            pivot("Side wall", (x, y, 0), lambda w=w, s=s: bay_wall(w, cover, s < 0), -s * pi / 2)
        pivot("Wing", (s * 3060, -5600, 0), lambda: bay_wall(2280, cover), pi)
        for y in (-3260, -1280):

            def pilaster():
                box("Pier", ZERO, (368, 318, HEIGHT), post, 19)
                for a in range(-3, 4):
                    rod((a * 42, -159, -1422), (a * 42, -159, 1403), 11, brass)
                for sign in S:
                    for h, w, d, m in [
                        (1653, 262, 461, wood),
                        (1481, 84, 413, brass),
                        (1420, 34, 482, wood),
                    ]:
                        box("Capital", (0, 0, h * sign), (d, d, w), m, 8)

            pivot("Portal", (x, y, HEIGHT / 2), pilaster, -s * pi / 2)
        pivot(
            "Transom",
            (x, -2270, 2645),
            lambda: box("Lintel", (0, 0, 456), (2280, 304, 912), post, 9),
            -s * pi / 2,
        )
    for y in (-2790, -1750):
        pivot("Street door", (4200, y, 0), door, -pi / 2)
    box("Night outside", (4285, -2270, 1290), (184, 2374, 2580), ink)
    # Writing room. Open passage between the piers.
    box("Writing room floor", (-6090, -1760, -43), (3780, 7710, 86), wood)
    box("Writing room ceiling", (-6090, -1760, HEIGHT + 40), (3780, 7710, 80), cloth)
    for x, y, w, a in [(-7960, -1750, 7620, pi / 2), (-6090, 2010, 3780, 0), (-6090, -5600, 3780, pi)]:
        pivot("Study wall", (x, y, 0), lambda w=w: bay_wall(w, cover, False), a)
    for y in (861, -1730, -4339):
        for x in (-2750, 0, 2750):
            ceiling_lamp(x, y, (x == 0 and y != -1730) or (x < 0 and y == -1730))
        box("Beam", (0, y + 1100, 3459), (8350, 232, 193), post, 12)
        box("Bead", (0, y + 1100, 3362), (8350, 126, 17), brass, 6)
    runner(-3260, 4680, 2270)


def hall():
    cover = wallpaper()
    length = BAY * BAYS
    y0 = HALL_END - length * 0.5
    box("Parquet", (0, y0, -37), (HALF * 2, length, 74), wood, 4)
    box("Ceiling", (0, y0, HEIGHT + 35), (HALF * 2, length, 70), cloth)
    runner(y0, length, 1880)
    for i in range(BAYS):
        y = HALL_END - (i + 0.5) * BAY
        for s in S:

            def room(i=i, s=s):
                bay_wall(BAY, cover)
                # Sconce to the latch side, fielded panelling under the dado.
                pivot("Guest room", (519, 0, 0), door)
                sconce(-856, 2048, lit(i, s))
                for x in (-1373, -327, 1370):
                    face_frame(x, -14, 2009, 213, 1897, 14, wood)
                    face_frame(x, -18, 2009, 178, 1862, 4, brass)

            pivot("Room bay", (s * HALF, y, 0), room, -s * pi / 2)
        box("Cross beam", (0, y + BAY / 2 - 70, 3376), (HALF * 2, 186, 284), post, 11)
        box("Astragal", (0, y + BAY / 2 - 70, 3233), (HALF * 2, 118, 21), brass, 8)
        ceiling_lamp(0, y, i in (0, 3, 6))


def lit(i, s):
    return (i + (s > 0)) % 3 != 1


PARTS.update({"Lobby": (lobby, ZERO), "Hall": (hall, ZERO)})


def service_bell():
    lathe(
        "Bell foot",
        ZERO,
        [(0, 0), (81, 0), (87, 3), (88, 9), (82, 16), (70, 20), (67, 26), (0, 26)],
        ink,
        72,
    )
    for z, r in [(4, 86), (16, 81), (24, 69)]:
        ring((0, 0, z), r, 1.3, gold)
    lathe(
        "Gong",
        ZERO,
        [
            (0, 75),
            (21, 73),
            (44, 63),
            (58, 44),
            (62, 29),
            (67, 28),
            (69, 31),
            (67, 37),
            (65, 46),
            (61, 54),
            (56, 61),
            (48, 68),
            (39, 73),
            (25, 77),
            (14, 79),
            (8, 80),
        ],
        gold,
        88,
    )
    ring((0, 0, 35), 68, 1, brass)
    ring((0, 0, 80), 9, 2, brass)
    lathe(
        "Plunger",
        ZERO,
        [(0, 65), (4, 65), (4, 97), (16, 99), (19, 102), (18, 106), (8, 107), (0, 107)],
        steel,
    )


def register():
    for s in S:
        box("Lip", (0, s * 174, 7), (512, 18, 32), brass, 4)
        box("Book board", (s * 116, 0, 2), (229, 337, 12), leather, 5)
        for i in range(12):
            slab((s * 113, 0, 9 + i * 1.3), 219, 321, 1.37, 3, paper if i % 4 else ivory, 0.39)

        def leaf(u, v, s=s):
            return (
                s * (2 + 219 * u),
                318 * v - 159,
                24 + 12 * sin(u * pi) - 5 * exp(-u * 13) + 0.7 * sin(15 * v),
            )

        surface("Register", ivory, 48, 24, leaf, False, s * 0.38)
        for i in range(23):
            cord(
                "Rule",
                [V(leaf(j / 36, 0.07 + i * 0.039)) + V((0, 0, 0.14)) for j in range(2, 35)],
                0.32,
                wine,
            )
        for u in (0.26, 0.69, 0.8):
            cord(
                "Ledger column", [V(leaf(u, j / 24)) + V((0, 0, 0.18)) for j in range(1, 24)], 0.38, brass
            )
    box("Book rest", (0, 0, -12), (538, 391, 26), wood, 9)
    rod((-161, -180, 32), (41, -180, 32), 7, black, top=4.3)
    for x in (-136, -126):
        rod((x, -180, 32), (x + 4, -180, 32), 7.4, gold)


def desk():
    mahogany = finish("#753021", 0.011, 0.264, (0.38, 11, 7), 0.000113, 0, "#4d1e17")
    sh = Patina(mahogany)
    rub = sh.l("MULTIPLY", sh.band(sh.y, -405, 101), sh.noise(0.007, (0.45, 1, 1)))
    sh.tint("#d19462", rub)
    sh.set(sh.bs.inputs["Roughness"], sh.l("MULTIPLY_ADD", rub, 0.31, 0.259))
    slab((0, 0, -38), 2480, 820, 76, 39, mahogany, 17, "Front counter")
    for d, m in [(49, brass), (62, gold)]:
        cord("Inlay", rect(2480, 820, 44, -d), 2, m, True)
    scuffs((0, -370, 0.04), 2210, 49, 129, 65, paper)
    for z, w, d, h, m in [
        (-982, 2370, 686, 76, post),
        (-921, 2342, 664, 49, brass),
        (-506, 2280, 612, 849, post),
        (-136, 2334, 666, 45, wood),
        (-97, 2380, 712, 43, brass),
    ]:
        slab((0, 0, z), w, d, h, 20, m, 8, "Mahogany case")
    for i in range(5):
        x = (i - 2) * 441
        face_frame(x, -317, -523, 372, 666, 28, wood)
        face_frame(x, -321, -523, 329, 624, 8, brass)
        box("Raised panel", (x, -310, -523), (295, 36, 592), post, 15)
        for t in (-1, 1):
            box("Stop", (x + t * 204, -316, -523), (7, 15, 706), gold, 2)
    for x in (-1070, -433, 433, 1070):
        rod((x, -309, -806), (x, -486, -806), 23, brass)
        disc((x, -330, -806), 46, 14, gold, 4)
    rod((-1121, -486, -806), (1121, -486, -806), 21, gold)
    for x in (-1121, 1121):
        ball("Finial", (x, -486, -806), (26, 26, 26), brass)
    pad(-29, -41, 906, 644)
    pivot("Call bell", (-581, -236, 0), service_bell)
    library_lamp(-633, 202)
    pivot("Register", (-955, -116, 84), register, -0.049).rotation_euler.x = 0.29
    for s in S:
        box("Stand", (-955, -116 + 149 * s, 28 + 21 * s), (412, 58, 56 + 42 * s), post, 5)
    for x in (-1070, -798):
        ball("Pin", (x, 44, 66), (14, 14, 14), gold)


def keys():
    box("Key board", (0, 61, 1630), (2010, 118, 1312), post, 13)
    face_frame(0, -21, 1630, 1998, 1302, 54, wood)
    face_frame(0, -37, 1630, 1931, 1238, 9, gold)
    for j in range(5):
        z = 2162 - j * 231
        box("Hook rail", (0, -24, z), (1912, 47, 63), wood, 6)
        for i in range(11):
            x = (i - 5) * 168
            disc((x, -51, z), 16, 13, brass, 3)
            path([(x, -48, z), (x, -103, z), (x, -103, z + 21)], 4.4, gold, 11, "Cup hook")
            if R.random() < 0.14:
                continue

            def tag():
                ring(ZERO, 19, 2, steel).rotation_euler.x = pi / 2
                slab((0, 1, -75), 65, 118, 6, 32, brass, 2, "Blank fob").rotation_euler.x = pi / 2
                for h in (-42, -114):
                    stud(0, -2, h, 3, True, gold)
                ring((20, -6, -24), 13, 3, steel).rotation_euler.x = pi / 2
                rod((24, -6, -36), (51, -6, -89), 3, steel)
                box("Bit", (49, -6, -83), (16, 4, 12), steel, 1.8)

            pivot("Room key", (x, -88, z - 17), tag, U(-0.35, 0.35)).rotation_euler.y = U(-0.13, 0.18)


PARTS.update({"Desk": (desk, DESK), "Keys": (keys, (-1080, 1790, 0))})

HINGE, SCROLL_LEAD, PANEL, PAIRS = -155, 250, 121, 9
PAD_Z, EDGE, DEPTH = 7, -49, 258
STEPS, ACROSS = 32, 28


def scroll():
    n = STEPS * (1 + PAIRS * 2)
    roll = uv_sheet(
        "Continuous roll",
        print_stock("type"),
        n,
        ACROSS,
        lambda u, v: (HINGE - SCROLL_LEAD + u * (SCROLL_LEAD + 2 * PANEL * PAIRS), EDGE + v * DEPTH, PAD_Z),
        0.13,  # thin bond, thinner than the inside radius of a closed pleat
    )
    for item in roll.data.uv_layers.active.data:
        u = item.uv.x * (1 + PAIRS * 2)
        item.uv = item.uv.y, 1 - (min(u, 1) * SCROLL_LEAD + max(0, u - 1) * PANEL) / (SCROLL_LEAD + 2 * PANEL * PAIRS)

    def rule():
        def stock(u, v):
            x, y = (u - 0.5) * 207, (v - 0.5) * 74.52
            d = max(0, x - y - 122)
            return x - 0.38 * d, y + 0.38 * d, 0.17 * sin(x * 0.07 + y * 0.03) + 0.019 * d * d

        o = uv_sheet("Onion skin", print_stock("card"), 96, 36, stock, 0.72)
        o.modifiers.new("Cut edge", "BEVEL").width = 0.14
        corner = [stock(1, 0), stock(0.916, 0), stock(1, 0.24)]
        mesh("Fold back", ZERO, paper, [V(p) + V((0, 0, 0.14)) for p in corner], [(0, 1, 2)])

    pivot("Confirmation slip", (HINGE - 130, EDGE - 21, PAD_Z + 3), rule)

    def clip():
        path(
            [
                (4, 8, 4.55),
                (4, 33, 4.55),
                (-11, 33, 4.55),
                (-11, 1, 4.55),
                (-19, -7, 4.55),
                (-24, -7, 2.5),
                (-24, -7, -1.72),
                (-13, -7, -1.72),
                (-9, 3, -1.72),
                (-9, 25, -1.72),
                (1, 25, -1.72),
                (1, 1, -1.72),
            ],
            0.97,
            steel,
            2,
            "Folded wire",
        )

    pivot("Wire clip", (HINGE - 223, EDGE, PAD_Z + 2), clip)


PARTS["Scroll"] = (scroll, DESK)


def cart():
    canvas = finish("#bea584", 0.13, 0.73, depth=0.00046, discolour="#8e6849")
    g.weave(canvas, 1.24, 0.00041)
    sh = Patina(canvas)
    tide = sh.l("MULTIPLY", sh.band(sh.z, 180, 460), sh.noise(0.004, (1, 1, 0.67)))
    sh.tint("#5f392c", tide)
    sh.tint("#66402b", sh.mask(sh.noise(0.006, (1, 1, 0.44)), 0.598, 9))
    tape = texture("#9c784d", 0.135, 0.69, (3, 3, 1))
    patch = finish("#d8bd8f", 0.34, 0.7, discolour="#b28868")
    g.weave(patch, 0.95, 0.00016)
    frame = finish("#989599", 0.094, 0.31, (1, 4, 2), 0.000083, 0.77, "#6a422b")
    # Parameterise the free panels by distance around a rectangular rim.
    # Wrinkles gather under each suspender, slack drops between them.
    pathpts = rect(1612, 564, 97)
    perim = [0]
    for a, b in zip(pathpts, pathpts[1:] + pathpts[:1]):
        perim.append(perim[-1] + (b - a).length)

    def panel(u, v):
        import bisect

        s = u * perim[-1]
        j = min(len(pathpts) - 1, max(0, bisect.bisect_right(perim, s) - 1))
        t = (s - perim[j]) / (perim[j + 1] - perim[j])
        a, b = pathpts[j], pathpts[(j + 1) % len(pathpts)]
        p = a.lerp(b, t)
        normal = V(
            (
                p.x * 0.0001 if abs(p.x) < 716 else (abs(p.x) - 709) / 97 * (1 if p.x > 0 else -1),
                p.y * 0.0001 if abs(p.y) < 189 else (abs(p.y) - 185) / 97 * (1 if p.y > 0 else -1),
                0,
            )
        ).normalized()
        anchor = s * 16 / perim[-1]
        slot = anchor - round(anchor)
        q = slot + 0.095 * (1 - v) * sin(7 * anchor + v * 4)
        ridge = 16 * exp(-68 * q * q) - 11 * exp(-270 * (q - 0.128) ** 2)
        r0 = sin(s * 0.016 + 1.7 * sin(s * 0.027) + v * 3.9)
        ridge += 7 * r0 + 3.7 * sin(s * 0.052 + 6 * v + sin(15 * v))
        tuck = 12 * sin(v * 38 + sin(s * 0.008 + v * 4) * 3) * exp(-(((v - 0.21) * 6) ** 2))
        p += normal * (ridge * (0.28 + sin(pi * v) ** 0.56) + tuck + 16 * sin(4 * v))
        p.z = 192 + 653 * v - (2 + 14 * (1 - v)) * abs(slot) - 16 * (1 - v) * sin(pi * u * 6 + 0.87)
        return p

    surface("Stained duck", canvas, 480, 57, panel, True, 3.6)
    slab((0, 0, 194), 1608, 564, 14, 99, canvas, 5, "Bag bottom")
    for z in (160, 853):
        cord("Bent rail", rect(1660, 618, 97, z), 15, frame, True)
    for v in (0.025, 0.076, 0.925, 0.988):
        cord("Felled seam", [panel(i / 480, v) for i in range(480)], 3.3, tape, True)
    for i in range(16):
        p = panel(i / 16, 1)
        dx, dy = p.x, p.y
        normal = V((0, 1 if dy > 0 else -1, 0)) if abs(dy) > 244 else V((1 if dx > 0 else -1, 0, 0))
        top = p + normal * (309 - abs(dy) if normal.y else 830 - abs(dx))
        path(
            [
                p - normal * 7 - V((0, 0, 52)),
                top - normal * 22 + V((0, 0, 31)),
                top + normal * 22 + V((0, 0, 31)),
                p + normal * 9 - V((0, 0, 76)),
            ],
            10,
            tape,
            19,
            "Tab",
        )
        ball("Rivet", p + normal * 17 - V((0, 0, 57)), (9, 9, 9), brass)

    def repair(u, v):
        p = panel(0.196 + 0.049 * u + 0.003 * v, 0.31 + 0.223 * v - 0.014 * u)
        p.y -= 5
        return p

    surface("Darn", patch, 36, 27, repair, False, 3.1)
    for s in (0.049, 0.951):
        for i in range(19):
            for line in [lambda t, s=s: repair(t, s), lambda t, s=s: repair(s, t)]:
                a = 0.05 + i * 0.047
                cord("Lock stitch", [line(a + t) - V((0, 1.3, 0)) for t in (0, 0.014, 0.032)], 1.08, dark)
    for s in S:
        for t in S:
            p = V((s * 788, t * 283, 0))
            rod(p + V((0, 0, 162)), p + V((0, 0, 843)), 16, frame)
            for z in (206, 781):
                roundel("Union", p + V((0, 0, z)), 20, 29, steel, 2)

            def wheel():
                roundel("Caster plate", (0, 0, 139), 59, 18, frame, 4)
                roundel("Swivel", (0, 0, 120), 38, 28, brass, 3)
                disc((29, 0, 53), 53, 33, black, 8)
                for side in S:
                    disc((29, 17 * side, 53), 37, 4, frame, 2)
                    rod((29, 24 * side, 53), (0, 24 * side, 113), 14, steel)
                    disc((29, 33 * side, 53), 12, 11, brass, 2)

            pivot("Caster", (s * 727, t * 264, 0), wheel, U(-0.8, 0.74))
        path(
            [(s * 799, -269, 762), (s * 913, -269, 860), (s * 913, 269, 860), (s * 799, 269, 762)],
            14,
            frame,
            51,
            "Grab rail",
        )
        rod((s * 913, -159, 860), (s * 913, 159, 860), 19, leather)
        rod((s * 731, -305, 160), (s * 731, 308, 160), 18, frame)
    for x in range(-610, 710, 104):
        box("Slat", (x, 0, 165), (87, 585, 29), wood, 5)


PARTS["Cart"] = (cart, CART)

# One full stride every fourteen frames, four planted samples per step.
# Work in the armature's -Y space. Keep the last mark in front of the desk.
RUN_LAST = 88
PERIOD = 14
DISTANCE = 2.45
RUN_SPEED = DISTANCE * 24 / PERIOD
RUN_START = -1.32 - RUN_SPEED * (RUN_LAST - 1) / 24
STANCE = 3.22 / PERIOD


def run_cycle(rig):
    import gait

    P = gait.P
    rest = {b.name: b.matrix_local.copy() for b in rig.data.bones}
    base = gait._base_quats(rig)
    hip = P + "Hips"
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"

    def set_bone(name, m, f):
        pb = rig.pose.bones[name]
        q = (current[pb.parent.name] @ rest[pb.parent.name].inverted() @ rest[name]).inverted() @ m
        pb.rotation_quaternion = q.to_quaternion()
        pb.keyframe_insert("rotation_quaternion", frame=f)
        current[name] = m

    def point(name, head, d):
        y0 = rest[name].to_3x3().col[1].normalized()
        m = (y0.rotation_difference(d.normalized()).to_matrix() @ rest[name].to_3x3()).to_4x4()
        m.translation = head
        return m

    for f in range(1, RUN_LAST + 1):
        t = (f - 1) / PERIOD
        y = -t * DISTANCE
        step = cos(2 * tau * (t - STANCE * 0.5))
        sway = 0.021 * cos(tau * (t - STANCE * 0.5))
        dh = V((sway, y, -0.082 - 0.042 * step))
        current = {hip: Matrix.Translation(dh) @ rest[hip]}
        pelvis = rig.pose.bones[hip]
        pelvis.location = (rest[hip].inverted() @ current[hip]).translation
        pelvis.keyframe_insert("location", frame=f)
        for side, sign, phase in (("Left", 1, t % 1), ("Right", -1, (t + 0.5) % 1)):
            prefix = P + side
            up, lo, foot = [prefix + k for k in ("UpLeg", "Leg", "Foot")]
            l1, l2 = [rig.data.bones[k].length for k in (up, lo)]
            H = rest[up].translation + dh
            A = rest[foot].translation.copy()
            A.x = 0.063 * sign
            A.z += 0.023
            A.y += y + DISTANCE * (phase - STANCE * 0.5)
            pitch = 0
            if phase > STANCE:
                u = (phase - STANCE) / (1 - STANCE)
                A.y -= DISTANCE * (0.5 - 0.5 * cos(pi * u))
                A.z += (0.202 + 0.098 * cos(pi * u)) * sin(pi * u)
                pitch = 0.91 * sin(pi * u) ** 1.4 * (1 + 0.56 * cos(pi * u))
            # Soften the reach before touchdown, keeping stance targets exact.
            if phase > STANCE:
                reach = sqrt(max(0, (l1 + l2 - 0.012) ** 2 - (A.x - H.x) ** 2 - (A.z - H.z) ** 2))
                A.y = H.y + max(-reach, min(reach, A.y - H.y))
            d = A - H
            if phase <= STANCE and d.length >= l1 + l2:
                raise ValueError(f"Unreachable stance at {f}")
            length = min(d.length, l1 + l2 - 0.0001)
            v = d.normalized()
            a = (l1 * l1 - l2 * l2 + length**2) / (2 * length)
            k = sqrt(max(0, l1 * l1 - a * a))
            fw = V((0, -1, 0))
            knee = H + v * a + (fw - v * fw.dot(v)).normalized() * k
            set_bone(up, point(up, H, knee - H), f)
            set_bone(lo, point(lo, knee, H + v * length - knee), f)
            m = Matrix.Rotation(pitch, 4, "X") @ rest[foot]
            m.translation = A
            set_bone(foot, m, f)
        for suffix in ("Spine", "Spine1", "Spine2", "Neck", "Head", "LeftShoulder", "RightShoulder"):
            name = P + suffix
            parent = rig.pose.bones[name].parent.name
            m = current[parent] @ rest[parent].inverted() @ rest[name]
            if suffix in ("Spine", "Neck"):
                tilt = 0.31 + 0.022 * step if suffix == "Spine" else -0.17
                p = m.translation.copy()
                m = Matrix.Rotation(tilt, 4, "X") @ m
                m.translation = p
            else:
                m = m @ base[name].to_matrix().to_4x4()
            if suffix == "Head":
                p = m.translation.copy()
                m = Matrix.Rotation(0.045 * sin(2 * tau * t - 0.7), 4, "X") @ m
                m.translation = p
            if suffix == "Spine2":
                p = m.translation.copy()
                m = Matrix.Rotation(0.114 * cos(tau * t + 0.65), 4, "Z") @ m
                m.translation = p
            set_bone(name, m, f)

        for side, s in (("Left", 1), ("Right", -1)):
            prefix = P + side
            theta = 0.17 + s * 0.812 * cos(tau * t + 0.61)
            for suffix, angle, x in [("Arm", theta, s * 0.315), ("ForeArm", theta - 1.41, s * 0.035)]:
                name = prefix + suffix
                parent = rig.pose.bones[name].parent.name
                origin = current[parent] @ rest[parent].inverted() @ rest[name]
                direction = V((x, sin(angle), -cos(angle)))
                set_bone(name, point(name, origin.translation, direction), f)
            hand = prefix + "Hand"
            origin = current[name] @ rest[name].inverted() @ rest[hand]
            set_bone(hand, point(hand, origin.translation, direction), f)


def running_skirt(rig, body, wool):
    """Cut the hem to clear the posed calves. Bake once per stride in hip space."""
    from gait import P

    scene = bpy.context.scene
    sections, around = 20, 64
    shapes = []
    for f in range(1, PERIOD + 1):
        scene.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        origin = rig.pose.bones[P + "Hips"].head.copy()
        shape = []
        # The body mask already omits the skin hidden under the suit.
        calves = [
            v.co - origin for v in body.evaluated_get(dg).data.vertices if v.co.z < origin.z - 0.018
        ]
        for j in range(sections + 1):
            u = j / sections
            z = -0.317 + u * 0.386
            pts = [v for v in calves if abs(v.z - z) < 0.056]
            # Rounded silhouette with ease at the knee and slack at the back.
            front = min([-0.138] + [p.y - 0.076 for p in pts])
            back = max([0.127] + [p.y + 0.06 for p in pts])
            shape.append((front, back))
        for _ in range(5):
            shape = [
                tuple(
                    sum(p[k] for p in shape[max(0, i - 1) : i + 2]) / (2 if i in (0, sections) else 3)
                    for k in range(2)
                )
                for i in range(sections + 1)
            ]
        shapes.append(shape)

    def point(u, v, frame):
        a = tau * u
        hem = 1 - v
        j = round(v * sections)
        front, back = shapes[frame][j]
        phase = tau * frame / PERIOD
        wave = cos(8 * a + phase) * 0.009 * hem**2
        width = 0.187 - 0.049 * v**1.6 + wave + 0.007 * cos(a + phase) * hem
        depth = (back - front) * 0.5 + 0.038 * hem - 0.024 * v**3 + wave
        y = (front + back) * 0.5 - 0.01
        if v > 0.68:
            # Leave room for the raised knee at the front while tucking
            # the back under the jacket a little sooner.
            waist = 0.68 + 0.034 * min(1, max(0, -2 * sin(a)))
            taper = min(1, max(0, (v - waist) / (0.82 - waist)))
            y = y * (1 - taper) - 0.008 * taper
            depth = depth * (1 - taper) + 0.058 * taper
            width = width * (1 - taper) + 0.101 * taper
        z = -0.317 + v * 0.386 + hem**4 * (0.011 * cos(3 * a + phase) + 0.009 * sin(5 * a))
        return V((width * cos(a), y + depth * sin(a) * (1.0 + 0.39 * cos(a) ** 2), z))

    cloth = surface("Running skirt", wool, around, sections, lambda u, v: point(u, v, 0), True, 0.0016)
    cloth.parent = rig
    cloth.shape_key_add(name="Cut")
    for i in range(PERIOD):
        key = cloth.shape_key_add(name=f"Stride {i}")
        for n, pt in enumerate(key.data):
            pt.co = point(n % around / around, (n // around) / sections, i)
        for f in range(i + 1, RUN_LAST + 1, PERIOD):
            for offset in (-1, 0, 1):
                key.value = float(offset == 0)
                key.keyframe_insert("value", frame=f + offset)
    for f in range(1, RUN_LAST + 1):
        scene.frame_set(f)
        cloth.location = rig.pose.bones[P + "Hips"].head
        cloth.keyframe_insert("location", frame=f)


def runner_figure():
    import figlib

    with bpy.data.libraries.load(str(k.ROOT / "assets/figures/figures.blend")) as (_, data):
        data.collections = ["fig_07_walk"]
    figure = data.collections[0]
    g.current.children.link(figure)
    rig = next(o for o in figure.objects if o.type == "ARMATURE")
    rig.animation_data_clear()
    figlib.reset(rig)
    figlib.curl_fingers(rig, 41, 22)
    fabric = g.finish("oxblood", 291, 0.65, 0, (1, 1, 1.5), 0.12)
    g.weave(fabric, 0.00072, 0.00007)
    for o in list(figure.objects):
        if o.type != "MESH":
            continue
        if "elegantsuit" in o.name:
            for slot in o.material_slots:
                slot.material = fabric
            for v in o.data.vertices:
                x, y, z = v.co
                u = min(1, max(0, (0.76 - z) / 0.25))
                v.co.x *= 1 + 0.23 * u
                v.co.y += u * (0.32 * (y + 0.032) + 0.005 * sin(91 * x))
            # Turned collar, belt and skirt in three weights of worsted.
            skirt = g.finish("plum", 390, 0.7, pile=0.1)
            o.data.materials.append(skirt)
            o.data.materials.append(g.pressed_linen())
            links = [set() for _ in o.data.vertices]
            for edge in o.data.edges:
                a, b = edge.vertices
                links[a].add(b)
                links[b].add(a)
            skirt_ids = {v.index for v in o.data.vertices if v.co.z < 0.58}
            frontier = set(skirt_ids)
            while frontier:
                frontier = set().union(*(links[v] for v in frontier)) - skirt_ids
                skirt_ids.update(frontier)
            for poly in o.data.polygons:
                x, y, z = poly.center
                if poly.vertices[0] in skirt_ids and z < 0.93:
                    poly.material_index = len(o.data.materials) - 2
                if z > 1.252 and abs(x) < 0.125:
                    poly.material_index = len(o.data.materials) - 1
            # Retain the jacket. A running skirt spans both legs instead of
            # inheriting two independent thigh rotations at its centre seam.
            hidden = o.vertex_groups.new(name="Walking skirt")
            hidden.add(list(skirt_ids), 1, "REPLACE")
            mask = o.modifiers.new("Replace skirt", "MASK")
            mask.vertex_group = hidden.name
            mask.invert_vertex_group = True
            fitted_belt(rig, o)
            sub = o.modifiers.new("Tailoring", "SUBSURF")
            sub.levels = sub.render_levels = 1
        if "shoes" in o.name:
            for slot in o.material_slots:
                slot.material = g.finish("ink", 92, 0.29)
            for sign, side in zip(S, ("Right", "Left")):
                ids = [v.index for v in o.data.vertices if v.co.x * sign > 0]
                for group in o.vertex_groups:
                    group.remove(ids)
                o.vertex_groups[figlib.P + side + "Foot"].add(ids, 1, "REPLACE")
            for v in o.data.vertices:
                if v.co.z > 0.083:
                    v.co.z = 0.083 + (v.co.z - 0.083) * 0.21
        if "Delete.shoes03" in o.modifiers:
            o.modifiers.remove(o.modifiers["Delete.shoes03"])
            # The library's walk mask stops just below the knee. Retain
            # the whole knee joint as the hem swings up during flight.
            suit_mask = o.modifiers["Delete.female_elegantsuit01"]
            vg = o.vertex_groups[suit_mask.vertex_group]
            knees = [v.index for v in o.data.vertices if v.co.z < 0.63]
            if suit_mask.invert_vertex_group:
                vg.remove(knees)
            else:
                vg.add(knees, 1, "REPLACE")
            hide = o.vertex_groups.new(name="Inside shoes")
            hide.add(
                [
                    v.index
                    for v in o.data.vertices
                    if v.co.z < 0.05 or (0.555 < v.co.z < 0.87 and abs(v.co.x) < 0.325)
                ],
                1,
                "REPLACE",
            )
            body = o
            mask = o.modifiers.new("Inside shoes", "MASK")
            mask.vertex_group = hide.name
            mask.invert_vertex_group = True
    rig.location = (0, 0, 0)
    run_cycle(rig)
    running_skirt(rig, body, skirt)
    rig.rotation_euler.z = pi
    rig.location = (-0.475, RUN_START, 0)
    scene = bpy.context.scene
    shoes = next(o for o in figure.objects if "shoes" in o.name)
    heights = []
    for f in range(1, PERIOD + 1):
        scene.frame_set(f)
        obj = shoes.evaluated_get(bpy.context.evaluated_depsgraph_get())
        heights.append(min((obj.matrix_world @ p.co).z for p in obj.data.vertices))
    print("Sole height", heights)
    rig.location.z = 0.008 - min(heights)
    scene.frame_set(1)


PARTS["Runner"] = (runner_figure, ZERO)


def fitted_belt(rig, suit):
    # Fit to the jacket on both seams of the belt. Use the nearest jacket
    # vertex weights so the belt follows the bend at the waist.
    from mathutils.kdtree import KDTree

    kd = KDTree(len(suit.data.vertices))
    for v in suit.data.vertices:
        kd.insert(v.co, v.index)
    kd.balance()

    def section(z):
        pts = []
        for edge in suit.data.edges:
            a, b = [suit.data.vertices[j].co for j in edge.vertices]
            if (a.z - z) * (b.z - z) < 0 and abs(a.x) < 0.201:
                pts.append(a.lerp(b, (z - a.z) / (b.z - a.z)))

        def place(u):
            angle = tau * u
            q = V((cos(angle), sin(angle), 0))
            # The jacket is convex at its waist.
            distances = [(p - V((0, -0.037, z))).dot(q) for p in pts]
            p = pts[distances.index(max(distances))]
            return p + q * 0.009

        return place

    sections = [section(z) for z in (0.929, 0.944, 0.962)]
    belt = surface(
        "Self belt",
        g.finish("ink", 190, 0.38),
        84,
        2,
        lambda u, v: sections[round(v * 2)](u),
        True,
        0.002,
    )
    belt.parent = rig
    for vg in suit.vertex_groups:
        belt.vertex_groups.new(name=vg.name)
    for v in belt.data.vertices:
        _, idx, _ = kd.find(v.co)
        for w in suit.data.vertices[idx].groups:
            belt.vertex_groups[w.group].add([v.index], w.weight, "REPLACE")
    mod = belt.modifiers.new("Skin", "ARMATURE")
    mod.object = rig
    belt.modifiers.new("Press", "SMOOTH").iterations = 5


# Verse four. Separate collections like the three cutaways in shot 21.
TILL = (60000, 0, 0)
COATS = (70000, 0, 0)
STAFF = (80000, 0, 0)


def fascia(p, w, h, d, r, m, b=0, name="Face plate"):
    o = slab(p, w, h, d, r, m, b, name)
    o.rotation_euler.x = pi / 2
    return o


def mould(p, w, h, r, b, m):
    x, y, z = p
    return cord("Raised bead", [(x + v.x, y, z + v.y) for v in rect(w, h, r)], b, m, True)


def bar_fittings():
    import gr_house

    barwood = finish("#783522", 0.019, 0.31, (0.18, 11, 5), 0.00009, 0, "#a05435")
    box("Polished bartop", ZERO, (2850, 788, 82), barwood, 18).location.z = -41
    for y in (-344, 350):
        box("Stringing", (0, y, 0), (2840, 3, 1), brass, 0.3)
    scuffs((0, -320, 0.01), 1150, 94, 60, 68, dark)
    amber = paint("#78251b", 0.17, 0.23)
    box("Bar back", (0, 1230, 367), (3500, 57, 2100), post, 8)
    for x in (-1080, -390, 390, 1080):
        box("Mirror", (x, 1193, 382), (665, 12, 1380), paint("#85747e", 0.32, 0.86), 5)
        face_frame(x, 1178, 382, 682, 1397, 17, brass)
    for z in (0, 354, 708):
        box("Shelf", (0, 976, z - 27), (3110, 397, 54), wood, 12)
        box("Gallery", (0, 779, z - 14), (3110, 15, 17), brass, 4)

        def back_bar():
            for i in range(-10, 11):
                gr_house.bottle(
                    i * 0.119, U(-0.08, 0.08), 0, U(0.19, 0.311), R.choice([amber, ink, lacquer])
                )

        pivot("Unlabelled stock", (0, 954, z), back_bar).scale = (1000,) * 3


def relief(x, y, z, w, h, patinated):
    """A pair of cast volutes and leaves. Dark matter packed into the chased channels."""
    fascia((x, y + 2, z), w, h, 5, 9, patinated, 1)
    mould((x, y, z), w - 4, h - 4, 8, 1.8, gold)
    mould((x, y, z), w - 11, h - 11, 6, 0.91, dark)
    for s in S:

        def point(u, v, d=0, s=s):
            return (x + s * (w * 0.5 - 9) * u, y - d, z + (h * 0.5 - 8) * v)

        for j in (0, 1):
            curve = []
            for i in range(48):
                a = i / 47
                t = 1.72 + a * 7.8
                u = 0.76 - 0.22 * cos(t) * (1 - a)
                v = 0.89 * sin(t) * (1 - a)
                if j:
                    u, v = 0.81 - u, -v * 0.83
                curve.append(point(u, v))
            cord("Recess", curve, 3.2, dark)
            cord("Chasing", [(u, v - 1.68, a) for u, v, a in curve], 2.18, gold)
            ball("Curl", V(curve[-1]) + V((0, -2, 0)), (3.6, 2.5, 3.5), brass)
        path(
            [
                point(u, v, 2)
                for u, v in [
                    (0, 0.1),
                    (0.16, 0.64),
                    (0.32, 0.77),
                    (0.53, 0.15),
                    (0.74, -0.46),
                    (0.91, -0.26),
                ]
            ],
            2.1,
            gold,
            9,
        )
        for u, v, a in [
            (0.13, 0.25, -0.31),
            (0.44, 0.12, 0.46),
            (0.64, 0.64, 0.21),
            (0.88, -0.67, -0.19),
        ]:
            o = ball("Acanthus", point(u, v, 1.8), (w * 0.041, 2.3, h * 0.062), brass)
            o.rotation_euler.y = s * a
    disc((x, y - 2, z), h * 0.21, 6, brass, 1)
    ring((x, y - 5, z), h * 0.18, 1.43, gold).rotation_euler.x = pi / 2
    ball("Boss", (x, y - 5, z), (h * 0.13, 4, h * 0.13), lacquer)


def cash_register():
    bar_fittings()
    cast = finish("#b97534", 0.106, 0.35, (1, 1, 1), 0.000096, 0.79, "#613323")
    oxidised = finish("#704027", 0.171, 0.47, depth=0.000095, metal=0.6, discolour="#361619")
    enamel = finish("#170f1c", 0.062, 0.23, depth=0.000045, metal=0.43, discolour="#533135")
    bone = finish("#ffedc8", 0.16, 0.2, depth=0.000016, discolour="#e3b571")
    bright = paint("#ffd48a", 0.143, 0.94)
    # Mahogany till with fielded drawer, lock escutcheon and pull
    for z, w, d, h, m in [
        (11, 476, 424, 22, post),
        (23, 468, 416, 6, gold),
        (60, 458, 409, 70, wood),
        (97, 473, 420, 12, brass),
        (107, 464, 411, 10, cast),
    ]:
        slab((0, 0, z), w, d, h, 16, m, min(3, h * 0.33))
    for w, h, y, m in [(422, 59, -205, black), (417, 54, -209, wood), (390, 39, -213, post)]:
        fascia((0, y, 60), w, h, 7, 9, m, 1.4)
    mould((0, -217, 60), 393, 42, 8, 1.42, gold)
    for s in S:
        relief(s * 122, -218, 60, 133, 34, oxidised)
        disc((41 * s, -222, 60), 10, 9, gold, 2)
        stud(41 * s, -228, 60, 4, m=steel)
    path([(-41, -223, 60), (-41, -244, 60), (41, -244, 60), (41, -223, 60)], 5.2, bright, 11)
    # Curved shoulders, stepped keyboard, blank domed caps
    for s in S:
        profile = [
            (-194, 107),
            (190, 107),
            (190, 280),
            (42, 280),
            (25, 276),
            (-2, 225),
            (-174, 158),
            (-194, 144),
        ]
        o = solid("Cast cheek", (211 * s, 0, 0), profile, 20, cast, 4)
        o.rotation_euler = Matrix(((0, 0, 1), (1, 0, 0), (0, 1, 0))).to_euler()
        for dx in (5, 10):
            path(
                [
                    (s * (211 + dx), y, z)
                    for y, z in [(-190, 121), (-183, 144), (-15, 211), (9, 229), (40, 269), (171, 269)]
                ],
                2.32,
                gold,
                11,
            )
        for y, z in [(-163, 129), (-23, 180), (147, 137)]:
            rod((s * 218, y, z), (s * 224, y, z), 5, gold)

    def keyboard():
        box("Key bed", ZERO, (409, 230, 31), enamel, 6)
        for j in range(4):
            y = -81 + j * 52
            for i in range(10):
                x = (i - 4.5) * 38 + (-3 if j % 2 else 3)
                roundel("Socket", (x, y, 16), 12, 3, oxidised, 1)
                roundel("Bushing", (x, y, 18), 9, 3, brass, 1)
                roundel("Shank", (x, y, 28), 5, 21, steel, 1)
                z = 39 + U(-0.53, 0.53)
                roundel("Key bezel", (x, y, z), 15.7, 8, bright, 2.5)
                roundel("Inset", (x, y, z + 3.91), 13.8, 1, black, 0.24)
                ball(
                    "Polished blank",
                    (x, y, z + 4),
                    (12.95, 12.95, 2.42),
                    lacquer if i in (0, 9) else bone,
                )
            rod((-196, y - 23, 16), (196, y - 23, 16), 1.3, brass)
        for s in S:
            box("Rail", (s * 198, 0, 17), (6, 220, 7), gold, 2)
            for y in (-100, 100):
                stud(198 * s, y, 21, 2.4, False, steel)

    pivot("Keyboard", (0, -82, 149), keyboard).rotation_euler.x = 0.35
    slab((0, -193, 132), 409, 21, 39, 6, cast, 4)
    relief(0, -204, 132, 382, 36, oxidised)
    # Rear housing, pop-up indicator flags behind glass
    slab((0, 111, 208), 438, 166, 213, 25, cast, 8)
    for z in (218, 305, 315):
        slab((0, 111, z), 446, 172, 7, 26, gold, 2)
    relief(54, 24, 263, 287, 67, oxidised)
    for x in (-98, 205):
        for z in (239, 285):
            stud(x, 27, z, 4.5, m=steel)
    slab((47, 109, 374), 313, 117, 122, 20, cast, 9)
    fascia((47, 50, 374), 290, 94, 6, 11, oxidised, 2)
    fascia((47, 46, 374), 278, 84, 5, 8, black, 1)
    for i in range(5):
        x = 47 + 51 * (i - 2)
        z = 376 if i != 3 else 362
        rod((x, 40, 331), (x, 40, z - 24), 3, steel)
        fascia((x, 39, z), 44, 56, 4, 7, brass, 1)
        fascia((x, 36, z), 40, 51, 3, 5, bone, 1)
    for s in S:
        x = 47 + 148 * s
        lathe(
            "Reeded post",
            (x, 35, 319),
            [(0, 0), (12, 0), (12, 12), (9, 15), (8, 32), (8, 83), (12, 96), (12, 108), (0, 108)],
            gold,
        )
        for i in range(10):
            a = i * tau / 10
            roundel("Reeding", (x + 7.85 * cos(a), 35 + 7.85 * sin(a), 373), 1.3, 56, brass, 0.54)
        ball("Finial", (x, 40, 445), (10, 10, 13), gold)
    box("Window", (47, 29, 374), (282, 2, 83), g.glass, 0.65)
    for z in (326, 423, 432):
        slab((47, 98, z), 321, 151, 11, 14, gold if z != 423 else brass, 3)
    # Cast crown
    points = [
        (-141, 0),
        (141, 0),
        (141, 8),
        (80, 17),
        (57, 35),
        (22, 43),
        (-22, 43),
        (-57, 35),
        (-80, 17),
        (-141, 8),
    ]
    solid("Pediment", (47, 76, 435), points, 69, cast, 3).rotation_euler.x = pi / 2
    path([(47 + x, 40, 435 + z) for x, z in points[2:]], 3, gold, 14)
    for s in S:
        for j in range(6):
            x = 47 + s * (39 + 12 * j)
            ball("Pearl", (x, 40, 446), (5 - j * 0.39, 3, 5 - j * 0.39), gold)
    for r, y, m in [(21, 39, gold), (18, 36, oxidised), (14, 32, brass), (11, 30, lacquer)]:
        disc((47, y, 456), r, 5, m, 1.6)
    # Hand crank, journal and bright turned grip
    for x, r, d, m in [
        (224, 69, 9, oxidised),
        (231, 64, 9, cast),
        (237, 53, 6, gold),
        (243, 44, 9, brass),
        (256, 23, 25, steel),
    ]:
        roundel("Axle", (x, 94, 213), r, d, m, 2).rotation_euler.y = pi / 2
    rod((262, 94, 213), (262, -51, 120), 16, brass, top=10)
    rod((274, 94, 213), (271, -51, 120), 4, gold, top=3)
    disc_end = lathe(
        "Handle",
        (252, -51, 120),
        [
            (0, 0),
            (16, 0),
            (16, 19),
            (10, 24),
            (11, 34),
            (16, 51),
            (19, 87),
            (17, 105),
            (11, 111),
            (0, 112),
        ],
        bright,
    )
    disc_end.rotation_euler.y = pi / 2
    for x, y, z, r in [(271, 94, 213, 21), (366, -51, 120, 9)]:
        roundel("Cap nut", (x, y, z), r, 9, steel, 2).rotation_euler.y = pi / 2

    def medallion():
        relief(0, 0, 0, 143, 41, oxidised)

    pivot("Side casting", (222, -81, 150), medallion, pi / 2).rotation_euler = (
        Matrix.Rotation(pi / 2, 3, "Z") @ Matrix.Rotation(0.34, 3, "Y").transposed()
    ).to_euler()
    scuffs((0, -192, 151.5), 366, 9, 42, 21, oxidised)
    receipt_printer(cast, oxidised)
    till_paper()


def receipt_printer(cast, oxidised):
    x = -155
    slab((x, 63, 272), 118, 125, 127, 13, cast, 6)
    for s in S:
        box("Paper yoke", (x + s * 49, 98, 364), (10, 83, 97), cast, 5)
        roundel("Spool bearing", (x + s * 49, 103, 395), 23, 13, gold, 2).rotation_euler.y = pi / 2
        for r, d, m in [(11, 24, steel), (6, 27, brass)]:
            roundel("Axle collar", (x + s * 49, 103, 395), r, d, m, 1).rotation_euler.y = pi / 2
        for y in (23, 57):
            stud(x + s * 51, y, 337, 3.1, False, steel)
    for r, w, m in [(45, 81, paper), (14, 83, leather), (8, 98, steel)]:
        roundel("Supply", (x, 103, 395), r, w, m, 0.6).rotation_euler.y = pi / 2
    for s in S:
        for i in range(7):
            ring((x + s * 40.46, 103, 395), 18 + 3.85 * i, 0.27, brass).rotation_euler.y = pi / 2
    slab((x, 25, 336), 93, 26, 4, 5, black, 1.2)
    for y in (18, 32):
        rod((x - 43, y, 339), (x + 43, y, 339), 3.6, steel)
    for i in range(41):
        solid(
            "Knife tooth", (x + (i - 20) * 2.1, 14, 340), [(-1.05, 0), (1.05, 0), (0, 2.6)], 1, steel
        ).rotation_euler.x = pi / 2
    fascia((x, -2, 271), 100, 91, 6, 12, oxidised, 2)
    mould((x, -6, 271), 96, 87, 11, 2, gold)
    for r, y, m in [(32, -9, cast), (24, -13, gold), (19, -16, oxidised), (15, -18, brass)]:
        disc((x, y, 271), r, 7, m, 2)
    disc((x, -22, 275), 5, 2, black)
    box("Keyway", (x, -22, 269), (4, 2, 12), black, 1)


PARTS["Till"] = (cash_register, TILL)


SLIP_W, SLIP_H = 40, 76


def till_paper():
    # The print is on the outside of the curl. Leave the back unprinted
    # while the leading edge is still pointing up out of the machine.
    slip = uv_sheet(
        "Torn receipt",
        texture("#fff3df", 0.86, 0.79, depth=0.000049),
        SLIP_W,
        SLIP_H,
        lambda u, v: (-155 + 80 * (u - 0.5), 25, 339 + v * 2),
        0.16,
    )
    slip.data.materials.append(print_stock("receipt"))
    slip.modifiers["Backing"].material_offset = 1


# Dimensions in mm, with the artwork in 38 x 68 design units.
TICKET_PITCH, TICKET_WIDTH = 30, 46
FIRST_FLAT, PUNCHED = 94, 99
LAST_CHECK = (PUNCHED - FIRST_FLAT) * TICKET_PITCH
REEL_X, REEL_Z, REEL_R = -126, 101, 48
GUIDE_X, GUIDE_Z, GUIDE_R = -TICKET_PITCH / 2, 10.25, 9.19
STEP = 0.54 / tau
SPAN = hypot(GUIDE_X - REEL_X, REEL_Z - GUIDE_Z)
CONTACT = atan2(REEL_Z - GUIDE_Z, GUIDE_X - REEL_X) + asin((REEL_R + GUIDE_R) / SPAN)
TICKET_LEAD = sqrt(SPAN**2 - (REEL_R + GUIDE_R) ** 2) + GUIDE_R * CONTACT


def ticket_band():
    """One continuous strip, from 001 at the core to 100 on the counter."""
    from itertools import pairwise

    stock = print_stock("tickets")
    dye = finish("#d20420", 0.95, 0.67, depth=0.000023, discolour="#9b0015")
    vertices, faces, coords = [], [], []
    existing = {}

    def point(x, y):
        # Measure along the paper from the underside of the guide.
        s = (x + 19) * TICKET_PITCH / 38
        y *= TICKET_WIDTH / 68
        if s < -TICKET_LEAD:
            # Integrate r d(theta) on an Archimedean spiral to keep the pitch
            # of the perforations constant as the reel fills up.
            r = sqrt(REEL_R**2 + 2 * STEP * (s + TICKET_LEAD))
            a = CONTACT + (r - REEL_R) / STEP
            return REEL_X + r * sin(a), y, REEL_Z + r * cos(a)
        q = s + GUIDE_R * CONTACT
        if q < 0:
            return (
                GUIDE_X - GUIDE_R * sin(CONTACT) + q * cos(CONTACT),
                y,
                GUIDE_Z - GUIDE_R * cos(CONTACT) - q * sin(CONTACT),
            )
        if s <= 0:
            a = -s / GUIDE_R
            return GUIDE_X - GUIDE_R * sin(a), y, GUIDE_Z - GUIDE_R * cos(a)
        x = GUIDE_X + s
        blend = min(1, s / 15) ** 2
        z = (
            0.21 * cos(0.104 * x + 2)
            + 0.28 * sin(0.041 * x + y * 0.011)
            + 0.06 * cos(y * 0.21 + x * 0.076)
            + 0.51 * (2 * y / TICKET_WIDTH) ** 8
            + 0.91 * exp(-(((x - LAST_CHECK) / 42) ** 2))
            + 3.7 * exp((x - LAST_CHECK - 1.5 * TICKET_PITCH) / 8)
        )
        return x, y + blend * (1.2 * sin(x * 0.022) + sin(x * 0.007)), GUIDE_Z - GUIDE_R + blend * z

    def poly(*pts):
        f = []
        for u, v in pts:
            x, y = round(u + mid, 4), round(v, 4)
            if (x, y) not in existing:
                existing[x, y] = len(vertices)
                vertices.append(point(x, y))
            f.append(existing[x, y])
            coords.append(((index % 10 + 0.5 + u / 38) / 10, (9 - index // 10 + 0.5 + v / 68) / 10))
        faces.append(f)

    def block(left, b, right, t):
        # Short chords keep each turn clear of its neighbour.
        n = ceil((right - left) / 3)
        for j in range(n):
            x = left + (right - left) * j / n
            end = left + (right - left) * (j + 1) / n
            poly((x, b), (end, b), (end, t), (x, t))

    def margin(s, b, t, near, far):
        # Carry each slot wall right through the bridges, so solidifying
        # the sheet makes no overlapping end caps at the perforations.
        def edge(y, fraction):
            outer = 19 - max(0, abs(y) - 32) * 1.45
            return s * (15 + fraction * (outer - 15)), y

        pts = [edge(b, near), edge(b, far), edge(t, far), edge(t, near)]
        poly(*(pts if s == 1 else pts[::-1]))

    def ink_ring():
        def pt(u, v):
            a = u * tau
            r = 6.62 + v * (2.25 + 0.118 * sin(11 * a) + 0.11 * sin(37 * a))
            x, y, z = point(mid + r * cos(a), 14 + r * sin(a))
            return x, y, z + 0.062

        surface("Vermilion punch ink", dye, 128, 2, pt, True)

    for index in range(len(SIGNS["ticket_roll"]["numbers"])):
        mid = (index + 1 - FIRST_FLAT) * 38
        # Each perforation is a real slot. The narrow uncut webs connect the two checks.
        ys = [-34, -32] + [-31.5 + d * 3.5 + offset for d in range(18) for offset in (0, 2.25)] + [32, 34]
        punch = index + 1 == PUNCHED
        # Keep the same cuts on either side of each perforation.
        ys = sorted(set(ys + [0] + [4 + i for i in range(21)]))
        for b, t in pairwise(ys):
            gap = -31.5 <= b < 30 and ((b + 0.01 + 31.5) % 3.5) < 2.25
            for s in S:
                margin(s, b, t, 0, 0.895)
                if not gap or (index == 0 and s == -1) or (index == 99 and s == 1):
                    margin(s, b, t, 0.895, 1)
            block(-15, b, -10, t)
            block(10, b, 15, t)
            if not punch:
                block(-10, b, 10, t)
            elif b < 4 or b >= 24:
                for x in range(-10, 10):
                    block(x, b, x + 1, t)
        if punch:
            outline = [(x, 4) for x in range(-10, 10)]
            outline += [(10, y) for y in ys if 4 <= y < 24]
            outline += [(x, 24) for x in range(10, -10, -1)]
            outline += [(-10, y) for y in reversed(ys) if 4 < y <= 24]

            def rim(pt):
                x, y = pt
                r = 6.6 / sqrt(x * x + (y - 14) ** 2)
                return x * r, 14 + (y - 14) * r

            for a, b in zip(outline, outline[1:] + outline[:1]):
                poly(rim(a), a, b, rim(b))
            ink_ring()
    o = mesh("Continuous cloak checks", ZERO, stock, vertices, faces)
    uv = o.data.uv_layers.new()
    for d, p in zip(uv.data, coords):
        d.uv = p
    o.modifiers.new("Pasteboard", "SOLIDIFY").thickness = 0.29
    o.shape_key_add(name="Freshly unreeled")
    curl = o.shape_key_add(name="Lifting corner")
    for v in curl.data:
        x, y, _ = v.co
        if x > LAST_CHECK + TICKET_PITCH:
            t = (x - LAST_CHECK - TICKET_PITCH) / (0.5 * TICKET_PITCH)
            lift = (0.65 - y / (2 * TICKET_WIDTH)) * t**2
            v.co.z += 4.5 * lift
            v.co.x -= 2.1 * lift


def spindle():
    m = finish("#40202c", 0.034, 0.28, depth=0.000051, metal=0.45, discolour="#812532")
    for z, w, d, t, mat in [
        (4, 142, 108, 8, black),
        (10, 146, 111, 5, brass),
        (18, 143, 106, 13, m),
        (25, 136, 101, 4, gold),
    ]:
        slab((-123, 0, z), w, d, t, 16, mat, 1.9)
    for s in S:
        y = s * 37
        box("Anchor", (REEL_X, y, 30), (117, 21, 9), brass, 4)
        for x in (-176, -76):
            stud(x, y, 36, 4, False, steel)
        for yy, w, mat in [(y, 1, m), (y + s * 5, 0.77, brass)]:
            shape = [
                (-46, 0),
                (46, 0),
                (19, 24),
                (14, 71),
                (10, 80),
                (6, 83),
                (-6, 83),
                (-10, 80),
                (-14, 71),
                (-19, 24),
            ]
            solid(
                "Cast yoke",
                (REEL_X, yy, 32),
                [(x * w, z * w) for x, z in shape],
                9 if w == 1 else 3,
                mat,
                2,
            ).rotation_euler.x = pi / 2
        for rad, offset, d, mat in [
            (16, 6, 7, brass),
            (13, 10, 6, gold),
            (9, 16, 9, steel),
            (7, 23, 7, brass),
        ]:
            disc((REEL_X, y + s * offset, REEL_Z), rad, d, mat, 1.4)
        path([(-66, y, 31), (-29, 32 * s, 31), (GUIDE_X, 32 * s, GUIDE_Z)], 4, gold, 7)
    stud(REEL_X, -64, REEL_Z, 5, m=gold)
    disc((GUIDE_X, 0, GUIDE_Z), 9, 61, brass, 1)
    disc((GUIDE_X, 0, GUIDE_Z), 5, 74, steel, 0.8)

    # Kraft tube with a stripe printed inside the bore and round both rims.
    kraft = finish("#b47643", 0.95, 0.83, depth=0.00008, discolour="#804528")
    band = finish("#531b33", 0.82, 0.64)
    axis = (REEL_X, 0, REEL_Z)
    outer = sqrt(REEL_R**2 + 2 * STEP * (TICKET_LEAD - (FIRST_FLAT - 1) * TICKET_PITCH)) - 0.41
    bore = outer - 6
    lathe(
        "Kraft core", axis, [(bore, -24), (outer, -24), (outer, 24), (bore, 24), (bore, -24)], kraft, 144
    ).rotation_euler.x = pi / 2
    for s in S:
        for radius, w, mat in [
            (bore + 0.63, 0.32, band),
            (bore + 1.45, 3.3, band),
            (bore + 5.16, 0.24, band),
            (bore + 2, 0.25, ivory),
        ]:
            z = s * (24.04 if mat == band else 24.08)
            lathe("Core print", axis, [(radius, z), (radius + w, z)], mat, 144).rotation_euler.x = pi / 2
        lathe(
            "Bore stripe", axis, [(bore - 0.04, s * 17), (bore - 0.04, s * 22)], band, 144
        ).rotation_euler.x = pi / 2
    disc(axis, bore, 18, post, 0.55)
    disc(axis, 19, 21, brass, 0.8)
    disc(axis, 11, 24, m, 0.6)
    disc(axis, 6, 84, steel, 0.4)


def cloakroom():
    maple = finish("#994b32", 0.033, 0.35, (0.7, 15, 3), 0.000094, 0, "#53201a")
    sh = Patina(maple)
    wear = sh.l("MULTIPLY", sh.band(sh.y, -115, 240), sh.noise(0.006, (0.16, 0.95, 1)))
    sh.tint("#dfa46f", sh.mask(wear, 0.27, 1.36))
    box("Cloakroom counter", (1790, 148, -36), (5160, 892, 72), maple, 17)
    for y in (-243, -238, 281, 288):
        box("Brass inlay", (1790, y, 0), (5100, 2, 1), brass, 0.42)
    scuffs((1790, 19, 0), 4590, 372, 267, 78, post)
    for x in (-235, 273, 1119, 2217, 3221, 3729, 3898):
        scuffs((x, -50, 0), 150, 83, 18, 26, brass)
    box("Panelling", (1700, 693, 124), (5740, 55, 1480), post, 9)
    box("Rail", (1700, 641, 114), (5740, 42, 105), wood, 7)
    for i in range(12):
        x = -413 + i * 393
        face_frame(x, 651, 362, 366, 862, 12, brass)
        fascia((x, 616, 122), 54, 88, 11, 18, brass, 3)
        for z in (94, 149):
            stud(x, 608, z, 4)
        for end, up in [(488, 238), (457, 109)]:
            path([(x, 620, 118), (x, 544, 114), (x, end, up - 26), (x, end, up)], 9, gold, 21)
            ball("Coat peg", (x, end, up), (14, 15, 15), brass)
    pivot("Check bell", (0, 178, 0), service_bell).scale = (0.9,) * 3
    spindle()
    ticket_band()


PARTS["Tickets"] = (cloakroom, COATS)


def dial():
    # Enamel face under a domed crystal, separate baton indices and pinned hands.
    cream = finish("#ffedca", 0.247, 0.44, depth=0.000039, discolour="#dfbf93")
    z = 142
    for y, r, t, m in [
        (-146, 132, 21, black),
        (-158, 129, 13, brass),
        (-166, 125, 9, steel),
        (-171, 120, 7, ink),
        (-176, 115, 5, cream),
    ]:
        disc((0, y, z), r, t, m, 2)
    for y, r, w, m in [
        (-176, 118, 3, gold),
        (-177, 123, 2, steel),
        (-179, 108, 0.6, ink),
        (-179, 82, 0.45, brass),
    ]:
        ring((0, y, z), r, w, m).rotation_euler.x = pi / 2
    for i in range(60):
        major = i % 5 == 0
        r = 94 if major else 102
        a = tau * i / 60
        x, h = r * sin(a), z + r * cos(a)
        if major:
            fascia((x, -180, h), 8, 19, 3, 1.2, brass, 0.65).rotation_euler.rotate_axis("Z", -a)
        mark = box("Baton", (x, -182, h), (6 if major else 1.4, 1.7, 18 if major else 5), ink, 0.44)
        mark.rotation_euler.y = a
    for i, (w, length, a) in enumerate([(9, 70, -pi / 2), (6.5, 95, 0)]):
        shape = [
            (-w * 0.35, -17),
            (w * 0.35, -17),
            (w, 0.55 * length),
            (w * 0.43, length),
            (0, length + 4),
            (-w * 0.43, length),
            (-w, 0.55 * length),
        ]
        o = solid("Blued hand", (0, -185 - i * 4, z), shape, 2.25, ink, 0.45)
        o.rotation_euler = (Matrix.Rotation(a, 3, "Y") @ Matrix.Rotation(pi / 2, 3, "X")).to_euler()
        rod(
            (sin(a) * 11, -186.6 - i * 4, z + cos(a) * 11),
            (sin(a) * length * 0.88, -186.6 - i * 4, z + cos(a) * length * 0.88),
            1.23,
            brass,
        )
    for r, y, m in [(10, -192, brass), (6, -195, ink), (4, -198, gold)]:
        disc((0, y, z), r, 4, m, 0.92)
    lathe(
        "Convex glass",
        (0, -177, z),
        [(119, 0), (117, 8), (108, 13), (76, 20), (49, 24), (18, 26), (0, 26.5)],
        g.glass,
        96,
    ).rotation_euler.x = pi / 2


def time_stock(m, name, loc):
    # A clipped top right corner keys the direction of insertion.
    def point(u, v):
        return (
            124 * (u - 0.5) - 8 * max(0, u * 8 - 7) * max(0, v * 20 - 19),
            -0.51 * (v**4) * cos(5 * u + 0.7),
            175 * (v - 1),
        )

    card = uv_sheet(name, m, 8, 20, point, 0.53)
    card.location = loc
    return card


def rack():
    m = print_stock("grid")
    for x in (307, 474):
        fascia((x, -24, -2), 165, 550, 42, 16, wood, 4)
        mould((x, -46, -2), 156, 536, 11, 1.2, brass)
        box("Rack shoe", (x, -87, -255), (152, 81, 25), post, 3)
        box("Foot bead", (x, -128, -244), (149, 4, 5), brass, 1.5)
        for dx in S:
            box("Rack cheek", (x + dx * 74, -83, -1), (11, 84, 525), post, 3)
            box("Lip", (x + dx * 74, -124, -1), (7, 5, 520), brass, 2)
        for j in range(10):
            z = 170 - j * 44
            y = -55 - j * 6
            if (x + j) % 7 not in (2, 4):
                o = time_stock(m, "Blank card", (x + U(-2, 2), y + 0.59, z + U(51, 66)))
                o.rotation_euler.y = U(-0.03, 0.03)
                for v in o.data.vertices:
                    v.co.z = v.co.z * 0.39
            fascia((x, y - 2, z), 140, 39, 2.0, 4, leather, 1)
            box("Divider", (x, y - 2.8, z + 19), (141, 2.2, 4), brass, 1.6)
            for s in S:
                stud(x + 66 * s, y - 4, z + 4, 1.9)
        for s in S:
            stud(x, -49, s * 253, 5, m=steel)


def strike():
    # This crosshead slides on two columns. A short cam at the foot of the
    # stroke presses the platen towards the card. The springs compress below.
    for s in S:
        x = 84 * s
        for r, t, m in [(11, 32, brass), (12, 17, ink), (13, 12, steel)]:
            # A bored sleeve around the guide. The carriage moves vertically.
            a = t / 2
            lathe("Slide", (x, -200, 0), [(7.4, -a), (r, -a), (r, a), (7.4, a), (7.4, -a)], m)
        for z in (-14, 14):
            ring((x, -200, z), 10, 1.9, gold)
        box("Cross pin", (x, -179, 0), (12, 24, 11), brass, 3)
    fascia((0, -182, 0), 181, 29, 19, 6, brass, 3, "Stamp carriage")
    fascia((0, -196, 0), 140, 25, 13, 6, ink, 3)
    fascia((0, -203, 0), 122, 21, 4, 5, steel, 1)
    for i in (-1, 0, 1):
        box("Flute", (0, -205, i * 5), (88, 2, 2.4), brass, 0.9)
    for s in S:
        stud(54 * s, -206, 0, 3.65, m=steel)
        stud(68 * s, -203, 0, 3.35)
    fascia((0, -173, 0), 113, 17, 6, 3, black, 1, "Ink pad")
    fascia((0, -169, 0), 110, 16, 3, 2, paint("#30142a", 0.72), 0.6, "Ribbon")


def recorder():
    hammered = finish("#541d2b", 0.35, 0.29, (1, 1, 1), 0.000065, 0.38, "#35162a")
    # Axes of the front plate are local X and Y. Chipping follows the
    # rolled rims, with the heaviest loss at the guides and the keyway.
    sh = Patina(hammered)
    wear = sh.l(
        "MAXIMUM", sh.band(sh.l("ABSOLUTE", sh.x), 161, 15), sh.band(sh.l("ABSOLUTE", sh.y), 284, 18)
    )
    wear = sh.l("MAXIMUM", wear, sh.band(sh.y, -162, 32))
    chipped = sh.l("MULTIPLY_ADD", wear, 0.19, sh.noise(0.126, (1.1, 2, 1)))
    sh.tint("#bf8350", sh.mask(chipped, 0.727, 11))
    metal = sh.mask(chipped, 0.778, 14)
    sh.tint("#c9ac91", metal)
    sh.set(sh.bs.inputs["Metallic"], sh.l("MULTIPLY_ADD", metal, 0.48, 0.37))
    fascia((0, -62, 0), 345, 595, 116, 37, post, 12)
    fascia((0, -119, 0), 336, 584, 41, 35, hammered, 11)
    mould((0, -137, 0), 315, 561, 21, 2.9, brass)
    mould((0, -138, 0), 303, 549, 18, 1.3, gold)
    for s in S:
        for t in S:
            stud(132 * s, -141, 256 * t, 4, m=steel)
        for j in range(8):
            fascia((s * 125, -141, -54 - j * 16), 24, 6, 3, 3, black, 1)
            box("Louvre", (s * 125, -143, -52 - j * 16), (24, 6, 3), brass, 1)
        for z in (87, 197):
            roundel("Hinge", (s * 166, -114, z), 9, 77, brass, 1)
            for dz in (-32, 32):
                ring((s * 166, -114, z + dz), 9, 1.7, steel)
    dial()
    # Guide throat and locking door
    fascia((0, -149, -123), 151, 192, 20, 15, black, 3)
    mould((0, -160, -123), 144, 188, 11, 2, steel)
    fascia((0, -160, -122), 132, 181, 4, 7, brass, 1.65)
    fascia((0, -182, -220), 197, 101, 28, 13, hammered, 6)
    # The card continues down the channel behind the locking door.
    fascia((0, -176, -171), 146, 7, 19, 2, brass, 1)
    box("Card slot", (0, -166.2, -167.6), (128, 2, 1), black, 0.31)
    mould((0, -196, -221), 177, 71, 9, 1.4, brass)
    for y, r, m in [(-197, 24, ink), (-203, 20, brass), (-207, 14, steel)]:
        disc((0, y, -222), r, 7, m, 2)
    disc((0, -211, -219), 4, 1, black)
    box("Lock", (0, -211, -226), (3, 2, 13), black, 0.51)
    for s in S:
        for j in range(3):
            box("Rib", (54 * s, -197, -222 + j * 8), (40, 4, 3), brass, 1)
        x = 84 * s
        for z in (4, -169):
            box("Shoe", (x, -174, z), (29, 76, 21), hammered, 5)
            stud(x, -212, z, 4.6, m=steel)
            roundel("Stop", (x, -200, z), 13, 24, brass, 2)
        roundel("Guide rod", (x, -200, -79), 6.9, 176, steel, 1)
        winding = [
            (x + 9 * cos(i * tau / 24), -200 + 9 * sin(i * tau / 24), i / 240 * 108) for i in range(241)
        ]
        spring = cord("Return spring", winding, 1.4, steel)
        spring.location.z = -146
        spring.name = "Return spring " + str(s)
        for z in (-154, -149):
            ring((x, -200, z), 10, 2, brass)
    o = time_stock(print_stock("punch0"), "Clock card", (0, -164, -55))
    o.data.materials.append(print_stock("punch1"))
    pivot("Reciprocating head", (0, 0, -29), strike)


def staff_room():
    box("Staff passage", (0, 38, 0), (3060, 72, 2150), wallpaper(), 3)
    for x in (-512, 684):
        box("Trim", (x, -11, 0), (98, 30, 2150), wood, 5)
        for s in S:
            box("Fillet", (x + 37 * s, -28, 0), (4, 6, 2150), brass, 1)
    pivot("Chair rail", (0, 0, -1273), lambda: wainscot(0, 2800))
    rack()
    pivot("Time recorder", ZERO, recorder)


PARTS["Recorder"] = (staff_room, STAFF)


def sensitised_stock():
    m = texture("#fffdfa", 0.72, 0.81, depth=0.000041)
    m.name = "Optical brightener"
    sh = Patina(m)
    plate = bpy.data.images.load(str(LIB.with_name("hotel_fluorescence.png")), check_existing=True)
    plate.pack()
    plate.colorspace_settings.name = "Non-Color"
    letters = sh.node("TexImage", image=plate).outputs[0]
    # One surface: the stock and the letters reflect identically in ordinary light.
    gain = sh.node("Math", operation="MULTIPLY", name="Ink response")
    sh.set(gain.inputs[0], letters)
    sh.set(gain.inputs[1], 0)
    colour = sh.node("MixRGB", blend_type="ADD")
    sh.set(colour.inputs[0], 1)
    sh.set(colour.inputs[1], (0.13, 0.055, 0.4, 1))
    flux = sh.node("VectorMath", operation="SCALE")
    sh.set(flux.inputs[0], (1, 0.78, 0.97))
    sh.set(flux.inputs["Scale"], gain.outputs[0])
    sh.set(colour.inputs[2], flux.outputs[0])
    sh.set(sh.bs.inputs["Emission Color"], colour.outputs[0])
    m.cycles.emission_sampling = "NONE"

    def bent(u, v):
        bow = 0.24 * (2 * u - 1) ** 4 + 0.13 * sin(tau * v + 0.2)
        curl = 1.82 * (u * v) ** 9 + 0.37 * (1 - u) ** 12
        return (216 * (u - 0.5), 129.6 * (v - 0.5), 4.44 + bow + curl)

    o = uv_sheet("White card", m, 45, 29, bent, 0.42)
    o.location = (3, -5, 0)
    o.rotation_euler.z = -0.082


def tube_lamp():
    enamel = finish("#2b2341", 0.123, 0.27, (1, 4, 1), 0.000043, 0.52, "#191322")
    ceramic = finish("#ebcc99", 0.065, 0.36, depth=0.000026, discolour="#a66f44")
    tube = paint("#372355", 0.24, 0.17)
    tube.cycles.emission_sampling = "NONE"
    tube.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = k.lin("#ab72ff")
    # Weighted ballast and its recessed foot switch, in front of the lamp cord.
    for z, w, d, t, m in [
        (3, 269, 85, 6, black),
        (7, 278, 90, 6, brass),
        (18, 276, 87, 22, enamel),
        (29, 264, 81, 4, brass),
        (34, 254, 77, 9, enamel),
    ]:
        slab((0, 0, z), w, d, t, 18, m, min(t * 0.41, 4))
    for x, m in ((81, ivory), (51, lacquer)):
        for r, z, t, mat in [(12, 39, 3, gold), (9, 41, 3, black), (7, 44, 8, m)]:
            roundel("Push button", (x, -11, z), r, t, mat, 1.35)
    for j in range(14):
        slab((-74 + 7 * j, 3, 39), 3.1, 29, 1.4, 1.48, black, 0.55, "Vent")
    for s in S:
        x = s * 111
        for y in (-25, 25):
            stud(x, y, 39, 2.85, False, steel)
        for r, z, t, m in [(11, 42, 8, brass), (9, 51, 15, steel), (11, 61, 5, gold)]:
            roundel("Joint", (x, 0, z), r, t, m, 1)
        path([(x, 0, 58), (x, 0, 102), (x, -53, 134), (x, -96, 134)], 7, brass, 21)
        rod((x, -69, 134), (x, -83, 134), 10, steel)
    path(
        [(-95, 32, 17), (-95, 77, 8), (-135, 91, 5), (-276, 84, 5), (-311, 148, 5), (-312, 162, -237)],
        3.7,
        dark,
        23,
        "Flex",
    )
    rod((-95, 34, 17), (-95, 61, 17), 7, black, top=4)
    y, z = -111, 134

    def shade(u, v):
        a = -0.43 + 3.11 * v
        return ((u - 0.5) * 369, y + 35 * sin(a), z + 36 * cos(a))

    surface("Baked enamel reflector", enamel, 14, 44, shade, False, 2.3)
    for v in (0, 1):
        rod(shade(0, v), shade(1, v), 2.35, brass)
    for s in S:
        # Ceramic tombstones with a separate ferrule and brass tilt screw
        for x, r, d, m in [
            (184, 36, 5, brass),
            (188, 33, 5, enamel),
            (193, 15, 7, steel),
            (197, 12, 4, brass),
            (200, 7, 4, gold),
        ]:
            roundel("End cheek", (x * s, y, z), r, d, m, 1.2).rotation_euler.y = pi / 2
        for x in (170, 175):
            cord("Binding", [(x * s, *shade(0, i / 46)[1:]) for i in range(47)], 1.7, gold)
        for x, r, d, m in [
            (169, 24, 25, ceramic),
            (156, 20, 7, brass),
            (149, 17, 9, steel),
            (144, 17, 2, black),
        ]:
            roundel("Socket", (x * s, y, z), r, d, m, 1).rotation_euler.y = pi / 2
        for x in (163, 170, 177):
            ring((x * s, y, z), 24, 0.96, ceramic).rotation_euler.y = pi / 2
    for x in (-123, 123):
        ring((x, y, z), 29, 1.24, brass).rotation_euler.y = pi / 2
    roundel("Violet tube", (0, y, z), 15.9, 291, tube, 3).rotation_euler.y = pi / 2


def ultraviolet():
    box("Back wall", (0, 854, 151), (3300, 80, 2390), wallpaper(), 3)
    pivot("Study panelling", (0, 813, -496), lambda: wainscot(0, 3270))
    box("Parquet", (0, 0, -776.15), (3270, 2500, 22), wood)
    pivot("Examination lamp", (0, 267, 0.04), tube_lamp)
    sensitised_stock()


PARTS["Ultraviolet"] = (ultraviolet, TABLE)
