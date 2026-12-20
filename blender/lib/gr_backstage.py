"""Backstage, in metres. Add (0, 8.6, .45) to register with the club deck.
The pin rail faces the door. The dressing room opens off the prompt end.
"""

import json
from math import pi, tau, sin, cos, exp, sqrt
from random import Random
import bpy, bmesh
from mathutils import Vector as V
import sr_kit as k
import gr_kit as g
from gr_kit import (
    box,
    ball,
    rod,
    roundel,
    ring,
    cord,
    surface,
    lathe,
    face_frame,
    rounded_path,
    Shader,
)

LIB = g.library.with_name("backstage.blend")
SIGNS = json.loads((k.ROOT / "config/signs.json").read_text())
R = Random(g.seed)
U = R.uniform
HINGE = (0.571, -0.076, 0)
PLATE = 1.558


def paint(c, rough=0.56, metal=0, glow=0):
    m, b = k._principled(c)
    b.inputs[0].default_value = k.lin(c)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if glow:
        b.inputs["Emission Color"].default_value = k.lin(c)
        b.inputs["Emission Strength"].default_value = glow
        m.cycles.emission_sampling = "NONE"
    return m


def texture(c, scale=90, rough=0.62, grain=(1, 1, 1), depth=0.00032, metal=0, pile=0):
    m = g.finish("cream", scale, rough, metal, grain, pile)
    m.name = c
    for e, a in zip(m.node_tree.nodes["Color Ramp"].color_ramp.elements, (0.64, 1.24)):
        e.color = (*(b * a for b in k.lin(c)[:3]), 1)
    m.node_tree.nodes["Bump"].inputs["Distance"].default_value = depth
    return m


def finishes():
    global gold, brass, shell, steel, coal, walnut, oat, red, ivory, plum, leather, dust
    g.materials()
    gold = texture("#eeb05a", 76, 0.28, (1, 1, 9), 0.000066, 0.84)
    brass = texture("#b6793f", 52, 0.365, (1, 1, 8), 0.00012, 0.79)
    steel = texture("#80757a", 92, 0.39, (1, 4, 1), 0.00013, 0.8)
    coal = paint("#211821", 0.53, 0.24)
    walnut = texture("#62301c", 8, 0.39, (1, 17, 18))
    shell = texture("#462327", 12, 0.48, (17, 16, 1))
    oat = texture("#b58a67", 16, 0.61, (1, 20, 20))
    red = texture("#851726", 59, 0.44, (3, 3, 1), 0.00012)
    ivory = texture("#f0d3ac", 45, 0.43)
    plum = g.pile("plum", False)
    leather = texture("#482433", 125, 0.49)
    dust = paint("#93644a", 0.85)


def lamp(p, w, c="#ffce94", size=0.22, to=None, shine=False):
    d = bpy.data.lights.new("Bounce", "AREA" if to else "POINT")
    o = g.attach(bpy.data.objects.new("Light", d))
    o.location = p
    o.visible_glossy = o.visible_transmission = shine
    d.energy = w
    d.color = k.lin(c)[:3]
    if to:
        o.rotation_euler = (V(to) - V(p)).to_track_quat("-Z", "Y").to_euler()
        d.shape = "DISK"
        d.size = size
    else:
        d.shadow_soft_size = size
    return o


def pivot(name, p, fn, angle=0):
    start = len(g.current.objects)
    fn()
    parts = list(g.current.objects)[start:]
    root = g.attach(bpy.data.objects.new(name, None))
    root.location = p
    root.rotation_euler.z = angle
    for o in parts:
        if not o.parent:
            o.parent = root
    return root


def disk(p, r, d, m, b=0.0004):
    o = roundel("Escutcheon", p, r, d, m, b)
    o.rotation_euler.x = pi / 2
    return o


def screw(x, y, z, r=0.005):
    disk((x, y, z), r * 1.12, 0.0009, coal)
    disk((x, y - 0.00052, z), r, 0.00145, gold, 0.00065)
    box(
        "Driver slot", (x, y - 0.00125, z), (1.64 * r, 0.00017, 0.22 * r), coal, 0.00006
    ).rotation_euler.y = U(-pi, pi)


def edge(m, w, h, c, depth, spread):
    """Distance to nearest edge with broken oxide front."""
    sh = Shader(m)
    b = sh.tree.nodes["Principled BSDF"]
    l = sh.math
    sep = sh.node("SeparateXYZ")
    sh.set(sep.inputs[0], sh.node("TexCoord").outputs["Object"])
    d = l(
        "MINIMUM",
        *(l("SUBTRACT", half, l("ABSOLUTE", sep.outputs[i])) for half, i in [(w / 2, 0), (h / 2, 2)]),
    )
    noise = sh.tree.nodes["Noise Texture"].outputs[0]
    fac = l(
        "MULTIPLY_ADD",
        l("ADD", d, l("MULTIPLY", spread, noise)),
        -1 / depth,
        1 + 0.43 * spread / depth,
    )
    mix = sh.node("MixRGB")
    sh.set(mix.inputs[0], fac)
    sh.set(mix.inputs[1], b.inputs[0].links[0].from_socket)
    sh.set(mix.inputs[2], k.lin(c))
    sh.set(b.inputs[0], mix.outputs[0])
    return m


