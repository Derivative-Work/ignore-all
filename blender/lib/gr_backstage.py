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
    red = coachpaint()
    horizontal = coachpaint(True)
    pooled = texture("#530f1a", 87, 0.244)
    box("Solid core", (0, -0.008, 1.102), (1.122, 0.061, 2.182), red, 0.005)
    for s in (-1, 1):
        box(
            "Stile",
            (0.494 * s, -0.051, 1.102),
            (0.133, 0.028, 2.18),
            worn_stile() if s < 0 else red,
            0.003,
        )
    for a, b in ((0.012, 0.35), (0.866, 1.113), (1.424, 1.69), (2.052, 2.192)):
        box("Rail", (0, -0.051, (a + b) / 2), (0.856, 0.028, b - a), horizontal, 0.003)
    for a, b in ((0.35, 0.866), (1.113, 1.424), (1.69, 2.052)):
        h, z = b - a, (a + b) / 2
        box("Muntin", (0, -0.051, z), (0.082, 0.028, h), red, 0.002)
        for x in [-0.234, 0.234]:
            field_panel(x, z, h, True, red, pooled)
    for x in [-0.231, 0.231]:
        for z, h in [(0.573, 0.686), (1.287, 0.43), (1.843, 0.435)]:
            # Keep the planted moulding at its original outer dimensions.
            face_frame(x, 0.037, z, 0.404, h, 0.017, red)
            face_frame(x, 0.026, z, 0.404, h, 0.014, pooled, 0.012)
            field_panel(x, z, h, False, red, pooled)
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
        shoe_brass(),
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

    varnish_runs(red)
    kick_marks()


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
    for x in [-0.623, 0.638, -0.69, 0.686]:
        for i in range(31):
            z = R.choice([0.317, 0.435, 0.527]) + U(-0.03, 0.03)
            chip(
                x + U(-0.009, 0.009),
                -0.065 if abs(x) < 0.67 else -0.058,
                z,
                U(0.004, 0.016),
                U(0.001, 0.006),
                R.choice([oat, walnut, dust]),
            )
    # Flush landing and 9 mm rise with continuous tapered approach.
    g.mesh(
        "Bevelled threshold",
        (0, 0, 0),
        texture("#ecad58", 32, 0.326, (4, 1, 1), 0.00018, 0.62),
        [
            (x, y, z)
            for x in [-0.564, 0.564]
            for y, z in [(-0.25, 0), (-0.127, 0.009), (0.14, 0.009), (0.25, 0)]
        ],
        [(i, i + 4, i + 5, i + 1) for i in range(3)],
    )
    for i in range(8):
        rod(
            (-0.556, -0.228 + i * 0.012, 0.0018 + 0.00088 * i),
            (0.556, -0.228 + i * 0.012, 0.0018 + 0.00088 * i),
            0.00094,
            gold,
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
    enamel = texture("#b31c1d", 83, 0.322, metal=0.4)
    galvanised = texture("#989297", 111, 0.413, metal=0.77)
    p = Patina(enamel)
    l = p.l
    edge_wear = l("MAXIMUM", p.band(p.z, 0.319, 0.02), p.band(p.z, 0.108, 0.008))
    chips = l("MULTIPLY_ADD", edge_wear, 0.246, p.noise(87))
    p.tint("#593832", p.mask(chips, 0.738, 63))
    p.tint("#beb1a1", p.mask(chips, 0.779, 49))
    p.relief(chips, 0.00071)
    p.set(p.bs.inputs["Coat Weight"], 0.249)

    def metal(a, h):
        r = 0.12 + 0.137 * h
        if h < 0.094:
            r *= max(0, sin(h / 0.094 * pi / 2)) ** 0.44
        for centre, h0, width, depth in [
            (-1.02, 0.176, 0.052, 0.013),
            (-1.951, 0.248, 0.042, 0.008),
            (-0.61, 0.318, 0.021, 0.0027),
            (-2.402, 0.124, 0.019, 0.007),
        ]:
            r -= depth * exp(
                -((sin((a - centre) * 0.5) * 0.292 / width) ** 2 + ((h - h0) / width) ** 2)
            )
        r += 0.0016 * sin(7 * a + 0.8 * h) * min(1, h * 11)
        return (r * cos(a), r * sin(a), h + 0.0012 * sin(3 * a) * h / 0.32)

    pail = surface(
        "Galvanised fire pail", enamel, 156, 72, lambda u, v: metal(tau * u, 0.32 * v), True, 0.0024
    )
    pail.location = (x, y, z)
    for h, r, m in [
        (0.32, 0.0066, enamel),
        (0.315, 0.002, galvanised),
        (0.284, 0.0033, enamel),
        (0.109, 0.0043, enamel),
    ]:
        cord("Rolled edge", [metal(i * tau / 165, h) for i in range(165)], r, m, True).parent = pail
    cord("Fold", [metal(-1.059, 0.047 + 0.003 * i) for i in range(91)], 0.0023, enamel).parent = pail
    for i in range(8):
        ball(
            "Rivet", metal(-1.1, 0.065 + i * 0.034), (0.0038,) * 3, brass if i == 5 else enamel
        ).parent = pail
    sand = texture("#e2af69", 449, 0.932, depth=0.0027)
    surface(
        "Fire sand",
        sand,
        108,
        40,
        lambda u, v: (
            0.157 * v * cos(tau * u),
            0.157 * v * sin(tau * u),
            0.282 + 0.016 * (1 - v**1.52) + 0.005 * sin(tau * u * 3 + 7 * v) * v,
        ),
        True,
    ).parent = pail
    for i in range(38):
        a = U(-pi, pi)
        cord(
            "Worn lip",
            [metal(a + t * 0.0018, 0.3255) for t in range(R.randint(4, 47))],
            U(0.00052, 0.00163),
            galvanised,
        ).parent = pail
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
    for side in [-1, 1]:
        screw(x + 0.032 * side, -0.039, 0.931)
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
    for i, (x, c, kind, d, angle) in enumerate(
        [
            (-0.685, "#73402b", "bag", 1.266, 1.195),
            (-0.518, "#773b52", "coat", 0.917, 1.274),
            (-0.354, "#e0b894", "gown", 1.351, 1.225),
            (-0.201, "#30243a", "coat", 0.801, 1.263),
            (-0.069, "#ab8468", "bag", 1.15, 1.287),
            (0.131, "#98192e", "gown", 1.398, 1.177),
            (0.321, "#654044", "bag", 1.33, 1.158),
            (0.576, "#24213e", "coat", 0.926, 0.927),
        ]
    ):
        pivot("Wardrobe", (x, 0, 0), lambda: costume(c, kind, d, angle), angle)
    lamp((0.78, -0.692, 2.184), 23, "#ffe2bc", 0.742, (0.28, 0, 1.176), True)


def fit_wardrobe(rack):
    """Hang the eight looks clear of each other and the two end posts."""
    outfits = sorted(
        (o for o in rack.children if o.name.startswith("Wardrobe")), key=lambda o: o.location.x
    )
    for outfit, x in zip(outfits, (-0.658, -0.486, -0.313, -0.14, 0.035, 0.21, 0.388, 0.584)):
        outfit.location.x = x
        outfit.delta_scale.y = 0.8
        # Bend the steel round the 36 mm bar in rack space. Compression of
        # the hanging fabric mustn't also draw the neck through the bar.
        angle = outfit.rotation_euler.z
        for o in outfit.children:
            kind = o.name.split(".")[0]
            if kind not in ("Crook", "Hook"):
                continue
            knots = o.data.splines[0].points
            for i, knot in enumerate(knots):
                if kind == "Crook":
                    u = max(0, (i - 1) / (len(knots) - 2))
                    y = 0.028 * (3 - 2 * u) * u * u
                    z = 1.698 + 0.062 * u if i else 1.631
                else:
                    a = pi * 1.15 * i / (len(knots) - 1)
                    y, z = 0.028 * cos(a), 1.76 + 0.02186 * sin(a)
                knot.co = (sin(angle) * y, cos(angle) * y / outfit.delta_scale.y, z, 1)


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
    bricks = Courses()
    for x1, x2 in [(-6, -0.565), (0.565, 3.29), (4.51, 6.98), (-0.565, 0.565), (3.29, 4.51)]:
        lo = 2.2 if x2 - x1 < 1.3 else 0
        bricks.wall(x1, x2, lo, 3.36, -0.007)
        # Carry the original rear reveal all the way back to y=.166.
        # It defines the holdout silhouette at the far jamb in shot 18.
        box("Backing", ((x1 + x2) / 2, 0.124, (lo + 3.36) / 2), (x2 - x1, 0.084, 3.36 - lo), mortar)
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
    bricks.finish()
    old_fixings()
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
    lamp((-0.64, -1.246, 0.422), 18, "#ffd396", 0.877, (-0.14, 0, 0.08))
    lamp((0.911, -1.89, 1.85), 17, "#f5d6be", 0.894, (0.35, 0, 1.4), True)
    lamp((-0.37, -1.63, 2.754), 119, "#ffdfc1", 1.37, (0, 0, 1.26))
    lamp((0.47, -2.084, 1.47), 44, "#ffddbd", 1.35, (0, 0, 1.38))
    lamp((-1.725, -0.725, 0.92), 3.5, "#ffe6bf", 0.287, (-1.24, -0.18, 0.505), True)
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
    fit_wardrobe(pivot("Rack", (-3.4, -0.351, 0), rail, 0.021))
    backstage_tools()
    for i in range(197):
        x = U(-5.8, 6.73) if i % 2 else R.gauss(0, 0.405)
        y = -1.14 + R.choice([-1, 1]) * R.choice([0.447, 0.503]) if i % 2 else -0.64
        # Mat the high loops beneath the door, preserving the random draw
        # order and the untouched nap outside the swept arc.
        pressed = (x - HINGE[0]) ** 2 + (y - HINGE[1]) ** 2 < 1.18**2
        cord(
            "Pulled yarn",
            [
                (x, y, 0.009),
                (x + 0.005, y + U(-0.009, 0.009), U(0.0092, 0.0099) if pressed else U(0.01, 0.013)),
                (x + U(0.007, 0.024), y - U(-0.002, 0.018), 0.008),
            ],
            U(0.00025, 0.00084),
            R.choice([oat, shell, dust]),
        )


VANITY = (4.76, 4.42, 0)
SASH = (6.89, 2.36, 0)
CENTRE = 1.51
TOP = 0.794


def wax(number, drawn=False):
    m = paint("#c11728", 0.372)
    sh = Shader(m)
    bs = sh.tree.nodes["Principled BSDF"]
    master = "drag" if drawn else "rouge"
    tex = sh.node("TexImage", image=bpy.data.images.load(str(LIB.with_name(f"{master}{number}.png"))))
    tex.image.pack()
    plane = sh.node("SeparateXYZ")
    sh.set(plane.inputs[0], sh.node("TexCoord").outputs["Object"])
    xy = sh.node("CombineXYZ")
    for i, j in enumerate((0, 2)):
        sh.set(xy.inputs[i], sh.math("MULTIPLY_ADD", plane.outputs[j], 1 / (2.34, 1.04)[i], 0.5))
    sh.set(tex.inputs[0], xy.outputs[0])
    sh.set(bs.inputs[0], tex.outputs[0])
    sh.set(bs.inputs["Coat Weight"], 0.274)
    sh.set(bs.inputs["Coat Roughness"], 0.213)
    pressure = tex.outputs["Alpha"]
    relief = sh.node("Bump")
    sh.set(relief.inputs["Height"], pressure)
    sh.set(relief.inputs["Distance"], 0.00019)
    sh.set(relief.inputs["Strength"], 0.62)
    sh.set(bs.inputs["Normal"], relief.outputs[0])
    sh.set(bs.inputs["Coat Normal"], relief.outputs[0])
    sh.set(bs.inputs["Roughness"], sh.math("MULTIPLY_ADD", pressure, -0.218, 0.504))
    mix = sh.node("MixShader")
    sh.set(mix.inputs[0], pressure)
    sh.set(mix.inputs[1], sh.node("BsdfTransparent").outputs[0])
    sh.set(mix.inputs[2], bs.outputs[0])
    sh.set(sh.tree.nodes["Material Output"].inputs[0], mix.outputs[0])
    # Pigment on the front face. Glossy rays from the silver see its reverse.
    o = wax_surface(tex.image, number, m)
    o.visible_shadow = False
    o.hide_render = number == 34
    if drawn:
        # Only part of a ridge is actually in contact with the glass.
        # Retain the real reflection but lighten its dark reverse.
        back = sh.node("NewGeometry").outputs["Backfacing"]
        area = sh.math("MULTIPLY_ADD", back, -0.45, 1)
        sh.set(mix.inputs[0], sh.math("MULTIPLY", pressure, area))
        sh.set(bs.inputs["Coat Weight"], 0.18)
        sh.set(bs.inputs["Coat Roughness"], 0.31)
        sh.set(bs.inputs["Specular IOR Level"], 0.33)
        sh.set(relief.inputs["Distance"], 0.00014)
    return o


def replace_deposit(number):
    # Keep the appended object's transform, visibility and light linking.
    # Replace only its deposit, leaving the cached library and its other
    # mirror views alone.
    old = bpy.data.objects[f"Rouge {number}"]
    previous = g.current
    try:
        g.current = old.users_collection[0]
        deposit = wax(number, drawn=True)
        old.data = deposit.data
        bpy.data.objects.remove(deposit, do_unlink=True)
    finally:
        g.current = previous


def mirror():
    box("Backboard", (0, 0.045, CENTRE), (2.599, 0.061, 1.301), shell, 0.012)
    silver = texture("#fbf4eb", 151, 0.026, (1, 1, 1), 0.000002, 1)
    for e, a in zip(silver.node_tree.nodes["Color Ramp"].color_ramp.elements, [0.976, 1.015]):
        e.color = (*[v * a for v in k.lin("#fbf4eb")[:3]], 1)
    # Ground glass with a shallow facet, eased at each end of the cut.
    rings = [(0.012, 0.005), (0.011, 0.00509), (0.0018, 0.0071), (0.0005, 0.00761), (0, 0.0083)]
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    points = [(sx * (1.17 - r), y, sz * (0.52 - r)) for r, y in rings for sx, sz in corners]
    faces = [(0, 1, 2, 3)]
    for i in range(0, len(points) - 4, 4):
        for j in range(4):
            a, b = i + j, i + (j + 1) % 4
            faces.append((a, a + 4, b + 4, b))
    pane = g.mesh("Silvered glass", (0, 0, CENTRE), silver, points, faces)
    # The arris scatters light along the inside of the bevel.
    pane.data.materials.append(paint("#f4e1cd", 0.25, 0.57, 1.73))
    for facet in pane.data.polygons[1:5]:
        facet.material_index = 1
    # The backing shows through pinholes in the silver. Its diffuse fill
    # represents daylight scattered inside the glass, even under the lip.
    backing = texture("#9d8670", 26, 0.92, (1, 2, 13))
    p = Patina(backing)
    p.tint("#76554a", p.mask(p.noise(17, (1, 1, 18)), 0.44, 4))
    p.set(p.bs.inputs["Emission Color"], p.base.links[0].from_socket)
    p.set(p.bs.inputs["Emission Strength"], 4.1)
    backing.cycles.emission_sampling = "NONE"
    box("Silver backing", (0, 0.013, CENTRE), (2.34, 0.002, 1.04), backing)
    tarnish = [paint(c, 0.58, 0.18) for c in ["#ad9c91", "#c9bcae", "#897669"]]
    for j in range(405):
        x, z = U(-1.165, 1.165), U(-0.51, 0.51)
        d = 0.004 + R.expovariate(94)
        if R.random() < 0.64:
            z = R.choice([-1, 1]) * (0.52 - d)
        else:
            x = R.choice([-1, 1]) * (1.17 - d)
        if x > 0.65 and z < -0.18:
            continue
        chip(x, 0.00489, CENTRE + z, U(0.0003, 0.0018), U(0.0002, 0.0013), R.choice(tarnish))
    foxing(silver)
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
    for m in bulbs:
        p = Patina(m)
        p.relief(p.noise(419), 0.000059, 0.3)
        p.tint("#ab8869", p.mask(p.noise(181), 0.653, 4))
    for i, m in enumerate(bulbs[1:]):
        sh = Shader(m)
        edge_colour = sh.node("ValToRGB")
        sh.set(edge_colour.inputs[0], sh.node("LayerWeight").outputs["Facing"])
        for e, c, pos in zip(edge_colour.color_ramp.elements, ["#ffeed7", "#ffae66"], [0.08, 0.66]):
            e.color = k.lin(c)
            e.position = pos
        sh.set(sh.tree.nodes["Principled BSDF"].inputs["Emission Color"], edge_colour.outputs[0])
        bs = sh.tree.nodes["Principled BSDF"]
        sh.set(
            bs.inputs["Emission Strength"],
            sh.math(
                "MULTIPLY",
                bs.inputs["Emission Strength"].default_value,
                sh.math("MULTIPLY_ADD", Patina(m).noise(172), -0.148, 1.059),
            ),
        )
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
            "Opal globe",
            (x, -0.086, z),
            shape,
            bulbs[0 if j in (7, 32) else 1 if j in (20, 2, 27) else 2],
            72,
        )
        globe.rotation_euler.x = pi / 2
        if j not in (7, 32):
            lamp((x, -0.104, z), 0.43 if j not in (20, 2, 27) else 0.19, "#ffb469", 0.059, shine=True)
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
    # The varnish wears through first at the wrists, then over the rolled edge.
    for top in (False, True):
        wood = texture("#713528" if top else "#5c2d1e", 7.61, 0.447, (1, 18, 15), 0.00018)
        p = Patina(wood)
        l = p.l
        grain = p.noise(41, (1, 9, 6))
        wear = l("MAXIMUM", p.band(p.x, 0.387, 0.51), p.band(p.x, -0.411, 0.621))
        front = p.band(p.y, -0.331 if top else -0.343, 0.133 if top else 0.039)
        if not top:
            front = l("MULTIPLY", front, p.band(p.z, 0.021, 0.037))
        patches = l(
            "ADD",
            l("MULTIPLY", wear, front),
            l("MULTIPLY_ADD", p.noise(17, (0.64, 2.1, 2.3)), 0.78, -0.386),
        )
        p.tint("#b4734a", p.mask(patches, 0.111, 1.39))
        p.tint("#d9ab75", p.mask(l("ADD", patches, grain), 1.211, 1.74))
        p.relief(grain, 0.00031)
        if top:
            box("Worn walnut", (0, -0.302, 0.787), (2.709, 0.66, 0.014), wood, 0.006)
            residue(wood)
        else:
            box("Carcase", (0, -0.302, 0.751), (2.754, 0.682, 0.069), wood, 0.023)
    box("Inlaid lip", (0, -0.302, 0.778), (2.738, 0.674, 0.006), brass, 0.002)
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


