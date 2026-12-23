"""The Glass Room, M3. Metres, audience faces +Y. out is a directory or single still PNG.
Prepare the closed-circuit picture with club_tv.py in Blender and then project Python.
For a crane strip use shot=3 picks=1,11,20,30,35,48,58,69.
For a concert run with the full set use shot=d_band edits=1710:1949.
"""

import os, sys, traceback, json, time
from pathlib import Path
from math import pi, sin, cos, radians
import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import sr_kit as k
import gr_band

import gr_kit as kit
import gr_street as street
import gr_club_tv as tv
from gr_kit import material, box, ball, rod, place, Shader


def beacon(rig, back):
    # Give the kit emitters a luminous centre. Only the designated surfaces
    # receive spill, avoiding green indirect bounces into the rest of the set.
    objects = bpy.data.objects
    for part in ("led", "iris", "halo"):
        obj = objects["probe." + part]
        obj.visible_diffuse = obj.visible_glossy = False
        m = obj.active_material
        m.cycles.emission_sampling = "NONE"
        g = Shader(m)
        emission = next(n for n in g.tree.nodes if n.type == "EMISSION")
        strength = emission.inputs["Strength"]
        strength.driver_remove("default_value")
        if part == "halo":
            k.drive(strength, "default_value", None, rig, "sing", "7*x")
            continue
        if part == "led":
            radius = g.node("LayerWeight").outputs["Facing"]
        else:
            radius = g.math(
                "MULTIPLY",
                1 / (0.16 * k.PROBE_R),
                g.distance(g.node("TexCoord").outputs["Object"], (0, 0, 0)),
            )
        core = g.fade(radius)
        gain = g.node("Value").outputs[0]
        k.drive(gain, "default_value", None, rig, "led", "x")
        g.set(strength, g.math("MULTIPLY", gain, g.math("ADD", 3.2, g.math("MULTIPLY", 48, core))))
    # Glossy-only softboxes. Facing fades the silhouette of each card.
    cards = []
    for loc, scale, role in [
        ((-2.91, 2.05, 1.34), (0.23, 0.19, 0.52), "rim"),
        ((-1.52, 1.68, 1.31), (0.19, 0.26, 0.45), "key"),
    ]:
        cardmat = k.mat_emission("Silk reflection", role, 1)
        cardmat.cycles.emission_sampling = "NONE"
        g = Shader(cardmat)
        emission = next(n for n in g.tree.nodes if n.type == "EMISSION")
        facing = g.node("LayerWeight").outputs["Facing"]
        g.set(emission.inputs["Strength"], g.math("MULTIPLY", 5, g.fade(facing)))
        card = ball("Softbox", loc, scale, cardmat)
        cards.append(card)
        card.visible_camera = card.visible_shadow = card.visible_diffuse = False
    back.active_material = back.active_material.copy()
    for obj, reach, power in [(objects["probe.shell"], 0.14, 4), (back, 0.34, 0.92)]:
        m = obj.active_material
        m.cycles.emission_sampling = "NONE"
        g = Shader(m)
        b = g.tree.nodes["Principled BSDF"]
        if obj != back:
            g.set(b.inputs["Roughness"], 0.145)
        # Coordinates in LED space, including the kit's parent scale.
        pos = g.node("TexCoord", object=objects["probe.led"]).outputs["Object"]
        d = g.math("MULTIPLY", rig.scale.x / reach, g.distance(pos, (0, 0, 0)))
        gain = g.node("Value").outputs[0]
        k.drive(gain, "default_value", None, rig, "led", f"{power}*x")
        g.set(b.inputs["Emission Color"], k.col("standby"))
        g.set(b.inputs["Emission Strength"], g.math("MULTIPLY", gain, g.fade(d)))
    return cards