def plate():
    spec = SIGNS["door_plate"]
    m = edge(
        texture("#eab15b", 120, 0.34, (1, 1, 5), 0.000055, 0.74), 0.56, 0.124, "#613315", 0.011, 0.03
    )
    sh = Shader(m)
    rub = sh.distance(sh.node("TexCoord").outputs["Object"], (0.042, 0, -0.027))
    sh.set(
        sh.tree.nodes["Principled BSDF"].inputs["Roughness"],
        sh.math("MULTIPLY_ADD", rub, 0.65, 0.223),
    )
    box("Oxide shadow", (0, -0.068, PLATE), (0.564, 0.006, 0.128), shell, 0.002)
    slab = box("Nameplate", (0, -0.073, PLATE), (0.56, 0.007, 0.124), m, 0.0024)
    for s in [-1, 1]:
        for t in [-1, 1]:
            screw(s * 0.262, -0.0766, PLATE + t * 0.045, 0.0063)
    for w, h, r in [(0.544, 0.108, 0.00052), (0.539, 0.103, 0.00025)]:
        cord(
            "Ruled edge",
            rounded_path(
                [
                    (i * w / 2, -0.07646, PLATE + j * h / 2)
                    for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))
                ],
                0.006,
                True,
            ),
            r,
            brass,
            True,
        )
    font = bpy.data.curves.new("Engraving", "FONT")
    font.font = bpy.data.fonts.load(str(k.ROOT / "remotion/public/fonts" / spec["font"]))
    font.body = spec["text"]
    font.align_x = "CENTER"
    font.align_y = "CENTER"
    font.space_character = 1.34
    font.resolution_u = 16
    ob = g.attach(bpy.data.objects.new("Punch", font))
    ob.rotation_euler.x = pi / 2
    bpy.context.view_layer.update()
    font.size *= 0.451 / ob.dimensions.x
    font.offset = 0
    font.extrude = 0.00165
    bpy.context.view_layer.update()
    ob.location = (0, -0.0766, PLATE - sum(p[1] for p in ob.bound_box) / 8)
    # Cut recessed lettering into the plate and set the wax short of flush.
    punch = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bm = bmesh.new()
    bm.from_mesh(punch)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.000002)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(punch)
    bm.free()
    cutter = g.attach(bpy.data.objects.new("Die", punch))
    cutter.location = ob.location
    cutter.rotation_euler.x = pi / 2
    bpy.data.objects.remove(ob, do_unlink=True)
    cut = slab.modifiers.new("Graver", "BOOLEAN")
    cut.operation = "DIFFERENCE"
    cut.use_self = True
    cut.use_hole_tolerant = True
    cut.object = cutter
    bpy.context.view_layer.update()
    metal = bpy.data.meshes.new_from_object(slab.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    slab.modifiers.clear()
    slab.data = metal
    cutter.name = "Black wax"
    cutter.location.y += 0.00205
    cutter.data.materials.append(k.mat_matte("Wax", "black"))
    for i in range(75):
        x, z = U(-0.238, 0.238), R.choice([-1, 1]) * U(0.032, 0.052)
        cord(
            "Cleaning scratch",
            [(x, -0.07653, PLATE + z), (x + U(0.001, 0.022), -0.07653, PLATE + z + U(-0.001, 0.001))],
            U(0.000025, 0.00009),
            brass,
        )


def chip(x, y, z, w, h, m):
    a = U(-1, 1)
    pts = []
    for i in range(17):
        t = tau * i / 17
        u, v = w * cos(t) * U(0.45, 1), h * sin(t) * U(0.41, 1)
        pts.append((u, v + a * 0.15 * u))
    o = g.solid("Chipped paint", (x, y, z), pts, 0.00014, m)
    o.rotation_euler.x = pi / 2


def leaf():
    box("Solid core", (0, -0.008, 1.102), (1.122, 0.061, 2.182), red, 0.005)
    for s in (-1, 1):
        box("Stile", (0.494 * s, -0.051, 1.102), (0.133, 0.028, 2.18), red, 0.003)
    for a, b in ((0.012, 0.35), (0.866, 1.113), (1.424, 1.69), (2.052, 2.192)):
        box("Rail", (0, -0.051, (a + b) / 2), (0.856, 0.028, b - a), red, 0.003)
    for a, b in ((0.35, 0.866), (1.113, 1.424), (1.69, 2.052)):
        h, z = b - a, (a + b) / 2
        box("Muntin", (0, -0.051, z), (0.082, 0.028, h), red, 0.002)
        for x in [-0.234, 0.234]:
            box("Raised field", (x, -0.046, z), (0.324, 0.025, h - 0.064), red, 0.012)
            for d, y, r, m in [
                (0.013, -0.061, 0.014, red),
                (0.03, -0.055, 0.006, shell),
                (0.041, -0.054, 0.012, red),
            ]:
                face_frame(x, y, z, 0.386 - d, h - d, r, m)
    for x in [-0.231, 0.231]:
        for z, h in [(0.573, 0.686), (1.287, 0.43), (1.843, 0.435)]:
            box("Inside panel", (x, 0.033, z), (0.36, 0.027, h - 0.042), red, 0.013)
            for trim in (0.0, 0.034):
                face_frame(x, 0.037, z, 0.404 - trim, h - trim, 0.017, red)
    disk((-0.493, 0.046, 0.977), 0.046, 0.042, brass, 0.004)
    cord(
        "Inside lever",
        rounded_path(
            [
                (-0.493, 0.047, 0.977),
                (-0.493, 0.13, 0.977),
                (-0.356, 0.13, 0.977),
                (-0.356, 0.105, 0.977),
            ],
            0.028,
        ),
        0.014,
        gold,
    )
    plate()
    x, z = -0.493, 0.977
    for i in range(143):
        a = U(0, tau)
        r = U(0.042, 0.082)
        chip(
            x + r * cos(a) * 0.75,
            -0.0651,
            z + r * sin(a),
            U(0.0004, 0.006),
            U(0.0004, 0.0028),
            R.choice([dust, shell]),
        )
    for i in range(92):
        chip(-0.557, -0.0651, U(0.39, 1.49), U(0.0003, 0.003), U(0.0008, 0.01), dust)
    for h, r in [(z, 0.043), (0.832, 0.029)]:
        for y, size, d, m in [
            (-0.07, r, 0.011, brass),
            (-0.077, r - 0.005, 0.006, gold),
            (-0.082, r - 0.011, 0.006, brass),
        ]:
            disk((x, y, h), size, d, m, 0.002)
        for s in [-1, 1]:
            screw(x, -0.085, h + s * (r - 0.016), 0.003)
    disk((x, -0.087, 0.832), 0.010, 0.007, gold)
    box("Keyway", (x, -0.091, 0.832), (0.002, 0.001, 0.012), coal)
    disk((x, -0.107, z), 0.017, 0.055, gold, 0.003)
    cord(
        "Return lever",
        rounded_path(
            [(x, -0.114, z), (x, -0.147, z), (x + 0.141, -0.147, z), (x + 0.141, -0.116, z)],
            0.032,
            steps=32,
        ),
        0.0135,
        gold,
    ).data.bevel_resolution = 9
    rod((x + 0.032, -0.147, z), (x + 0.11, -0.147, z), 0.0148, brass)
    box(
        "Shoe plate",
        (0, -0.067, 0.162),
        (1.06, 0.005, 0.239),
        edge(
            texture("#b77638", 58, 0.43, (1, 1, 8), 0.0002, 0.73),
            1.06,
            0.239,
            "#643e26",
            0.026,
            0.052,
        ),
        0.002,
    )
    for i in [-1, 1]:
        for j in range(7):
            screw((j - 3) * 0.17, -0.0696, 0.162 + i * 0.105)
    for j in range(98):
        x = U(-0.48, 0.41)
        z = U(0.06, 0.19)
        cord(
            "Heel mark",
            [(x, -0.06955, z), (x + U(0.005, 0.072), -0.06955, z + U(-0.015, 0.015))],
            U(0.0001, 0.00048),
            brass,
        )


def door():
    def hung():
        start = len(g.current.objects)
        leaf()
        for o in list(g.current.objects)[start:]:
            o.location -= V(HINGE)

    pivot("Door swing", HINGE, hung)
    for s in (-1, 1):
        for d, y, w, m in [
            (0, 0.022, 0.047, shell),
            (0.044, -0.022, 0.089, walnut),
            (0.045, -0.056, 0.016, shell),
            (0.115, -0.049, 0.02, brass),
        ]:
            x = 0.565 + d + w / 2
            box("Jamb", (s * x, y, 1.10 + d / 2), (w, 0.205 if not d else 0.052, 2.2 + d), m, 0.004)
            if s > 0:
                box(
                    "Lintel",
                    (0, y, 2.2 + d + w / 2),
                    (2 * x + w, 0.205 if not d else 0.052, w),
                    m,
                    0.005,
                )
    for s in [-1, 1]:
        box("Door stop", (s * 0.562, 0.068, 1.1), (0.041, 0.029, 2.2), shell, 0.002)
    for z in (0.216, 1.11, 1.967):
        for j in range(5):
            roundel(
                "Hinge knuckle",
                (0.571, -0.076, z + j * 0.024),
                0.011,
                0.023,
                gold if j % 2 else brass,
                0.001,
            )
        for h in [z - 0.013, z + 0.111]:
            ball("Finial", (0.571, -0.076, h), (0.012,) * 3, gold)
    # Flush landing and 9 mm rise with continuous tapered approach.
    g.mesh(
        "Bevelled threshold",
        (0, 0, 0),
        brass,
        [
            (x, y, z)
            for x in [-0.564, 0.564]
            for y, z in [(-0.25, 0), (-0.127, 0.009), (0.14, 0.009), (0.25, 0)]
        ],
        [(i, i + 4, i + 5, i + 1) for i in range(3)],
    )
    for j in range(9):
        rod((-0.558, -0.12 + j * 0.027, 0.009), (0.558, -0.12 + j * 0.027, 0.009), 0.001, gold)
    for x in [-0.53, 0.53]:
        for y in [-0.103, 0.109]:
            g.screw((x, y, 0.009), gold)


def parts():
    return {
        "Door": door,
        "Hall": hall,
        "Flats": flats,
        "Mirror": lambda: pivot("Vanity glass", VANITY, mirror),
        "Dressing": lambda: pivot("Dressing room", VANITY, dressing),
        "Vanity": lambda: pivot("Dressing table", VANITY, vanity),
        "Sash": lambda: pivot("Window wall", SASH, sash, -pi / 2),
        "Blind": lambda: pivot("Shade", SASH, blind, -pi / 2),
        "Neighbour": lambda: pivot("Apartment", SASH, apartment, -pi / 2),
    }


def worklight(x, y, z):
    p = (x, y, z)
    disk((x, y + 0.125, z), 0.092, 0.044, coal, 0.006)
    rod((x, y, z + 0.174), (x, y + 0.125, z + 0.036), 0.021, steel)
    lathe(
        "Enamel hood",
        p,
        [
            (0, 0.18),
            (0.061, 0.18),
            (0.071, 0.146),
            (0.108, 0.109),
            (0.111, 0.1),
            (0.102, 0.096),
            (0.054, 0.12),
            (0, 0.12),
        ],
        coal,
    )
    bulb = paint("#ffc18c", 0.35, 0, 6.7 + 0.37 * cos(3.4 * x))
    globe = lathe(
        "Service bulb",
        p,
        [
            (0, -0.104),
            (0.016, -0.104),
            (0.04, -0.09),
            (0.057, -0.071),
            (0.063, -0.044),
            (0.06, -0.024),
            (0.048, 0.004),
            (0.032, 0.024),
            (0.029, 0.044),
            (0.029, 0.058),
            (0, 0.058),
        ],
        bulb,
        36,
    )
    globe.modifiers.new("Blown glass", "SUBSURF").levels = 2
    roundel("Socket", (x, y, z + 0.09), 0.036, 0.076, steel, 0.003)
    for i in range(3):
        ring((x, y, z + 0.052 + 0.006 * i), 0.035, 0.003, brass)
    for j in range(10):
        a = tau * j / 10
        cord(
            "Guard",
            rounded_path(
                [
                    (x + r * cos(a), y + r * sin(a), z + h)
                    for r, h in [(0.085, 0.1), (0.085, -0.121), (0.035, -0.147), (0, -0.147)]
                ],
                0.029,
            ),
            0.0036,
            coal,
        )
    for h in (0.087, -0.01, -0.104):
        ring((x, y, z + h), 0.086, 0.004, steel)
    lamp((x, y - 0.094, z - 0.025), 36, "#ffb473", 0.16)


def bucket():
    x, y, z = -1.254, -0.218, 0.39
    enamel = texture("#bd1c20", 65, 0.33, metal=0.23)
    lathe(
        "Fire pail",
        (x, y, z),
        [
            (0, 0),
            (0.074, 0.019),
            (0.111, 0.053),
            (0.137, 0.13),
            (0.163, 0.32),
            (0.16, 0.322),
            (0.133, 0.131),
            (0.102, 0.062),
            (0, 0.009),
        ],
        enamel,
        80,
    )
    for h, r in [(0.32, 0.164), (0.288, 0.159), (0.115, 0.133)]:
        ring((x, y, z + h), r, 0.006, enamel)
    for s in [-1, 1]:
        rod((x + s * 0.15, y, z + 0.265), (x + s * 0.179, y, z + 0.265), 0.011, brass)
    cord(
        "Bail",
        [
            (
                x + 0.177 * cos(i * pi / 64),
                y + 0.135 * sin(i * pi / 64),
                z + 0.265 + 0.211 * sin(i * pi / 64),
            )
            for i in range(65)
        ],
        0.004,
        steel,
    )
    disk((x, -0.026, 0.93), 0.051, 0.026, coal)
    cord(
        "Hook",
        rounded_path(
            [(x, -0.03, 0.93), (x, -0.075, 0.847), (x, -0.11, 0.847), (x, -0.118, 0.887)], 0.028
        ),
        0.009,
        steel,
    )


def rail():
    for s in [-1, 1]:
        x = s * 0.765
        rod((x, -0.26, 0.096), (x, 0.26, 0.096), 0.02, steel)
        rod((x, 0, 0.1), (x, 0, 1.79), 0.017, steel)
        for y in [-0.218, 0.218]:
            disk((x, y, 0.044), 0.044, 0.036, coal, 0.004)
            disk((x, y - 0.021, 0.044), 0.018, 0.006, brass)
            rod((x, y, 0.05), (x, y, 0.1), 0.01, steel)
        roundel("Socket", (x, 0, 1.75), 0.025, 0.07, brass, 0.002)
    rod((-0.82, 0, 1.76), (0.82, 0, 1.76), 0.018, steel)
    for j, c in enumerate(
        ["#5f2539", "#b3977b", "#3d3042", "#9d3b3d", "#c9a68c", "#503441", "#2e2542", "#b58266"]
    ):
        m = texture(c, 129, 0.68, (3, 3, 1), 0.00045, pile=0.083)
        drop = U(1.05, 1.42)
        phase = U(-4, 4)

        def suit():
            cord(
                "Hook",
                [(0, 0.035 * cos(i * 0.077), 1.76 + 0.039 * sin(i * 0.077)) for i in range(54)]
                + [(0, 0, 1.677), (0, 0, 1.556)],
                0.004,
                steel,
            )

            def cover(u, v):
                a = tau * u
                fl = (
                    sin(7 * a + v * 4 + sin(5 * v + a) + phase)
                    + 0.46 * sin(13 * a + phase + v * 3)
                    + 0.28 * sin(19 * a + 2 * v)
                )
                r = 0.23 + 0.77 * min(1, (1 - v) * 9) ** 0.58
                return (
                    (0.074 + 0.009 * fl) * cos(a) * r + 0.024 * sin(phase + v * 3),
                    (0.248 + 0.015 * fl) * sin(a) * r,
                    1.651 - (1 - v) * drop + 0.013 * fl * (1 - v) ** 3 - 0.056 * sin(a) ** 2 * v**4,
                )

            surface("Costume cover", m, 96, 52, cover, True, 0.002)
            for v in (0.016, 0.882):
                cord("Bound edge", [cover(i / 96, v) for i in range(96)], 0.003, leather, True)
            cord("Zip", [cover(0.25, i / 66) for i in range(67)], 0.004, brass)
            ball("Tab", cover(0.25, 0.914), (0.006, 0.008, 0.021), gold)

        pivot("Wardrobe", (-0.657 + j * 0.177 + U(-0.014, 0.014), 0, 0), suit, U(-0.46, -0.23))


def flats():
    canvas = texture("#967353", 81, 0.81, (1, 1, 3), 0.0007)
    g.weave(canvas, 0.0016, 0.00018)
    pine = texture("#804a2d", 8, 0.59, (19, 19, 1))
    for j in range(10):
        x = -5.59 + j * 1.28
        box("Flat", (x, -2.572, 1.65), (1.276, 0.028, 3.3), canvas, 0.003)
        for s in [-1, 1]:
            box("Frame", (x + s * 0.611, -2.514, 1.65), (0.052, 0.077, 3.29), pine, 0.004)
        for z in [0.1, 1.07, 2.1, 3.18]:
            box("Cleat", (x, -2.511, z), (1.17, 0.075, 0.075), oat, 0.003)
            for s in [-1, 1]:
                disk((x + s * 0.548, -2.471, z), 0.007, 0.006, coal)
        if j in (1, 3, 6, 8):
            box("Foot", (x, -2.15, 0.044), (0.094, 0.74, 0.08), pine, 0.004)
            box(
                "Jack brace", (x, -2.166, 1.078), (0.069, 0.08, 2.167), pine, 0.004
            ).rotation_euler.x = 0.288
            for n in range(2):
                phase = U(-pi, pi)
                length = U(0.32, 0.414)
                fill = U(0.121, 0.156)

                def bag(u, v):
                    a = tau * u
                    pinch = sin(v * pi) ** 0.28
                    crease = sin(7 * a + sin(13 * v) + phase) + 0.46 * cos(21 * a + v)
                    r = (0.95 + 0.08 * cos(8 * v + phase)) * (1 + 0.071 * crease)
                    z = sin(a) * r * pinch
                    return (
                        length * (v - 0.5) + 0.012 * cos(3 * a) * cos(phase) * (1 - pinch),
                        fill * (0.8 + 0.2 * pinch * r) * cos(a),
                        0.079 * max(-0.76, z) + 0.009 * sin(6 * v + phase) + 0.005 * cos(a),
                    )

                sack = surface("Canvas weight", canvas, 60, 40, bag, True)
                sack.location = (x + (2 * n - 1) * (0.052 + length / 2), -2.022 + n * 0.062, 0.058)
                sack.rotation_euler.z = U(-0.24, 0.24)
                for v in (0, 1):
                    cord(
                        "Sack seam", [bag(i / 60, v) for i in range(60)], 0.003, oat, True
                    ).parent = sack
                cord("Sack welt", [bag(0.25, i / 50) for i in range(51)], 0.002, dust).parent = sack
    x = -3.06
    box("Belaying rail", (x, -2.23, 1.147), (2.3, 0.206, 0.083), walnut, 0.009)
    for s in (-1, 1):
        box("Post", (x + s * 1.05, -2.263, 0.654), (0.09, 0.114, 1.31), pine, 0.009)
    for j in range(12):
        xx = x + (j - 5.5) * 0.171
        lathe(
            "Pin",
            (xx, -2.202, 1.16),
            [
                (0.014, -0.19),
                (0.018, 0.039),
                (0.026, 0.066),
                (0.025, 0.088),
                (0.018, 0.103),
                (0.021, 0.198),
                (0.026, 0.218),
                (0.023, 0.243),
                (0, 0.253),
            ],
            oat,
        )
        if j in (2, 6, 9):
            continue
        path = [(xx + U(-0.09, 0.09), -2.255, 3.49), (xx + 0.018, -2.254, 1.25)]
        for i in range(80):
            a = i * tau / 20
            path.append((xx + 0.038 * cos(a), -2.206 + 0.041 * sin(a), 1.259 - 0.00075 * i))
        g.rope("Line", path, 0.009)
        for fibre in list(g.current.objects)[-3:]:
            fibre.active_material = oat
        l = U(0.235, 0.437)
        for i in range(R.randint(5, 9)):
            w = U(0.046, 0.073)
            cord(
                "Hank",
                [
                    (
                        xx + w * cos(t * 0.0982),
                        -2.183 + 0.094 * sin(t * 0.0982) - 0.009 * i,
                        1.232 - l * (1 + sin(t * 0.0982)) - 0.008 * i,
                    )
                    for t in range(64)
                ],
                0.0075,
                oat,
                True,
            )


def hall():
    mortar = texture("#694d49", 15)
    bricks = g.Masonry()
    paints = [
        texture(c, 64, 0.77, depth=0.00164)
        for c in [
            "#a9806d",
            "#aa806a",
            "#aa806e",
            "#b88f78",
            "#997267",
            "#79515a",
            "#7a4d53",
            "#70424a",
        ]
    ]
    for x1, x2 in [(-6, -0.565), (0.565, 3.29), (4.51, 6.98), (-0.565, 0.565), (3.29, 4.51)]:
        lo = 2.2 if x2 - x1 < 1.3 else 0
        box("Mortar", ((x1 + x2) / 2, 0.092, (lo + 3.36) / 2), (x2 - x1, 0.148, 3.36 - lo), mortar)
        for j in range(42):
            z = 0.04 + j * 0.08
            if z < lo:
                continue
            x = x1
            while x < x2 - 0.001:
                w = min(x2 - x, 0.126 if x == x1 and j % 2 else 0.252)
                bricks.add(
                    (x + w / 2, U(0.012, 0.017), z),
                    (max(0.003, w - 0.005), 0.042, 0.075),
                    R.choice(paints[:5] if j >= 13 else paints[5:]),
                )
                x += w
        if not lo:
            for z, w, d, m in [
                (0.082, 0.164, 0.066, shell),
                (0.161, 0.021, 0.078, walnut),
                (1.04, 0.063, 0.05, shell),
                (1.09, 0.018, 0.041, brass),
            ]:
                box("Dado", ((x1 + x2) / 2, -0.021, z), (x2 - x1, d, w), m, 0.004)
            for i in range(int((x2 - x1) * 23)):
                chip(
                    U(x1 + 0.06, x2 - 0.06),
                    -0.0461,
                    U(1.018, 1.064),
                    U(0.002, 0.043),
                    U(0.0006, 0.005),
                    dust,
                )
    bricks.build("Distemper", 0.004)
    for y, z in [(-1.28, 3.365), (-1.28, -0.062)]:
        box("Shell", (0.49, y, z), (13, 2.6, 0.091), shell)
    # The same timber lining continues around both ends of the passage.
    for x, side in [(-6, 1), (7, -1)]:
        box("Return", (x, -1.28, 1.65), (0.09, 2.61, 3.36), mortar)
        for z, h in [(0.075, 0.15), (1.04, 0.069), (2.62, 0.158)]:
            box("End rail", (x + side * 0.064, -1.28, z), (0.049, 2.6, h), walnut, 0.005)
        for j in range(23):
            box(
                "Lining",
                (x + side * 0.049, -0.057 - j * 0.112, 0.583),
                (0.018, 0.111, 0.91),
                shell,
                0.002,
            )
        for y in (-0.262, -2.319, -2.43):
            xx = x + side * 0.132
            rod((xx, y, 0.012), (xx, y, 3.33), 0.031, steel)
            for z in (0.306, 1.53, 2.473):
                roundel("Drop collar", (xx, y, z + 0.06 * cos(y)), 0.04, 0.068, brass, 0.003)
        lamp((x + side * 0.824, -1.19, 2.83), 23, "#ffd39e", 1.15, (x, -1.313, 1.751))
    box("Dressing room threshold", (3.9, 0.07, -0.022), (1.22, 0.16, 0.044), walnut, 0.001)
    for i in range(16):
        x = -6
        while x < 6.99:
            d = min(7 - x, U(1.8, 3.8))
            box(
                "Oak board",
                (x + d / 2, -0.08 - i * 0.16, -0.021),
                (d - 0.003, 0.159, 0.042),
                R.choice([walnut, shell, walnut]),
                0.0017,
            )
            x += d
    carpet = texture("#74303b", 150, 0.86, (2, 1, 1), 0.0008, pile=0.09)
    sh = Shader(carpet)
    sep = sh.node("SeparateXYZ")
    sh.set(sep.inputs[0], sh.node("TexCoord").outputs["Object"])
    sh.set(
        sh.tree.nodes["Color Ramp"].inputs[0],
        sh.math(
            "MULTIPLY_ADD",
            sh.math("ABSOLUTE", sep.outputs[1]),
            -1.04,
            sh.tree.nodes["Noise Texture"].outputs[0],
        ),
    )
    # The pile is crushed and faded on the two walking lines. Loose yarn
    # appears only along the binding and at the turn into the doorway.
    bs = sh.tree.nodes["Principled BSDF"]
    lanes = sh.math("ABSOLUTE", sh.math("SUBTRACT", sh.math("ABSOLUTE", sep.outputs[1]), 0.121))
    mark = sh.node("TexNoise")
    sh.set(mark.inputs[0], sh.node("TexCoord").outputs["Object"])
    sh.set(mark.inputs["Scale"], 7.6)
    fade = sh.math(
        "MULTIPLY_ADD", lanes, -3.85, sh.math("MULTIPLY_ADD", mark.outputs[0], 1.31, -0.265)
    )
    m = sh.node("MixRGB")
    sh.set(m.inputs[0], fade)
    sh.set(m.inputs[1], bs.inputs[0].links[0].from_socket)
    sh.set(m.inputs[2], k.lin("#854041"))
    sh.set(bs.inputs[0], m.outputs[0])
    box("Trodden runner", (0.46, -1.14, 0.004), (12.8, 1.025, 0.008), carpet, 0.003)
    for s in [-1, 1]:
        for h, w in [(0.45, 0.026), (0.42, 0.005), (0.504, 0.012)]:
            box("Woven border", (0.46, -1.14 + s * h, 0.008), (12.8, w, 0.001), dust)
    for i in range(13):
        x = i - 5.79
        box("Joist", (x, -1.26, 3.21), (0.111, 2.58, 0.215), walnut, 0.006)
    for j in range(3):
        z = 2.56 + j * 0.053
        rod((-6, -0.077, z), (7, -0.077, z), 0.017, steel)
        for i in range(13):
            x = i - 5.32
            rod((x, -0.077, z), (x + 0.035, -0.077, z), 0.023, brass)
    for x in [-4.67, -1.168, 1.17, 4.897]:
        worklight(x, -0.169, 2.018 + (0.24 if abs(x) > 2 else 0))
        rod((x, -0.056, 1.99), (x, -0.056, 2.56), 0.013, steel)
        disk((x, -0.046, 2.56), 0.061, 0.07, coal)
    for x in [-1.59, 1.52]:
        rod((x, -0.057, 0.14), (x, -0.057, 2.57), 0.019, steel)
        for z in [0.244, 0.861, 1.24, 2.202]:
            roundel("Union", (x, -0.057, z), 0.025, 0.043, brass, 0.003)
        box("Junction box", (x, -0.063, 1.38), (0.16, 0.106, 0.222), coal, 0.014)
        box("Lid", (x, -0.12, 1.38), (0.151, 0.018, 0.212), steel, 0.007)
        for s in [-1, 1]:
            for t in [-1, 1]:
                screw(x + s * 0.059, -0.129, 1.38 + t * 0.09)
    bucket()
    lamp((-0.37, -1.63, 2.754), 119, "#ffdfc1", 1.37, (0, 0, 1.26))
    lamp((0.47, -2.084, 1.47), 44, "#ffddbd", 1.35, (0, 0, 1.38))
    # A broad gradient in the direction of the proscenium, reflected in metal.
    for x, z, c in [(-1.28, 2.31, "#ffcf97"), (0.72, 1.65, "#ffe4c5"), (-3.08, 1.85, "#a9b4f8")]:
        m = paint(c, glow=1)
        sh = Shader(m)
        sh.set(
            sh.tree.nodes["Principled BSDF"].inputs["Emission Strength"],
            sh.math("MULTIPLY", 3.5, sh.fade(sh.node("LayerWeight").outputs["Facing"])),
        )
        soft = ball("Silk bounce", (x, -1.97, z), (1.04, 0.25, 0.69), m)
        soft.visible_camera = soft.visible_shadow = soft.visible_diffuse = False
    for x in [-4.17, 0, 3.23]:
        lamp((x, -1.42, 2.93), 93, "#ffbd8a", 1.61, (x, -1.49, 0.61))
        lamp((x, -1.21, 2.557), 63, "#b3bfff", 1.57, (x, -2.53, 1.26))
    pivot("Rack", (-3.4, -0.351, 0), rail, 0.021)
    from gr_props import chair

    pivot("Spare", (2, -0.378, 0), chair, pi - 0.195)

    def stack():
        # Inverted seat to seat.
        pivot("Upper", (0, 0, 1.029), chair, 0).rotation_euler.x = pi

    pivot("Stack", (2, -0.378, 0), stack, -0.164)
    for i in range(197):
        x = U(-5.8, 6.73) if i % 2 else R.gauss(0, 0.405)
        y = -1.14 + R.choice([-1, 1]) * R.choice([0.447, 0.503]) if i % 2 else -0.64
        cord(
            "Pulled yarn",
            [
                (x, y, 0.009),
                (x + 0.005, y + U(-0.009, 0.009), U(0.01, 0.013)),
                (x + U(0.007, 0.024), y - U(-0.002, 0.018), 0.008),
            ],
            U(0.00025, 0.00084),
            R.choice([oat, shell, dust]),
        )


VANITY = (4.76, 4.42, 0)
SASH = (6.89, 2.36, 0)
CENTRE = 1.51
TOP = 0.794


def wax(number):
    m = paint("#c11728", 0.372)
    sh = Shader(m)
    bs = sh.tree.nodes["Principled BSDF"]
    tex = sh.node("TexImage", image=bpy.data.images.load(str(LIB.with_name(f"rouge{number}.png"))))
    tex.image.pack()
    plane = sh.node("SeparateXYZ")
    sh.set(plane.inputs[0], sh.node("TexCoord").outputs["Generated"])
    xy = sh.node("CombineXYZ")
    for i, j in enumerate((0, 2)):
        sh.set(xy.inputs[i], plane.outputs[j])
    sh.set(tex.inputs[0], xy.outputs[0])
    sh.set(bs.inputs[0], tex.outputs[0])
    sh.set(bs.inputs["Coat Weight"], 0.12)
    sh.set(bs.inputs["Coat Roughness"], 0.283)
    pressure = tex.outputs["Alpha"]
    relief = sh.node("Bump")
    sh.set(relief.inputs["Height"], pressure)
    sh.set(relief.inputs["Distance"], 0.00027)
    sh.set(relief.inputs["Strength"], 0.43)
    sh.set(bs.inputs["Normal"], relief.outputs[0])
    mix = sh.node("MixShader")
    sh.set(mix.inputs[0], pressure)
    sh.set(mix.inputs[1], sh.node("BsdfTransparent").outputs[0])
    sh.set(mix.inputs[2], bs.outputs[0])
    sh.set(sh.tree.nodes["Material Output"].inputs[0], mix.outputs[0])
    # Pigment on the front face. Glossy rays from the silver see its reverse.
    o = g.mesh(
        "Rouge " + str(number),
        (0, -0.0001, CENTRE),
        m,
        [(x, 0, z) for x, z in [(-1.17, -0.52), (1.17, -0.52), (1.17, 0.52), (-1.17, 0.52)]],
        [(0, 1, 2, 3)],
    )
    o.visible_shadow = False
    o.hide_render = number == 34


def mirror():
    box("Backboard", (0, 0.045, CENTRE), (2.599, 0.061, 1.301), shell, 0.012)
    silver = edge(
        texture("#f4e9e2", 151, 0.026, (1, 1, 1), 0.000002, 1), 2.34, 1.04, "#211522", 0.007, 0.051
    )
    for e, a in zip(silver.node_tree.nodes["Color Ramp"].color_ramp.elements, [0.976, 1.015]):
        e.color = (*[v * a for v in k.lin("#fbf4eb")[:3]], 1)
    box("Silvered glass", (0, 0.009, CENTRE), (2.34, 0.008, 1.04), silver, 0.003)
    tarnish = [paint(c, 0.64, 0.38) for c in ["#584137", "#7d6551", "#4a2d28"]]
    for j in range(405):
        x, z = U(-1.165, 1.165), U(-0.51, 0.51)
        d = 0.004 + R.expovariate(94)
        if R.random() < 0.64:
            z = R.choice([-1, 1]) * (0.52 - d)
        else:
            x = R.choice([-1, 1]) * (1.17 - d)
        if x > 0.65 and z < -0.18:
            continue
        chip(x, 0.00489, CENTRE + z, U(0.0005, 0.0047), U(0.0003, 0.0031), R.choice(tarnish))
    face_frame(0, 0, CENTRE, 2.474, 1.174, 0.134, ivory, 0.076)
    for w, h, m, r in [
        (2.348, 1.048, gold, 0.009),
        (2.37, 1.07, walnut, 0.01),
        (2.582, 1.282, brass, 0.014),
        (2.611, 1.311, shell, 0.021),
    ]:
        face_frame(0, -0.036, CENTRE, w, h, r, m)
    for j in range(179):
        x, z = U(-1.24, 1.24), U(-0.61, 0.61)
        d = U(0.547, 0.559) if j % 3 else U(0.625, 0.637)
        w = U(0.001, 0.013)
        if j % 4:
            z = R.choice([-d, d])
            chip(x, -0.0381, CENTRE + z, w, U(0.001, 0.003), dust)
        else:
            x = R.choice([-1, 1]) * (d + 0.65)
            chip(x, -0.0381, CENTRE + z, U(0.001, 0.004), w, dust)
    for n in (16, 34):
        wax(n)
    bulbs = [paint("#ffcf97", 0.29, 0, n) for n in [0, 4.1, 11.74]]
    bulbs[0] = paint("#bbb0a2", 0.36)
    for i, m in enumerate(bulbs[1:]):
        sh = Shader(m)
        edge_colour = sh.node("ValToRGB")
        sh.set(edge_colour.inputs[0], sh.node("LayerWeight").outputs["Facing"])
        for e, c, pos in zip(edge_colour.color_ramp.elements, ["#ffeed7", "#ffae66"], [0.08, 0.66]):
            e.color = k.lin(c)
            e.position = pos
        sh.set(sh.tree.nodes["Principled BSDF"].inputs["Emission Color"], edge_colour.outputs[0])
    stations = [(i * 0.205, s * 0.585) for i in range(-6, 7) for s in (-1, 1)]
    stations.extend((s * 1.23, i * 0.195) for i in range(-2, 3) for s in [-1, 1])
    for j, (x, h) in enumerate(stations):
        z = CENTRE + h
        for y, r, d, m in [
            (-0.042, 0.048, 0.009, brass),
            (-0.052, 0.04, 0.014, ivory),
            (-0.066, 0.025, 0.023, ivory),
            (-0.078, 0.021, 0.012, gold),
        ]:
            disk((x, y, z), r, d, m, 0.002)
        for i in range(3):
            disk((x, -0.079 - 0.004 * i, z), 0.018, 0.002, steel)
        r = U(0.0379, 0.0399)
        shape = [(0.015, 0), (0.018, 0.017), (0.024, 0.024)] + [
            (r * cos(t), 0.054 + r * sin(t))
            for t in [-0.805 + i * (pi / 2 + 0.805) / 40 for i in range(41)]
        ]
        globe = lathe(
            "Opal globe", (x, -0.086, z), shape, bulbs[0 if j == 7 else 1 if j == 20 else 2], 72
        )
        globe.rotation_euler.x = pi / 2
        if j != 7:
            lamp((x, -0.104, z), 0.43 if j != 20 else 0.19, "#ffb469", 0.059)
            globe.visible_shadow = False
        for s in [-1, 1]:
            screw(x + s * 0.036, -0.059, z, 0.0024)
    for x, z, tilt, w, h in [
        (-1.073, 1.137, 0.18, 0.152, 0.114),
        (-1.115, 1.26, -0.12, 0.116, 0.15),
        (-0.875, 1.042, -0.054, 0.112, 0.141),
        (1.137, 1.79, 0.28, 0.135, 0.091),
    ]:
        card = box(
            "Photograph verso",
            (x, -0.017, z),
            (w, 0.0015, h),
            texture(R.choice(["#d6ad79", "#fbddac", "#e1be98"]), 97),
            0.0004,
        )
        card.rotation_euler = (0.153, tilt, 0.024)
    for x in [-1.154, 1.154]:
        for z in [0.946, 2.079]:
            screw(x, -0.038, z)
    lamp((-0.12, -1.507, 2.43), 167, "#ffe7d9", 2.23, (0, 0, 1.435))
    lamp((1.245, -0.65, 1.83), 41, "#ffd7ad", 0.67, (0.16, 0, 1.36))
    lamp((-0.911, -0.39, 1.933), 38, "#ffca93", 0.71, (-0.48, -0.297, 0.8))


def dressing():
    # Continuation of the corridor brick wall with an open jamb.
    plaster = texture("#af7969", 17, 0.84, depth=0.00056)
    wall = texture("#bc9480", 35, 0.84, depth=0.0006)
    box("Plaster", (0, 0.163, 1.68), (4.47, 0.154, 3.36), plaster)
    box("Plaster", (-2.269, -2.077, 1.68), (0.17, 4.43, 3.36), plaster)
    box("Ceiling", (0, -2.049, 3.37), (4.5, 4.52, 0.089), wall)
    for i in range(27):
        box(
            "Dressing room boards",
            (-2.144 + 0.162 * i, -2.076, -0.036),
            (0.161, 4.415, 0.072),
            R.choice([shell, walnut, walnut]),
            0.002,
        )
    for x, w in [(-1.837, 0.733), (0.94, 2.379)]:
        box("Painted lining", (x, -4.214, 1.666), (w, 0.086, 3.332), wall)
        for z, h in [(0.098, 0.196), (0.964, 0.088), (3.07, 0.141)]:
            box("Moulding", (x, -4.16, z), (w, 0.047, h), shell, 0.007)
    box("Painted head", (-0.86, -4.214, 2.773), (1.235, 0.086, 1.14), wall)
    for s in [-1, 1]:
        box("Opening", (-0.86 + s * 0.645, -4.181, 1.137), (0.093, 0.113, 2.274), walnut, 0.007)
    box("Head", (-0.86, -4.184, 2.223), (1.385, 0.122, 0.112), walnut, 0.009)
    for z, w, m in [
        (0.128, 0.244, shell),
        (0.246, 0.022, brass),
        (0.964, 0.073, walnut),
        (3.08, 0.156, shell),
        (3.17, 0.043, brass),
    ]:
        box("Skirting", (0, 0.05, z), (4.32, 0.069, w), m, 0.009)
        box("Return", (-2.152, -2.014, z), (0.071, 4.162, w), m, 0.009)
    pivot("Costume rack", (-1.765, -2.354, 0), rail, pi / 2)
    for s in [-1, 1]:
        # Opaline pendants above a shared floor.
        x, y = s * 0.888, -2.095 - 0.76 * s
        rod((x, y, 2.562), (x, y, 3.37), 0.008, coal)
        lathe(
            "Holder",
            (x, y, 2.642),
            [(0.134, 0), (0.118, 0.047), (0.046, 0.076), (0.046, 0.124), (0.022, 0.137), (0, 0.146)],
            brass,
        )
        ball("Pendent opal", (x, y, 2.612), (0.149, 0.149, 0.141), paint("#ffdbac", 0.35, 0, 4.1))
        lamp((x, y, 2.429), 126, "#ffcf9d", 0.41)
    # Three leaves. Tonal stripes in the silk follow the changing folds.
    x, y = -0.572, -3.22
    for idx, a in enumerate([0.62, -0.273, 0.517]):

        def screen():
            face_frame(0, 0, 1.004, 0.684, 1.79, 0.046, walnut)
            face_frame(0, -0.009, 1.004, 0.643, 1.737, 0.011, brass)
            for s in [-1, 1]:
                roundel("Foot", (0.341 * s, 0, 0.06), 0.021, 0.12, walnut, 0.004)
                roundel("Cap", (0.341 * s, 0, 0.019), 0.023, 0.038, brass, 0.004)
                ball("Finial", (0.341 * s, 0, 1.952), (0.032, 0.032, 0.043), brass)
                for z in [0.45, 0.51, 1.44, 1.5]:
                    roundel("Hinge", (0.364 * s, 0, z), 0.009, 0.051, gold)
            silk = texture("#ebbf98", 59, 0.715, pile=0.17)

            def panel(u, v):
                a = 63 * u + sin(21 * u + idx) + 0.35 * sin(v * 6 + 9 * u)
                return (
                    0.645 * (u - 0.5),
                    0.017 * sin(a) + 0.007 * cos(a * 2.16 + v) + 0.014 * sin(pi * v),
                    0.13 + v * 1.751,
                )

            surface("Gathered silk", silk, 174, 35, panel, thickness=0.002)
            for v in [0.036, 0.95]:
                cord("Ribbon", [panel(j / 171, v) for j in range(172)], 0.005, red)

        pivot("Screen leaf", (x + 0.364 * cos(a), y + 0.364 * sin(a), 0), screen, a)
        x += 0.728 * cos(a)
        y += 0.728 * sin(a)
    lamp((0.51, -1.67, 1.793), 158, "#ffdebb", 2.5, (0.46, -3.31, 1.5))
    lamp((1.91, -1.737, 1.941), 84, "#c7ceff", 1.67, (-1.3, -2, 1.03))


def table():
    # Walnut kneespace vanity, two ranks of drawers, brass-edged linoleum.
    box("Carcase", (0, -0.302, 0.751), (2.754, 0.682, 0.069), walnut, 0.023)
    box("Inlaid lip", (0, -0.302, 0.778), (2.738, 0.674, 0.006), brass, 0.002)
    lino = texture("#773d32", 27, 0.503, depth=0.00017)
    box("Linoleum", (0, -0.302, 0.787), (2.709, 0.66, 0.014), lino, 0.006)
    for s in [-1, 1]:
        x = 1.064 * s
        box("Plinth", (x, -0.28, 0.055), (0.472, 0.597, 0.11), shell, 0.009)
        box("Pedestal", (x, -0.285, 0.398), (0.525, 0.605, 0.661), walnut, 0.012)
        for i in range(4):
            z = 0.165 + i * 0.151
            box("Drawer", (x, -0.593, z), (0.466, 0.046, 0.142), walnut, 0.007)
            face_frame(x, -0.619, z, 0.43, 0.106, 0.008, shell)
            for side in [-1, 1]:
                disk((x + side * 0.068, -0.628, z), 0.02, 0.026, brass)
            cord(
                "Bail pull",
                rounded_path(
                    [
                        (x - 0.07, -0.629, z),
                        (x - 0.07, -0.668, z - 0.026),
                        (x + 0.07, -0.668, z - 0.026),
                        (x + 0.07, -0.629, z),
                    ],
                    0.04,
                ),
                0.007,
                gold,
            )
        for j in range(55):
            chip(U(-1.29, 1.29), -0.6431, U(0.739, 0.765), U(0.001, 0.018), 0.0014, dust)
    for x, y, r in [(-0.211, -0.441, 0.043), (0.557, -0.38, 0.037), (0.626, -0.29, 0.042)]:
        for j in range(3):
            a = U(0, tau)
            cord(
                "Water stain",
                [
                    (x + r * cos(a + i * 0.046), y + r * sin(a + i * 0.046), TOP + 0.000021)
                    for i in range(R.randint(16, 126))
                ],
                0.00023,
                dust,
            )
    lamp((-0.78, -0.96, 2.648), 118, "#fff1e6", 0.84, (-0.7, -0.32, 0.85), True)
    lamp((1.55, -0.61, 1.148), 31, "#ffe4bf", 0.39, (0.21, -0.32, 0.87))
    lamp((-0.44, -1.07, 1.521), 49, "#ffe7d4", 1.32, (0, -0.31, TOP))
    lamp((0.93, -0.83, 1.424), 29, "#ffce9f", 0.57, (0.57, -0.38, TOP))


def lipstick(x, y, c, h, slant):
    m = texture(c, 183, 0.367, (3, 3, 1), 0.000026)
    p = (x, y, TOP)
    lathe(
        "Refill",
        p,
        [
            (0, 0),
            (0.009, 0),
            (0.010, 0.001),
            (0.010, 0.033),
            (0.0097, 0.035),
            (0.0083, 0.036),
            (0.0083, 0.057),
            (0.0076, 0.058),
            (0.0066, 0.058),
            (0.0066, 0.038),
            (0, 0.038),
        ],
        gold,
        72,
    )
    for z, r, mat in [
        (0.002, 0.0096, brass),
        (0.006, 0.0099, brass),
        (0.029, 0.01, coal),
        (0.031, 0.01, brass),
        (0.036, 0.0085, brass),
        (0.055, 0.0083, brass),
    ]:
        ring((x, y, TOP + z), r, 0.00052, mat)

    def tip(u, v):
        a = u * tau
        t = min(1, max(0, (v - 0.73) / 0.27))
        r = 0.00643 * (1 - t**2.35) * (1 - 0.025 * sin(8 * a) * t)
        return (
            r * cos(a),
            r * sin(a),
            0.049
            + h * min(1, v / 0.79)
            + 0.74 * r * cos(a + slant) * v
            + 0.0018 * t
            + 0.00024 * sin(3 * a) * sin(pi * t),
        )

    surface("Sloped wax", m, 77, 46, tip, True).location = p
    lathe(
        "Hollow cap",
        (x + 0.029, y + 0.016, TOP),
        [
            (0.01, 0),
            (0.01, 0.049),
            (0.0098, 0.05),
            (0.009, 0.051),
            (0, 0.051),
            (0, 0.049),
            (0.009, 0.049),
            (0.009, 0),
            (0.01, 0),
        ],
        gold,
    )
    ring((x + 0.029, y + 0.016, TOP + 0.003), 0.0099, 0.00052, brass)


def compact():
    p = (-0.345, -0.385, TOP)
    lathe(
        "Compact",
        p,
        [
            (0, 0),
            (0.041, 0),
            (0.046, 0.002),
            (0.048, 0.007),
            (0.048, 0.014),
            (0.046, 0.016),
            (0.044, 0.015),
            (0.043, 0.011),
            (0, 0.011),
        ],
        gold,
        88,
    )
    powder = texture("#e8aa89", 430, 0.89, depth=0.00008)
    roundel("Rouge pan", (-0.345, -0.385, TOP + 0.013), 0.043, 0.004, powder, 0.001)
    ring((-0.345, -0.385, TOP + 0.015), 0.044, 0.001, brass)
    rod((-0.368, -0.337, TOP + 0.015), (-0.322, -0.337, TOP + 0.015), 0.003, gold)

    def lid():
        roundel("Compact lid", (0, 0.048, 0), 0.048, 0.006, gold, 0.002)
        roundel("Inset", (0, 0.048, 0.003), 0.043, 0.002, paint("#faf4f0", 0.058, 1))
        ring((0, 0.048, 0.004), 0.044, 0.0012, brass)

    pivot("Hinged lid", (-0.345, -0.337, TOP + 0.015), lid).rotation_euler.x = 1.21
    puff = texture("#f2c596", 510, 0.92, depth=0.00019, pile=0.44)
    ball("Powder puff", (-0.43, -0.423, TOP + 0.011), (0.041, 0.041, 0.013), puff)
    ring((-0.43, -0.423, TOP + 0.009), 0.04, 0.0015, ivory)
    surface(
        "Satin band",
        red,
        32,
        4,
        lambda u, v: (
            -0.43 + 0.079 * (u - 0.5),
            -0.423 + 0.018 * (v - 0.5) + 0.025 * (u - 0.5),
            TOP + 0.013 + 0.017 * sin(pi * u) ** 0.55,
        ),
        thickness=0.00067,
    )
    for i in range(179):
        x, y = R.gauss(-0.372, 0.049), R.gauss(-0.435, 0.024)
        r = U(0.00018, 0.00125)
        ball("Spilt powder", (x, y, TOP + 0.0001), (r, r, 0.00013), powder)


def cosmetics():
    compact()
    for x, y, c, h, a in [
        (-0.198, -0.342, "#b50c2d", 0.027, 1),
        (-0.253, -0.262, "#831734", 0.018, -1.3),
        (0.411, -0.311, "#de3a39", 0.024, 0.29),
        (0.811, -0.233, "#9a1430", 0.021, 2),
    ]:
        lipstick(x, y, c, h, a)
    for x, y, h, colour in [(-0.648, -0.279, 0.054, "#f6c6ad"), (0.323, -0.187, 0.037, "#ffd9ba")]:
        lathe(
            "Milk glass pot",
            (x, y, TOP),
            [
                (0, 0),
                (0.042, 0),
                (0.046, 0.003),
                (0.047, h - 0.012),
                (0.04, h - 0.007),
                (0.04, h),
                (0.036, h),
                (0.036, 0.007),
                (0, 0.007),
            ],
            g.china,
            80,
        )
        for j in range(3):
            ring((x, y, TOP + h - 0.008 + j * 0.003), 0.04, 0.00086, ivory)
        cream = paint(colour, 0.396)
        surface(
            "Finger sweep",
            cream,
            88,
            40,
            lambda u, v: (
                0.036 * v * cos(tau * u),
                0.036 * v * sin(tau * u),
                h - 0.009 + 0.004 * sin(8 * v + tau * u) * v - 0.012 * exp(-9 * v * v),
            ),
            True,
        ).location = (x, y, TOP)
        roundel("Bakelite lid", (x - 0.083, y - 0.042, TOP + 0.009), 0.046, 0.018, red, 0.004)
        ring((x - 0.083, y - 0.042, TOP + 0.013), 0.045, 0.0012, gold)
    for i, c in enumerate(["#753035", "#c47961", "#351b24", "#f1ac84", "#db6052"]):
        x, y = 0.071 + 0.041 * i, -0.4 + U(-0.06, 0.06)

        def grease():
            h = U(0.057, 0.095)
            rod((0, 0, 0), (h, 0, 0), 0.009, texture(c, 168, 0.57), "Greasepaint", 0.0082)
            rod((0.004, 0, 0), (h - 0.014, 0, 0), 0.0093, ivory, "Paper")
            for j in [0.007, 0.011, h - 0.018]:
                rod((j, 0, 0), (j + 0.00068, 0, 0), 0.0094, brass)

        pivot("Stick", (x, y, TOP + 0.0094), grease, U(-2.01, -1.12))
    for i in range(14):
        x, y = R.gauss(-0.108, 0.058), R.gauss(-0.474, 0.043)

        def pin():
            pts = [(0, 0, 0), (0.051, 0, 0)] + [
                (0.051 + 0.002 * sin(j * pi / 25), 0.002 - 0.002 * cos(j * pi / 25), 0)
                for j in range(26)
            ]
            pts += [
                (0.049 - j * 0.0005, 0.004 + 0.00077 * sin(j * 0.59), 0.0003 * sin(j * 0.53))
                for j in range(97)
            ]
            cord("Kirby grip", pts, 0.00062, coal)

        pivot("Grip", (x, y, TOP + 0.00068 + i * 0.00012), pin, U(-pi, pi))


def water():
    x, y = 0.714, -0.401
    # A single boundary where the water wets the glass. Using two complete
    # vessels would introduce an air gap and internal reflections here.
    cup = lathe(
        "Tumbler",
        (x, y, TOP),
        [
            (0, 0),
            (0.029, 0),
            (0.032, 0.002),
            (0.0329, 0.010),
            (0.033, 0.012),
            (0.03895, 0.126),
            (0.039, 0.127),
            (0.0388, 0.1277),
            (0.0381, 0.128),
            (0.0376, 0.128),
            (0.0369, 0.1277),
            (0.0367, 0.127),
            (0.03664, 0.126),
            (0.0342, 0.084),
            (0.03006, 0.013),
            (0.030, 0.012),
            (0.0296, 0.0103),
            (0.028, 0.009),
            (0.026, 0.009),
            (0, 0.009),
        ],
        g.glass,
        112,
    )
    cup.data.materials.append(g.crystal(1.5 / 1.333, rough=0.012))
    for face in cup.data.polygons:
        if face.index >= 13 * 112:
            face.material_index = 1
    lathe(
        "Water",
        (x, y, TOP),
        [
            (0.0342, 0.084),
            (0.0341, 0.08345),
            (0.0338, 0.08298),
            (0.03305, 0.08262),
            (0.0321, 0.0825),
            (0.031, 0.0825),
            (0, 0.0825),
        ],
        g.crystal(1.333, rough=0.013),
        112,
    )
    # Broken arcs on the outside of the rolled lip and just inside it.
    for j in range(2):

        def print_line(u, v):
            a = (u - 0.5) * 1.17 - 1.54
            pressure = 0.0091 + 0.0022 * cos(4 * pi * u + 0.7) + 0.00054 * sin(91 * u)
            h = sin(pi * u) ** 0.83 * pressure * (0.46 if j else 1)
            z = 0.12723 - h * (1 - v) - 0.00028 * sin(23 * u)
            r = (0.03659 + 0.058 * (z - 0.127)) if j else (0.0391 + 0.052 * (z - 0.127))
            return x + r * cos(a), y + r * sin(a), TOP + z

        stain = texture("#c0152c", 312, 0.416, (3.7, 1, 0.8), depth=0.00002)
        sh = Shader(stain)
        sh.set(
            sh.tree.nodes["Principled BSDF"].inputs["Alpha"],
            sh.math("MULTIPLY_ADD", sh.tree.nodes["Noise Texture"].outputs[0], 3.97, -1.13),
        )
        surface("Rouge transfer", stain, 120, 8, print_line)


def hairbrush():
    def brush():
        ball("Bristle cushion", (0, 0, 0.022), (0.064, 0.035, 0.012), coal)
        ball("Brush back", (0, 0, 0.014), (0.069, 0.04, 0.014), walnut)
        rim = ring((0, 0, 0.018), 0.038, 0.0014, gold)
        rim.scale.x = 1.704
        lathe(
            "Grip",
            (0.05, 0, 0.012),
            [
                (0.019, 0),
                (0.011, 0.024),
                (0.009, 0.037),
                (0.013, 0.096),
                (0.012, 0.107),
                (0.008, 0.114),
                (0, 0.117),
            ],
            walnut,
        ).rotation_euler.y = pi / 2
        rod((0.068, 0, 0.012), (0.077, 0, 0.012), 0.012, brass)
        for j in range(151):
            r = sqrt((j + 0.5) / 151)
            a = j * 2.4
            x, y = 0.061 * r * cos(a), 0.032 * r * sin(a)
            z = 0.022 + 0.011 * sqrt(1 - r * r)
            for k0 in range(4):
                cord(
                    "Boar bristle",
                    [
                        (x, y, z - 0.003),
                        (x * 1.05, y * 1.06, z + 0.014),
                        (
                            1.11 * x + U(-0.002, 0.002),
                            1.19 * y + U(-0.002, 0.002),
                            z + U(0.018, 0.022),
                        ),
                    ],
                    0.00064,
                    leather if j % 4 else oat,
                )

    pivot("Hairbrush", (0.438, -0.471, TOP), brush, -0.411)


def towel():
    linen = texture("#ead9bc", 233, 0.822, (1, 1, 2), 0.0008, pile=0.29)
    g.weave(linen, 0.0018, 0.00016)
    for j in range(3):

        def weave(u, v):
            a = 6 * u + sin(7 * v + j)
            hang = max(0, 0.274 - 1.04 * v)
            return (
                0.857 + 0.356 * u + 0.024 * sin(4 * v + j * 0.41) + 0.017 * j,
                -0.649
                + max(0, v - 0.25) * 0.572
                - 0.022 * (1 - v) ** 3 * (sin(14 * u + sin(19 * u)) + 0.4 * sin(27 * u))
                - 0.012 * j
                - 0.027 * min(1, hang * 19),
                TOP
                + 0.004
                + 0.009 * j
                + 0.0037 * sin(2 * a)
                + 0.002 * cos(24 * u + 8 * v)
                - hang * (1 + 0.12 * cos(a) + 0.036 * j),
            )

        surface("Terrycloth", linen, 106, 93, weave, thickness=0.005)
        for v in [0.011, 0.045, 0.056, 0.093]:
            cord(
                "Woven selvage",
                [weave(i / 100, v) for i in range(101)],
                0.002,
                red if v in [0.045, 0.056] else linen,
            )


def wig():
    # Cork block, marcel waves combed from a side part, short rolled ends.
    import numpy as np

    p = (-1.127, -0.363, TOP)
    lathe(
        "Millinery stand",
        p,
        [
            (0, 0),
            (0.102, 0),
            (0.105, 0.008),
            (0.102, 0.016),
            (0.069, 0.025),
            (0.062, 0.033),
            (0.027, 0.043),
            (0.019, 0.065),
            (0.015, 0.136),
            (0.027, 0.158),
            (0.033, 0.182),
            (0, 0.19),
        ],
        walnut,
        88,
    )
    for z, r in [(0.016, 0.101), (0.035, 0.057), (0.067, 0.02), (0.135, 0.017)]:
        ring((p[0], p[1], TOP + z), r, 0.002, gold)
    cork = texture("#b58863", 170, 0.78, depth=0.00049)
    lathe(
        "Block",
        p,
        [
            (0, 0.17),
            (0.058, 0.17),
            (0.062, 0.18),
            (0.056, 0.222),
            (0.071, 0.241),
            (0.083, 0.286),
            (0.089, 0.371),
            (0.068, 0.424),
            (0, 0.451),
        ],
        cork,
        84,
    ).scale.y = 1.159
    for s in [-1, 1]:
        cord(
            "Block seam",
            [
                (p[0] + s * r * 0.53, p[1] - r, TOP + z)
                for r, z in [
                    (0.061, 0.176),
                    (0.055, 0.22),
                    (0.07, 0.242),
                    (0.082, 0.286),
                    (0.089, 0.371),
                ]
            ],
            0.00067,
            shell,
        )

    def wave(a, t):
        curtain = (1 + sin(a)) ** 0.4
        bend = a + 0.103 * sin(6.6 * t + 1.5 * a) * t + 0.092 * sin(13 * t)
        theta = t * (1.36 + curtain * 0.956)
        q = sin(theta)
        roll = sin(17 * t + sin(3 * a) + 0.92 * cos(5 * t + a))
        r = (
            0.119 * q
            + 0.008 * q * roll
            + 0.036 * t**3 * curtain
            + 0.007 * sin(t * 24 - 4 * a) * t * t
        )
        return (
            0.03 * (1 - t) ** 3 + r * cos(bend),
            r * sin(bend) * 1.103,
            0.353
            + 0.134 * cos(theta)
            - 0.047 * t * curtain
            + 0.008 * q * roll
            + 0.014 * t * sin(4 * a),
        )

    hair = texture("#421d1a", 169, 0.47, depth=0.00015)
    surface("Set waves", hair, 192, 92, lambda u, v: wave(tau * u, v), True, -0.004).location = p
    rand = np.random.default_rng(g.seed)
    for c, n in [("#542516", 7200), ("#793717", 3400), ("#a25a30", 1660), ("#33181a", 4120)]:
        a = rand.uniform(0, tau, (n, 1))
        t = np.linspace(0, 1, 47)[None, :] * rand.uniform(0.935, 1.04, (n, 1))
        q = np.sin(t * (1.36 + (1 + np.sin(a)) ** 0.4 * 0.956))
        bend = (
            a
            + 0.103 * np.sin(6.6 * t + 1.5 * a) * t
            + 0.092 * np.sin(13 * t)
            + 0.013 * np.sin(16 * t + a)
        )
        roll = np.sin(17 * t + np.sin(3 * a) + 0.92 * np.cos(5 * t + a))
        r = (
            0.119 * q
            + 0.008 * q * roll
            + 0.036 * t**3 * (1 + np.sin(a)) ** 0.4
            + 0.007 * np.sin(t * 24 - 4 * a) * t * t
        )
        r += rand.uniform(0.00015, 0.006, (n, 1)) * q
        coords = np.stack(
            [
                0.03 * (1 - t) ** 3 + r * np.cos(bend),
                1.103 * r * np.sin(bend),
                0.353
                + 0.134 * np.cos(t * (1.36 + (1 + np.sin(a)) ** 0.4 * 0.956))
                - 0.047 * t * (1 + np.sin(a)) ** 0.4
                + 0.008 * q * roll
                + 0.014 * t * np.sin(4 * a)
                + rand.uniform(0.0005, 0.006, (n, 1)),
            ],
            -1,
        )
        data = bpy.data.hair_curves.new("Finger waves")
        data.add_curves([47] * n)
        data.attributes["position"].data.foreach_set("vector", coords.astype("f").ravel())
        radius = data.attributes.new("radius", "FLOAT", "POINT")
        radius.data.foreach_set("value", np.tile(np.linspace(0.000179, 0.000042, 47, dtype="f"), n))
        data.materials.append(paint(c, 0.49))
        g.attach(bpy.data.objects.new("Auburn", data)).location = p


def coat():
    from gr_props import chair

    chair()
    cloth = texture("#32304a", 423, 0.74, depth=0.0001, pile=0.18)
    g.weave(cloth, 0.00087, 0.00006)

    def fall(u, v):
        a = (u - 0.5) * 2
        t = pi * min(1, max(0, (v - 0.66) / 0.175))
        p = 16 * u + sin(23 * u) + 0.58 * cos(14 * u + 3 * v)
        fold = 0.015 * sin(p * 1.53) + 0.014 * sin(53 * u + v) + 0.009 * cos(93 * u - 4 * v)
        y = -0.242 - 0.111 * cos(t) + fold * (1 - v) ** 0.7 + 0.026 * a * a
        z = (
            0.301
            + min(v, 0.66) * 1.09
            + 0.049 * sin(t)
            - max(0, v - 0.835) * 2.71
            - 0.084 * a**6
            + 0.022 * fold
            + 0.018 * sin(p) * (1 - v)
        )
        return 0.292 * a * (1 - 0.101 * v), y, z

    surface("Overcoat", cloth, 158, 124, fall, thickness=0.007)
    for u in [0.004, 0.495, 0.504, 0.996]:
        cord("Topstitch", [fall(u, j / 150) for j in range(151)], 0.0011, leather)
    for j in [0.012, 0.024, 0.972]:
        cord("Hem", [fall(i / 145, j) for i in range(146)], 0.0023, cloth)
    for s in [-1, 1]:

        def sleeve(u, v):
            a = tau * u
            r = (
                0.049
                + 0.037 * v
                + 0.009
                * sin(29 * v + 1.33 * sin(16 * v) + 2 * a + s)
                * exp(-(((v - 0.47) / 0.22) ** 2))
                + 0.003 * cos(46 * v + 3 * a)
            )
            r *= min(1, (1 - v) * 8) ** 0.42
            return (
                s * (0.278 - 0.062 * v + 0.022 * sin(5 * v + s)) + r * cos(a),
                -0.306 - 0.114 * (1 - v) + r * sin(a) * 0.665,
                0.227 + 0.803 * v + 0.044 * sin(3 * v),
            )

        surface("Sleeve", cloth, 58, 76, sleeve, True, 0.005)
        for v in [0.008, 0.094]:
            cord("Cuff", [sleeve(i / 64, v) for i in range(64)], 0.002, leather, True)
        for j in range(3):
            disk(sleeve(0.75, 0.024 + j * 0.034), 0.008, 0.004, shell)


def vanity():
    table()
    cosmetics()
    water()
    hairbrush()
    towel()
    wig()
    pivot("Chair and coat", (-0.387, -1.032, 0), coat, -0.29)


ROLLER = 2.464
DOWN = 0.792
RISE = 1.558
PULL = 0.638


def glazing():
    # Low reflection on the two parallel sashes. Use thin panes so the light
    # in the apartment reaches the corridor without caustic noise.
    m = paint("#b2acbe", 0.093, 1)
    sh = Shader(m)
    mix = sh.node("MixShader")
    sh.set(mix.inputs[0], 0.024)
    sh.set(mix.inputs[1], sh.node("BsdfTransparent").outputs[0])
    sh.set(mix.inputs[2], sh.tree.nodes["Principled BSDF"].outputs[0])
    sh.set(sh.tree.nodes["Material Output"].inputs[0], mix.outputs[0])
    return m


def sash():
    plaster = texture("#b87868", 34, 0.87, depth=0.00057)
    trim = texture("#85402d", 9, 0.421, (14, 14, 1))
    for s in [-1, 1]:
        box("Plaster pier", (1.875 * s, 0.143, 1.68), (2.03, 0.248, 3.36), plaster)
        for z, h in [(0.116, 0.232), (0.226, 0.033), (0.961, 0.064), (3.114, 0.127)]:
            box("Skirt", (1.93 * s, -0.016, z), (1.964, 0.072, h), walnut, 0.008)
        box("Panel stile", (s * 1.887, -0.022, 1.67), (0.084, 0.091, 3.34), walnut, 0.009)
        face_frame(s * 1.434, -0.013, 0.592, 0.788, 0.605, 0.019, walnut)
        box("Panel rail", (s * 1.44, -0.026, 2.542), (0.899, 0.067, 0.047), walnut, 0.005)
    box("Lower plaster", (0, 0.014, 0.299), (1.872, 0.019, 0.58), plaster)
    for z, h in [(0.361, 0.722), (2.911, 0.904)]:
        box("Wall", (0, 0.144, z), (1.743, 0.248, h), plaster)
    for i, (w, h, y, d, m) in enumerate(
        [
            (1.775, 1.779, 0.114, 0.061, trim),
            (1.86, 1.854, -0.01, 0.086, walnut),
            (1.94, 1.934, -0.017, 0.018, brass),
            (1.976, 1.97, -0.006, 0.027, trim),
        ]
    ):
        face_frame(0, y, 1.589, w, h, d, m, 0.24 if not i else 0.071)
    box("Stool", (0, -0.019, 0.717), (2.106, 0.427, 0.062), walnut, 0.012)
    box("Bead", (0, -0.225, 0.72), (2.088, 0.023, 0.035), brass, 0.009)
    box("Apron", (0, -0.036, 0.619), (1.968, 0.056, 0.122), trim, 0.008)
    for x in [-0.779, 0.779]:
        box("Corbel", (x, -0.081, 0.57), (0.107, 0.111, 0.233), walnut, 0.018)
    clear = glazing()
    for z, h, y in [(1.267, 0.991, 0.043), (2.09, 0.688, 0.117)]:
        face_frame(0, y, z, 1.633, h, 0.061, trim, 0.057)
        face_frame(0, y - 0.025, z, 1.57, h - 0.061, 0.014, brass)
        box("Crown glass", (0, y, z), (1.568, 0.002, h - 0.058), clear)
    for s in [-1, 1]:
        x = 0.838 * s
        box("Pulley stile", (x, -0.004, 2.252), (0.061, 0.022, 0.159), brass, 0.004)
        box("Mortise", (x, -0.018, 2.252), (0.035, 0.012, 0.095), coal, 0.005)
        # Flanged sheave, polished groove and a dark rivet around the axle.
        disk((x, -0.026, 2.25), 0.0217, 0.004, brass)
        disk((x, -0.033, 2.25), 0.0165, 0.01, gold)
        disk((x, -0.039, 2.25), 0.0217, 0.003, brass)
        disk((x, -0.041, 2.25), 0.016, 0.002, gold)
        disk((x, -0.043, 2.25), 0.0082, 0.002, coal)
        screw(x, -0.044, 2.25, 0.006)
        for t in [-1, 1]:
            screw(x, -0.016, 2.25 + t * 0.063)
        path = rounded_path(
            [
                (x + s * 0.021, 0.058, 1.243),
                (x + s * 0.021, -0.033, 1.243),
                (x + s * 0.021, -0.033, 1.35),
            ],
            0.03,
        )
        for i in range(49):
            a = pi * i / 48
            path.append((x + s * 0.021 * cos(a), -0.033, 2.25 + 0.021 * sin(a)))
        path.extend(
            rounded_path(
                [
                    (x - s * 0.021, -0.033, 1.11),
                    (x - s * 0.021, -0.033, 0.978),
                    (x - s * 0.021, 0.055, 0.978),
                ],
                0.027,
            )
        )
        cord(
            "Sash cord",
            path,
            0.005,
            texture("#c9a17a", 126, 0.74, (2, 2, 9), depth=0.00052, pile=0.13),
        )
        for z in [1.024, 1.16]:
            box("Cord clamp", (x, -0.039, z), (0.058, 0.004, 0.017), brass, 0.002)
            screw(x, -0.041, z)
        x = 0.46 * s
        for dx in [-0.057, 0.057]:
            disk((x + dx, -0.011, 0.774), 0.021, 0.028, brass)
        cord(
            "Lift",
            rounded_path(
                [
                    (x - 0.057, -0.021, 0.775),
                    (x - 0.057, -0.067, 0.775),
                    (x + 0.057, -0.067, 0.775),
                    (x + 0.057, -0.021, 0.775),
                ],
                0.023,
            ),
            0.009,
            gold,
        )
        for i in range(27):
            chip(s * U(0.872, 0.962), -0.0456, U(0.85, 2.343), 0.002, 0.006, dust)
    box("Catch", (0, 0.018, 1.792), (0.125, 0.072, 0.013), brass, 0.005)
    roundel("Lock", (0, 0.028, 1.811), 0.029, 0.034, brass, 0.004)
    rod((0, 0.029, 1.82), (0.086, 0.004, 1.839), 0.011, gold)
    ball("Thumbpiece", (0.088, 0.004, 1.84), (0.019, 0.014, 0.016), gold)


def pull():
    # Every point is recomputed in backstage.action. The path runs from the
    # hem to the top of the turned pull, with constant segment length.
    cord("Blind cord", [(0, 0, -i * 0.006) for i in range(29)], 0.0028, oat)

    def turn():
        lathe(
            "Walnut acorn",
            (0, 0, 0),
            [
                (0, -0.092),
                (0.013, -0.091),
                (0.024, -0.081),
                (0.024, -0.074),
                (0.014, -0.065),
                (0.01, -0.043),
                (0.013, -0.031),
                (0.019, -0.02),
                (0.018, -0.014),
                (0.01, -0.009),
                (0.008, -0.001),
                (0, 0),
            ],
            walnut,
            72,
        )
        for z, r in [
            (-0.011, 0.013),
            (-0.024, 0.017),
            (-0.066, 0.015),
            (-0.075, 0.024),
            (-0.087, 0.018),
        ]:
            ring((0, 0, z), r, 0.0016, gold)
        ring((0, 0, -0.098), 0.009, 0.0027, gold).rotation_euler.y = pi / 2
        ring((0, 0, -0.133), 0.033, 0.0044, gold).rotation_euler.x = pi / 2

    pivot("Ring and pull", (0, 0, -0.168), turn)


def blind():
    linen = texture("#edd0a0", 91, 0.763, depth=0.00016, pile=0.085)
    g.weave(linen, 0.00079, 0.000082)
    sh = Shader(linen)
    for e, f in zip(sh.tree.nodes["Color Ramp"].color_ramp.elements, [0.885, 1.069]):
        e.color = (*(x * f for x in k.lin("#edcc9f")[:3]), 1)

    def drum():
        for x, r, d, m in [(0, 0.041, 1.824, linen), (0, 0.013, 2.046, steel)]:
            ob = roundel("Spring barrel", (x, 0, 0), r, d, m, 0.0015)
            ob.rotation_euler.y = pi / 2
        for s in [-1, 1]:
            for i, (x, r, d, m) in enumerate(
                [
                    (0.917, 0.044, 0.014, brass),
                    (0.926, 0.039, 0.006, gold),
                    (0.938, 0.029, 0.019, walnut),
                    (0.963, 0.028, 0.018, brass),
                ]
            ):
                roundel("Collar", (x * s, 0, 0), r, d, m, 0.002).rotation_euler.y = pi / 2
            for i in range(15):
                a = i * tau / 15
                rod(
                    (s * 0.915, 0.04 * sin(a), 0.04 * cos(a)),
                    (s * 0.924, 0.04 * sin(a), 0.04 * cos(a)),
                    0.002,
                    gold,
                )
            rod((s * 0.929, 0.024, -0.007), (s * 0.929, 0.039, -0.007), 0.002, coal)

    lamp((0.39, -0.836, 2.021), 15, "#ffe6c7", 0.31, (0.657, -0.217, 2.281))
    lamp((0.594, -1.205, 1.105), 14, "#ffd69b", 0.67, (0.669, -0.267, 0.56))
    pivot("Roller", (0, -0.304, ROLLER), drum)
    for s in [-1, 1]:
        x = 0.981 * s
        box("Brass foot", (x, -0.068, ROLLER), (0.087, 0.026, 0.17), brass, 0.007)
        box("Spring bracket", (x, -0.19, ROLLER), (0.018, 0.251, 0.071), brass, 0.008)
        roundel("Housing", (x, -0.304, ROLLER), 0.039, 0.022, gold, 0.002).rotation_euler.y = pi / 2
        roundel(
            "Pin", (x + s * 0.022, -0.304, ROLLER), 0.019, 0.025, brass, 0.002
        ).rotation_euler.y = pi / 2
        for z in [ROLLER - 0.065, ROLLER + 0.065]:
            screw(x, -0.082, z, 0.006)
    # Diffuse light transmitted by holland. Compute the broad penumbra in
    # window space so the shadow of the meeting rail stays put as it rolls.
    axes = sh.node("SeparateXYZ")
    sh.set(axes.inputs[0], sh.node("NewGeometry").outputs["Position"])
    rail = sh.math("ABSOLUTE", sh.math("SUBTRACT", axes.outputs[2], 1.762))
    shade = sh.fade(sh.math("MULTIPLY", 4.2, rail))
    bs = sh.tree.nodes["Principled BSDF"]
    sh.set(bs.inputs["Emission Color"], k.lin("#ffdcad"))
    sh.set(bs.inputs["Emission Strength"], sh.math("MULTIPLY_ADD", shade, -0.29, 0.81))
    linen.cycles.emission_sampling = "NONE"

    def fabric(u, v):
        return (
            1.824 * (u - 0.5),
            0.0021 * sin(17 * u + v) * cos(7 * v) + 0.0019 * sin(61 * u + sin(11 * v)) * (1 - v),
            v - 1,
        )

    sheet = surface("Holland", linen, 114, 53, fabric)
    sheet.location = (0, -0.263, ROLLER)
    sheet.scale.z = ROLLER - DOWN
    for x in [-0.907, 0.907]:
        cord("Selvedge", [(x, -0.002, -1), (x, -0.002, 0)], 0.0013, ivory).parent = sheet

    def hem():
        box("Lath", (0, 0, 0), (1.837, 0.023, 0.041), linen, 0.009)
        for h in [-0.013, 0.013]:
            rod((-0.914, -0.011, h), (0.914, -0.011, h), 0.0011, oat)
        for s in [-1, 1]:
            box("End cap", (s * 0.918, 0, 0), (0.018, 0.024, 0.042), brass, 0.004)
        disk((PULL, -0.012, 0), 0.014, 0.009, gold)
        screw(PULL, -0.017, 0)
        ring((PULL, -0.016, -0.019), 0.01, 0.002, brass).rotation_euler.x = pi / 2
        pivot("Lift cord", (PULL, -0.017, -0.026), pull)

    pivot("Blind hem", (0, -0.263, DOWN), hem)
    lamp((0.11, 0.55, 1.36), 55, "#ffcc90", 1.21, (0.11, -0.41, 1.36)).data.use_shadow = False
    lamp((-0.36, 0.54, 2.012), 33, "#ced1ff", 1.24, (-0.36, -0.41, 2.012)).data.use_shadow = False
    lamp((-0.71, -1.561, 2.005), 34, "#ffbc88", 1.36, (0.12, -0.114, 1.95))
    lamp((0.97, -0.71, 2.65), 13, "#ffbe94", 0.58, (0.91, -0.11, 2.38))


def armchair():
    velvet = g.pile("oxblood", False)
    piping = texture("#ca6550", 76, 0.56, pile=0.18)
    for s in [-1, 1]:
        for t in [-1, 1]:
            leg = lathe(
                "Club foot",
                (0.35 * s, 0.297 * t, 0),
                [
                    (0.017, 0),
                    (0.026, 0.009),
                    (0.023, 0.038),
                    (0.016, 0.049),
                    (0.023, 0.104),
                    (0.041, 0.176),
                    (0.039, 0.214),
                ],
                walnut,
            )
            leg.rotation_euler.y = -0.176 * s
    box("Webbing", (0, 0, 0.257), (0.896, 0.774, 0.203), velvet, 0.081)

    def back(u, v):
        a = 4 * u
        b = 3 * v + 0.25
        s = 2 * u - 1
        z = 0.365 + 0.836 * v - 0.082 * s**4 * v**8
        return (
            0.459 * s * (0.91 + 0.09 * v),
            0.229 - 0.095 * s * s + 0.091 * v - 0.037 * g.tuft(a, b),
            z,
        )

    surface("Buttoned cushion", velvet, 181, 140, back, thickness=0.012)
    box("Backrest", (0, 0.382, 0.809), (0.811, 0.152, 0.741), velvet, 0.068).modifiers[0].segments = 8
    for j in range(1, 6):
        for i in range(1, 8):
            if (i + j) % 2:
                continue
            x, y, z = back(i / 8, (j * 0.5 - 0.25) / 3)
            ball("Button", (x, y - 0.021, z), (0.02, 0.012, 0.02), velvet)
    cord("Crest", [back(i / 150, 1) for i in range(151)], 0.007, piping)
    box("Cushion", (0, -0.071, 0.433), (0.667, 0.663, 0.191), velvet, 0.089).modifiers[
        0
    ].segments = 12

    def sq(t):
        return (1 if t > 0 else -1) * abs(t) ** 0.254

    for z in [0.375, 0.492]:
        cord(
            "Piping",
            [
                (0.324 * sq(cos(i * tau / 164)), -0.071 + 0.32 * sq(sin(i * tau / 164)), z)
                for i in range(164)
            ],
            0.004,
            piping,
            True,
        )
    for s in [-1, 1]:
        box("Arm pad", (s * 0.386, -0.022, 0.511), (0.192, 0.779, 0.442), velvet, 0.084).modifiers[
            0
        ].segments = 10
        bolster = lathe(
            "Rolled arm",
            (s * 0.4, 0.321, 0.699),
            [
                (0, 0),
                (0.101, 0),
                (0.111, 0.247),
                (0.115, 0.608),
                (0.126, 0.719),
                (0.114, 0.758),
                (0.086, 0.77),
                (0, 0.784),
            ],
            velvet,
            84,
        )
        bolster.rotation_euler.x = pi / 2
        ring((s * 0.4, -0.434, 0.699), 0.115, 0.006, piping).rotation_euler.x = pi / 2
        for j in range(17):
            a = tau * j / 17
            disk((s * 0.4 + 0.094 * cos(a), -0.443, 0.699 + 0.094 * sin(a)), 0.005, 0.005, brass)
        for z in (0.252, 0.31, 0.369, 0.43, 0.49):
            disk((s * 0.4, -0.412, z), 0.005, 0.005, brass)


def standard():
    lathe(
        "Standard",
        (0, 0, 0),
        [
            (0, 0),
            (0.19, 0),
            (0.191, 0.021),
            (0.162, 0.035),
            (0.093, 0.05),
            (0.051, 0.09),
            (0.035, 0.115),
            (0.019, 0.472),
            (0.014, 1.147),
            (0.034, 1.174),
            (0.037, 1.229),
            (0.021, 1.253),
            (0.021, 1.539),
        ],
        brass,
        64,
    )
    for z, r in [
        (0.033, 0.166),
        (0.113, 0.038),
        (0.446, 0.021),
        (1.14, 0.023),
        (1.194, 0.038),
        (1.264, 0.024),
    ]:
        ring((0, 0, z), r, 0.005, gold)
    shade = paint("#ffbf78", 0.63, glow=2.12)

    def pleat(u, v):
        a = tau * u
        r = 0.284 - 0.139 * v + 0.0074 * cos(83 * a)
        return r * cos(a), r * sin(a), 1.276 + 0.305 * v

    surface("Silk shade", shade, 498, 8, pleat, True, 0.002)
    for z, r in [(1.276, 0.286), (1.581, 0.147)]:
        ring((0, 0, z), r, 0.007, brass)
    rod((0, 0, 1.39), (0, 0, 1.609), 0.006, gold)
    ball("Drop", (0, 0, 1.611), (0.018, 0.018, 0.033), brass)
    for i in range(3):
        rod((0, 0, 1.565), (0.146 * sin(i * tau / 3), 0.146 * cos(i * tau / 3), 1.581), 0.003, brass)
    for j in range(45):
        ball("Pull chain", (-0.061, -0.072, 1.35 - j * 0.005), (0.003,) * 3, brass)
    lamp((0, 0, 1.171), 43, "#ffaf61", 0.22)
    lamp((0, 0, 1.652), 46, "#ffb26c", 0.24)


TV = (0.234, 3.562, -0.011)


def television():
    from gr_props import television as cabinet

    start = len(g.current.objects)
    tv = pivot("The wireless", TV, cabinet, pi - 0.065)
    tv.scale = (1.35,) * 3
    for ob in list(g.current.objects)[start:]:
        if ob.name.startswith("Phosphor"):
            ob.active_material = paint("#c6dcff", 0.28, 0, 3.47)
            ob.active_material.node_tree.nodes["Principled BSDF"].inputs[0].default_value = k.lin(
                "#26375c"
            )
        if ob.name.startswith("Mains"):
            ob.hide_render = True

    def console():
        m = g.walnut_veneer()
        box("Console", (0, 0, 0.954), (0.883, 0.545, 0.082), m, 0.022)
        box("Cabinet", (0, 0, 0.809), (0.829, 0.487, 0.255), m, 0.017)
        for x in [-0.202, 0.202]:
            box("Grille", (x, -0.248, 0.816), (0.37, 0.022, 0.177), oat, 0.006)
            face_frame(x, -0.262, 0.816, 0.376, 0.194, 0.012, brass)
            for j in range(22):
                box(
                    "Reed",
                    (x + 0.016 * (j - 10.5), -0.263, 0.816),
                    (0.007, 0.009, 0.173),
                    walnut,
                    0.003,
                )
        for s in [-1, 1]:
            for t in [-1, 1]:
                p = (s * 0.395, t * 0.239, 0.267)
                rod(p, (s * 0.33, t * 0.177, 0.705), 0.016, walnut, "Splayed leg", 0.034)
                rod(p, (s * 0.385, t * 0.228, 0.337), 0.017, brass, "Shoe", 0.02)

    pivot("Console table", (TV[0], TV[1], 0), console, -0.065)
    cord(
        "Flex",
        rounded_path(
            [
                (0.126, 3.733, 1.067),
                (0.147, 3.942, 0.986),
                (0.113, 3.993, 0.312),
                (0.119, 4.438, 0.316),
            ],
            0.113,
        ),
        0.005,
        coal,
    )
    lamp((0.198, 3.252, 1.208), 9, "#a0c0ff", 0.381, (0, 2.4, 0.81))


def apartment():
    from gr_street import brickwork

    soot = brickwork("#452836", 2.74, 3.6)
    stone = texture("#766273", 41, 0.79, depth=0.00145)
    for x, y, z, w, h in [
        (0, 2.49, -1.182, 8, 3.66),
        (0, 2.49, 4.678, 8, 4.66),
        (-2.491, 2.49, 1.496, 2.984, 1.708),
        (2.491, 2.49, 1.496, 2.984, 1.708),
    ]:
        box("Sooty brick", (x, y, z), (w, 0.28, h), soot, 0.005)
    for s in [-1, 1]:
        box("Airshaft return", (2.791 * s, 1.33, 2.168), (2.59, 0.16, 8), soot, 0.002, pi / 2)
        rod((1.423 * s, 2.193, -2.31), (1.423 * s, 2.193, 6.91), 0.06, steel)
        for j in range(8):
            roundel("Joint", (1.423 * s, 2.193, -0.868 + j * 0.936), 0.072, 0.109, coal, 0.008)
    for z, w, h in [(0.626, 2.31, 0.143), (0.549, 2.16, 0.065), (2.393, 2.235, 0.129)]:
        box("Weathered stone", (0, 2.341, z), (w, 0.498, h), stone, 0.009)
    frame = texture("#906457", 48, 0.617, (5, 5, 1))
    face_frame(0, 2.431, 1.52, 1.962, 1.655, 0.104, frame, 0.162)
    face_frame(0, 2.419, 1.52, 1.84, 1.551, 0.042, walnut, 0.092)
    box("Transom", (0, 2.459, 1.961), (1.826, 0.121, 0.057), frame, 0.008)
    for x in [-0.51, 0, 0.51]:
        box("Light", (x, 2.459, 2.117), (0.037, 0.097, 0.284), frame, 0.005)
    box("Old glass", (0, 2.475, 1.519), (1.824, 0.002, 1.55), glazing())
    for s in [-1, 1]:

        def curtain(u, v):
            a = 48 * u + sin(17 * u) + 0.56 * sin(6 * v + u)
            return (
                s * (0.754 + 0.53 * u + 0.14 * sin(3.93 * v)),
                2.799 + 0.047 * sin(a) + 0.009 * sin(a * 2 + v),
                0.558 + 1.959 * v + 0.016 * cos(23 * u) * (1 - v),
            )

        surface("Curtain", g.pile("plum", True), 108, 46, curtain, thickness=0.003)
    paper = texture("#bc7b59", 46, 0.69)
    box("Papered wall", (0, 4.529, 1.872), (5.28, 0.083, 3.281), paper)
    # Flocked scallops in alternating courses.
    flock = texture("#8b4849", 118, 0.83, pile=0.14)
    for i in range(19):
        for j in range(12):
            x = (j - 5.5) * 0.344 + 0.172 * (i % 2)
            z = 0.408 + i * 0.148
            for w in [0.075, 0.111, 0.146]:
                cord(
                    "Damask arch",
                    [
                        (x + w * cos(t * pi / 26), 4.481, z + 0.963 * w * sin(t * pi / 26))
                        for t in range(27)
                    ],
                    0.0035,
                    flock,
                )
    box("Skirt", (0, 4.445, 0.412), (5.28, 0.082, 0.286), walnut, 0.008)
    box("Floor", (0, 3.728, 0.217), (5.21, 2.44, 0.1), walnut, 0.003)
    box("Rug", (0, 3.557, 0.274), (2.668, 1.713, 0.014), leather, 0.004)
    for s in [-1, 1]:
        box("Return", (s * 2.53, 3.57, 1.836), (0.131, 2.177, 3.2), paper)
    pivot("Easy chair", (-0.817, 3.732, 0.277), armchair, 0.113)
    pivot("Standard lamp", (0.867, 3.89, 0.267), standard)
    television()
    lamp((-0.52, 2.86, 2.561), 111, "#ffce96", 1.359, (0, 3.718, 1.21))
    lamp((0.39, 2.86, 1.57), 24, "#ffc288", 1.43, (0.21, 3.716, 1.36))
    lamp((-1.034, 1.16, 3.741), 173, "#8a96ff", 2.245, (0, 2.411, 1.73))
    lamp((1.071, 1.361, 0.298), 67, "#b2b7ff", 1.528, (0, 2.413, 1.52))