RAIL = (1.064, -0.764, 0.749)


def towel_rail():
    x, y, z = RAIL
    rod((x - 0.233, y, z), (x + 0.233, y, z), 0.011, brass, "Towel bar")
    for side in (-1, 1):
        xx = x + 0.223 * side
        disk((xx, -0.646, z), 0.024, 0.007, brass, 0.002)
        disk((xx, -0.652, z), 0.016, 0.006, gold, 0.002)
        rod((xx, -0.655, z), (xx, y, z), 0.009, brass, top=0.007)
        ball("Rail elbow", (xx, y, z), (0.016,) * 3, brass)
        for r, b, dx in [(0.0114, 0.0016, 0.02), (0.0111, 0.001, 0.025)]:
            ring((xx - dx * side, y, z), r, b, gold).rotation_euler.y = pi / 2


def towel():
    # One continuous bath loop weave. The two hems are at different
    # heights. The damp pile is flattened in the border and on the bar.
    cotton = texture("#f4e6d7", 367, 0.92, (1.7, 1, 1.1), 0.0018, pile=0.38)
    p = Patina(cotton)
    nap = p.noise(432, (1.47, 1, 1))
    p.tint("#ae9383", p.mask(nap, 0.53, 2.3))
    p.relief(nap, 0.0018, 0.89)
    band = texture("#952436", 193, 0.76, depth=0.00022, pile=0.13)
    hem = texture("#e4cdb6", 220, 0.83, depth=0.00026, pile=0.18)
    for mat in (hem, band):
        g.weave(mat, 0.0018, 0.00046)
    # Crosswise rows every 2 mm with a finer sampling around the turn.
    n, front, arc, back = 180, 180, 40, 217
    h = front + arc + back

    def cloth(u, j, extra=0):
        a = pi * min(1, max(0, (j - front) / arc))
        rear = j > front + arc
        t = max(0, front - j, j - front - arc)
        f = t / (back if rear else front)
        inset = min(j, h - j)
        # Two deep pleats pull in towards the middle as the ends hang.
        phase = u + 0.024 * f * sin(4 * u + 3 * f) + 0.023 * rear * f
        valley = exp(-(((phase - 0.285) / 0.073) ** 2))
        crest = exp(-(((phase - 0.634) / 0.11) ** 2))
        fold = (
            0.019 * valley
            - 0.018 * crest
            + 0.009 * sin(17 * phase + 2.6 * f)
            + 0.0045 * sin(32 * u + 1.39 * f)
        )
        drop = t * 0.002 + f * ((u - 0.53) * (-0.015 if rear else 0.022) + 0.0013 * cos(6 * phase))
        fold *= (1 - exp(-f * 5)) * (0.64 if rear else 1) * (1 - 0.34 * f**3)
        lift = 0.0016 * (1 + cos(19 * u + 0.74)) * exp(-(((u - 0.27) / 0.32) ** 2))
        r = 0.0141 + lift + extra
        if inset <= 6:
            r += 0.001
        elif 14 <= inset <= 31:
            r -= 0.00082
        x = (u - 0.5) * (0.371 - 0.037 * f) + 0.007 * f - 0.006 * f * sin(4 * phase + 2 * f)
        y = -(r + f * 0.006) * cos(a) + fold
        z = r * sin(a) - drop
        return x, y, z

    obj = surface("Cotton terry", cotton, n, h, lambda u, v: cloth(u, v * h), thickness=0.005)
    obj.modifiers["Backing"].offset = 0
    obj.data.materials.append(hem)
    obj.data.materials.append(band)
    for face in obj.data.polygons:
        j, i = divmod(face.index, n)
        end = min(j, h - 1 - j)
        if min(i, n - 1 - i) < 2 or end < 6:
            face.material_index = 1
        elif 14 <= end < 31:
            face.material_index = 2 if 18 <= end < 27 or end in (15, 29) else 1
    for j in (1, 5, 14, 31, h - 31, h - 14, h - 5, h - 1):
        cord("Hem stitching", [cloth(i / n, j, 0.00245) for i in range(n + 1)], 0.00058, hem)
    for u in (0, 1):
        cord("Bound selvedge", [cloth(u, j) for j in range(h + 1)], 0.00262, hem)
    # Loose loops of yarn stand proud of the nap, particularly at the
    # edges. Batch the fibres into one curve to keep the scene light.
    rng = Random(g.seed)
    loops = bpy.data.curves.new("Pile loops", "CURVE")
    loops.dimensions = "3D"
    loops.bevel_depth = 0.00022
    loops.bevel_resolution = 0
    loops.materials.append(cotton)
    for i in range(6400):
        u = rng.uniform(0.015, 0.985)
        j = rng.uniform(6, front + arc)
        if 13 < j < 32:
            continue
        height = rng.uniform(0.003, 0.0041)
        curl = rng.uniform(-0.003, 0.003)
        line = loops.splines.new("POLY")
        line.points.add(4)
        for idx, point in enumerate(line.points):
            a = idx * pi / 4
            point.co = (
                *cloth(
                    u + curl * sin(a) + 0.0014 * cos(a),
                    j + 0.37 * cos(a),
                    0.002 + (height - 0.002) * sin(a),
                ),
                1,
            )
    g.attach(bpy.data.objects.new("Uncut pile", loops))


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
            0.00051,
            dust,
        )

    # Lay adjacent ribbons of hair on a common cap. Offset their waves,
    # width, and terminal curl separately, leaving the forehead of the block clear.
    hair = texture("#381c19", 187, 0.618, depth=0.000081)
    rand = np.random.default_rng(g.seed)

    def locks(a, t, fuzz=0):
        s, c = np.sin, np.cos
        theta = a + pi / 2
        sides = np.clip((0.957 - c(theta + 0.145)) * 2.44, 0, 1)
        length = 1.18 + 1.374 * sides + 0.102 * s(7 * a) + 0.135 * c(3 * a)
        b = t * length
        phase = 5.85 * b + 0.824 * c(3 * a) + 1.34 * s(4 * t + a)
        groove = c(23 * a + 1.17 * c(5 * a) + 0.623 * s(b * 5))
        wave = s(phase) + 0.276 * s(2 * phase + 1.33)
        sweep = 0.313 * s(3.09 * b + 0.278 * c(6 * a)) + 0.123 * s(1.379 * b + 0.57)
        bend = a + sweep + 0.135 * s(7.92 * b + 1.61 * a) * t + 0.04 * s(15 * a + 4 * b)
        lift = 0.017 * wave + 0.0071 * groove + 0.004 * s(37 * a + 1.17 * b)
        r = (0.116 + lift + fuzz) * s(b) + 0.043 * sides * t**2 + 0.008 * s(a * 13 + 3) * t**4
        r += 0.021 * s(8 * t - 0.235 + 0.608 * c(4 * a)) * t**5
        z = 0.361 + 0.129 * c(b) - 0.053 * t * sides + 0.012 * c(7 * a) * t * t + 0.715 * lift * s(b)
        z += 0.014 * s(11 * t + 4 * a) * t**3 + fuzz * c(b)
        return (0.037 * (1 - t) ** 3 + r * c(bend), 1.118 * r * s(bend), z)

    # A dark foundation only under the roots. The tips and wisps have
    # silhouettes entirely made of strands.
    surface(
        "Hair net", hair, 273, 85, lambda u, v: locks(u * tau, v * 0.884, -0.0057), True, -0.002
    ).location = p
    for col, n in [
        ("#4c221c", 6900),
        ("#682c1b", 5300),
        ("#9d4926", 3070),
        ("#37171a", 6120),
        ("#ae6739", 383),
    ]:
        loose = n < 500
        angle = rand.uniform(0, tau, (n, 1))
        length = rand.uniform(0.919, 1.064 if not loose else 1.135, (n, 1))
        t = np.linspace(0, 1, 61)[None, :] * length
        phase = rand.uniform(0, tau, (n, 1))
        distance = rand.uniform(-0.002, 0.007 if not loose else 0.021, (n, 1))
        bristle = np.sin(phase + 18 * t + angle) * (0.022 if loose else 0.0046)
        drift = rand.normal(size=(n, 1)) * t**3 * (0.061 if loose else 0.009)
        xyz = locks(angle + drift + bristle, t, distance + bristle * 0.33)
        data = bpy.data.hair_curves.new("Finger waves")
        data.add_curves([61] * n)
        data.attributes["position"].data.foreach_set("vector", np.stack(xyz, -1).astype("f").ravel())
        radius = data.attributes.new("radius", "FLOAT", "POINT")
        radius.data.foreach_set(
            "value",
            np.tile(np.linspace(0.000175 if not loose else 0.000106, 0.000043, 61, dtype="f"), n),
        )
        strand = paint(col, 0.391)
        bs = strand.node_tree.nodes["Principled BSDF"]
        bs.inputs["Sheen Weight"].default_value = 0.213
        data.materials.append(strand)
        g.attach(bpy.data.objects.new("Auburn marcel", data)).location = p
    lamp(
        (-1.439, -0.221, 1.494), 8.34, "#ffcf98", 0.221, (-1.146, -0.337, 1.141), True
    ).light_linking.receiver_collection = g.current
    for x in [-0.419, 0.492]:
        lamp(
            (x, -0.732, 1.141), 6.3, "#fff0d7", 0.187, (x, -0.267, 0.824), True
        ).light_linking.receiver_collection = g.current