def light(p, role, w, size, target=None, angle=None):
    d = bpy.data.lights.new(role, "SPOT" if angle else "AREA" if target else "POINT")
    o = k.link(bpy.data.objects.new(role, d))
    if p == (6.8, 2, 2.7):
        o.visible_glossy = False
        o.visible_transmission = False
    d.energy = w
    d.color = k.col(role)[:3]
    o.location = p
    if target:
        o.rotation_euler = (Vector(target) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    if angle:
        d.spot_size = radians(angle)
        d.spot_blend = 0.38
    if angle or not target:
        d.shadow_soft_size = size
    else:
        d.size = size
    return o


def load_library():
    if not kit.library.exists():
        raise FileNotFoundError(
            "Run timeout 1500 scripts/capped.sh 18 scratch/tools/blender-5.2.6-linux-x64/blender -b --factory-startup -setaudio None --python blender/build_club.py --"
        )
    with bpy.data.libraries.load(str(kit.library)) as (src, data):
        data.collections = [n for n in src.collections if not n.startswith("fig_")]
    for image in bpy.data.images:
        if image.source == "FILE" and image.filepath and not image.packed_file:
            path = Path(bpy.path.abspath(image.filepath))
            if not path.is_file():
                raise FileNotFoundError(path)


def carpet():
    m = kit.finish("oxblood", 225, 0.79)
    g = Shader(m)
    p = g.node("SeparateXYZ")
    g.set(p.inputs[0], g.node("TexCoord").outputs["Object"])
    # Project the motif onto the dominant face, including the vertical risers.
    normal = g.node("SeparateXYZ")
    g.set(normal.inputs[0], g.node("NewGeometry").outputs["Normal"])

    def projected(i):
        weight = g.math("GREATER_THAN", g.math("ABSOLUTE", normal.outputs[i]), 0.7)
        a = g.math("MULTIPLY", p.outputs[i], g.math("SUBTRACT", 1, weight))
        return g.math("MULTIPLY", g.math("ADD", a, g.math("MULTIPLY", weight, p.outputs[2])), 29)

    x, y = projected(0), projected(1)
    pattern = g.math("ADD", g.math("COSINE", x), g.math("COSINE", y))
    stripe = g.math(
        "LESS_THAN", g.math("ABSOLUTE", g.math("SUBTRACT", g.math("ABSOLUTE", pattern), 0.55)), 0.115
    )
    mix = g.node("MixRGB")
    g.set(mix.inputs[0], stripe)
    g.set(mix.inputs[1], k.col("oxblood"))
    g.set(mix.inputs[2], k.col("plum"))
    g.set(g.tree.nodes["Principled BSDF"].inputs[0], mix.outputs[0])
    return m


def parquet():
    """Four narrow staves to a square. Batch by grain direction and timber."""
    batches = {(vertical, tone): ([], []) for vertical in (False, True) for tone in range(5)}
    for row in range(36):
        y = -6 + 0.34 * (row + 0.5)
        for col in range(42):
            x = -7 + 0.34 * (col + 0.5)
            vertical = (row + col) % 2
            if y < -0.56 and -5 < y:
                continue
            if y > 3.27 and abs(x) < 2.54:
                continue
            for stave in range(4):
                vertices, faces = batches[vertical, kit.rng.randrange(5)]
                offset = 0.085 * (stave - 1.5)
                base = len(vertices)
                top = kit.rng.uniform(-0.0005, 0.00042)
                for z in (-0.008, top):
                    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                        dx = 0.04184 * i + offset if vertical else 0.1694 * i
                        dy = 0.1694 * j if vertical else 0.04184 * j + offset
                        vertices.append((x + dx, y + dy, z))
                for side in (
                    (3, 2, 1, 0),
                    (4, 5, 6, 7),
                    (0, 1, 5, 4),
                    (1, 2, 6, 5),
                    (2, 3, 7, 6),
                    (3, 0, 4, 7),
                ):
                    faces.append(tuple(base + i for i in side))
    box("Underlay", (0, 0, -0.084), (14, 12, 0.16), black)
    for (vertical, tone), (vertices, faces) in batches.items():
        grain = (12, 1, 5) if vertical else (1, 12, 5)
        wax = kit.finish("walnut", 5 + tone, 0.257 + 0.024 * tone, 0, grain)
        wax.node_tree.nodes["Bump"].inputs["Distance"].default_value = 0.00027
        for e in wax.node_tree.nodes["Color Ramp"].color_ramp.elements:
            e.color = (*[c * (0.819 + 0.14 * tone) for c in e.color[:3]], 1)
        kit.mesh("Basket weave", (0, 0, 0), wax, vertices, faces, 0.00072).modifiers[0].segments = 2
    scuff = kit.material("walnut", rough=0.62)
    for centre in (-4.32, -1.4, 1.64, 4.42):
        for i in range(25):
            x = centre + kit.rng.choice((-0.67, 0.67)) + kit.rng.uniform(-0.21, 0.21)
            y = kit.rng.uniform(0.52, 1.26)
            kit.cord(
                "Chair rub", [(x, y, 0.00046), (x + 0.053, y + 0.022 * sin(i), 0.00046)], 0.00056, scuff
            )


def house():
    rug = carpet()
    parquet()
    box("Aisle", (0, -2.68, 0.003), (1.99, 6.5, 0.006), rug, 0.002)
    for s in (-1, 1):
        box("Binding", (s * 0.963, -2.68, 0.007), (0.028, 6.5, 0.006), gold, 0.002)
    for y, z in [(-3.95, 0.24), (-1.45, 0.12)]:
        for s in [-1, 1]:
            box("Terrace", (s * 3.95, y, z / 2), (5.9, 2.5, z), rug, 0.02)
            box("Pile return", (s * 3.95, y + 1.236, z + 0.001), (5.897, 0.023, 0.009), rug, 0.004)
            box("Aisle return", (s * 1.014, y, z + 0.001), (0.023, 2.48, 0.009), rug, 0.004)
            box("Nosing", (s * 3.95, y + 1.25, z - 0.02), (5.9, 0.02, 0.035), gold)
    for y in [-6, 6]:
        box("Wall", (0, y, 2.25), (14, 0.12, 4.5), navy)
    ceiling = place("Ceiling", (0, 0, 0))
    place("Door", (0, -5.88, 0), pi)
    place("Station", (-4.02, -5.56, 0), pi)
    place("Bar", (4.08, -5.573, 0), pi)
    light((4.1, -4.662, 2.584), "key", 51, 1.19, (4.08, -5.63, 1.66)).visible_glossy = False
    for x in (-6, -4, -2, 2, 4, 6):
        place("Bay", (x, -5.934, 0), pi)
    for s in (-1, 1):
        for y in (-5, -3, -1, 1, 3, 5):
            if s < 0 or y not in (1, 3):
                place("Bay", (s * 6.94, y, 0), -s * pi / 2)
        x = s * 7
        for y, length, z, h in [
            (-3, 6, 2.25, 4.5),
            (5, 2, 2.25, 4.5),
            (2, 4, 0.43, 0.86),
            (2, 4, 4, 0.99),
        ]:
            box("Wall", (x, y, z), (0.12, length, h), navy)
        if s < 0:
            box("Wall", (x, 2, 2.18), (0.12, 4, 2.64), navy)
        for z in [0.86, 3.52, 4.14]:
            box("Rail", (s * 6.92, 0, z), (0.09, 12, 0.055), gold, 0.012)
        for y in [-5.7, -4, -2, 0, 4, 5.7]:
            box("Pier", (s * 6.86, y, 2.25), (0.22, 0.28, 4.5), wine, 0.025)
            for j in [-1, 1]:
                box("Fillet", (s * 6.74, y + 0.12 * j, 2.25), (0.02, 0.022, 4.5), gold)
            place("Sconce", (s * 6.74, y, 2.46), -s * pi / 2)
            for z in (0.3, 3.49, 3.59, 4.02):
                box("Capital", (s * 6.84, y, z), (0.296, 0.418, 0.083), gold, 0.021)
            light((s * 6.42, y, 2.46), "key", 32, 0.22)
    light((6.8, 2, 2.7), "rim", 380, 3, (0, 1, 1))
    interior = set(bpy.context.scene.objects)
    place("Window", (6.916, 2, 0), -pi / 2)
    if shot in ("3", "4", "d_band", "d_tv_static"):
        # Retain the street in reflections without expanding every object
        # into the close-up scene's view layer.
        with bpy.data.libraries.load(str(street.library)) as (_, data):
            data.collections = ["Avenue"]
        kit.place("Avenue", (0,0,0))
    else:
        street.load()
    light((6.8, 2, 2.7), "rim", 160, 3, (0, 1, 1))
    return [ceiling] + [obj for obj in bpy.context.scene.objects if obj not in interior]


def stage():
    for name in ("Deck", "Drop", "Wings"):
        place(name, (0, 0, 0))
    valance = place("Valance", (0, 0, 0))
    drop = next(o for o in bpy.data.collections["Drop"].objects if o.name.startswith("Pinch"))
    velvet = drop.active_material.copy()
    drop.active_material = velvet
    g = Shader(velvet)
    b = g.tree.nodes["Principled BSDF"]
    d = g.distance(g.node("NewGeometry").outputs["Position"], (-0.7, 5.74, 1.7))
    low = g.node("SeparateXYZ")
    g.set(low.inputs[0], g.node("NewGeometry").outputs["Position"])
    glow = g.math(
        "MULTIPLY", 1.03, g.fade(g.math("MULTIPLY", 0.427, g.math("SUBTRACT", low.outputs[2], 0.76)))
    )
    wash = g.node("VectorMath", operation="SCALE")
    g.set(wash.inputs[0], k.col("key")[:3])
    g.set(wash.inputs["Scale"], g.math("MULTIPLY", 0.85, g.fade(g.math("MULTIPLY", 0.55, d))))
    combined = g.node("VectorMath", operation="MULTIPLY_ADD")
    g.set(combined.inputs[0], k.col("lipstick")[:3])
    g.set(combined.inputs[1], glow)
    g.set(combined.inputs[2], wash.outputs[0])
    g.set(b.inputs["Emission Color"], combined.outputs[0])
    g.set(b.inputs["Emission Strength"], 1)
    # Keep front-line props out of the dedicated band study.
    front_line = [
        place("Mic", (-0.32, 3.18, 0.45)),
        place("Stool", (0.84, 3.27, 0.45)),
        place("Side", (2.22, 3.44, 0.45)),
    ]
    # Low spill from the lamps, pointed upstage at the boards.
    for i in range(-5, 6):
        x = 0.44 * i
        y = 2.48 + 0.52 * (x / 2.85) ** 2
        light((x, y - 0.009, 0.534), "key", 0.41, 0.048, (x, y + 0.164, 0.45), 107)
    for name, x, a in [
        ("Vibes", -2.185, -0.018),
        ("Bongos", -0.89, 0),
        ("Bass", 0, 0),
        ("Kit", 1.085, 0),
        ("Horn", 2.31, -1.46),
    ]:
        place(name, (x, 5.218 if name in ("Vibes", "Kit") else 5.1, 0.63), a)
    return valance, front_line


def detail_probe():
    r = k.PROBE_R
    root = bpy.data.objects["probe.body"]
    # Re-tessellate in place, keeping the driven emitter and its exact radius.
    import bmesh

    dome = bpy.data.objects["probe.led"]
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=112, v_segments=56, radius=0.13 * r)
    bm.to_mesh(dome.data)
    bm.free()
    k.smooth(dome)
    for h in (-0.56, 0.57):
        seam = kit.ring((0, 0, r * h), r * ((1 - h * h) ** 0.5 - 0.0016), r * 0.0037, black)
        seam.parent = root
    for radius in (0.397, 0.441):
        rim = kit.ring((0, -r * 0.967, r * 0.05), radius * r, r * 0.004, chrome)
        rim.rotation_euler.x = pi / 2
        rim.parent = root
    for i in range(8):
        a = i * pi / 4
        p = (r * 0.42 * cos(a), -r * 0.969, r * (0.05 + 0.42 * sin(a)))
        ball("Stud", p, (r * 0.015, r * 0.007, r * 0.015), chrome).parent = root
        slot = box(
            "Screw slot", (p[0], p[1] - r * 0.007, p[2]), (r * 0.024, r * 0.002, r * 0.004), black
        )
        slot.parent = root
        slot.rotation_euler.y = a
    for side in ("l", "r"):
        pin = rod((-0.073 * r, 0, 0), (0.073 * r, 0, 0), 0.048 * r, chrome, "Pivot")
        pin.parent = bpy.data.objects["probe.elbow_" + side]
        for s in (-1, 1):
            boss = rod((s * 0.072 * r, 0, 0), (s * 0.076 * r, 0, 0), 0.027 * r, black, "Axle recess")
            boss.parent = pin.parent


def club_joints():
    """Additional articulation only for the Glass Room, including its TV portrait."""
    detail_probe()
    root = bpy.data.objects["probe.body"]
    r = k.PROBE_R
    # Shoulder sockets sit outside the skin. The kit's inset pivots left the
    # first part of each rod inside the sphere, even with both arms at rest.
    for side, sign in (("l", -1), ("r", 1)):
        shoulder = bpy.data.objects["probe.shoulder_" + side]
        shoulder.location.x = sign * r * 1.082
        shoulder.driver_remove("rotation_euler", 1)
        shoulder.rotation_euler.y = -sign * .032
        bearing = rod((sign * r * .978, 0, -.1*r), shoulder.location, .059*r, chrome, "Shoulder bearing")
        bearing.parent = root
        ball("Shoulder joint", (0,0,0), (.069*r,) * 3, black).parent = shoulder
        elbow = bpy.data.objects["probe.elbow_" + side]
        wrist = k.empty("Wrist " + side, (0,0,-.9*r), elbow)
        rod((-.06*r,0,0), (.06*r,0,0), .033*r, chrome, "Jaw pin").parent = wrist
        ball("Swivel pin", (0,0,0), (.04*r,) * 3, black).parent = wrist
        for jaw in (-1, 1):
            finger = bpy.data.objects[f"probe.finger_{side}{jaw}"]
            finger.parent = wrist
            finger.location.z = -.067 * r