def coat():
    from gr_props import chair

    chair()
    first_piece = len(g.current.objects)

    def tweed(c):
        m = texture(c, 276, 0.79, (1.7, 1, 1.1), 0.00048, pile=0.18)
        g.weave(m, 0.0022, 0.00037)
        p = Patina(m)
        nap = p.noise(473, (1, 1, 0.72))
        p.tint("#5b241c", p.mask(nap, 0.50, 3.7))
        p.tint("#e4a66e", p.mask(nap, 0.599, 4.2))
        p.relief(nap, 0.0008, 0.64)
        return m

    wool = tweed("#b66736")
    felt = tweed("#a4532f")
    satin = texture("#71243a", 155, 0.442, (1, 1, 0.26), 0.00008, 0.097, pile=0.14)
    stitch = paint("#e69d64", 0.77)
    piping = paint("#72351e", 0.77)
    horn = texture("#3e1c20", 93, 0.255, (11, 1, 1))

    def panel(x, v, d=0):
        # v measures the drop from the shoulder. Negative values carry
        # the back over the rounded crest, nearly to the seat cushion.
        a = pi * max(0, min(1, -v / 0.31))
        t = max(0, v, -v - 0.31)
        front = max(v, 0)
        hip = exp(-(((v - 0.58) / 0.32) ** 2))
        side = x * (0.249 + 0.056 * t**1.43 - 0.009 * hip)
        lean = -0.013 + 0.029 * t + 0.011 * sin(6 * t + 1.48) - 0.01 * sin(a)
        p = 11 * x + 3 * t + 0.8 * sin(9 * x + 4 * t)
        ease = 0.014 * sin(p) + 0.008 * sin(22 * x + 3 * t) + 0.004 * sin(31 * x - 4 * t)
        # Longer hanging flutes below the waist, short bias creases
        # where the weight pulls at the armholes.
        tension = exp(-(((v - 0.216) / 0.2) ** 2)) * x * x
        ripple = 0.012 * tension * sin(39 * v - 9 * abs(x) + x) + 0.005 * sin(50 * v - 6 * x) * hip
        folds = ease * (0.38 + 0.76 * t) + ripple + 0.011 * sin(7 * x - 2 * t) * t
        r = 0.116 + folds + d + 0.018 * t + 0.012 * sin(3 * x + 2 * t) * hip
        y = -0.237 - r * cos(a) - 0.06 * max(0, -v - 0.31) * (1 + 0.31 * sin(p))
        z = (
            0.959
            + sin(a) * (0.050 + 0.56 * folds + d)
            - 0.69 * t
            + 0.049 * front * x
            - 0.027 * abs(x) ** 9 * (1 - 0.861 * sin(a))
            - 0.013 * sin(3 * x + 5 * t) * t
            + ease * front**3
        )
        return V((side + lean, y, z))

    def line(name, fn, r, mat, n=90, loop=False):
        return cord(name, [fn(i / n) for i in range(n + int(not loop))], r, mat, loop)

    def layer(name, m, fn, n, h, thickness=0.003, wrap=False):
        o = surface(name, m, n, h, fn, wrap, thickness)
        o.modifiers["Backing"].offset = 0
        return o

    layer("Camel overcoat", wool, lambda u, v: panel(2 * u - 1, 1 - v * 1.81), 170, 204, 0.006)
    for t in (0.99, 0.968, -0.804, -0.78):
        line("Turned hem", lambda u: panel(2 * u - 1, t, 0.003), 0.0011, felt)
    line("Centre back seam", lambda v: panel(0, -0.269 - v * 0.539, 0.003), 0.0014, piping)
    line("Back yoke", lambda u: panel(2 * u - 1, -0.39 + 0.041 * cos(tau * u), 0.003), 0.0014, felt)
    for s in [-1, 1]:
        for x in (0.98, 0.55):
            line(
                "Shaped side seam",
                lambda u: panel(
                    s * (x + 0.028 * sin(7 * u)) if x < 0.9 else s * x, 1 - u * 1.81, 0.003
                ),
                0.0013,
                felt,
                150,
            )
        line(
            "Shoulder seam",
            lambda u: panel(s * (0.32 + 0.68 * u), -0.19 + 0.055 * u, 0.003),
            0.0013,
            piping,
        )

    # Open throat, with the centre pleat in the silk lining pulled over
    # the chair back. The collar follows the same curved neck opening.
    def opening(v):
        return 0.387 * max(0, 1 - v / 0.493) ** 0.81

    def inside(u, v):
        x = 2 * u - 1
        t = -0.236 * sqrt(max(0, 1 - x * x)) * (1 - v) + v * 0.488
        fold = (
            0.007
            + 0.003 * sin(10 * x + 6 * v)
            + 0.001 * cos(18 * x - 3 * v)
            + 0.004 * exp(-(((x - 0.03) / 0.09) ** 2))
        )
        return panel(x * opening(max(0, v * 0.488)), t, 0.006 + fold * sin(pi * u))

    layer("Wine silk yoke", satin, inside, 92, 96, 0.0018)
    line("Box pleat", lambda v: inside(0.499, v), 0.001, leather)
    line("Neck tape", lambda u: inside(u, 0), 0.002, piping)

    def collar(u, v):
        a = pi * u
        t = -0.236 * sin(a)
        base = panel(-0.386 * cos(a), t, 0.006)
        roll = 0.015 * v + 0.006 * sin(pi * v)
        return base + V(
            (
                -roll * cos(a),
                roll * sin(a) - 0.028 * v * cos(a) ** 2,
                (0.057 + 0.006 * cos(a) + 0.004 * sin(13 * u)) * v,
            )
        )

    layer("Collar stand", felt, collar, 104, 30, 0.0055)

    def turnover(u, v):
        a = pi * u
        return collar(u, 1) + V(
            (
                -cos(a) * (0.006 + 0.052 * v),
                sin(a) * (0.005 + 0.058 * v) - 0.016 * v * cos(a) ** 2,
                0.009 * sin(pi * v) - 0.052 * v,
            )
        )

    layer("Folded collar", wool, turnover, 112, 24, 0.005)
    line("Collar edge", lambda u: turnover(u, 0.99), 0.0023, felt)
    line("Collar welt", lambda u: turnover(u, 0.926) + V((0, 0, 0.002)), 0.00084, stitch)
    line("Collar roll", lambda u: collar(u, 1), 0.003, felt)
    line(
        "Hanger loop",
        lambda u: (
            collar(0.421 + 0.122 * u, 0.69) + V((0, -0.022 * sin(pi * u), -0.021 * sin(pi * u)))
        ),
        0.0035,
        leather,
    )

    # The buttons are dark horn with a recessed well, holes and thread.
    def button(p, r, tangent):
        start = len(g.current.objects)
        x, y, z = p
        disk((x, y - r * 0.19, z), r, r * 0.39, horn, r * 0.117)
        ring((x, y - r * 0.39, z), r * 0.80, r * 0.095, horn).rotation_euler.x = pi / 2
        for i in (-1, 1):
            for j in (-1, 1):
                disk(
                    (x + r * 0.238 * i, y - r * 0.389, z + r * 0.238 * j), r * 0.121, r * 0.041, coal
                )
            rod(
                (x - r * 0.238, y - r * 0.433, z + r * 0.238 * i),
                (x + r * 0.238, y - r * 0.433, z + r * 0.238 * i),
                r * 0.065,
                piping,
            )

        angle = tangent.to_2d().angle_signed(V((1, 0)))
        for o in list(g.current.objects)[start:]:
            offset = o.location - p
            o.location = p + V(
                (
                    offset.x * cos(angle) - offset.y * sin(angle),
                    offset.x * sin(angle) + offset.y * cos(angle),
                    offset.z,
                )
            )
            o.rotation_euler.z += angle

    for s in (-1, 1):
        # Each point meets the collar at the gorge. Raised roll along
        # the inner edge, hand stitching set in from the outer edge.
        def lapel(u, v):
            t = (0.023 + 0.013 * s) * (1 - v) + (0.499 + 0.019 * s) * v
            w = 0.39 * (1 - v) ** 0.87 * (1 + 0.20 * sin(pi * v))
            x = s * (opening(t) - 0.034 + u * w)
            turn = 0.013 + 0.019 * sin(pi * u) ** 1.3 + 0.008 * (1 - u)
            return panel(x, t, 0.006 + (turn + 0.008 * s * u) * ((1 - v) ** 0.43)) + V(
                (0, 0, 0.023 * u * (1 - v))
            )

        layer("Notched lapel", wool, lapel, 41, 74, 0.0058)
        line("Lapel edge", lambda t: lapel(1, t), 0.0025, felt)
        line("Roll line", lambda t: lapel(0, t), 0.0025, felt)
        line("Pick stitching", lambda t: lapel(0.944, t * 0.85) + V((0, -0.0029, 0)), 0.00079, stitch)

        def tip(u, v):
            neck = 0 if s == -1 else 1
            p = turnover(neck, u)
            q = lapel(u * 0.791, 0) + V((0, -0.001, 0.001 + 0.031 * u**3))
            return p.lerp(q, v) + V(
                (s * 0.001 * sin(v * pi), -0.005 * sin(pi * v), 0.003 * sin(2 * pi * u))
            )

        layer("Collar point", felt, tip, 32, 36, 0.005)
        line("Collar topstitch", lambda t: tip(0.94, t) + V((0, -0.0027, 0)), 0.00076, stitch)

        # Inset pocket mouths, flaps and a welt following the body.
        def flap(u, v):
            t = 0.664 + 0.046 * s - 0.043 * u + 0.065 * v - 0.011 * v**3 * (2 * u - 1) ** 12
            return panel(s * (0.244 + 0.491 * u), t, 0.009 + 0.005 * v + 0.005 * sin(pi * u))

        layer("Flap pocket", wool, flap, 42, 18, 0.0048)
        line("Pocket opening", lambda u: flap(u, 0), 0.0038, piping)
        line("Pocket topstitch", lambda u: flap(u, 0.90) + V((0, -0.0024, 0)), 0.0007, stitch)
        line(
            "Front dart",
            lambda v: panel(s * (0.42 + 0.048 * cos(5 * v)), 0.268 + 0.309 * v, 0.003),
            0.00091,
            piping,
        )

        def arm(u, v):
            # A flat, empty sleeve bends inward at the elbow. The far
            # sleeve hangs lower and the two wrists twist independently.
            a = tau * u + s * 0.296 * v
            elbow = exp(-(((v - 0.55) / 0.164) ** 2))
            cap = min(1, max(0, v / 0.136))
            crease = (
                0.008 * sin((43 + 5 * s) * v + 4.1 * cos(a) + s)
                + 0.0048 * cos(72 * v + 1.9 * sin(a + s))
            ) * elbow
            r = (
                0.074 - 0.022 * v + 0.008 * cos(5 * a + 6 * v) + 0.009 * sin(3 * a + 2 * v) + crease
            ) * sqrt(max(0.0004, 1 - (1 - cap) ** 2))
            x = s * (0.208 + 0.064 * sin(3.16 * v) - 0.016 * v) - 0.008 + 0.047 * v * v
            if s < 0:
                x += 0.014 + 0.068 * v**2
            y = -0.332 - 0.115 * (1 - exp(-v * 6.8)) - 0.041 * v + 0.002 * s + 0.008 * sin(6 * v + s)
            z = (
                1.005
                - 0.664 * v
                + 0.008 * s
                + 0.018 * (1 - s) * v * v * (1 - v * 2)
                + 0.02 * cos(a) * v**2
            )
            return V(
                (x + r * cos(a), y + r * (0.54 - 0.23 * v) * sin(a), z + 0.013 * cos(a + s) * elbow)
            )

        layer("Draped sleeve", wool, arm, 89, 128, 0.004, True)
        line("Sleeve head", lambda u: arm(u, 0.069), 0.0019, felt, 90, True)
        line("Sleeve seam", lambda v: arm(0.751, v), 0.00165, felt, 135)
        line("Sleeve vent", lambda v: arm(0.811, 1 - v * 0.181), 0.0021, piping)
        for v in (0.932, 0.992):
            line("Turned cuff", lambda u: arm(u, v), 0.0015, felt, 90, True)
        layer(
            "Cuff silk",
            satin,
            lambda u, v: arm(u, 1 - 0.025 * v) + V((0, 0, -0.003 * (1 - v))),
            72,
            6,
            0.002,
            True,
        )
        for j in range(3):
            v = 0.967 - j * 0.032
            button(arm(0.78, v) + V((0, -0.0035, 0)), 0.008, arm(0.804, v) - arm(0.756, v))

    # Bound lapel buttonhole and the welt across the breast pocket.
    for u, m, r in [(0.594, piping, 0.0017), (0.568, stitch, 0.00058)]:
        line(
            "Lapel buttonhole",
            lambda t: lapel(0.387 + t * 0.337, u * 0.134 - 0.029 * t) + V((0, -0.003, 0)),
            r,
            m,
            22,
        )

    def front_edge(u, v):
        return panel(-0.101 + 0.186 * u, 0.48 + v * 0.516, 0.0058 + 0.003 * sin(pi * u))

    layer("Button stand", wool, front_edge, 16, 83, 0.004)
    line("Facing seam", lambda v: front_edge(0, v), 0.0018, felt)
    for j in range(3):
        v = 0.073 + 0.31 * j
        button(
            front_edge(0.56, v) + V((0, -0.0043, 0)),
            0.0144,
            front_edge(0.87, v) - front_edge(0.25, v),
        )

    def welt(u, v):
        return panel(0.392 + 0.423 * u, 0.259 - 0.053 * u + 0.023 * v, 0.007 + 0.004 * (1 - v))

    layer("Breast pocket", wool, welt, 33, 8, 0.0036)
    line("Breast welt", lambda u: welt(u, 0), 0.0016, felt)
    for o in list(g.current.objects)[first_piece:]:
        o["coat"] = True
    lamp(
        (-0.305, -1.279, 1.109), 32, "#d4deff", 0.783, (0, -0.3, 0.811), True
    ).light_linking.receiver_collection = g.current


def fit_vanity(early=False):
    """Fit the visible and reflected props for the mirror cameras."""
    objs = bpy.data.objects
    if "Dressing table" not in objs:
        return
    # Give each hanging costume its own space on the rail.
    coats = sorted(
        (
            o
            for o in (objs["Costume rack"].children if "Costume rack" in objs else ())
            if o.name.startswith("Wardrobe")
        ),
        key=lambda o: o.location.x,
    )
    for garment, x in zip(coats, [-0.682, -0.501, -0.325, -0.146, 0.034, 0.209, 0.388, 0.584]):
        garment.location.x = x
        garment.delta_scale.y = 0.82
    if early and "Costume rack" in objs:
        fit_wardrobe(objs["Costume rack"])
    # Seat the table props at the polish. The thin cases touch the wood.
    tissue = 0
    for o in sorted(objs["Dressing table"].children, key=lambda ob: ob.name):
        name = o.name.split(".")[0]
        if early and name in ("Plinth", "Pedestal"):
            # Let the rear corners clear the base moulding.
            o.delta_location.y = -0.004
        elif name == "Blotted tissue":
            o.delta_location = (
                *[(0, 0), (-0.014, -0.044), (-0.01, 0), (0.015, -0.009), (0, 0)][tissue],
                0.00026,
            )
            tissue += 1
        elif name == "Stick" or name == "Bakelite lid" or name == "Cold coffee":
            o.delta_location.z = 0.000035
        elif name == "Powder puff":
            o.delta_scale.z = 0.84
    for o in objs["Hairbrush"].children:
        if o.name.startswith("Grip"):
            o.delta_location.z = 0.0071
    # A grip is just over 5 cm long. Keep its original yaw and find the
    # nearest clear spot on the dressing table, including the two curved tips.
    placed = []
    for pin in sorted(
        (o for o in objs["Dressing table"].children if o.name.startswith("Grip")),
        key=lambda o: o.name,
    ):
        a = pin.rotation_euler.z
        for j in range(401):
            r = 0.0042 * sqrt(j)
            x = pin.location.x + r * cos(j * 2.4)
            y = pin.location.y + r * sin(j * 2.4)
            pts = [
                (x + t * 0.0033 * cos(a) - 0.002 * sin(a), y + t * 0.0033 * sin(a) + 0.002 * cos(a))
                for t in range(17)
            ]
            if all(
                -0.281 < xx < 0.034
                and -0.608 < yy < -0.393
                and all((xx - px) ** 2 + (yy - py) ** 2 > 0.008**2 for px, py in placed)
                for xx, yy in pts
            ):
                pin.location = (x, y, TOP + 0.00096)
                placed.extend(pts)
                break
        else:
            raise ValueError(f"No free space for {pin.name}")


def vanity():
    table()
    cosmetics()
    water()
    hairbrush()
    vanities()
    towel_rail()
    pivot("Hand towel", RAIL, towel)
    # Keep the wig on its approved random stream after retiring two
    # fringes with 117 loops apiece (two draws per loop).
    for _ in range(2 * 117 * 2):
        R.random()

    def turn_wig():
        start = len(g.current.objects)
        wig()
        for part in list(g.current.objects)[start:]:
            part.location -= V((-1.127, -0.363, TOP))

    pivot("Wig on block", (-1.127, -0.363, TOP), turn_wig, 0.33)
    pivot("Chair and coat", (-0.387, -1.032, 0), coat, -0.29)


ROLLER = 2.464
DOWN = 0.792
RISE = 1.558
PULL = 0.385


def glazing():
    # Low reflection on the two parallel sashes. Use thin panes so the light
    # in the apartment reaches the corridor without caustic noise.
    m = paint("#b2acbe", 0.093, 1)
    sh = Shader(m)
    mix = sh.node("MixShader")
    wear = Patina(m)
    fleck = wear.noise(307)
    sh.set(
        mix.inputs[0],
        wear.l("MULTIPLY_ADD", wear.l("MAXIMUM", 0, wear.l("SUBTRACT", fleck, 0.603)), 0.37, 0.033),
    )
    wear.relief(wear.noise(8.5), 0.00074)
    wear.tint("#ba9c87", wear.mask(fleck, 0.717, 13))
    sh.set(mix.inputs[1], sh.node("BsdfTransparent").outputs[0])
    sh.set(mix.inputs[2], sh.tree.nodes["Principled BSDF"].outputs[0])
    sh.set(sh.tree.nodes["Material Output"].inputs[0], mix.outputs[0])
    return m


def sash():
    plaster = texture("#b87868", 34, 0.87, depth=0.00057)
    trim = texture("#85402d", 9, 0.421, (14, 14, 1))
    stain = Patina(trim)
    loss = stain.noise(46, (1.56, 1, 0.64))
    stain.tint("#cc9a69", stain.mask(loss, 0.739, 35))
    stain.tint("#583324", stain.mask(loss, 0.774, 54))
    stain.relief(loss, 0.0018)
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
    for side in [-1, 1]:
        for z in [0.783, 1.765, 2.126]:
            for _ in range(28):
                x = side * U(0.79, 0.838)
                chip(
                    x,
                    0.014 if z < 1.82 else 0.088,
                    z + U(-0.033, 0.054),
                    U(0.0006, 0.0045),
                    U(0.002, 0.007),
                    R.choice([oat, shell, dust]),
                )
        for _ in range(79):
            x = side * U(0.199, 0.778)
            z = R.choice([0.784, 1.705]) + U(0.004, 0.023)
            chip(x, 0.0139, z, U(0.00071, 0.009), U(0.0007, 0.0031), R.choice([dust, shell, oat]))
    for _ in range(63):
        x = U(-0.731, 0.747)
        z = U(0.78, 0.843)
        ball("Sill grit", (x, 0.041, z), (U(0.00039, 0.0016), 0.00016, 0.00038), dust)
    for x, z, w in [(-0.622, 1.224, 0.062), (0.58, 1.59, 0.043), (-0.29, 1.66, 0.066)]:
        hazy = paint("#dfd2bd")
        sh = Shader(hazy)
        sh.set(sh.tree.nodes["Principled BSDF"].inputs["Alpha"], 0.113)
        for j in range(4):
            cord(
                "Dry wipe",
                [
                    (x + (w + j * 0.002) * sin(i * 0.033), 0.0416, z + w * cos(i * 0.033))
                    for i in range(34)
                ],
                U(0.00035, 0.0012),
                hazy,
            )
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
    cord("Blind cord", [(0, 0, -i * 0.0021) for i in range(81)], 0.0039, oat)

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
        ring((0, 0, -0.133), 0.034, 0.0057, gold).rotation_euler.x = pi / 2

    pivot("Ring and pull", (0, 0, -0.168), turn)