def stage_arm(original):
    """Keep a fine satin reflection of the overhead spot on the near rod."""
    arm = original.copy()
    for face in arm.polygons:
        face.use_smooth = len(face.vertices) == 4
    satin = original.materials[0].copy()
    shader = satin.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = k.lin("#242127")
    shader.inputs["Roughness"].default_value = 0.33
    arm.materials[0] = satin
    return arm


def audience():
    global signal
    settings = iter(("Coffee", "Table", "Party", "Cleared", "Table", "Cleared", "Coffee", "Party"))
    for s in (-1, 1):
        for x in (2.36, 5.31):
            for y, z in ((-3.82, 0.24), (-1.29, 0.12)):
                p = (x * s, y, z)
                place("Booth", p)
                place(next(settings), p, kit.rng.uniform(-pi, pi))
                light((s * x, y, z + 0.97), "key", 2, 0.07)
        for x in [4.32] if s < 0 else [1.64, 4.42]:
            place(
                "Party" if x == 1.64 else ("Coffee" if s < 0 else "Table"),
                (s * x, 1.25, 0),
                kit.rng.uniform(-1.2, 1.2),
            )
            light((s * x, 1.25, 0.97), "key", 2, 0.07)
            for j in (-1, 1):
                position = (s * x + j * kit.rng.uniform(0.661, 0.86), kit.rng.uniform(0.73, 1.12), 0)
                angle = j * kit.rng.uniform(0.69, 1.42)
                place("Chair", position, angle)
                if (x == 4.42 and j == 1) or (s < 0 and j < 0):
                    place("Bag", position, angle)

    place("VIP", (-1.4, 1.46, 0))
    place("TV", (-1.4, 1.46, 0), -0.52)
    place("Chair", (-0.69, 1.32, 0), 1.32)
    owner = k.empty("Owner rig", (-0.69, 1.32, 0))
    place("Owner", (0, 0, 0), -1.54, owner)
    # Give this chair an independent material for the driven LED spill.
    chair = k.empty("Probe seat", (-2.29, 1.71, 0))
    chair.rotation_euler.z = -0.79
    tv.set_back(chair)
    for source in bpy.data.collections["Chair"].objects:
        obj = k.link(source.copy())
        obj.parent = chair
        if source.name.startswith("Back"):
            obj.data = obj.data.copy()
            back = obj
    probe = k.probe(loc=(-2.29, 1.71, tv.SEATED), scale=0.2 / k.PROBE_R, led_role="standby", led=led)
    probe["sing"] = sing
    cards = beacon(probe, back)
    club_joints()
    probe["arm_l"] = probe["arm_r"] = 0.44
    probe.rotation_euler = (-0.32, 0, 2.35)
    signal = tv.Link(probe, (-1.4, 1.46, 0))
    signal.pose(sing, 0)
    tv.tune(shot, 1, signal)
    light((-2.94, 1.69, 1.32), "rim", 16, 0.65, probe.location)
    light((-1.52, 1.68, 1.34), "key", 10, 0.42, probe.location)
    return cards


def lighting():
    light((0, -2, 4.12), "rim", 350, 5, (0, 1, 0))
    light((0, -0.4, 2.1), "rim", 120, 2, (0, 3, 0.45))
    light((0, 0.2, 3.9), "key", 420, 4, (0, 3, 1))
    for s in [-1, 1]:
        light((s * 4, 1, 3.1), "key", 260, 2, (s * 4, 3.7, 2))
        light((s * 3, -4, 3.9), "key", 195, 3, (s * 3, -3, 0.5))
    light((0.2, 2.83, 4.24), "key", 3600, 0.12, (0.25, 3.33, 0.45), 36)
    start = (-4.9, -5.4, 4.27)
    end = (0, 3.35, 0.45)
    light(start, "key", 6200, 0.08, end, 15).data.spot_blend = 0.94
    light((0, 3.8, 2.55), "key", 220, 0.32, (0, 5.74, 1.83), 78).data.spot_blend = 1
    # Emissive volume gives a soft chord-length falloff without noisy scattering.
    # Haze pass for house views only. Keep the plate and reverse angles clean.
    m = bpy.data.materials.new("Haze")
    m.use_nodes = True
    nodes = m.node_tree.nodes
    out = nodes.get("Material Output")
    nodes.remove(nodes.get("Principled BSDF"))
    vol = nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Density"].default_value = 0
    # Generated Z runs down the cone. Normalize radial distance by
    # the local radius and taper both ends to zero before the caps.
    g = Shader(m)
    xyz = g.node("TexCoord").outputs["Generated"]
    split = g.node("SeparateXYZ")
    g.set(split.inputs[0], xyz)
    x, y, z = split.outputs
    u, v = [g.math("SUBTRACT", a, 0.5) for a in (x, y)]
    r2 = g.math("ADD", g.math("MULTIPLY", u, u), g.math("MULTIPLY", v, v))
    width = g.math("ADD", 0.015, g.math("MULTIPLY", 0.485, z))
    profile = g.fade(g.math("DIVIDE", r2, g.math("MULTIPLY", width, width)))
    length = g.math("MULTIPLY", z, g.math("SUBTRACT", 1, z))
    g.set(
        vol.inputs["Emission Strength"],
        g.math("MULTIPLY", 0.4, g.math("MULTIPLY", profile, length)),
    )
    vol.inputs["Emission Color"].default_value = k.col("key")
    m.node_tree.links.new(vol.outputs[0], out.inputs["Volume"])
    beam = rod(
        start, Vector(start) + 1.25 * (Vector(end) - Vector(start)), 0.045, m, "Follow spot", 1.49
    )
    beam.visible_shadow = False
    beam.visible_diffuse = False
    beam.visible_glossy = False
    return beam