def blind():
    linen = texture("#edd0a0", 91, 0.763, depth=0.00016, pile=0.085)
    g.weave(linen, 0.00163, 0.000166)
    sh = Shader(linen)
    for e, f in zip(sh.tree.nodes["Color Ramp"].color_ramp.elements, [0.885, 1.069]):
        e.color = (*(x * f for x in k.lin("#edcc9f")[:3]), 1)

    def drum():
        roller_marks()
        for x, r, d, m in [(0, 0.041, 1.824, linen), (0, 0.013, 1.9399, steel)]:
            ob = roundel("Spring barrel", (x, 0, 0), r, d, m, 0.0015)
            ob.rotation_euler.y = pi / 2
        for s in [-1, 1]:
            for i, (x, r, d, m) in enumerate(
                [
                    (0.917, 0.044, 0.014, brass),
                    (0.926, 0.039, 0.006, gold),
                    (0.938, 0.029, 0.019, walnut),
                    (0.961, 0.028, 0.016, brass),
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

    lamp((0.39, -0.836, 2.021), 9, "#ffe6c7", 0.31, (0.657, -0.217, 2.281))
    lamp(
        (0.594, -1.205, 1.105), 14, "#ffd69b", 0.61, (PULL, -0.267, 0.56), True
    ).light_linking.receiver_collection = g.current
    for s in [-1, 1]:
        lamp(
            (0.84 * s, -0.923, 2.238), 4.9, "#ffe8ce", 0.353, (0.965 * s, -0.278, 2.465), True
        ).light_linking.receiver_collection = g.current
    lamp(
        (0.473, -0.947, 1.871), 2.47, "#ffdec6", 0.324, (PULL, -0.29, 1.688), True
    ).light_linking.receiver_collection = g.current
    pivot("Roller", (0, -0.304, ROLLER), drum)
    pivot("Recoil", (0, -0.304, ROLLER), ratchet)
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
    weave = Patina(linen)
    weave.tint("#b1875d", weave.mask(weave.noise(19, (1.2, 1, 0.67)), 0.593, 2.3))
    weave.relief(weave.noise(140, (3.3, 1, 0.65)), 0.00062)
    weave.set(
        bs.inputs["Emission Strength"],
        weave.l(
            "MULTIPLY",
            bs.inputs["Emission Strength"].links[0].from_socket,
            weave.l("MULTIPLY_ADD", weave.noise(84), 0.329, 0.833),
        ),
    )

    def takeoff(x, v):
        # Clear the ratchet at the ends and follow the cylindrical roll
        # at the middle, even with only a handspan of blind left down.
        end = min(1, max(0, (abs(x) - 0.796) / 0.041))
        return (0.003 + 0.011 * end) * min(1, v / 0.78) ** 4

    def fabric(u, v):
        return (
            1.824 * (u - 0.5),
            # Tangent takeoff on the window side clears the turning ratchet.
            takeoff(1.824 * (u - 0.5), v)
            + 0.0021 * (1 - v) * sin(17 * u + v) * cos(7 * v)
            + 0.0019 * sin(61 * u + sin(11 * v)) * (1 - v),
            v - 1,
        )

    sheet = surface("Holland", linen, 114, 53, fabric)
    sheet.location = (0, -0.263, ROLLER)
    sheet.scale.z = ROLLER - DOWN
    for x in [-0.907, 0.907]:
        cord(
            "Selvedge",
            [(x, -0.002 + takeoff(x, i / 53), i / 53 - 1) for i in range(54)],
            0.0013,
            ivory,
        ).parent = sheet

    def hem():
        box("Batten", (0, -0.012, 0), (1.839, 0.022, 0.044), oat, 0.005)
        for i in range(67):
            x = (i - 33) * 0.027
            rod((x, -0.024, 0.012), (x + 0.012, -0.024, 0.012), 0.0007, ivory)
        disk((PULL, -0.023, 0), 0.0236, 0.008, brass, 0.002)
        disk((PULL, -0.027, 0), 0.017, 0.007, walnut)
        screw(PULL, -0.032, 0, 0.007)
        box("Lath", (0, 0, 0), (1.837, 0.023, 0.041), linen, 0.009)
        for h in [-0.013, 0.013]:
            rod((-0.914, -0.011, h), (0.914, -0.011, h), 0.0011, oat)
        for s in [-1, 1]:
            box("End cap", (s * 0.918, 0, 0), (0.018, 0.024, 0.042), brass, 0.004)
        disk((PULL, -0.012, 0), 0.014, 0.009, gold)
        screw(PULL, -0.017, 0)
        ring((PULL, -0.029, -0.019), 0.01, 0.002, brass).rotation_euler.x = pi / 2
        pivot("Lift cord", (PULL, -0.029, -0.026), pull)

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
    antimacassar(back)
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


BROADCAST = LIB.parent / "tv_hypnotist"


def phosphor():
    # Project onto the club cabinet's actual curved tube. Centre-cut the
    # widescreen broadcast to the aperture, keeping square picture pixels.
    m = paint("#c6dcff", 0.235, 0, 3.47)
    m.name = "Evening broadcast"
    p = Patina(m)
    l = p.l
    p.set(p.base, k.lin("#192236"))
    p.set(p.bs.inputs["Coat Weight"], 0.19)
    p.set(p.bs.inputs["Coat Roughness"], 0.16)
    x = l("ADD", p.x, 0.037)
    z = l("SUBTRACT", p.z, 0.946)
    radial = l("ADD", l("MULTIPLY", l("MULTIPLY", x, x), 33), l("MULTIPLY", l("MULTIPLY", z, z), 52))
    curve = l("MULTIPLY_ADD", radial, 0.021, 0.981)
    u = l("MULTIPLY_ADD", l("MULTIPLY", x, curve), -9 / (16 * 0.271), 0.5)
    v = l("MULTIPLY_ADD", l("MULTIPLY", z, curve), 1 / 0.271, 0.5)
    pos = p.node("CombineXYZ")
    p.set(pos.inputs[0], u)
    p.set(pos.inputs[1], v)
    # Small broad halo carried only by this tube. Multiple taps of the
    # same frame, in picture space, so the bloom cannot leak onto the room.
    image = bpy.data.images.load(str(BROADCAST / "0001.jpg"))

    def sample(dx=0, dy=0):
        node = p.node("TexImage", image=image, extension="EXTEND", label="Broadcast")
        xy = pos.outputs[0]
        if dx or dy:
            offset = p.node("VectorMath", operation="ADD")
            p.set(offset.inputs[0], xy)
            p.set(offset.inputs[1], (dx / 1280, dy / 720, 0))
            xy = offset.outputs[0]
        p.set(node.inputs[0], xy)
        bw = p.node("RGBToBW")
        p.set(bw.inputs[0], node.outputs[0])
        return bw.outputs[0]

    level = l("MULTIPLY", sample(), 0.865)
    for i in range(12):
        a = i * 2.4
        r = 1.8 + 0.997 * i
        level = l("MULTIPLY_ADD", sample(r * cos(a), r * sin(a)), 0.135 / 12, level)
    shoulder = l("POWER", level, 0.77)
    picture = l("MULTIPLY_ADD", shoulder, 2.939, 0.059)
    edge = l("MULTIPLY_ADD", l("MULTIPLY", radial, radial), -0.091, 1)
    # Fade subpixel line contrast during the long view to avoid aliasing.
    gain = p.node("Value", name="Scan contrast")
    gain.outputs[0].default_value = 0.081
    scan = l("MULTIPLY_ADD", l("COSINE", l("MULTIPLY", v, tau * 208)), gain.outputs[0], 0.921)
    light = l("MULTIPLY", l("MULTIPLY", picture, edge), scan)
    on = p.node("MixRGB", name="Programme")
    p.set(on.inputs[0], 0.0)
    p.set(on.inputs[1], (3.47, 3.47, 3.47, 1))
    p.set(on.inputs[2], light)
    p.set(p.bs.inputs["Emission Strength"], on.outputs[0])
    return m


def screen_variant(tube, variant):
    """Change the local append of the cached CRT shader, never the library."""
    shader = Shader(tube.active_material)
    nodes = shader.tree.nodes
    strength = nodes["Principled BSDF"].inputs["Emission Strength"]
    if variant == "black":
        shader.tree.links.remove(strength.links[0])
        strength.default_value = 0
    elif variant == "white":
        # Replace the sum of the 13 picture taps just before the shoulder.
        # Leave edge loss, scan modulation, glass and coat connected.
        shoulder, = (n for n in nodes if n.type == "MATH" and n.operation == "POWER")
        level = shoulder.inputs[0]
        shader.tree.links.remove(level.links[0])
        level.default_value = 1
        nodes["Programme"].inputs[0].default_value = 1
    elif variant == "uv":
        # Follow the unshifted image socket back to pos in phosphor().
        pos, = (n.inputs[0].links[0].from_node for n in nodes
                if n.label == "Broadcast" and n.inputs[0].links[0].from_node.type == "COMBXYZ")
        pos.inputs[2].default_value = 1
        emit = shader.node("Emission")
        shader.set(emit.inputs[0], pos.outputs[0])
        shader.set(nodes["Material Output"].inputs[0], emit.outputs[0])
    else:
        raise ValueError(variant)


def television():
    from gr_props import television as cabinet

    start = len(g.current.objects)
    tv = pivot("The wireless", TV, cabinet, pi - 0.065)
    tv.scale = (1.35,) * 3
    for ob in list(g.current.objects)[start:]:
        if ob.name.startswith("Phosphor"):
            ob.active_material = phosphor()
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
    masonry = Courses(True)
    for a, b, z, h in [
        (-2.83, 2.83, -0.79, 0.654),
        (-2.83, 2.83, 2.344, 4.69),
        (-2.83, -0.994, 0.654, 2.344),
        (0.994, 2.83, 0.654, 2.344),
    ]:
        masonry.wall(a, b, z, h, 2.331)
    masonry.finish()
    wet_pipe = texture("#39313e", 71, 0.269, (3, 3, 1), 0.00074, 0.503)
    for side in [-1, 1]:
        box("Airshaft return", (2.791 * side, 1.33, 2.168), (2.59, 0.16, 8), soot, 0.002, pi / 2)
        x = 1.265 * side if side > 0 else -1.568
        y = 2.184
        r = 0.062 if side > 0 else 0.041
        rod((x, y, -1.12), (x, y, 4.723), r, wet_pipe)
        for j in range(6):
            z = -0.689 + 0.927 * j + (0.344 if side < 0 else 0)
            roundel("Socket", (x, y, z), r + 0.014, 0.111, wet_pipe, 0.006)
            for d in [-0.05, 0.043]:
                ring((x, y, z + d), r + 0.014, 0.005, steel)
            box("Cast lug", (x, y + 0.084, z), (0.192, 0.055, 0.057), coal, 0.008)
            for sign in [-1, 1]:
                xx = x + sign * (r + 0.025)
                box("Stand-off", (xx, y + 0.113, z), (0.037, 0.114, 0.042), wet_pipe, 0.0038)
                disk((xx, y + 0.049, z), 0.014, 0.017, steel, 0.001)
                screw(xx, y + 0.039, z, 0.008)
    lamp((1.67, 1.782, 2.738), 26, "#93acff", 0.674, (1.32, 2.29, 1.296), True)
    lamp((-1.251, 1.951, 0.489), 12, "#d59964", 0.664, (-1.017, 2.364, 1.144), True)
    for z, w, h in [(0.626, 2.31, 0.143), (0.549, 2.16, 0.065), (2.393, 2.235, 0.129)]:
        box("Weathered stone", (0, 2.341, z), (w, 0.498, h), stone, 0.009)
    frame = texture("#906457", 48, 0.617, (5, 5, 1))
    face_frame(0, 2.431, 1.52, 1.962, 1.655, 0.104, frame, 0.162)
    face_frame(0, 2.419, 1.52, 1.84, 1.551, 0.042, walnut, 0.092)
    face_frame(0, 2.35, 1.515, 1.915, 1.643, 0.056, walnut)
    for z, h, y in [(1.332, 1.191, 2.401), (2.102, 0.388, 2.48)]:
        face_frame(0, y, z, 1.804, h, 0.052, frame, 0.061)
        face_frame(0, y - 0.031, z, 1.752, h - 0.051, 0.016, walnut)
        box("Old glass", (0, y, z), (1.756, 0.002, h - 0.053), glazing())
    for x in [-0.492, 0.492]:
        box("Light", (x, 2.461, 2.103), (0.036, 0.063, 0.342), frame, 0.006)
    for s in [-1, 1]:

        def curtain(u, v):
            a = 53 * u + 1.33 * sin(18 * u + 0.79 * s) + sin(4.6 * v + 2 * u)
            return (
                s
                * (0.639 + 0.588 * u + 0.216 * sin(3.47 * v + 0.075 * s) - 0.023 * cos(2.8 * a + v)),
                2.759 + 0.061 * sin(a) + 0.013 * sin(2 * a + v) + 0.02 * sin(6 * v + u),
                0.542 + 1.918 * v + 0.024 * cos(19 * u + s) * (1 - v) ** 4,
            )

        silk = texture("#7a3940" if s < 0 else "#763840", 91, 0.59, pile=0.21)
        surface("Curtain", silk, 199, 72, curtain, thickness=0.003)
        for u in (0.008, 0.035):
            cord("Taped edge", [curtain(u, j / 112) for j in range(113)], 0.004, oat)
        for v in [0.083, 0.094]:
            cord("Lower hem", [curtain(i / 152, v) for i in range(153)], 0.0031, brass)
    sitting_room()
    pivot("Easy chair", (-0.792, 3.743, 0.277), armchair, 0.113)
    pivot("Standard lamp", (0.867, 3.89, 0.267), standard)
    television()
    lamp((-0.52, 2.86, 2.561), 65, "#ffce96", 1.359, (0, 3.718, 1.21))
    lamp((0.671, 3.537, 1.716), 7.5, "#ffc58a", 0.314, (-0.301, 3.027, 1.107), True)
    lamp((-0.76, 2.94, 1.891), 8, "#ffebd6", 0.342, (0.04, 3.617, 1.132), True)
    lamp((0.39, 2.86, 1.57), 11, "#ffc288", 1.43, (0.21, 3.716, 1.36))
    lamp((-1.034, 1.16, 3.741), 173, "#8a96ff", 2.245, (0, 2.411, 1.73))
    lamp((1.071, 1.361, 0.298), 67, "#b2b7ff", 1.528, (0, 2.413, 1.52))


# The common wear shaders all use metres. Keep the low-frequency location of
# wear independent of the fine-scale breakup at its edge.
class Patina(Shader):
    def __init__(self, m):
        super().__init__(m)
        self.bs = self.tree.nodes["Principled BSDF"]
        self.xyz = self.node("TexCoord").outputs["Object"]
        self.split = self.node("SeparateXYZ")
        self.set(self.split.inputs[0], self.xyz)
        self.x, self.y, self.z = self.split.outputs
        self.l = self.math
        self.base = self.bs.inputs[0]

    def noise(self, hz, grain=(1, 1, 1), vec=None):
        v = self.node("VectorMath", operation="MULTIPLY")
        self.set(v.inputs[0], self.xyz if vec is None else vec)
        self.set(v.inputs[1], grain)
        n = self.node("TexNoise")
        self.set(n.inputs[0], v.outputs[0])
        self.set(n.inputs["Scale"], hz)
        self.set(n.inputs["Detail"], 3.5)
        return n.outputs[0]

    def band(self, x, c, w):
        return self.l(
            "MAXIMUM",
            0,
            self.l("MULTIPLY_ADD", self.l("ABSOLUTE", self.l("SUBTRACT", x, c)), -1 / w, 1),
        )

    def mask(self, n, t, slope):
        return self.l("MULTIPLY_ADD", n, slope, -t * slope)

    def attr(self, name):
        return self.node("Attribute", attribute_name=name).outputs["Fac"]

    def tint(self, c, f):
        mix = self.node("MixRGB")
        self.set(mix.inputs[0], self.l("MINIMUM", 1, self.l("MAXIMUM", 0, f)))
        self.set(
            mix.inputs[1],
            self.base.links[0].from_socket if self.base.links else self.base.default_value,
        )
        self.set(mix.inputs[2], k.lin(c) if isinstance(c, str) else c)
        self.set(self.base, mix.outputs[0])

    def relief(self, value, d, strength=0.46):
        b = self.node("Bump")
        socket = self.bs.inputs["Normal"]
        if socket.links:
            self.set(b.inputs["Normal"], socket.links[0].from_socket)
        self.set(b.inputs["Height"], value)
        self.set(b.inputs["Distance"], d)
        self.set(b.inputs["Strength"], strength)
        self.set(socket, b.outputs[0])


def fired(wet):
    m = texture("#503039" if wet else "#c59a80", 119, 0.71, (1, 2, 1.7), 0.0019)
    p = Patina(m)
    l = p.l
    p.tint(p.node("Attribute", attribute_name="Clay").outputs["Color"], 1)
    field = p.noise(14, (1, 1, 1.52))
    pit = p.noise(181)
    edge = p.attr("Loss")
    streak = p.noise(6.9, (4.2, 1, 0.43))
    if wet:
        run = l("ADD", l("MULTIPLY", 0.28, field), streak)
        p.tint("#201826", p.mask(run, 0.602, 5.3))
        p.tint("#917167", p.mask(run, 0.356, -9))
        p.set(p.bs.inputs["Roughness"], l("MAXIMUM", 0.18, l("MULTIPLY_ADD", run, -1.46, 1.42)))
        p.set(p.bs.inputs["Coat Weight"], p.mask(run, 0.57, 3.6))
        p.set(p.bs.inputs["Coat Roughness"], 0.143)
        p.relief(streak, 0.003)
    else:
        high = p.band(p.z, 1.47, 0.276)
        low = p.band(p.z, 0.448, 0.205)
        wear = l("MAXIMUM", high, low)
        chips = l(
            "MULTIPLY_ADD",
            edge,
            0.174,
            l("ADD", l("MULTIPLY", field, 0.48), l("MULTIPLY", pit, 0.52)),
        )
        chips = l("MULTIPLY_ADD", wear, 0.102, chips)
        chips = l("MULTIPLY_ADD", l("MAXIMUM", 0, l("SUBTRACT", p.noise(28), 0.596)), 0.93, chips)
        p.tint("#66332b", l("MULTIPLY", wear, l("MULTIPLY", 0.62, field)))
        p.tint("#c3aa85", p.mask(chips, 0.68, 45))
        p.tint("#925038", p.mask(chips, 0.719, 53))
        p.tint("#542d28", p.mask(chips, 0.755, 27))
        p.relief(p.mask(l("MINIMUM", chips, 0.722), 0.67, 12), -0.0014)
        salts = l("MULTIPLY_ADD", p.band(p.z, 0.11, 0.38), 0.33, field)
        p.tint("#c1a694", p.mask(salts, 0.723, 6))
        p.tint("#291c1b", l("MULTIPLY", p.attr("Smoke"), l("MULTIPLY_ADD", streak, 0.77, 0.57)))
        p.tint(
            "#472326",
            l("MULTIPLY", l("MAXIMUM", low, high), p.mask(p.noise(105, (0.055, 1, 1.94)), 0.67, 6)),
        )
    p.relief(field, 0.0047, 0.62)
    return m


class Courses:
    """Independent closed solids with a tooled mortar bed and broken arrises."""

    def __init__(self, wet=False):
        self.wet = wet
        self.verts, self.faces, self.edges, self.colours, self.smoke = [], [], [], [], []
        self.mortar = g.Masonry()
        self.grout = texture("#574652" if wet else "#977665", 142, 0.91, depth=0.0023)
        self.dark = texture("#714c48", 126, 0.898, depth=0.002)
        self.clay = fired(wet)

    def block(self, x, y, z, w, h, colour):
        slope = U(-0.002, 0.002)
        skew = U(-0.0019, 0.0019)
        face = U(-0.0061, 0.0021)
        # Sample the perimeter of a knocked corner, then roll it over into
        # the bed. A different bite is removed from every course.
        start = len(self.verts)
        N = 10 if w > 0.15 else 6
        loop = []
        for i, j in [(1, -1), (1, 1), (-1, 1), (-1, -1)]:
            bite = min(0.19 * w, U(0.003, 0.0085) + (U(0, 0.023) if R.random() < 0.107 else 0))
            if i * j < 0:
                loop.extend(
                    [
                        (i * (w / 2 - bite), j * h / 2),
                        (i * (w / 2 - 0.22 * bite), j * (h / 2 - 0.31 * bite)),
                    ]
                )
                loop.extend([(i * w / 2, j * (h / 2 - bite)), (i * w / 2, 0)])
            else:
                loop.extend(
                    [
                        (i * w / 2, j * (h / 2 - bite)),
                        (i * (w / 2 - 0.29 * bite), j * (h / 2 - 0.21 * bite)),
                    ]
                )
                loop.extend(
                    [(i * (w / 2 - bite), j * h / 2)]
                    + [
                        (i * w * (0.5 - k / N), j * h / 2)
                        for k in range(1, N)
                        if w * (0.5 - k / N) < w / 2 - bite and w * k / N < w - 0.022
                    ]
                )
        n = len(loop)

        def point(a, b, d, loss):
            self.verts.append((x + a, y + d + skew * a / w, z + b + slope * a / w))
            self.edges.append(loss)
            self.colours.append(colour)
            haze = 0
            if not self.wet:
                for xx in [-4.67, -1.168, 1.17, 4.897]:
                    dz = z + b - (2.15 if abs(xx) < 2 else 2.392)
                    if -0.23 < dz < 1.12:
                        haze += (
                            0.84
                            * exp(
                                -(((x + a - xx - 0.046 * dz) / (0.107 + 0.146 * max(0, dz))) ** 2)
                                - (dz / 0.56) ** 2
                            )
                            * min(1, (dz + 0.23) / 0.23)
                        )
            self.smoke.append(haze)

        for a, b in loop:
            point(a, b, 0.033, 0)
        self.faces.append(tuple(reversed(range(start, start + n))))
        rough = [U(0, 0.0018) + (U(0.001, 0.008) if R.random() < 0.072 else 0) for _ in loop]
        for level in range(4):
            first = len(self.verts)
            for i, (a, b) in enumerate(loop):
                r = rough[i]
                inset = [0, 0.001, 0.0034, 0.011][level] + r * [0.14, 0.64, 0.97, 0.63][level]
                d = face + [0.007, 0.002, 0, -0.0006][level] + r * (1 - level * 0.32)
                point(
                    a * (1 - 2 * inset / w),
                    b * (1 - 2 * inset / h),
                    d + U(-0.00065, 0.00065),
                    [0.58, 0.89, 0.42, 0][level] + r * 43,
                )
                j = first + i
                k = first + (i + 1) % n
                self.faces.append((j - n, k - n, k, j))
        self.faces.append(tuple(range(first, first + n)))

    def wall(self, x1, x2, bottom, top, y):
        box(
            "Mortar bed",
            ((x1 + x2) / 2, y + 0.058, (bottom + top) / 2),
            (x2 - x1, 0.084, top - bottom),
            self.grout,
        )
        z = bottom
        row = 0
        while z < top - 0.035:
            h = U(0.074, 0.085)
            if top - z < h + 0.04:
                h = top - z
            colour = self.grout if self.wet or z >= 1.02 else self.dark
            x = x1
            while x < x2 - 0.035:
                w = U(0.214, 0.27)
                if x == x1 and row % 2:
                    w *= 0.49
                if x2 - x < w + 0.078:
                    w = x2 - x
                crack = R.random() < 0.038
                paint = R.choice(
                    (
                        ["#523b46", "#70443d", "#543440", "#673d38", "#412f38", "#3d3042"]
                        if self.wet
                        else ["#bd957e", "#ae826b", "#c19b84", "#b7896e", "#b28e78"]
                        if z >= 1.02
                        else ["#87534d", "#76454a", "#7c5051", "#6b4043"]
                    )
                )
                if crack:
                    paint = R.choice(
                        ["#a2644f", "#784739", "#7e4c45"] if not self.wet else ["#392737", "#594240"]
                    )
                centre = z + h / 2 + U(-0.0013, 0.0013)
                size = h - U(0.006, 0.011)
                if crack and w > 0.192 and R.random() < 0.5:
                    cut = U(0.073, w - 0.08)
                    for a, b in [(0, cut), (cut, w)]:
                        self.block(x + (a + b) / 2, y, centre, b - a - 0.007, size, k.lin(paint))
                else:
                    self.block(x + w / 2, y, centre, w - U(0.006, 0.011), size, k.lin(paint))
                # The faces of the pointing are slightly below the fired clay.
                # Terminate pointing flush at the reveal. A half joint
                # projecting through the right jamb fouls the closed leaf.
                edge = not self.wet and x == x1 == 0.565
                self.mortar.add(
                    (x + (0.0045 if edge else 0), y + U(0.014, 0.019), z + h / 2),
                    (0.009 if edge else 0.018, 0.017, h),
                    colour,
                )
                if not crack:
                    # The bed over the lintel also ends at the opening.
                    head = not self.wet and x1 == -0.565 and bottom == 2.2 and row == 0
                    self.mortar.add(
                        (x + w / 2, y + U(0.014, 0.018), z + (0.004 if head else 0)),
                        (w + 0.001, 0.016, 0.008 if head else 0.016),
                        colour,
                    )
                x += w
            z += h
            row += 1

    def finish(self):
        self.mortar.build("Struck joints", 0.003, 1)
        o = g.mesh(
            "Clinker" if self.wet else "Old brick",
            (0, 0, 0),
            self.clay,
            self.verts,
            self.faces,
            smooth=True,
        )
        import numpy as np

        for name, a in [("Loss", self.edges), ("Smoke", self.smoke)]:
            o.data.attributes.new(name, "FLOAT", "POINT").data.foreach_set("value", np.array(a, "f"))
        o.data.color_attributes.new(name="Clay", type="FLOAT_COLOR", domain="POINT").data.foreach_set(
            "color", np.array(self.colours, "f").ravel()
        )


def old_fixings():
    rust = texture("#753d2c", 93, 0.75, metal=0.42)
    for x, z in [
        (1.01, 2.242),
        (1.352, 2.244),
        (0.92, 1.918),
        (-1.37, 1.24),
        (-1.22, 1.23),
        (-2.48, 1.836),
        (1.857, 1.165),
        (2.132, 1.178),
    ]:
        disk((x, -0.01, z), 0.009, 0.016, coal)
        disk((x, -0.019, z), 0.0055, 0.004, rust)
        for _ in range(9):
            chip(
                x + U(-0.012, 0.012),
                -0.015,
                z + U(-0.009, 0.01),
                U(0.003, 0.009),
                U(0.001, 0.003),
                dust,
            )
        if R.random() < 0.6:
            rod((x, -0.018, z), (x, -0.044, z + 0.007), 0.002, steel)
            disk((x, -0.044, z + 0.007), 0.0046, 0.002, steel)
    for x in [-2.405, -1.878, 0.812, 1.434, 2.791, 3.115]:
        z = 1.867 + U(-0.024, 0.026)
        cord(
            "Abandoned clip",
            rounded_path(
                [(x, -0.011, z), (x, -0.036, z), (x, -0.036, z + 0.022), (x, -0.012, z + 0.022)],
                0.011,
            ),
            0.0033,
            rust,
        )
        disk((x, -0.014, z), 0.008, 0.014, steel)


def coachpaint(horizontal=False):
    m = texture("#831524", 42, 0.332, (1, 18, 27) if horizontal else (29, 22, 1), 0.00012)
    p = Patina(m)
    n = p.noise(4.2, (1, 1, 1.7))
    p.set(p.bs.inputs["Coat Weight"], 0.24)
    p.set(p.bs.inputs["Coat Roughness"], 0.274)
    p.set(p.bs.inputs["Roughness"], p.l("MULTIPLY_ADD", n, 0.38, 0.152))
    p.relief(p.noise(16, (1, 4, 9) if horizontal else (7, 6, 1)), 0.0005)
    return m


def worn_stile():
    m = coachpaint()
    p = Patina(m)
    l = p.l
    smear = p.noise(26, (1.3, 1, 0.54))
    grip = p.band(p.z, -0.126, 0.14)
    push = l("MULTIPLY", p.band(p.z, 0.181, 0.281), p.band(p.x, 0.017, 0.102))
    touch = l("MAXIMUM", grip, push)
    p.tint("#3b1c19", l("MULTIPLY", touch, l("MULTIPLY_ADD", smear, 1.38, 0.054)))
    old = l("MULTIPLY_ADD", touch, 0.14, p.noise(45, (1.3, 1, 0.8)))
    old = l("MULTIPLY_ADD", p.band(p.x, -0.06, 0.016), 0.152, old)
    p.tint("#cb885b", p.mask(old, 0.797, 62))
    p.tint("#4b2625", p.mask(old, 0.831, 48))
    p.relief(old, 0.001)
    return m


def field_panel(x, z, h, front, m, pooled):
    # Mitred ogee, shadow line, raised bevel, flat centre. Signed depth
    # keeps the jamb and the sweep of the leaf unchanged.
    w = 0.386 if front else 0.404
    y = -0.061 if front else 0.039
    sign = -1 if front else 1
    sections = [
        (0, 0),
        (0.001, 0.004),
        (0.003, 0.0055),
        (0.005, 0.0055),
        (0.007, 0.004),
        (0.009, 0.001),
        (0.012, 0),
        (0.014, -0.001),
        (0.015, -0.007),
        (0.017, -0.009),
        (0.02, -0.01),
        (0.022, -0.015),
        (0.026, -0.017),
        (0.03, -0.016),
        (0.043, -0.002),
        (0.045, -0.001),
        (0.047, 0.002),
        (0.049, 0.003),
        (0.053, 0.0035),
    ]
    vs = []
    fs = []
    for i, (d, depth) in enumerate(sections):
        for j, (a, b) in enumerate([(-1, -1), (1, -1), (1, 1), (-1, 1)]):
            vs.append((a * (w / 2 - d), sign * depth, b * (h / 2 - d)))
            if i:
                k = i * 4 + j
                f = i * 4 + (j + 1) % 4
                fs.append((k - 4, f - 4, f, k))
    fs.append(tuple(range(len(vs) - 4, len(vs))))
    panel = g.mesh("Raised and fielded", (x, y, z), m, vs, fs if front else [f[::-1] for f in fs])
    panel.data.materials.append(pooled)
    for f in panel.data.polygons:
        if f.index // 4 in [8, 9, 10, 11, 12]:
            f.material_index = 1
    for s in [-1, 1]:
        ball(
            "Pooled varnish",
            (x + s * (w / 2 - 0.026), y - 0.015 * sign, z - h / 2 + 0.026),
            (0.007, 0.0028, 0.005),
            pooled,
        )


def varnish_runs(red):
    for x, z, size in [
        (-0.532, 1.838, 0.046),
        (0.136, 1.069, 0.033),
        (0.151, 1.069, 0.015),
        (-0.314, 0.287, 0.024),
    ]:
        for a in [-1, 1]:
            cord(
                "Paint run",
                [(x + a * 0.002 * (1 - i / 24), -0.0648, z - size * i / 24) for i in range(25)],
                0.00094,
                red,
            )
        ball("Dried drip", (x, -0.0646, z - size), (0.0023, 0.0019, 0.004), red)
    primer = texture("#99603c", 96)
    wood = texture("#71391d", 38, 0.65, (21, 17, 1))
    for centre, w, h in [(-0.549, 0.005, 0.19), (0.551, 0.004, 0.052), (-0.539, 0.007, 0.038)]:
        for _ in range(28):
            x = centre + U(-0.003, 0.003)
            z = R.choice([0.426, 0.903, 1.112, 1.513]) + U(-h, h)
            chip(x, -0.06524, z, w, U(0.003, 0.014), primer)
            chip(x, -0.06543, z, 0.65 * w, U(0.002, 0.009), wood)


def shoe_brass():
    m = edge(
        texture("#e3a340", 58, 0.311, (1, 1, 12), 0.000103, 0.718),
        1.06,
        0.239,
        "#693722",
        0.034,
        0.065,
    )
    p = Patina(m)
    n = p.noise(14, (1, 1, 1.77))
    p.set(p.bs.inputs["Roughness"], p.l("MULTIPLY_ADD", n, 0.62, 0.065))
    p.tint("#72462b", p.mask(n, 0.62, 2.49))
    p.relief(p.noise(151, (0.037, 1, 6.73)), 0.000189)
    return m


def kick_marks():
    bright = texture("#ffc369", 68, 0.239, (1, 1, 12), 0.0001, 0.56)
    patina = texture("#764324", 123, 0.61)
    for i in range(38):
        x, z = U(-0.49, 0.415), U(0.062, 0.245)
        w, h = U(0.011, 0.087), U(-0.022, 0.016)
        for j in range(R.randint(2, 6)):
            o = U(-0.004, 0.006)
            cord(
                "Scraped brass",
                [
                    (x + t * w + U(-0.003, 0.003), -0.06974, z + o + t * h + 0.00093 * sin(pi * t))
                    for t in [0, 0.28, 0.63, 1]
                ],
                U(0.0001, 0.00054),
                R.choice([patina, bright, brass]),
            )
    for _ in range(13):
        x, z = U(-0.468, 0.411), U(0.072, 0.212)
        for i in range(7):
            chip(
                x + U(-0.029, 0.029), -0.06967, z + U(-0.005, 0.005), U(0.004, 0.021), 0.00089, patina
            )


def facing(name, points, m, depth=0.002, piping=None):
    """Sewn patch with edge piping, using a narrow ruled surface between seams."""
    left, right = points

    def cloth(u, v):
        def interp(pts):
            q = v * (len(pts) - 1)
            i = min(int(q), len(pts) - 2)
            return V(pts[i]).lerp(V(pts[i + 1]), q - i)

        p = interp(left).lerp(interp(right), u)
        return (p.x, p.y - 0.009 * sin(pi * u), p.z + 0.001 * sin(tau * u) * cos(v * 15))

    ob = surface(name, m, 16, 48, cloth, thickness=depth)
    if piping:
        cord("Edge stitch", [cloth(1, i / 72) for i in range(73)], 0.00138, piping)
    return ob


def costume(c, kind, drop, angle):
    bag = kind == "bag"
    robe = kind == "gown"
    ph = U(0, 6.28)
    m = texture(c, 123, 0.68 if bag else 0.476, (2, 2, 1), 0.00039, pile=0.12 if bag else 0.23)
    g.weave(m, 0.0013, 0.00014)
    lining = texture("#d99f6f" if robe else "#492a38", 122, 0.292, pile=0.06)
    if bag:
        p = Patina(m)
        p.tint("#542f27", p.mask(p.noise(18, (1.2, 1, 0.67)), 0.615, 6.3))
    # Steam-bent hardwood. Hooks are parallel to the bar's normal.
    direction = pi / 2 - angle
    cord(
        "Crook",
        [(0, 0, 1.631), (0, 0, 1.727)]
        + [
            (
                0.032 * (1 - cos(t * 0.086)) * cos(direction),
                0.032 * (1 - cos(t * 0.086)) * sin(direction),
                1.729 + 0.03 * sin(t * 0.086),
            )
            for t in range(16)
        ],
        0.0034,
        steel,
    )
    cord(
        "Hook",
        [
            (
                0.028 * cos(t * 0.081) * cos(direction),
                0.028 * cos(t * 0.081) * sin(direction),
                1.76 + 0.032 * sin(t * 0.081),
            )
            for t in range(54)
        ],
        0.0038,
        steel,
    )
    for s in (-1, 1):
        cord(
            "Maple shoulder",
            [
                (s * t * 0.214, 0, 1.653 - 0.073 * t + 0.009 * sin(pi * t))
                for t in [i / 24 for i in range(25)]
            ],
            0.0157,
            oat,
        )
    rod((-0.201, 0, 1.578), (0.201, 0, 1.578), 0.006, walnut)
    roundel("Ferrule", (0, 0, 1.667), 0.009, 0.024, brass)

    def cloth(u, v):
        a = tau * u
        narrow = exp(-(((v - 0.31) / 0.141) ** 2))
        fullness = (
            0.267
            if bag
            else 0.194
            + 0.018 * v
            - (0.048 if robe else 0.019) * narrow
            + (0.112 * v * v if robe else 0)
        )
        neck = (
            0.137 + 0.863 * min(1, v * drop / 0.117) ** 0.57
            if bag
            else 0.53 + 0.47 * min(1, v * drop / 0.077) ** 0.6
        )
        fold = (
            sin(13 * a + ph + 0.86 * sin(4 * v + 3 * a))
            + 0.59 * cos(23 * a + ph + 4 * v)
            + 0.24 * sin(37 * a + v * 8 + sin(5 * a))
        )
        pinch = 0.008 * sin(56 * v + 7 * a + ph) * exp(-(((v - 0.182) / 0.156) ** 2))
        z = 1.644 - drop * v - 0.044 * abs(cos(a)) ** 1.9 * (1 - v) ** 6
        z += 0.014 * fold * v**4 + 0.032 * v * v * cos(3 * a + ph)
        if robe:
            z -= 0.123 * max(0, -sin(a)) ** 6 * exp(-v * 16)
        return (
            (fullness + 0.01 * fold * v) * neck * cos(a) + 0.023 * sin(4 * v + ph) * v,
            (0.063 + 0.009 * fold + 0.005 * v * fold + pinch - 0.017 * narrow) * sin(a) * neck
            + 0.012 * sin(5 * v + 2 * a + ph) * v,
            z,
        )

    surface("Dust cover" if bag else "Costume", m, 124, 64, cloth, True, 0.0018)
    for v in (0, 0.087, 0.981, 1) if bag else (0.002, 0.964, 0.996):
        cord(
            "Bound edge",
            [cloth(i / 164, v) for i in range(164)],
            0.0021,
            leather if bag else lining,
            True,
        )
    if bag:
        for u in [0.002, 0.496, 0.733, 0.756]:
            cord("Welt", [cloth(u, j / 92) for j in range(93)], 0.0029, leather)
        for i in range(8):
            x, y, z = cloth(0.746, 0.087 + i * 0.12)
            disk((x, y - 0.003, z), 0.0104, 0.004, ivory, 0.0016)
            for s in [-1, 1]:
                disk((x + 0.003 * s, y - 0.005, z), 0.0014, 0.0007, coal)
        return
    for s in [-1, 1]:

        def sleeve(u, v):
            a = tau * u
            w = 0.059 - 0.018 * v + 0.013 * cos(a + ph) * sin(4 * v)
            w += 0.006 * sin(33 * v + 2 * a + ph) * exp(-(((v - 0.605) / 0.203) ** 2))
            w *= min(1, (0.015 + v) * 9) ** 0.64
            return (
                s * (0.188 + 0.057 * sin(2.43 * v + s * 0.232) + w * cos(a)),
                -0.047 * v + 0.016 * s * sin(3 * v + ph) + w * sin(a) - 0.009 * sin(7 * v + ph),
                1.591 - (0.196 if robe else 0.616) * v + 0.015 * cos(a) * v,
            )

        surface("Sleeve", m, 60, 61, sleeve, True, 0.0025)
        for v in (0.913, 0.988):
            cord(
                "Cuff", [sleeve(i / 64, v) for i in range(64)], 0.0031, gold if robe else lining, True
            )
        if not robe:
            if s < 0:
                facing(
                    "Folded shirt front",
                    (
                        [(-0.063, -0.054, 1.632), (-0.028, -0.083, 1.505), (0, -0.084, 1.365)],
                        [(0.063, -0.054, 1.632), (0.028, -0.083, 1.505), (0, -0.084, 1.365)],
                    ),
                    ivory,
                )
                for z in (1.555, 1.515, 1.475):
                    disk((0, -0.091, z), 0.0048, 0.003, brass)
            for j in range(3):
                x, y, z = sleeve(0.749, 0.852 + j * 0.044)
                disk((x, y, z), 0.0057, 0.0028, brass)

            def seam(xs, ys, zs):
                return [(s * x, y, z) for x, y, z in zip(xs, ys, zs)]

            facing(
                "Satin revers",
                (
                    seam(
                        [0.074, 0.054, 0.039, 0.006],
                        [0.007, -0.085, -0.092, -0.083],
                        [1.656, 1.578, 1.47, 1.304],
                    ),
                    seam(
                        [0.102, 0.137, 0.124, 0.009],
                        [-0.014, -0.079, -0.085, -0.084],
                        [1.645, 1.525, 1.55, 1.305],
                    ),
                ),
                lining,
                0.004,
                brass,
            )
            facing(
                "Flap",
                (
                    [(s * 0.053, -0.082, 1.161), (s * 0.055, -0.081, 1.116)],
                    [(s * 0.168, -0.061, 1.18), (s * 0.164, -0.072, 1.141)],
                ),
                m,
            )
    if not robe:
        for j in range(4):
            disk((0.007, -0.079, 1.308 - j * 0.081), 0.0105, 0.005, brass, 0.002)
        cord("Front edge", [cloth(0.748, j / 92) for j in range(93)], 0.0018, lining)
    else:
        for i in range(2):
            for j in range(83):
                u = 0.505 + 0.486 * (j + 0.45 * i) / 83
                x, y, z = cloth(u, 0.979 - 0.012 * i + 0.005 * sin(j * 0.36))
                disk(
                    (x, y - 0.003, z), U(0.0038, 0.0059), 0.0015, gold if j % 4 else brass
                ).rotation_euler.y = U(-0.6, 0.6)
        for v in [0.288, 0.303, 0.313]:
            cord("Sash", [cloth(i / 164, v) for i in range(164)], 0.005, lining, True)


def laundry():
    # Split willow over vertical stakes. Offset every pick by half a wave.
    wicker = [
        texture(c, 89, 0.55, (1, 1, 8))
        for c in ["#ae7546", "#8f5535", "#b47e53", "#955c39", "#b47441"]
    ]

    def point(t, z, d=0):
        a = t * tau
        r = (abs(cos(a)) ** 7 + abs(sin(a)) ** 7) ** (-1 / 7)
        return (r * (0.409 + 0.043 * z + d) * cos(a), r * (0.212 + 0.024 * z + d) * sin(a), z)

    surface("Basket lining", leather, 124, 4, lambda u, v: point(u, 0.031 + v * 0.556, -0.012), True)
    for i in range(88):
        rod(point(i / 88, 0.024), point(i / 88, 0.596), 0.0064, R.choice(wicker))
    for j in range(50):
        z = 0.036 + 0.011 * j

        def cane(u, v):
            return point(
                u, z + 0.012 * v + 0.0012 * sin(31 * u + j), 0.0075 * cos(88 * pi * u + j * pi)
            )

        surface("Willow", R.choice(wicker), 440, 1, cane, True, 0.0024)
    for z in [0.022, 0.578, 0.602, 0.647]:
        for j in range(2):
            cord(
                "Twisted rim",
                [
                    point(
                        i / 640,
                        z + 0.004 * cos(i * tau / 8 + j * pi),
                        0.005 + 0.004 * sin(i * tau / 8 + j * pi),
                    )
                    for i in range(640)
                ],
                0.007,
                walnut if z == 0.022 else oat,
                True,
            )
    box("Lid", (0, 0, 0.622), (0.881, 0.461, 0.06), wicker[3], 0.029)
    for j in range(29):
        x = (j - 14) * 0.028
        box("Split cane", (x, 0, 0.65), (0.026, 0.414, 0.009), R.choice(wicker), 0.004)
    for x in [-0.262, 0.248]:
        for y in (-0.245, 0.24):
            box("Belt", (x, y, 0.332), (0.049, 0.011, 0.628), leather, 0.004)
        box("Strap", (x, -0.003, 0.654), (0.049, 0.494, 0.014), leather, 0.005)
        box("Flap", (x, -0.255, 0.453), (0.046, 0.011, 0.348), leather, 0.004)
        for i in range(9):
            disk((x, -0.262, 0.299 + i * 0.023), 0.0038, 0.003, coal)
        for s in [-1, 1]:
            cord("Stitch", [(x + s * 0.018, -0.262, z) for z in [0.287, 0.618]], 0.00085, oat)
        face_frame(x, -0.263, 0.439, 0.064, 0.079, 0.009, brass)
        rod((x, -0.266, 0.399), (x, -0.274, 0.473), 0.0039, gold)
        disk((x, -0.253, 0.092), 0.008, 0.007, brass)
    for s in [-1, 1]:
        cord(
            "Rope handle",
            rounded_path(
                [
                    (s * (0.438 + 0.305 * (0.47 - z)), j, z)
                    for j, z in [(-0.097, 0.47), (-0.133, 0.31), (0.101, 0.31), (0.098, 0.47)]
                ],
                0.066,
            ),
            0.02,
            oat,
        )
        for y in [-0.102, 0.101]:
            box("Keeper", (s * 0.433, y, 0.47), (0.026, 0.053, 0.108), leather, 0.012)
    for i in range(12):
        disk(((i - 5.5) * 0.062, -0.243, 0.623), 0.0054, 0.006, brass)


def callboard():
    felt = texture("#4e2327", 116, 0.79, pile=0.22)
    box("Call board", (0, 0, 0), (0.828, 0.042, 0.558), felt, 0.006)
    face_frame(0, -0.017, 0, 0.833, 0.551, 0.037, walnut)
    face_frame(0, -0.032, 0, 0.809, 0.532, 0.007, brass)
    for i, (x, z, w, h) in enumerate(
        [
            (-0.259, 0.058, 0.184, 0.286),
            (0.234, 0.049, 0.186, 0.201),
            (-0.069, 0.113, 0.147, 0.137),
            (-0.14, -0.144, 0.204, 0.117),
            (0.063, -0.052, 0.145, 0.272),
            (0.259, -0.146, 0.165, 0.08),
        ]
    ):
        m = texture(R.choice(["#e9d3ae", "#daa68b", "#ecdfcd", "#efbd93"]), 127)
        a = U(-0.16, 0.144)

        def sheet(u, v):
            s, t = w * (u - 0.5), h * (v - 0.5)
            return (
                x + s * cos(a) - t * sin(a),
                -0.0255 - 0.0018 * i - 0.0016 * sin(u * 11 + v * 4) - 0.014 * u**4 * (1 - v) ** 5,
                z + t * cos(a) + s * sin(a) + 0.004 * sin(8 * u) * (1 - v) ** 6,
            )

        surface("Blank notice", m, 24, 18, sheet, thickness=0.00034)
        xx, yy, zz = sheet(U(0.37, 0.59), 0.924)
        rod((xx, -0.018, zz), (xx, yy - 0.008, zz), 0.0015, steel)
        ball("Tack", (xx, yy - 0.007, zz), (0.006, 0.004, 0.006), gold if i % 2 else red)
    for j in range(20):
        disk((U(-0.384, 0.38), -0.022, U(-0.243, 0.246)), 0.00183, 0.002, coal)


def extinguisher():
    copper = texture("#e38648", 53, 0.285, (1, 1, 5), 0.000138, 0.84)
    p = Patina(copper)
    p.tint("#612b21", p.mask(p.noise(12), 0.56, 4.7))
    for z in (0.27, 0.655):
        box("Wall anchor", (0, 0.111, z), (0.085, 0.083, 0.108), coal, 0.007)
        ring((0, 0, z), 0.097, 0.005, coal)
    lathe(
        "Copper cylinder",
        (0, 0, 0.15),
        [
            (0, 0),
            (0.074, 0),
            (0.092, 0.014),
            (0.093, 0.036),
            (0.093, 0.546),
            (0.091, 0.559),
            (0.081, 0.581),
            (0.056, 0.596),
            (0.041, 0.603),
            (0.041, 0.629),
            (0, 0.63),
        ],
        copper,
        104,
    )
    for z, r in [
        (0.173, 0.099),
        (0.201, 0.096),
        (0.682, 0.096),
        (0.711, 0.092),
        (0.752, 0.053),
        (0.779, 0.049),
    ]:
        ring((0, 0, z), r, 0.0045, brass)
    for j in range(16):
        ball("Peened rivet", (-0.062, -0.069, 0.224 + 0.029 * j), (0.004,) * 3, brass)
    roundel("Cap", (0, 0, 0.788), 0.056, 0.035, brass, 0.005)
    roundel("Plunger", (0, 0, 0.844), 0.012, 0.101, steel)
    roundel("Knob", (0, 0, 0.901), 0.043, 0.028, gold, 0.008)
    for i in range(20):
        a = tau * i / 20
        roundel("Grip", (0.055 * cos(a), 0.055 * sin(a), 0.787), 0.003, 0.024, gold, 0.001)
    cord(
        "Handle",
        rounded_path(
            [
                (-0.047, 0, 0.799),
                (-0.134, 0, 0.879),
                (-0.111, 0, 0.936),
                (0.113, 0, 0.936),
                (0.132, 0, 0.867),
                (0.046, 0, 0.798),
            ],
            0.041,
        ),
        0.008,
        brass,
    )
    cord(
        "Rubber hose",
        rounded_path(
            [
                (0.056, 0, 0.735),
                (0.144, 0, 0.771),
                (0.179, -0.015, 0.684),
                (0.179, -0.018, 0.181),
                (0.138, -0.074, 0.127),
                (0.082, -0.086, 0.159),
                (0.106, -0.082, 0.444),
            ],
            0.051,
        ),
        0.011,
        coal,
    )
    rod((0.106, -0.082, 0.427), (0.113, -0.08, 0.555), 0.018, gold, "Nozzle", 0.006)
    for z in [0.441, 0.468]:
        ring((0.107, -0.082, z), 0.0165, 0.002, brass)
    lamp((-0.326, -0.53, 0.841), 3.1, "#ffddac", 0.229, (0, 0, 0.66), True)


def backstage_tools():
    from gr_props import stool

    pivot("Hamper", (2.202, -0.375, 0), laundry, -0.172)
    pivot("Wing notices", (-2.148, -0.055, 1.492), callboard)
    pivot("Soda acid", (-0.897, -0.171, 0), extinguisher)
    pivot("Stool", (-5.569, -0.514, 0), stool, 0.146)
    for x, y in [(2.983, -0.273), (-1.976, -0.245), (-2.299, -0.201)]:
        box("Stage weight", (x, y, 0.063), (0.284, 0.208, 0.126), coal, 0.018)
        cord(
            "Cast grip",
            rounded_path(
                [
                    (x + u, y, h)
                    for u, h in [(-0.089, 0.095), (-0.079, 0.219), (0.081, 0.219), (0.092, 0.095)]
                ],
                0.032,
            ),
            0.015,
            steel,
        )
        for u in [-0.103, 0.1]:
            roundel("Boss", (x + u, y, 0.122), 0.029, 0.011, steel, 0.003)
    for x, y in [(-2.158, -0.29), (2.909, -0.358)]:
        z = 0.245 if x < 0 else 0.262
        for i in range(6):
            r = U(0.162, 0.204)
            cord(
                "Coiled cable",
                [
                    (x + r * cos(a), y + (r + 0.017) * sin(a), z + 0.019 * i + 0.005 * sin(a * 3 + i))
                    for a in (j * tau / 101 for j in range(101))
                ],
                0.0098,
                coal,
                True,
            )
        cord(
            "Tail",
            rounded_path(
                [
                    (x - 0.18, y, z + 0.086),
                    (x - 0.245, y - 0.089, 0.24),
                    (x - 0.21, y - 0.16, 0.016),
                    (x - 0.029, y - 0.234, 0.014),
                ],
                0.081,
            ),
            0.008,
            coal,
        )
        rod((x - 0.04, y - 0.23, 0.016), (x + 0.025, y - 0.253, 0.017), 0.016, steel)
    x = -4.743
    rod((x, -0.282, 0.164), (x - 0.273, -0.104, 1.744), 0.0156, oat)
    ball("Rounded handle", (x - 0.273, -0.104, 1.744), (0.0159,) * 3, oat)
    for _ in range(216):
        dx = U(-0.142, 0.137)
        dy = U(-0.038, 0.036)
        rod(
            (x + dx, -0.288 + dy, U(0.005, 0.022)),
            (x + 0.174 * dx - 0.029, -0.263 + 0.59 * dy, U(0.295, 0.336)),
            0.0038,
            R.choice([oat, dust, walnut]),
            "Broomcorn",
        )
    for z in [0.167, 0.186, 0.2, 0.253, 0.269, 0.282]:
        cord(
            "Binding",
            [
                (
                    x - 0.015 + (0.157 - z * 0.388) * cos(a),
                    -0.274 + 0.038 * sin(a),
                    z + 0.006 * cos(a),
                )
                for a in (j * tau / 62 for j in range(62))
            ],
            0.0045,
            red if z < 0.23 else brass,
            True,
        )


def roller_marks():
    # A doubled selvedge seam on the rotating barrel.
    for z in [0.011, 0.014, 0.018]:
        rod((-0.909, -sqrt(0.041**2 - z * z), z), (0.909, -sqrt(0.041**2 - z * z), z), 0.00146, oat)
    for i in range(19):
        x = 0.091 * (i - 9)
        rod((x, -0.039, 0.014), (x + 0.038, -0.039, 0.014), 0.0011, walnut)


def ratchet():
    key = texture("#e0a859", 98, 0.369, (1, 1, 5), 0.000063, 0.49)
    for s in [-1, 1]:
        x = 0.872 * s
        for i in [-1, 1]:
            ring((x + i * 0.027, 0, 0), 0.048, 0.0025, brass).rotation_euler.y = pi / 2
        roundel("Spring boss", (x, 0, 0), 0.047, 0.054, walnut, 0.002).rotation_euler.y = pi / 2
        surface(
            "Brass winding key",
            key,
            22,
            3,
            lambda u, v: (x + 0.052 * (v - 0.5), 0.049 * cos(u * 1.76), 0.049 * sin(u * 1.76)),
        )
        for a in [0.1, 1.585]:
            rod(
                (x - 0.023, 0.048 * cos(a), 0.048 * sin(a)),
                (x + 0.023, 0.048 * cos(a), 0.048 * sin(a)),
                0.003,
                gold,
            )


def antimacassar(back):
    linen = texture("#ddd2b3", 79, 0.814, pile=0.29)
    g.weave(linen, 0.00143, 0.00031)

    def lace(u, v):
        w = 0.52 + 0.54 * (u - 0.5) + 0.012 * sin(v * 4.2)
        f = min(v / 0.631, 1)
        x, y, z = back(w, 0.673 + 0.327 * f)
        a = pi * min(1, max(0, (v - 0.631) / 0.255))
        return (
            x,
            0.214
            + 0.037 * f
            + 0.114 * (1 - cos(a))
            + 0.017 * min(a / pi, 1) ** 2
            + 0.008 * sin(36 * u + 5 * v)
            - 0.292 * (w - 0.5) ** 2,
            z
            + 0.024
            + 0.036 * sin(a)
            - 0.005 * cos(87 * u) * (1 - v) ** 3
            - max(v - 0.886, 0) * 0.762,
        )

    surface("Antimacassar", linen, 140, 74, lace, thickness=0.003)
    for v in [0.012, 0.056, 0.074]:
        cord("Embroidered band", [lace(i / 128, v) for i in range(129)], 0.00177, oat)
    for j in range(32):
        x, y, z = lace(j / 32, 0)
        cord(
            "Scallop",
            [
                (x + 0.009 * cos(a), y - 0.002, z - 0.004 + 0.011 * sin(a))
                for a in [i * tau / 26 for i in range(26)]
            ],
            0.00167,
            ivory,
            True,
        )


def newspaper():
    wood = g.walnut_veneer()
    for s in [-1, 1]:
        for t in [-1, 1]:
            rod(
                (s * 0.176, t * 0.123, 0.016),
                (s * 0.129, t * 0.119, 0.602),
                0.013,
                walnut,
                "Spindle",
                0.023,
            )
    box("Magazine shelf", (0, 0, 0.261), (0.345, 0.27, 0.023), wood, 0.005)
    box("End table", (0, 0, 0.618), (0.429, 0.332, 0.053), wood, 0.023)
    box("Edge inlay", (0, 0, 0.621), (0.432, 0.335, 0.006), brass, 0.0026)
    page = texture("#e6d8b7", 185, 0.79)
    printed = page.copy()
    ink = Patina(printed)
    plate = ink.node(
        "TexImage", extension="EXTEND", image=bpy.data.images.load(str(LIB.with_name("evening.png")))
    )
    plate.image.colorspace_settings.name = "Non-Color"
    plate.image.pack()
    ink.tint("#1c1517", plate.outputs[0])

    def fold(u, v):
        return (
            -0.179 + 0.234 * u + 0.036 * v,
            0.123 - 0.337 * v + u * 0.02,
            0.675
            + 0.006 * cos(5 * u + 2 * v)
            + 0.013 * (1 - u) ** 5
            - 0.081 * max(0, (v - 0.76) * 4.166) ** 1.461,
        )

    # The stack compresses over the rounded edge, then the leaves splay
    # again. Constrain thickness along the same fold rather than sliding
    # the lower leaves forwards through the face of the newspaper.
    for j in range(6):
        depth = 6 - j
        dx, dy = U(-0.003, 0.003), U(-0.002, 0.002)

        def under(u, v):
            x, y, z = fold(u, v)
            bend = exp(-(((v - 0.868 - 0.066 * (u - 0.5)) / 0.091) ** 4))
            stack = 0.003 * depth
            gap = stack + bend * (0.00265 + 0.00047 * (depth - 1) - stack)
            flat = max(0, 1 - 1.38 * v)
            return (x + dx * flat, y + dy * flat, z - gap)

        surface("Folded newsprint", page, 76, 200, under, thickness=-0.000172)

    # A short front flap on the long backing sheet. Follow the actual paper
    # distance around its lip and back up inside the fold, so the type on the
    # return stays in register with the visible tops of all four columns.
    rows = [j / 200 for j in range(201)]
    path = [V(fold(0.5, v)) for v in rows]
    turn = 12
    last = 200 + turn + 14

    def outside(u, t):
        j = round(t * last)
        if j <= 200:
            return fold(u, rows[j])
        a = min(1, (j - 200) / turn) * pi
        v = rows[200 - max(0, j - 200 - turn)]
        x, y, z = fold(u, v)
        return (
            x,
            y + 0.00051 * (1 - cos(a)) - 0.00036 * sin(a),
            z - 0.00036 * (1 - cos(a)) - 0.00051 * sin(a),
        )

    path.extend(V(outside(0.5, j / last)) for j in range(201, last + 1))
    distances = [0]
    for a, b in zip(path, path[1:]):
        distances.append(distances[-1] + (a - b).length)
    width = 76
    paper = surface("Front page", printed, width, last, outside, thickness=-0.00012)
    mesh = paper.data
    uv = mesh.uv_layers.new(name="Press")
    for loop in mesh.loops:
        row, col = divmod(loop.vertex_index, width + 1)
        uv.data[loop.index].uv = (col / width, 1 - (distances[row] - distances[146]) / 0.165)
    x, y = 0.147, -0.012
    lathe(
        "Pressed glass ashtray",
        (x, y, 0.645),
        [
            (0, 0),
            (0.051, 0),
            (0.063, 0.007),
            (0.068, 0.032),
            (0.063, 0.039),
            (0.053, 0.038),
            (0.045, 0.014),
            (0, 0.014),
        ],
        g.glass,
        88,
    )
    for i in range(4):
        a = i * pi / 2
        ball("Rest", (x + 0.058 * cos(a), y + 0.058 * sin(a), 0.68), (0.011, 0.011, 0.006), brass)
    for i in range(11):
        ball("Ash", (x + U(-0.024, 0.023), y + U(-0.013, 0.02), 0.661), (0.008, 0.005, 0.002), coal)


def sitting_room():
    paper = texture("#a47a63", 37, 0.816, depth=0.00036)
    wall = Patina(paper)
    wall.tint("#bfa285", wall.mask(wall.noise(2.8, (2, 1, 0.3)), 0.409, 1.76))
    box("Floor", (0, 4.648, 0.219), (5.36, 4.389, 0.096), walnut)
    rug = texture("#682634", 187, 0.916, pile=0.3)
    box("Turkey rug", (-0.09, 3.422, 0.274), (2.791, 1.411, 0.014), rug, 0.006)
    for y in (2.788, 2.822, 3.98):
        box("Woven band", (0, y, 0.281), (2.639, 0.011, 0.002), oat)
        for i in range(52):
            box(
                "Motif",
                (-1.25 + i * 0.049, y + 0.028, 0.282),
                (0.024, 0.024, 0.001),
                leather,
                0,
                pi / 4,
            )
    for side in [-1, 1]:
        box("Return", (side * 2.51, 4.128, 1.783), (0.137, 3.29, 3.034), paper)
    for l, r in [(-2.54, -1.38), (-0.502, 2.54)]:
        box("Paper", ((l + r) / 2, 5.383, 1.714), (r - l, 0.119, 2.911), paper)
        box("Skirt", ((l + r) / 2, 5.307, 0.37), (r - l, 0.054, 0.21), walnut, 0.006)
        box("Chair rail", ((l + r) / 2, 5.302, 1.054), (r - l, 0.055, 0.066), walnut, 0.006)
    for i in range(6):
        x = -0.432 + i * 0.478
        box("Wallpaper seam", (x, 5.321, 1.837), (0.0045, 0.002, 2.531), dust)
    # Faded block-printed leaves with a little variation in the ground.
    printmat = texture("#a77963", 93, 0.796)
    for i in range(12):
        for j in range(8):
            x = -0.336 + 0.353 * j + 0.112 * (i % 2)
            z = 0.593 + 0.216 * i
            for s in [-1, 1]:
                path = [
                    (x + s * (0.007 + 0.041 * sin(t * pi)), 5.321, z + 0.068 * t)
                    for t in (k / 19 for k in range(20))
                ]
                cord("Faded leaf", path, 0.0019, printmat)
    box("Ceiling", (0, 4.326, 3.102), (5.187, 3.769, 0.107), ivory)
    box("Cornice", (0, 5.217, 2.98), (5.092, 0.202, 0.151), ivory, 0.017)
    x = 0.016
    roundel("Rose", (x, 4.21, 3.035), 0.178, 0.039, ivory, 0.013)
    rod((x, 4.21, 2.48), (x, 4.21, 3.05), 0.008, brass)
    ball("Opaline pendant", (x, 4.21, 2.358), (0.199, 0.199, 0.127), paint("#ffdab4", 0.39, 0, 3.21))
    for z in [2.34, 2.363]:
        ring((x, 4.21, z), 0.198, 0.005, brass)
    lamp((x, 4.21, 2.162), 35, "#ffc492", 0.212)
    box("Above the door", (-0.937, 5.388, 2.693), (0.89, 0.121, 0.853), paper)
    box("Dark hall", (0, 6.799, 1.876), (5.318, 0.133, 3.253), shell)
    box("Hall return", (-0.323, 6.082, 1.87), (0.149, 1.413, 3.27), leather)
    for w, h, d in [(0.903, 2.046, 0.088), (1.005, 2.142, 0.031)]:
        face_frame(-0.94, 5.274, 1.269, w, h, d, walnut)

    def ajar():
        box("Hall door", (0.432, 0, 1.292), (0.855, 0.057, 2.029), shell, 0.007)
        for z, h in [(0.74, 0.678), (1.747, 0.826)]:
            face_frame(0.426, -0.035, z, 0.616, h, 0.039, walnut)
        ball("Knob", (0.774, -0.064, 1.187), (0.039,) * 3, brass)

    pivot("Door to hall", (-1.38, 5.241, 0), ajar, -0.761)
    lamp((-0.629, 5.939, 1.47), 13, "#a5aaff", 0.591, (-0.998, 6.716, 1.976))
    x, z = 0.619, 1.932
    for w, h, d, m in [(0.557, 0.416, 0.039, walnut), (0.503, 0.363, 0.014, brass)]:
        face_frame(x, 5.295, z, w, h, d, m)
    box("Faded mount", (x, 5.299, z), (0.497, 0.015, 0.361), oat)
    image = texture("#63434b", 9, 0.884)
    p = Patina(image)
    p.tint("#b28263", p.mask(p.noise(3, (0.78, 1, 1.76)), 0.457, 3.93))
    box("Faded print", (x, 5.286, z), (0.403, 0.009, 0.272), image)
    pivot("Evening paper", (-0.307, 3.025, 0.273), newspaper, -0.091)


def wax_surface(image, number, mat):
    """Pressed wax on the first surface. Preserve a transparent border at
    the edges of the mesh for filtering, and let the map supply fine drag."""
    import numpy as np

    w, h = image.size
    rgba = np.empty(w * h * 4, dtype="f")
    image.pixels.foreach_get(rgba)
    step = 5
    w, h = w // step, h // step
    alpha = rgba[3::4].reshape(h, step, w, step)
    active = alpha.max(axis=(1, 3)) > 0
    pressure = alpha.mean(axis=(1, 3))
    for axis in [0, 1]:
        active = active | np.roll(active, 1, axis) | np.roll(active, -1, axis)
    height = np.zeros((h + 1, w + 1), dtype="f")
    for r in [0, 1]:
        for c in [0, 1]:
            height[r : r + h, c : c + w] += pressure * 0.25
    r, c = np.nonzero(active)
    corners = (r * (w + 1) + c)[:, None] + np.array([0, 1, w + 2, w + 1])
    used, indices = np.unique(corners.ravel(), return_inverse=True)
    y, x = np.divmod(used, w + 1)
    xyz = np.column_stack(
        (x * 2.34 / w - 1.17, -0.000046 - 0.000387 * height[y, x], y * 1.04 / h - 0.52)
    )
    me = bpy.data.meshes.new("Wax deposit")
    me.vertices.add(len(used))
    me.vertices.foreach_set("co", xyz.astype("f").ravel())
    me.loops.add(indices.size)
    me.loops.foreach_set("vertex_index", indices.astype("i").ravel())
    me.polygons.add(len(r))
    me.polygons.foreach_set("loop_start", np.arange(0, len(r) * 4, 4, dtype="i"))
    me.polygons.foreach_set("use_smooth", np.ones(len(r), dtype=bool))
    me.update(calc_edges=True)
    me.materials.append(mat)
    o = g.attach(bpy.data.objects.new(f"Rouge {number}", me))
    o.location = (0, 0, CENTRE)
    return o


def foxing(m):
    p = Patina(m)
    l = p.l
    # Water entered at the rebate, locally lifting the silver. Keep
    # separate scales for the pale veil, the tide lines and bare patches.
    x = p.band(l("ABSOLUTE", p.x), 1.17, 0.046)
    z = p.band(l("ABSOLUTE", p.z), 0.52, 0.041)
    edge = l("MAXIMUM", x, z)
    wet = l("ADD", l("MULTIPLY", 0.28, l("MINIMUM", x, z)), edge)
    field = l("ADD", p.noise(111), l("MULTIPLY", 0.66, p.noise(18)))
    field = l("ADD", field, l("MULTIPLY", 0.33, p.noise(358)))
    bloom = l("ADD", field, l("MULTIPLY", 0.364, wet))

    def loss(t, slope):
        return l(
            "MULTIPLY",
            l("MINIMUM", 1, l("MULTIPLY", 3, edge)),
            l("MINIMUM", 1, l("MAXIMUM", 0, p.mask(bloom, t, slope))),
        )

    cloud = loss(1.30, 4.1)
    bare = loss(1.435, 17)
    p.tint("#c8b7a4", cloud)
    p.tint("#9c8070", loss(1.392, 12))
    p.set(p.bs.inputs["Metallic"], l("MULTIPLY_ADD", cloud, -0.68, 1))
    mix = p.node("MixShader")
    p.set(mix.inputs[0], bare)
    p.set(mix.inputs[1], p.bs.outputs[0])
    p.set(mix.inputs[2], p.node("BsdfTransparent").outputs[0])
    p.set(p.tree.nodes["Material Output"].inputs[0], mix.outputs[0])
    dirt = p.mask(p.noise(436), 0.692, 0.654)
    p.tint("#b89a8d", dirt)
    finish = l("ADD", 0.028, l("ADD", l("MAXIMUM", 0, dirt), l("MULTIPLY", 0.42, cloud)))
    # The haze left by previous wipes reduces reflected contrast. Bypass
    # both adjustments for the original mirror.
    density = p.node("MixRGB", name="Silver density", blend_type="MULTIPLY")
    p.set(density.inputs[0], 0)
    p.set(density.inputs[1], p.base.links[0].from_socket)
    p.set(density.inputs[2], (0.39, 0.48, 0.56, 1))
    p.set(p.base, density.outputs[0])
    finish.node.name = "Silver roughness"
    p.set(p.bs.inputs["Roughness"], finish)


def residue(wood):
    """Old rings in the polish and very thin traces picked up by a cloth."""
    p = Patina(wood)
    l = p.l
    crumbs = p.noise(214)
    for x, y, r in [
        (-0.904, -0.298, 0.045),
        (-0.893, -0.321, 0.044),
        (-0.166, -0.16, 0.04),
        (0.581, -0.426, 0.042),
        (0.777, -0.431, 0.037),
        (0.755, -0.428, 0.036),
        (-0.288, -0.526, 0.044),
    ]:
        radial = p.distance(p.xyz, (x, y + 0.302, 0.007))
        wet = l("MULTIPLY", p.band(radial, r, 0.0041), p.mask(crumbs, 0.35, 2.49))
        p.tint("#ca8c62", wet)
        p.tint("#3d1818", l("MULTIPLY", p.band(radial, r + 0.003, 0.0019), p.mask(crumbs, 0.474, 4)))
    for x, y, r in [(-0.365, -0.438, 0.119), (0.225, -0.255, 0.061), (-0.44, -0.51, 0.062)]:
        d = p.distance(p.xyz, (x, y + 0.302, 0.007))
        intensity = l("ADD", p.band(d, 0, r), l("MULTIPLY_ADD", crumbs, 1.19, -0.594))
        p.tint("#f9bf8f", p.mask(intensity, 0.45, 2.28))
    for x, y, a in [(-0.825, -0.188, 0.44), (0.318, -0.571, -0.179)]:
        for r, m in [(0.006, walnut), (0.004, coal)]:
            ball(
                "Scorch", (x, y, TOP + 0.000018), (r * 3, r, 0.00018 if m == coal else 0.00013), m
            ).rotation_euler.z = a
    marks = [
        texture(c, 156, 0.487, depth=0.00007)
        for c in ["#91162b", "#b13936", "#973932", "#9c473a", "#ab6252"]
    ]
    for x, y, w, h, a in [
        (-0.239, -0.36, 0.077, 0.011, -0.588),
        (-0.623, -0.387, 0.111, 0.015, 0.296),
        (0.399, -0.36, 0.098, 0.012, -0.36),
        (0.761, -0.251, 0.186, 0.019, 0.249),
        (-0.069, -0.313, 0.161, 0.021, 0.348),
    ]:
        for i in range(23):
            j = U(-h, h)
            t = U(0, 0.5)
            d = U(0.036, 0.646)
            m = marks[R.randrange(3) if abs(j) < 0.33 * h and w < 0.134 else R.randrange(2, 5)]

            def smear(u, v):
                q = u * d + t - 0.5
                f = q * w
                b = j + q * q * 0.021 + (v - 0.5) * 0.0031 * sin(pi * u) ** 0.63
                return (
                    x + f * cos(a) - b * sin(a),
                    y + b * cos(a) + f * sin(a),
                    TOP + 0.000024 + i * 0.000003,
                )

            surface("Rouge dragged by rag", m, 16, 1, smear)


def handglass():
    # Face down, with a stepped scalloped back and a handle of tortoiseshell.
    shellac = texture("#764028", 49, 0.311, (1, 3, 1), 0.000091)
    p = Patina(shellac)
    p.tint("#291523", p.mask(p.noise(84), 0.481, 9.6))
    p.tint("#bd6436", p.mask(p.noise(53), 0.621, 7.2))
    for z, r, d, m in [
        (0.004, 0.069, 0.007, brass),
        (0.009, 0.071, 0.009, shellac),
        (0.014, 0.065, 0.004, gold),
        (0.017, 0.061, 0.006, shellac),
    ]:
        roundel("Hand mirror", (0, 0, z), r, d, m, 0.0016).scale.y = 1.18
    for r in [0.048, 0.052, 0.067]:
        ring((0, 0, 0.013 if r > 0.064 else 0.0198), r, 0.00124, gold).scale.y = 1.18
    for i in range(45):
        a = tau * i / 45
        ball("Beaded edge", (0.063 * cos(a), 0.07434 * sin(a), 0.0164), (0.00152,) * 3, gold)
    h = lathe(
        "Handle",
        (-0.056, 0, 0.011),
        [
            (0.021, 0),
            (0.015, 0.025),
            (0.013, 0.04),
            (0.016, 0.043),
            (0.014, 0.052),
            (0.012, 0.061),
            (0.01, 0.097),
            (0.017, 0.145),
            (0.021, 0.157),
            (0.019, 0.167),
            (0.008, 0.176),
            (0, 0.177),
        ],
        shellac,
        68,
    )
    h.rotation_euler.y = -pi / 2
    h.scale.x = 0.501
    for x, r in [(-0.079, 0.016), (-0.092, 0.015), (-0.101, 0.015), (-0.202, 0.019)]:
        band = ring((x, 0, 0.011), r, 0.00167, gold)
        band.rotation_euler.y = pi / 2
        band.scale.x = 0.51


def atomiser():
    juice = paint("#be4f26", 0.248, 0.16)
    bulbmat = texture("#781933", 203, 0.753, depth=0.00032, pile=0.16)
    g.weave(bulbmat, 0.00141, 0.00018)
    lathe(
        "Scent",
        (0, 0, 0.007),
        [(0, 0), (0.029, 0), (0.037, 0.012), (0.038, 0.061), (0.035, 0.063), (0, 0.061)],
        juice,
        80,
    )
    lathe(
        "Cut glass",
        (0, 0, 0),
        [
            (0, 0),
            (0.033, 0),
            (0.04, 0.006),
            (0.042, 0.025),
            (0.041, 0.067),
            (0.035, 0.082),
            (0.016, 0.094),
            (0.015, 0.103),
            (0.01, 0.103),
            (0.011, 0.092),
            (0.031, 0.079),
            (0.038, 0.065),
            (0.038, 0.012),
            (0.03, 0.007),
            (0, 0.007),
        ],
        g.glass,
        96,
    )
    for j in range(24):
        a = tau * j / 24
        ball("Flute", (0.04 * cos(a), 0.04 * sin(a), 0.042), (0.00343, 0.00343, 0.035), g.glass)
    for z, r in [(0.007, 0.041), (0.078, 0.037), (0.098, 0.015), (0.103, 0.015), (0.119, 0.012)]:
        ring((0, 0, z), r, 0.00181, gold)
    roundel("Pump", (0, 0, 0.11), 0.014, 0.024, brass, 0.0022)
    roundel("Cap", (0, 0, 0.122), 0.012, 0.004, gold, 0.001)
    rod((-0.022, -0.008, 0.115), (0.023, 0, 0.115), 0.0052, gold)
    rod((-0.022, -0.008, 0.115), (-0.023, -0.008, 0.115), 0.002, coal)

    def tube(t):
        return V(
            (
                0.019 + 0.126 * t - 0.051 * t * t,
                0.018 * sin(5.4 * t),
                0.115 - 0.079 * t * t + 0.013 * sin(tau * t),
            )
        )

    cord("Hose", [tube(i / 88) for i in range(89)], 0.0048, bulbmat)
    for s in [0, pi]:
        cord(
            "Braid",
            [
                tube(i / 295)
                + 0.00469
                * V(
                    (
                        sin(i * 0.647 + s) * i / 295,
                        cos(i * 0.647 + s),
                        sin(i * 0.647 + s) * (1 - i / 295),
                    )
                )
                for i in range(296)
            ],
            0.00062,
            oat,
        )
    ball("Squeeze bulb", (0.093, -0.052, 0.027), (0.0264, 0.046, 0.0268), bulbmat)
    for y in [-0.011, -0.09]:
        rod((0.093, y - 0.007, 0.028), (0.093, y + 0.003, 0.028), 0.01, gold)
    for i in range(46):
        u = U(-0.018, 0.019)
        cord(
            "Silk tassel",
            [
                (
                    0.094 + u * t * t,
                    -0.095 - 0.057 * t,
                    0.003 + 0.026 * (1 - t) ** 2 + 0.002 * sin(t * 7 + i),
                )
                for t in (j / 21 for j in range(22))
            ],
            0.000653,
            bulbmat if i % 4 else gold,
        )


def blotter(x, y, r):
    # A crushed sheet, with turned over edges and an irregular central blot.
    mat = texture("#f9e1c8", 341, 0.923, depth=0.000237, pile=0.13)
    p = Patina(mat)
    dirty = p.l("ADD", p.noise(56, (1.5, 1, 1.2)), p.l("MULTIPLY", 0.387, p.band(p.x, 0.004, 0.032)))
    p.tint("#cf725f", p.mask(dirty, 0.831, 6.75))
    p.tint("#9e1231", p.mask(dirty, 0.928, 11.54))
    f = U(0, tau)

    def fold(u, v):
        t = (u - 0.5) * 2
        b = (v - 0.5) * 2
        a = sin(4 * t + f + 7 * v) + 0.6 * sin(13 * b - 2 * u) + 0.39 * cos(29 * t + 13 * v)
        q = cos(8 * u - 4 * v + f) + 0.52 * cos(18 * t + 9 * b) + 0.4 * sin(33 * u + 19 * v)
        h = 0.48 + 0.183 * a + 0.158 * q + 0.211 * (b**6 + t**6) + 0.14 * abs(sin(19 * b + 8 * t + f))
        return (r * (t + 0.217 * a - 0.195 * t**3), r * (0.843 * b + 0.221 * q - 0.17 * b**3), r * h)

    ob = surface("Blotted tissue", mat, 96, 96, fold, thickness=0.00029)
    ob.rotation_euler.z = f
    ob.location = (x, y, TOP - min(v.co.z for v in ob.data.vertices) + 0.00009)


def makeup_tins():
    tin = texture("#ab9680", 134, 0.366, (1, 1, 13), 0.000067, 0.826)
    for x, y, r, c in [
        (0.032, -0.203, 0.041, "#831632"),
        (0.117, -0.165, 0.037, "#eca782"),
        (0.104, -0.259, 0.041, "#bc5a41"),
        (-0.033, -0.265, 0.037, "#3b252c"),
        (-0.821, -0.231, 0.035, "#e1ad81"),
    ]:
        m = texture(c, 142, 0.396, depth=0.000034)
        lathe(
            "Tin",
            (x, y, TOP),
            [
                (0, 0),
                (r - 0.004, 0),
                (r, 0.0017),
                (r, 0.019),
                (r - 0.003, 0.019),
                (r - 0.003, 0.003),
                (0, 0.003),
            ],
            tin,
            80,
        )
        for z in [0.004, 0.016, 0.019]:
            ring((x, y, TOP + z), r, 0.00093, steel if z == 0.016 else tin)
        phase = U(0, tau)

        def pigment(u, v):
            a = tau * u
            b = a + phase
            trough = exp(-12 * (v * sin(b) + 0.35 * v * v) ** 2 - 2 * v * v)
            return (
                x + (r - 0.0026) * v * cos(a),
                y + (r - 0.0026) * v * sin(a),
                TOP + 0.0155 - 0.0089 * trough + 0.00097 * v * sin(15 * v + 3 * b),
            )

        surface("Greasepaint", m, 73, 31, pigment, True)
        for j in range(3):
            cord(
                "Finger marks", [pigment(i / 75, j * 0.038 + 0.704) for i in range(4, 44)], 0.00028, m
            )
    for j, (x, y) in enumerate([(-0.063, -0.172), (-0.749, -0.184), (0.206, -0.125)]):
        for i in range(j + 1):
            z = TOP + 0.01 * i
            roundel("Loose lid", (x, y, z + 0.005), 0.041, 0.01, tin, 0.0019)
            ring((x, y, z + 0.006), 0.041, 0.0012, steel)
            ring((x, y, z + 0.01), 0.034, 0.00052, brass)


def vanities():
    from gr_props import coffee

    cup = pivot("Cold coffee", (0.549 - 0.257, -0.272 - 0.158, TOP - 0.747), coffee)
    for obj in cup.children:
        if obj.type == "CURVE" and abs(obj.location.x - 0.302) < 0.001:
            handle = obj.data.splines[0]
            handle.use_cyclic_u = False
            for i, knot in enumerate(handle.points):
                v = i / (len(handle.points) - 1)
                a = pi * (v - 0.5)
                knot.co = (-0.006 + 0.005 * v + 0.029 * cos(a), 0.022 * sin(a), 0, 1)
        if obj.name.startswith("Coffee"):
            obj.active_material = paint("#2a1617", 0.204)
    pivot("Dressing glass", (-0.748, -0.484, TOP), handglass, 0.225)
    pivot("Atomiser", (-0.55, -0.202, TOP), atomiser, 0.28)
    makeup_tins()
    for x, y, r in [
        (-0.553, -0.478, 0.052),
        (-0.605, -0.51, 0.031),
        (0.674, -0.541, 0.041),
        (0.746, -0.52, 0.044),
        (-0.998, -0.201, 0.031),
    ]:
        blotter(x, y, r)