def camera(frame):
    if shot == "41":
        return k.camera("Volunteer", (-0.81, 2.382, 1.515), (0.19, 2.533, 1.556), 31.85, 6.9, 1.73)
    if shot == "3":
        t = (frame - 1) / 68
        t = t * t * (3 - 2 * t)
        return k.camera(
            "Crane",
            (1.25 * (1 - t), -5.58 + 6.58 * t, 4.12 - 2.18 * t),
            (0, 3, 1.02 + 0.61 * t),
            19 - 3.3 * t,
        )
    if shot == "plan":
        c = k.camera("Plan", (0, 0, 20), (0, 0, 0))
        c.data.type = "ORTHO"
        c.data.ortho_scale = 22
        return c
    return k.camera(
        shot,
        *{
            "d_booth": ((-3.53, 0.68, 1.54), (-2.36, -1.53, 0.789), 35),
            "d_table": ((3.76, 2.39, 1.38), (4.42, 1.25, 0.923), 39),
            "d_curtain": ((2.887, 1.384, 0.748), (3.105, 3.28, 0.306), 33),
            "d_valance": ((0.79, 0.97, 3.27), (0, 3.27, 3.91), 44),
            "d_mic": ((-0.093, 2.392, 1.984), (-0.32, 3.18, 1.926), 53),
            "d_bass": ((0.14, 1.85, 1.58), (0.014, 4.92, 1.55), 30),
            "d_owner_side": ((0.12, 2.345, 1.5), (-0.786, 1.409, 1.086), 36),
            "d_foot": ((1.16, 1.54, 1.085), (0.49, 2.515, 0.46), 65),
            "d_setting": ((2.025, 0.587, 1.142), (1.623, 1.227, 0.909), 30),
            "d_band": ((0, -0.05, 2.421), (0, 4.94, 1.587), 28),
            "d_owner": ((0.175, 1.795, 1.514), (-0.698, 1.32, 1.136), 34),
            "d_tv_static": ((-0.951, 2.45, 1.203), (-1.4, 1.46, 0.947), 42),
            "d_tv": ((-0.951, 2.45, 1.203), (-1.4, 1.46, 0.947), 42),
            "d_wall": ((-3.55, 1.87, 1.67), (-6.91, 0.756, 1.427), 24),
            "d_ceiling": ((0.3, -3.17, 1.62), (0, -0.66, 4.475), 35),
            "d_window": ((2.57, 1.353, 1.739), (6.95, 2, 2.142), 31),
            "d_bar": ((3.923, -3.537, 1.59), (4.08, -5.51, 1.279), 19),
            "wide": ((0, -5.74, 1.98), (0, 2.5, 1.43), 14),
            "4": ((1.05, 0.35, 1.71), (0, 3.35, 1.765), 65, 1.65),
            "5": ((0.52, 2.98, 1.84), (-1.5, 1.52, 0.91), 40, 4),
            "6": ((-1.71, 2.46, 1.135), (-2.29, 1.71, 0.72), 34, 5.6),
        }[shot],
    )


def main(inspect=None):
    global led, sing, shot, wood, wine, gold, navy, black, chrome
    opts = dict(arg.split("=", 1) for arg in sys.argv[sys.argv.index("--") + 1 :])
    shot = opts["shot"]
    led, sing = float(opts.get("led", 1)), float(opts.get("sing", 0))
    if not (0 <= led <= 1 and 0 <= sing <= 1):
        raise ValueError("led and sing must be between 0 and 1")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.world = bpy.data.worlds.new("Blue hour")
    scene.world.color = k.col("midnight")[:3]
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = -1.65
    r = scene.render
    r.engine = "CYCLES"
    r.use_persistent_data = True
    r.resolution_x, r.resolution_y = map(int, opts.get("res", "1280x720").split("x"))
    r.resolution_percentage = 100
    r.fps = 24
    r.threads_mode = "FIXED"
    r.threads = 16
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    cy = scene.cycles
    cy.seed = json.loads((k.ROOT / "config/seeds.json").read_text())["main"]
    cy.samples = int(opts.get("spp", 32))
    cy.use_denoising = True
    cy.denoiser = "OPENIMAGEDENOISE"
    cy.max_bounces = 16
    cy.diffuse_bounces = 3
    cy.transmission_bounces = 14
    cy.transparent_max_bounces = 14
    cy.glossy_bounces = 6
    cy.volume_biased = True
    cy.volume_step_rate = 0.35
    cy.sample_clamp_indirect = 3
    if opts.get("device", "cpu") == "gpu":
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "OPTIX"
        prefs.refresh_devices()
        for d in prefs.devices:
            d.use = d.type == "OPTIX"
        if not any(d.use for d in prefs.devices):
            raise RuntimeError("OptiX unavailable")
        cy.device = "GPU"
    wine = material("oxblood", rough=0.75)
    navy, black = material("midnight"), material("ink")
    chrome = k.mat_chrome("Polished")
    load_library()
    wood = kit.finish("walnut", 7, 0.29, 0, (1, 11, 3))
    gold = kit.finish("gold", 94, 0.26, 0.76)
    cards = audience()
    probe = bpy.data.objects["probe"]
    seat = probe.location.copy(), probe.rotation_euler.copy()
    reflectors = [card.location.copy() for card in cards]
    overhead = house()
    valance, front_line = stage()
    ensemble = gr_band.from_stage(opts.get("band", "v2"))
    overhead.append(valance)
    beam = lighting()
    bpy.context.view_layer.update()
    print(scene.statistics(bpy.context.view_layer), flush=True)
    # Room inserts keep the one-frame default for a single plate. The
    # explicit local frame range is valid for any shot, including 4.
    concert = "edits" in opts
    if concert and (shot != "d_band" or "views" in opts):
        raise ValueError("Use edits with the d_band camera")
    scene.frame_end = gr_band.MUSIC["n_frames"] - 1 if concert else gr_band.LENGTH.get(shot, 1)
    default_end = scene.frame_end if "picks" in opts else street.LENGTH.get(shot, 1)
    requested = opts["edits"] if concert else opts.get("frames", f"1:{default_end}")
    first, last = map(int, requested.split(":"))
    out = Path(opts["out"]).resolve()
    if not 1 <= first <= last <= scene.frame_end or (first != last and out.suffix == ".png"):
        raise ValueError("Check frame range and output directory")
    views = [(shot, f) for f in range(first, last + 1)]
    if "picks" in opts:
        views = [(shot, int(f)) for f in opts["picks"].split(",")]
        if any(not first <= f <= last for _, f in views):
            raise ValueError("Pick outside the shot")
    if "views" in opts:
        views = [
            (view, frame)
            for view in opts["views"].split(",")
            for frame in ((1, 35, 69) if view == "3" else (1,))
        ]
    if inspect:
        views = [
            (v, n)
            for v in dict.fromkeys(name for name, _ in views)
            for n in range(1, gr_band.LENGTH.get(v, 1) + 1)
        ]
    # Record only sources that originally reflected. The bar and window
    # sources stay flagged in every view, including after a reverse shot.
    sources = [
        obj
        for obj in scene.objects
        if obj.type == "LIGHT" and obj.data.type == "AREA" and obj.visible_glossy
    ]
    near_arm = bpy.data.objects["probe.upper_r"]
    house_finish = near_arm.data
    stage_finish = stage_arm(house_finish) if any(view == "41" for view, _ in views) else None
    # The static plates are silent, including frame one of 6. Keep the
    # explicit LED override for lighting tests and the driven performance
    # in club_probe.py. Re-select the level on every batch view.
    timeline = json.loads((k.ROOT / "timing/map.json").read_text())
    first_sample = {s["id"]: s["start_frame"] for s in timeline["shots"]}
    level = json.loads((k.ROOT / "timing/voice.json").read_text())["led"]
    for shot, f in views:
        source_shot = "5" if shot in ("d_tv", "d_owner", "d_owner_side") else shot
        if "led" not in opts and source_shot in ("3", "4", "5", "6"):
            probe["led"] = level[first_sample[source_shot] + f - 1]
        else:
            probe["led"] = led
        probe.update_tag()
        stage_view = shot == "41"
        tv.tune(shot, f, signal)
        near_arm.data = stage_finish if stage_view else house_finish
        street.animate(shot, f, opts.get("rival", "lit" if stage_view else "dark"))
        if stage_view:
            # Seat centre at deck + 726 mm. Aim the kit lens back to stage left.
            probe.location = (0.84, 3.27, 1.3765)
            probe.rotation_euler = (-0.115, 0, -1.715)
            cards[0].location = (0.287, 2.81, 1.907)
            cards[1].location = (0.465, 3.802, 1.844)
        else:
            probe.location, probe.rotation_euler = seat
            for card, position in zip(cards, reflectors):
                card.location = position
        seated = tv.connected(shot)
        for part in [probe, *probe.children_recursive]:
            part.hide_render = not (seated or stage_view)
        reverse = shot in ("5", "6", "41")
        for source in sources:
            source.visible_glossy = not reverse and shot != "d_window"
        for card in cards:
            card.hide_render = not reverse or not (seated or stage_view)
        beam.hide_render = shot in ("plan", "4", "5", "6", "41")
        for obj in overhead:
            obj.hide_render = shot == "plan"
        for obj in front_line:
            obj.hide_render = shot in ("d_band", "d_bass")
        # On the reverse cut he reaches out from the cabinet toward the cup.
        pose = "Owner reverse" if shot in ("5", "6", "d_owner", "d_owner_side", "d_tv", "d_tv_static") else "Owner"
        owner = bpy.data.collections[pose]
        bpy.data.objects["Owner"].instance_collection = owner
        from gr_seated_hands import owner as rest_hands
        rest_hands(owner, f)
        rig = next(o for o in owner.all_objects if o.type == "ARMATURE")
        head = rig.pose.bones["mixamorig:Head"]
        head.rotation_mode = "XYZ"
        # Look toward the stage on the crane and toward the receiver on the reverse.
        head.rotation_euler.y = radians(-51 if shot in ("3", "wide", "plan") else 32)
        scene.frame_set(f)
        if concert:
            ensemble.pose(f)
        else:
            gr_band.perform(ensemble, shot, f)
        cam = camera(f)
        if inspect:
            for obj in overhead:
                obj.hide_viewport = obj.hide_render
            for obj in front_line:
                obj.hide_viewport = obj.hide_render
            inspect(shot, f, cam, ensemble, [beam])
            bpy.data.cameras.remove(cam.data, do_unlink=True)
            continue
        numbered = shot in ("3", "41") or "frames" in opts or "picks" in opts or concert
        base = "chorus" if concert else shot
        filename = f"{base}_{f:03}.png" if numbered else f"{base}.png"
        path = out if out.suffix == ".png" else out / filename
        if (first != last or "views" in opts) and path.exists():
            bpy.data.cameras.remove(cam.data, do_unlink=True)
            print("Existing", path)
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        r.filepath = str(path)
        t = time.monotonic()
        bpy.ops.render.render(write_still=True)
        bpy.data.cameras.remove(cam.data, do_unlink=True)
        print("Rendered", path, round(time.monotonic() - t, 2), "s", flush=True)


if __name__ == "__main__":
    try:
        main()
    except BaseException:
        traceback.print_exc()
        sys.stderr.flush()
        sys.stdout.flush()
        os._exit(1)
    sys.stdout.flush()
    os._exit(0)
