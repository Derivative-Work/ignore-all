"""The two theatres, in metres. Shop elevations are drawn facing local -Y."""

import json
from math import pi, sin, cos, tau, atan2
from random import Random

import bpy
from mathutils import Vector, Matrix
import gr_kit as g
from gr_kit import (
    box,
    ball,
    rod,
    cord,
    ring,
    lathe,
    solid,
    roundel,
    surface,
    face_frame,
    rounded_path,
    Shader,
    repeat_mesh,
)
import sr_kit as k

library = g.library.with_name("street.blend")
SIGNS = json.loads((k.ROOT / "config/signs.json").read_text())
CLUB = (9.24, -5.55, 0)
ANGLE = 1.029
APEX = (17.56, 6.15, 0)
WING = 10.4
BEND = 0.291
SMOKED_OPAL = "#272338"
SIDES = (-1, 1)
rng = Random(g.seed)

# All times are local, one-based film frames.
STRIKES = ((4, 0.52), (9, 0.78))
STRIKE_RISE, STRIKE_FALL = 1, 2
LAST_TUBE, DOWNBEAT = 14, 32
CHASE, OPENED, MONDAY, FULL = 50, 58, 73, 80
LENGTH = {"2": 79, "26": 95, "41": 94, "3": 69}


def ease(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def strike_gain(frame, circuit):
    """Two short attempts on the first two banks. All three catch together."""
    if frame >= LAST_TUBE - STRIKE_RISE:
        catch = ease(1 + (frame - LAST_TUBE) / STRIKE_RISE)
        return catch * (0.72 + 0.28 * ease((frame - LAST_TUBE) / (DOWNBEAT - LAST_TUBE)))
    if circuit == 2:
        return 0
    for start, peak in STRIKES:
        t = frame - start
        if -STRIKE_RISE < t < 1 + STRIKE_FALL:
            # The first exposure sees the rising tube, the second its peak.
            rise = ease((t + 0.8) / STRIKE_RISE)
            fall = ease((t - 1) / STRIKE_FALL)
            return peak * rise * (1 - fall)
    return 0


def circuits(view, f, rival="dark"):
    state = {f"gas{i}": strike_gain(f, i) if view == "2" else 1 for i in range(3)}
    state["club"] = sum(state.values()) / 3
    if view == "26":
        edge = float(f >= CHASE)
        top = (0.47 + 0.53 * ease((f - OPENED) / 5)) if f >= OPENED else 0
        lower = (0.45 + 0.55 * ease((f - MONDAY) / (FULL - MONDAY))) if f >= MONDAY else 0
    else:
        edge = top = lower = float(
            view
            in ("s_rival", "booth", "s_rival_posters", "gloves", "bolt", "fin", "lobby", "sightline")
            or (view != "s_rival_dark" and rival == "lit")
        )
    state.update(edge=edge, upper=top, lower=lower, steady=1)
    # Five interleaved lamp circuits. Keep three lamps worth of light
    # throughout the hand-off. The actual cue is still on its first frame.
    for i in range(5):
        for name, start, gain in (("chase", 1, 1), ("race", CHASE, edge)):
            step, offset = divmod(f - start, 4)
            level = float((i - step) % 5 < 3)
            after = float((i - step - 1) % 5 < 3)
            state[f"{name}{i}"] = gain * (level + (after - level) * ease(max(0, offset - 1) / 3))
    return state


def animate(view, frame, rival="dark"):
    if rival not in ("lit", "dark"):
        raise ValueError("rival=lit or rival=dark")
    gains = circuits(view, frame, rival)
    for m in bpy.data.materials:
        if "feed" in m:
            m.node_tree.nodes["Dimmer"].outputs[0].default_value = gains[m["feed"]]
        if "steam" in m:
            m.node_tree.nodes["Updraft"].outputs[0].default_value = frame / 24
    for lamp in bpy.data.lights:
        if "feed" in lamp:
            lamp.energy = lamp["watts"] * gains[lamp["feed"]]
    for obj in bpy.data.objects:
        if "reverse_only" in obj:
            obj.hide_render = view in ("26", "sightline")
        if "bill" in obj:
            obj.hide_render = gains[obj["bill"]] == 0
        if "swing" in obj:
            obj.rotation_euler.x = 0.034 * sin(frame * 0.087 + obj["swing"])


def paint(name, colour, rough=0.36, metal=0):
    m, p = k._principled("Street " + name)
    p.inputs[0].default_value = k.lin(colour) if colour.startswith("#") else k.col(colour)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    return m


def worn(role, scale, rough, metal=0, depth=0.00028, grain=(1, 1, 1)):
    m = g.finish(role, scale, rough, metal, grain)
    m.name = "Street " + role
    m.node_tree.nodes["Bump"].inputs["Distance"].default_value = depth
    return m


def current(m, feed, colour, watts, edge=None):
    """Keep bright practicals in reflections. Area sources supply their diffuse throw."""
    sh = Shader(m)
    p = sh.tree.nodes["Principled BSDF"]
    m.cycles.emission_sampling = "NONE"
    m["feed"] = feed
    level = sh.node("Value", name="Dimmer").outputs[0]
    sh.set(p.inputs["Emission Strength"], sh.math("MULTIPLY", level, watts))
    if edge:
        ramp = sh.node("ValToRGB")
        sh.set(ramp.inputs[0], sh.node("LayerWeight").outputs["Facing"])
        for key, c, stop in zip(ramp.color_ramp.elements, (colour, edge), (0.035, 0.33)):
            key.position, key.color = stop, k.lin(c)
        sh.set(p.inputs["Emission Color"], ramp.outputs[0])
    else:
        sh.set(p.inputs["Emission Color"], k.lin(colour))
    return m


def finishes():
    global gold, bronze, steel, rubber, noir, lacquer, porcelain, oxide, enamel, wire, tubes, glass
    gold = worn("gold", 81, 0.236, 0.81, 0.00017, (1, 1, 5))
    bronze = worn("brass", 53, 0.345, 0.68)
    steel = worn("chrome", 125, 0.19, 0.94, 0.000085, (1, 2, 9))
    rubber = worn("ink", 194, 0.61)
    noir = paint("Japanned iron", "#171426", 0.27, 0.5)
    lacquer = paint("Burgundy", "#870e1a", 0.236, 0.23)
    porcelain = worn("ivory", 98, 0.26, depth=0.000082)
    oxide = worn("walnut", 103, 0.75)
    enamel = worn("midnight", 31, 0.26, 0.24, 0.00031)
    wire = paint("Lead", "#423a49", 0.38, 0.54)
    glass = g.crystal(1.5, rough=0.016)
    tubes = [
        current(paint("Ruby", "#b74b42", 0.19), f"gas{i}", "#ff8167", 26, "#ff0802") for i in range(3)
    ]
    tubes += [
        current(paint("Warm outline", "#c8bdd0", 0.18), "gas1", "#ffe7a3", 13, "#ff8d28"),
        current(paint("Cherry", "#887985", 0.24), "upper", "#ff6442", 24, "#ff0305"),
        current(paint("Pearl", "#948798", 0.24), "upper", "#fff5e0", 16, "#ffc478"),
    ]


def local(point, angle=ANGLE, origin=CLUB):
    return Vector(origin) + Matrix.Rotation(angle, 3, "Z") @ Vector(point)


def panel(name, path, y, depth, mat, bevel=0.001):
    o = solid(name, (0, y, 0), path, depth, mat, bevel)
    o.rotation_euler.x = pi / 2
    return o


def vertical_ring(x, y, z, r, b, m):
    o = ring((x, y, z), r, b, m)
    o.rotation_euler.x = pi / 2
    return o


def fastening(x, y, z, r=0.009, rust=False, metal=None):
    if rust:
        a = rng.uniform(0.015, 0.106)
        path = [(x + r * (1 - i * 0.09) * rng.uniform(0.5, 1.75), z - i * a / 10) for i in range(11)]
        path += [
            (x - r * 0.25, z - a * 0.67),
            (x - r * 0.8, z - a * 0.29),
            (x - r * 1.6, z + r),
            (x + r * 0.7, z + r),
        ]
        panel("Run from bolt", path, y - 0.00019, 0.00036, oxide, 0)
        rod((x, y, z), (x, y - 0.001, z), r * 1.38, oxide)
    rod((x, y, z), (x, y - 0.003, z), r, metal or steel)
    a = rng.random() * pi
    slot = box("Screw slot", (x, y - 0.0031, z), (1.56 * r, 0.0005, 0.21 * r), rubber)
    slot.rotation_euler.y = a


# Plotter strokes in cap-height units. Extra strokes terminate behind the main run.
BENDS = {
    "T": [[(0, 1), (0.74, 1)], [(0.37, 0.98), (0.37, 0)]],
    "H": [[(0, 0), (0, 1)], [(0.67, 0), (0.67, 1)], [(0.02, 0.5), (0.65, 0.5)]],
    "E": [[(0.62, 1), (0, 1), (0, 0), (0.62, 0)], [(0.02, 0.5), (0.52, 0.5)]],
    "G": [
        [
            (0.71, 0.82),
            (0.6, 1),
            (0.18, 1),
            (0, 0.81),
            (0, 0.19),
            (0.18, 0),
            (0.57, 0),
            (0.72, 0.16),
            (0.72, 0.45),
            (0.4, 0.45),
        ]
    ],
    "L": [[(0, 1), (0, 0), (0.56, 0)]],
    "A": [[(0, 0), (0.36, 1), (0.41, 1), (0.77, 0)], [(0.15, 0.34), (0.62, 0.34)]],
    "S": [
        [
            (0.65, 0.85),
            (0.54, 1),
            (0.15, 1),
            (0, 0.87),
            (0, 0.66),
            (0.16, 0.55),
            (0.52, 0.46),
            (0.66, 0.34),
            (0.66, 0.14),
            (0.51, 0),
            (0.13, 0),
            (0, 0.16),
        ]
    ],
    "R": [
        [(0, 0), (0, 1), (0.48, 1), (0.66, 0.87), (0.66, 0.62), (0.5, 0.49), (0.04, 0.49)],
        [(0.34, 0.46), (0.7, 0)],
    ],
    "O": [
        [
            (0.4, 0),
            (0.54, 0),
            (0.73, 0.22),
            (0.73, 0.78),
            (0.54, 1),
            (0.18, 1),
            (0, 0.78),
            (0, 0.22),
            (0.18, 0),
            (0.36, 0),
        ]
    ],
    "M": [[(0, 0), (0, 1), (0.42, 0.36), (0.84, 1), (0.84, 0)]],
}


def tube_run(points, circuit, height=0.057, loop=False, detail=True):
    """Both electrodes turn 180 degrees towards the pan under opaque stop-off."""
    path = [Vector((x, -height, z)) for x, z in points]
    tube = cord("12 mm glass", path, 0.006, tubes[circuit], loop)
    tube.data.bevel_resolution = 6 if detail else 3
    if not detail:
        return
    if circuit < 3:
        # Red enamel stroke behind the tube catches the glow along the bend.
        red = channels[circuit]
        trace = cord("Ruby channel", [(p.x, 0.009, p.z) for p in path], 0.024, red, loop)
        trace.data.bevel_resolution = 6
    if not loop:
        for end, adjacent in ((0, 1), (-1, -2)):
            p = path[end]
            v = (p - path[adjacent]).normalized()
            turn = [
                p + 0.014 * (sin(a) * v + Vector((0, 1 - cos(a), 0)))
                for a in [j * pi / 24 for j in range(25)]
            ]
            q = turn[-1]
            cord("Blockout", turn + [q - 0.044 * v], 0.0061, rubber).data.bevel_resolution = 5
            rod(q - 0.032 * v, q - 0.053 * v, 0.0077, steel)
            rod(q - 0.05 * v, q - 0.088 * v, 0.0102, rubber)
            for d in (0.053, 0.059, 0.082):
                rod(q - d * v, q - (d + 0.002) * v, 0.0118, noir)
            x, y, z = q - 0.088 * v
            cord(
                "High tension",
                [
                    (x, y, z),
                    (x - 0.015 * v.x, y + 0.004, z - 0.015 * v.z),
                    (x - 0.025 * v.x, 0, z - 0.025 * v.z),
                ],
                0.004,
                rubber,
            )
    length = 0
    next_clip = 0.153 if not loop else 0.1
    for a, b in zip(path, path[1:] + path[:1] if loop else path[1:]):
        length += (b - a).length
        while length >= next_clip:
            p = b - (length - next_clip) * (b - a).normalized()
            x, y, z = p
            rod((x, 0, z), (x, -0.012, z), 0.014, steel)
            rod((x, -0.012, z), (x, y + 0.006, z), 0.0085, glass)
            for depth in (-0.016, y + 0.008):
                rod((x, depth, z), (x, depth - 0.004, z), 0.011, glass)
            v = (b - a).normalized()
            normal = Vector((v.z, 0, -v.x))
            cord(
                "Spring tie",
                [
                    p + 0.007 * (cos(t) * normal + Vector((0, -sin(t), 0)))
                    for t in [j * tau / 24 for j in range(25)]
                ],
                0.00135,
                steel,
            )
            next_clip += 0.264


def neon():
    global channels
    channels = [
        current(paint("Ruby backing", "#77131b"), f"gas{i}", "#ff0803", 0.54) for i in range(3)
    ]
    z = 4.73

    def silhouette(d):
        half = [
            (0, 0.635 - d),
            (2.65 - d, 0.635 - d),
            (2.65 - d, 0.495 - d),
            (2.94 - d, 0.495 - d),
            (2.94 - d, 0.33 - d),
            (3.14 - d, 0.33 - d),
            (3.14 - d, -0.33 + d),
            (2.94 - d, -0.33 + d),
            (2.94 - d, -0.495 + d),
            (2.65 - d, -0.495 + d),
            (2.65 - d, -0.635 + d),
            (0, -0.635 + d),
        ]
        return rounded_path(
            [(s * x, z + h) for s in (-1, 1) for x, h in half[::(-s)] if x], 0.115, True, 18
        )

    panel("Sign pan", silhouette(0), 0.116, 0.221, lacquer, 0.012)
    panel("Porcelain enamel", silhouette(0.03), 0.006, 0.012, enamel, 0.004)
    tube_run(silhouette(0.079), 3, 0.039, True)
    cord("Rolled trim", [(x, -0.009, h) for x, h in silhouette(0.029)], 0.012, gold, True)
    for i in range(-7, 8):
        for s in SIDES:
            fastening(i * 0.348, -0.001, z + s * 0.447, 0.010, True)
    for side in SIDES:
        for i in range(3):
            tube_run(
                [
                    (side * 2.55, z + (i - 1) * 0.14),
                    (side * (2.97 - 0.18 * abs(i - 1)), z + (i - 1) * 0.14),
                ],
                i,
            )
    letters = SIGNS["club_neon"]["text"]
    widths = [
        max(x for segment in BENDS[ch] for x, _ in segment) if ch != " " else 0.29 for ch in letters
    ]
    dx = 4.83 / (sum(widths) + 0.196 * (len(widths) - 1))
    x = -2.415
    group = 0
    for ch, w in zip(letters, widths):
        if ch == " ":
            group += 1
        else:
            for stroke in BENDS[ch]:
                cut = 0.16 if ch in "OSG" else 0.055 if ch == "R" else 0.031
                tube_run(
                    rounded_path([(x + dx * u, z + 0.662 * (v - 0.5)) for u, v in stroke], cut), group
                )
        x += dx * (w + 0.196)
    for s in SIDES:
        x = s * 2.35
        box("Transformer", (x, 0.316, z), (0.46, 0.23, 0.39), wire, 0.022)
        box("Lid", (x, 0.43, z), (0.48, 0.04, 0.403), steel, 0.012)
        for i in range(6):
            box("Louvre", (x, 0.452, z + 0.041 * i - 0.12), (0.32, 0.013, 0.016), noir, 0.005)
        for j in SIDES:
            rod((x + 0.128 * j, 0.33, z + 0.18), (x + 0.128 * j, 0.33, z + 0.261), 0.031, porcelain)
            cord(
                "Cable",
                rounded_path(
                    [
                        (x + 0.128 * j, 0.33, z + 0.26),
                        (x + 0.137 * j, 0.33, z + 0.41),
                        (x + 0.293 * j, 0.27, z + 0.51),
                        (x + 0.37 * j, 0.23, z + 0.34),
                        (x + 0.4 * j, 0.18, z + 0.12),
                    ],
                    0.12,
                ),
                0.009,
                rubber,
            )
        box("Sign post", (x, 0.185, 4.184), (0.078, 0.093, 0.41), noir, 0.008)


def lamp(loc, target, size, watts, colour, feed="steady", reflection=False):
    data = bpy.data.lights.new("Street light", "AREA" if target else "POINT")
    o = g.attach(bpy.data.objects.new("Pool", data))
    data["feed"], data["watts"] = feed, watts
    data.color = k.lin(colour)[:3]
    o.location = loc
    o.visible_glossy = o.visible_transmission = reflection
    if target:
        o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        data.shape = "RECTANGLE"
        data.size, data.size_y = size
    else:
        data.shadow_soft_size = size
    return o


def spill_on_road():
    # Long, low specular sources stand in for the reflected return and soffit
    # cut off by the canopy at the very low camera angle.
    for x, y, z, w, h, energy, c, feed in [
        (11.28, -5.27, 1.37, 4.05, 0.113, 112, "#ff1608", "club"),
        (11.55, -4.86, 1.13, 4.55, 0.092, 145, "#ff2209", "club"),
        (10.82, -4.45, 0.88, 3.66, 0.14, 58, "#ffb05c", "steady"),
        (11.85, -3.96, 0.64, 3.81, 0.095, 131, "#ff3012", "club"),
    ]:
        src = lamp((x, y, z), (x, y, -0.19), (h, w), energy, c, feed, True)
        src.rotation_euler.z = -0.27
        src.data.diffuse_factor = 0
        src.visible_transmission = src.visible_diffuse = src.visible_volume_scatter = False


def lighting():
    spill_on_road()
    lamp((9.97, -6.92, 2.27), (7.22, -5.42, 1.24), (2.66, 1.72), 64, "#ffce8b", reflection=True)
    lamp((10.18, -3.39, 2.02), (7.22, -5.52, 1.34), (1.15, 1.58), 79, "#ffca77", reflection=False)
    lamp((10.68, -5.76, 2.41), (12.42, -9.42, -0.13), (2.37, 0.61), 356, "#ff993d")
    lamp((9.77, -5.78, 3.91), (11.8, -8.09, -0.16), (4.34, 0.119), 186, "#ff2406", "club", True)
    lamp((16.48, -5.61, 5.9), (19.61, -1.44, 3.2), (2.1, 2.2), 539, "#6387ff", reflection=False)
    lamp((14.68, -7.65, 3.12), (20.73, 1.68, 3.15), (0.43, 3.37), 272, "#ffc16b", reflection=True)
    lamp((14, 1.75, 4.68), (14, -6.51, 0), (6.711, 1.1), 954, "#1c49ff")
    lamp((10.67, -6.06, 2.81), (13, -9.68, 0), (1.81, 0.11), 124, "#ff1808", "club", True)
    lamp((13, -4, 12), (7, -4, 4), (13, 9), 2450, "#648aff")
    lamp((13, 3, 10), (21, 4, 3), (13, 7), 2150, "#678cff")
    lamp((15.33, 13.19, 5.83), (19.68, 13.93, 3.6), (3.9, 2.07), 532, "#4169ff", reflection=False)
    lamp(local((0, -0.32, 4.77)), local((0, 0, 4.77)), (5, 0.45), 215, "#ff1007", "club")
    lamp(local((0, -0.18, 4.34)), local((0, -3, 0.1)), (5, 0.6), 280, "#ff1608", "club")
    lamp((8.97, -4.9, 2.39), (7, -5.3, 0.7), (2.4, 1.45), 490, "#ffbf69")
    lamp((9.38, -4.56, 2.36), (11, -5.5, 0), (3, 1), 210, "#ffab51")
    lamp((10.2, -4, 5.6), (7, -4, 6), (5, 2), 928, "#ff0905", "club")


def assets():
    return {
        "Upper": (upper, (0, 0, 0), 0),
        "Distance": (distance, (0, 0, 0), 0),
        "Block": (block, (0, 0, 0), 0),
        "Furniture": (furniture, (0, 0, 0), 0),
        "Road": (road, (0, 0, 0), 0),
        "Steam": (steam, (0, 0, 0), 0),
        "Rival": (rival, (0, 0, 0), 0),
        "Front": (front, (7, 0, 0), pi / 2),
        "Posters": (posters, (0, 0, 0), 0),
        "Doors": (doors, (7.17, -5.55, 0), pi / 2),
        "Canopy": (canopy, (0, 0, 0), 0),
        "Board": (board, CLUB, ANGLE),
        "Neon": (neon, CLUB, ANGLE),
        "Light": (lighting, (0, 0, 0), 0),
    }


def load():
    with bpy.data.libraries.load(str(library)) as (_, data):
        data.collections = ["Avenue"]
    bpy.context.scene.collection.children.link(data.collections[0])


def opal(feed):
    m = current(
        paint("Opal", SMOKED_OPAL if feed != "steady" else "#dab993", 0.29),
        feed,
        "#ffeed3" if feed != "steady" else "#ffdfa2",
        4.15 if feed != "steady" else 3.48,
    )
    sh = Shader(m)
    b = sh.tree.nodes["Principled BSDF"]
    xyz = sh.node("SeparateXYZ")
    sh.set(xyz.inputs[0], sh.node("TexCoord").outputs["Generated"])
    # The tube inside the cabinet is brightest along the middle of the panel.
    x, z = [
        sh.math("POWER", sh.math("ABSOLUTE", sh.math("MULTIPLY_ADD", xyz.outputs[i], 2, -1)), 8)
        for i in (0, 2)
    ]
    falloff = sh.math("SUBTRACT", 1, sh.math("MULTIPLY", 0.27, sh.math("MAXIMUM", x, z)))
    sh.set(
        b.inputs["Emission Strength"],
        sh.math("MULTIPLY", falloff, b.inputs["Emission Strength"].links[0].from_socket),
    )
    return m


def typecase(spec, finish):
    font = bpy.data.fonts.load(
        str(k.ROOT / "remotion/public/fonts" / spec["font"]), check_existing=True
    )
    letters = {}
    for ch in sorted(set("".join(spec["lines"])) - {" "}):
        data = bpy.data.curves.new("Sort", "FONT")
        data.body, data.font = ch, font
        data.resolution_u = 12
        data.extrude = 0.016
        data.bevel_depth = 0.0027
        data.bevel_resolution = 2
        obj = g.attach(bpy.data.objects.new("Block", data))
        letters[ch] = obj
    bpy.context.view_layer.update()
    glyphs = {}
    for ch, obj in letters.items():
        bounds = list(zip(*obj.bound_box))
        d = bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        width = max(bounds[0]) - min(bounds[0])
        d.transform(Matrix.Translation((-min(bounds[0]) - width / 2, -min(bounds[1]), 0)))
        d.materials.append(finish)
        glyphs[ch] = d, width, max(bounds[1]) - min(bounds[1])
        bpy.data.objects.remove(obj, do_unlink=True)
    return glyphs


def board(width=6, bottom=2.88, pitch=0.597, rival=False):
    spec = SIGNS["rival_board" if rival else "club_board"]
    # The newer house has die-cut foil pressed flush against smoked glass.
    # Without backlight it takes the same reflections, keeping the bill a surprise.
    glyphs = typecase(spec, paint("Letter", SMOKED_OPAL if rival else "#231d30", 0.29))
    trim = steel if rival else gold
    case = enamel if rival else lacquer
    box(
        "Display case",
        (0, 0.135, bottom + pitch),
        (width + 0.13, 0.26, 2 * pitch + 0.136),
        case,
        0.039,
    )
    face_frame(0, -0.018, bottom + pitch, width + 0.024, 2 * pitch + 0.029, 0.065, trim, 0.087)
    face_frame(0, -0.055, bottom + pitch, width - 0.042, 2 * pitch - 0.029, 0.015, noir)
    shadow = current(paint("Letter shadow", "#24202b"), "steady", "#ffcd83", 0.6)
    carrier = g.crystal(1.47, rough=0.019)
    carrier.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.092
    for j, line in enumerate(spec["lines"]):
        z = bottom + pitch * (1.5 - j)
        feed = ("upper", "lower")[j] if rival else "steady"
        box("Diffuser", (0, 0.001, z), (width, 0.03, pitch - 0.004), opal(feed), 0.006)
        gap = 0.106
        spans = [glyphs[c][1] if c != " " else 0.292 for c in line]
        sy = pitch * (0.742 if not j else 0.715) / glyphs["T"][2]
        # One centred run per rail, including the spaces. The two faces
        # share this geometry and the same changeable type.
        if rival and j:
            gap = 0.136
        width_ratio = (0.558, 0.775)[j] if rival else (0.64, 0.9)[j]
        sx = width * width_ratio / (sum(spans) + gap * (len(line) - 1))
        x = -width * width_ratio / 2
        for c, span in zip(line, spans):
            x += sx * span / 2
            if c != " ":
                d, w, h = glyphs[c]
                base = z - sy * glyphs["T"][2] / 2 + rng.uniform(-0.008, 0.008)
                skew = rng.uniform(-0.016, 0.016)
                letter = g.attach(bpy.data.objects.new("Changeable letter", d))
                letter.location = (x, -0.01453 if rival else -0.039, base)
                letter.scale = (sx, sy, 0.028 if rival else 0.65)
                letter.rotation_euler = (pi / 2, skew, 0)
                if rival:
                    # The unlit face is an unbroken sheet of smoked glass.
                    # Keep both foil silhouette and contact shadow out of every ray.
                    letter["bill"] = feed
                else:
                    box(
                        "Clear slide",
                        (x, -0.025, z),
                        (sx * w + 0.027, 0.006, pitch - 0.015),
                        carrier,
                        0.002,
                    )
                    back = repeat_mesh(letter, (x + 0.008, -0.015, base - 0.012))
                    back.scale = (sx * 1.025, sy * 1.015, 0.041)
                    back.rotation_euler = letter.rotation_euler
                    back.material_slots[0].link = "OBJECT"
                    back.material_slots[0].material = shadow
                    for side in SIDES:
                        box(
                            "Rail clip",
                            (x, -0.024, z + side * pitch * 0.474),
                            (0.028, 0.017, pitch * 0.064),
                            wire,
                            0.003,
                        )
            x += sx * (span / 2 + gap)
    for j in range(3):
        z = bottom + pitch * j
        box("Runner", (0, -0.031, z), (width, 0.048, 0.019), wire, 0.005)
        for s in SIDES:
            box("Lip", (0, -0.049, z + 0.01 * s), (width, 0.014, 0.009), trim, 0.003)
        for i in range(-4, 5):
            fastening(i * width * 0.116, -0.056, z, 0.0065, metal=trim)
    for s in SIDES:
        for i in range(5):
            fastening(s * (width / 2 + 0.012), -0.062, bottom + pitch * i / 2, 0.009, metal=trim)


def component(name, builder, *args):
    """Keep a stocked fitting off the stage. Instance it with g.place."""
    if name not in bpy.data.collections:
        parent = g.current
        group = g.group(name)
        builder(*args)
        bpy.context.scene.collection.children.unlink(group)
        g.current = parent
    return name


def bulb(index, rival):
    feed = ("race" if rival else "chase") + str(index)
    bulb_glass = paint("Frosted lamp", "#928280", 0.23)
    if rival:
        m = current(bulb_glass, feed, "#ffdfbd", 19.5, "#ff510f")
    else:
        m = current(bulb_glass, feed, "#ffac83", 6.05, "#ff7019")
    sh = Shader(m)
    p = sh.tree.nodes["Principled BSDF"]
    # Keep the direct end of the filament hot, lower its image in polished metal.
    # The club window transmits a glossy ray. Attenuate only reflections
    # in the rival's chrome, leaving the bulb hot through the glass.
    paths = sh.node("LightPath")
    reflect = paths.outputs["Is Glossy Ray"]
    if rival:
        reflect = sh.math("MULTIPLY", reflect, paths.outputs["Is Reflection Ray"])
    power = p.inputs["Emission Strength"]
    reflected_loss = 0.91 if rival else 0.66
    sh.set(
        power,
        sh.math(
            "MULTIPLY",
            power.links[0].from_socket,
            sh.math("MULTIPLY_ADD", reflect, -reflected_loss, 1),
        ),
    )
    lathe(
        "Glazed socket",
        (0, 0, 0),
        [
            (0.015, 0),
            (0.02, 0.002),
            (0.021, 0.007),
            (0.018, 0.01),
            (0.016, 0.017),
            (0.017, 0.02),
            (0.017, 0.024),
            (0.013, 0.025),
        ],
        porcelain,
        24,
    )
    lathe(
        "Screw cap",
        (0, 0, 0),
        [
            (0.013, 0.024),
            (0.014, 0.025),
            (0.013, 0.027),
            (0.014, 0.028),
            (0.013, 0.03),
            (0.014, 0.031),
            (0.012, 0.033),
        ],
        bronze,
        24,
    )
    profile = [(0.011, 0.032), (0.012, 0.036), (0.016, 0.041)]
    for i in range(16):
        a = -1 + (pi / 2 + 1) * i / 15
        profile.append((0.029 * cos(a), 0.067 + 0.029 * sin(a)))
    lathe("Round lamp", (0, 0, 0), profile, m, 28 if rival else 48)


def globe(point, index, rival=False, front=False):
    name = component(("Race" if rival else "Chase") + str(index % 5), bulb, index % 5, rival)
    lamp = g.place(name, point)
    lamp.rotation_euler.x = pi / 2 if front else pi
    return lamp


def canopy():
    corners = [(7.05, -8.54), (7.63, -8.54), (11.03, -2.89), (11.03, -1.31), (7.05, -1.31)]
    edge = rounded_path(corners, 0.23, True, 18)
    solid("Soffit", (0, 0, 2.727), edge, 0.214, bronze, 0.016)
    for z, r, m in [
        (2.635, 0.022, gold),
        (2.674, 0.014, noir),
        (2.706, 0.018, gold),
        (2.768, 0.036, lacquer),
        (2.81, 0.018, gold),
        (2.843, 0.025, bronze),
    ]:
        cord("Continuous ogee", [(x, y, z) for x, y in edge], r, m, True)
    box("South return", (7.384, -8.173, 3.46), (0.538, 0.124, 1.227), lacquer, 0.032)
    for i in range(30):
        y = -8.18 + 0.229 * i
        limit = min(10.91, 7.44 + (y + 8.54) * 0.602)
        if limit < 7.58:
            continue
        box(
            "Pressed panel", ((limit + 7.32) / 2, y, 2.616), (limit - 7.32, 0.223, 0.014), gold, 0.005
        )
        for j in range(int((limit - 7.55) / 0.218)):
            globe((limit - 0.339 - j * 0.218, y, 2.61), i + j)
    for j in range(2):
        for i in range(43):
            globe(local(((i - 21) * 0.147, -0.099 + 0.11 * j, 2.612)), i)
    # Northern return and chrome ribs.
    for x, y, w, angle in [(10.78, -2.15, 1.54, pi / 2), (9.04, -1.46, 3.93, pi)]:
        box("Canopy return", (x, y, 3.456), (w, 0.205, 1.222), lacquer, 0.054, angle)
        for i in range(7):
            p = local((0, -0.102, 2.967 + 0.159 * i), angle, (x, y, 0))
            box("Fluting", p, (w, 0.048, 0.044), gold, 0.018, angle)
            if i % 2 == 1:
                cord(
                    "Ruby return",
                    [
                        local((s * (w / 2 - 0.045), -0.145, 2.968 + 0.159 * i), angle, (x, y, 0))
                        for s in SIDES
                    ],
                    0.011,
                    tubes[0],
                )
    for y, pier in ((-2.64, -2.99), (-1.6, -0.61)):
        start, end = Vector((10.78, y, 3.95)), Vector((7.19, pier, 6.03))
        rod(start, end, 0.031, noir)
        for t in (0.08, 0.74, 0.86):
            rod(start.lerp(end, t), start.lerp(end, t + 0.044), 0.058, bronze)
        box("Anchor", (7.145, pier, 6.03), (0.17, 0.269, 0.39), wire, 0.018)
        box("Cleat", (10.78, y, 4.019), (0.27, 0.085, 0.189), bronze, 0.012)


def leaf(x, side):
    # Radial quads between the porthole and the four edges of the brass skin.
    angles = [i * tau / 128 for i in range(128)]
    angles += [atan2(h, s * 0.445) % tau for s in SIDES for h in (-1.654, 0.77)]
    angles.sort()

    def skin(u, v):
        a = angles[round(u * len(angles)) % len(angles)]
        limit = min(
            0.445 / max(0.0001, abs(cos(a))),
            (0.77 if sin(a) > 0 else 1.654) / max(0.0001, abs(sin(a))),
        )
        r = 0.19 + (limit - 0.19) * v
        return x + r * cos(a), -0.046, 1.664 + r * sin(a)

    o = surface("Ported leaf", door_brass, len(angles), 1, skin, True, -0.079)
    o.data.shade_flat()
    k.bevel(o, 0.003)
    o.modifiers.new("Planish", "WEIGHTED_NORMAL")
    face_frame(x, -0.049, 1.22, 0.788, 2.321, 0.015, bronze)
    for z, h in [(1.66, 1.127), (0.61, 0.562)]:
        face_frame(x, -0.053, z, 0.639, h, 0.018, gold)
        face_frame(x, -0.053, z, 0.696, h + 0.061, 0.008, bronze)
    rod((x, -0.05, 1.664), (x, -0.034, 1.664), 0.191, g.crystal(1.26, rough=0.043))
    for r, b, y, m in [
        (0.188, 0.014, -0.064, noir),
        (0.204, 0.025, -0.058, bronze),
        (0.187, 0.006, -0.079, gold),
        (0.23, 0.012, -0.055, gold),
    ]:
        vertical_ring(x, y, 1.664, r, b, m)
    for i in range(12):
        a = i * pi / 6
        fastening(x + 0.205 * cos(a), -0.083, 1.664 + 0.205 * sin(a), 0.006, metal=gold)
    box("Kick plate", (x, -0.062, 0.139), (0.824, 0.018, 0.217), bronze, 0.007)
    for s in SIDES:
        for z in (0.06, 0.22):
            fastening(x + s * 0.382, -0.071, z, 0.007)
        px = x + s * 0.274
        box("Escutcheon", (px, -0.059, 0.99), (0.091, 0.02, 0.162), bronze, 0.011)
        rod((px, -0.068, 0.99), (px, -0.145, 0.99), 0.019, gold)
        for z in (0.935, 1.045):
            fastening(px, -0.07, z, 0.006)
    rod((x - 0.332, -0.138, 0.99), (x + 0.332, -0.138, 0.99), 0.026, gold)
    for s in SIDES:
        ball("End cap", (x + s * 0.332, -0.138, 0.99), (0.015, 0.027, 0.027), bronze)
    for z in (0.34, 1.22, 2.161):
        lathe(
            "Barrel hinge",
            (x + side * 0.448, -0.064, z),
            [
                (0.009, -0.076),
                (0.016, -0.067),
                (0.013, -0.062),
                (0.013, -0.006),
                (0.016, 0),
                (0.013, 0.006),
                (0.013, 0.062),
                (0.017, 0.065),
                (0.009, 0.076),
            ],
            gold,
            32,
        )
    box("Door check", (x, -0.073, 2.325), (0.276, 0.071, 0.062), bronze, 0.009)
    cord(
        "Link",
        [(x, -0.1, 2.352), (x + side * 0.235, -0.184, 2.39), (x + side * 0.336, -0.073, 2.474)],
        0.012,
        gold,
    )


def stanchion(x, y):
    lathe(
        "Weighted brass post",
        (x, y, -0.025),
        [
            (0, 0),
            (0.144, 0),
            (0.148, 0.008),
            (0.144, 0.019),
            (0.129, 0.022),
            (0.125, 0.028),
            (0.106, 0.03),
            (0.059, 0.051),
            (0.042, 0.072),
            (0.034, 0.091),
            (0.034, 0.102),
            (0.023, 0.111),
            (0.021, 0.859),
            (0.032, 0.874),
            (0.035, 0.891),
            (0.031, 0.931),
            (0.039, 0.941),
            (0.039, 0.951),
            (0.023, 0.96),
        ],
        gold,
        72,
    )
    for r, h in ((0.129, 0.022), (0.032, 0.104), (0.032, 0.886), (0.034, 0.929)):
        ring((x, y, h - 0.025), r, 0.004, bronze)
    ball("Ball finial", (x, y, 0.964), (0.051,) * 3, gold).modifiers.new(
        "Turned", "SUBSURF"
    ).render_levels = 1
    for s in SIDES:
        vertical_ring(x + 0.041 * s, y, 0.879, 0.017, 0.004, bronze)


def entrance_pile(runner):
    m = worn("oxblood", 316 if runner else 502, 0.85, depth=0.0024)
    sh = Shader(m)
    point = sh.node("TexCoord").outputs["Generated"]
    p = sh.tree.nodes["Principled BSDF"]
    grit = sh.tree.nodes["Noise Texture"].outputs[0]
    scatter = streak_noise(sh, point, (33, 31, 5))
    grain = sh.math("MULTIPLY", grit, scatter)
    mask = ramp_mask(sh, grain, 0.138, 0.35)
    tint = mix_colour(sh, mask, "#520514", "#9f1119" if runner else "#bd1328")
    sh.set(p.inputs["Sheen Tint"], k.lin("#c93848"))
    sh.set(p.inputs["Sheen Weight"], 0.314 if runner else 0.56)
    sh.set(p.inputs["Sheen Roughness"], 0.64)
    sh.set(p.inputs["Specular IOR Level"], 0.098)
    if runner:
        split = sh.node("SeparateXYZ")
        sh.set(split.inputs[0], point)
        u, v = [sh.math("ABSOLUTE", sh.math("SUBTRACT", 0.5, t)) for t in split.outputs[:2]]
        noise = sh.math("MULTIPLY_ADD", streak_noise(sh, point, (14, 11, 2)), 0.145, -0.078)
        edge = sh.math("MAXIMUM", u, v)
        damp = ramp_mask(sh, sh.math("ADD", edge, noise), 0.404, 0.49)
        fade = ramp_mask(sh, sh.math("ADD", u, noise), 0.07, 0.256)
        faded = mix_colour(sh, mask, "#530c1c", "#892321")
        tint = mix_colour(sh, fade, faded, tint)
        tint = mix_colour(sh, damp, tint, "#440612")
        sh.set(p.inputs["Sheen Weight"], sh.math("MULTIPLY_ADD", damp, -0.26, 0.29))
    sh.set(p.inputs[0], tint)
    return m


def mat_fibres():
    r = Random(g.seed)
    for colour in ("#95602f", "#693413", "#a96a36"):
        verts, faces = [], []
        for i in range(10300):
            x, y = r.uniform(-0.77, 0.77), r.uniform(-1.042, -0.409)
            k0 = len(verts)
            verts.extend(
                [
                    (x - 0.0014, y, 0.012),
                    (x + 0.0014, y, 0.013),
                    (
                        x + r.uniform(-0.003, 0.003),
                        y + r.uniform(-0.004, 0.004),
                        r.uniform(0.016, 0.024),
                    ),
                ]
            )
            faces.append((k0, k0 + 1, k0 + 2))
        g.mesh("Cut coconut fibre", (0, 0, 0), paint("Coir", colour, 0.88), verts, faces)


def doors():
    global door_brass
    door_brass = worn("gold", 4.4, 0.334, 0.72, 0.00054, (2.6, 1, 1))
    for s in SIDES:
        leaf(0.448 * s, s)
        box("Door stop", (s * 0.916, 0.013, 1.229), (0.072, 0.117, 2.463), bronze, 0.009)
        for j in range(7):
            x = s * (0.94 + 0.026 * j)
            box(
                "Fluted jamb",
                (x, -0.037, 1.24),
                (0.033, 0.106, 0.025 + 2.45),
                gold if j % 2 == 0 else bronze,
                0.013,
            )
    for i in range(4):
        box(
            "Door head",
            (0, -0.032, 2.46 + 0.041 * i),
            (2.19, 0.115, 0.048),
            bronze if i % 2 else gold,
            0.013,
        )
    # The short vestibule sits behind the brass leaves. The interior set
    # keeps its own opaque wall on this side of the building.
    plush = worn("oxblood", 134, 0.79)
    box("Foyer back", (0, 1.43, 1.22), (2.37, 0.118, 2.64), plush)
    box("Foyer ceiling", (0, 0.76, 2.55), (2.37, 1.44, 0.118), noir)
    for i in range(-4, 5):
        box("Foyer rib", (i * 0.237, 1.359, 1.18), (0.017, 0.03, 2.46), bronze, 0.005)
    for s in SIDES:
        box("Return", (1.139 * s, 0.747, 1.24), (0.067, 1.49, 2.52), plush)
        box("Dado", (s * 1.103, 0.757, 1.128), (0.02, 1.49, 0.041), gold, 0.003)
        for i in range(5):
            box("Bead", (1.099 * s, 0.216 + i * 0.248, 1.26), (0.018, 0.019, 2.44), bronze, 0.005)
    amber = current(paint("Foyer opal", "#ffcd9c"), "steady", "#ff9d55", 1.44)
    for u, v in ((-0.156, 1.284), (0.57, 1.284)):
        roundel("Foyer globe", (u, v, 1.83), 0.071, 0.57, amber, 0.014)
        for z in (1.56, 1.622, 2.058, 2.104):
            ring((u, v, z), 0.072, 0.008, gold)
    lamp((0, 0.674, 2.163), None, 0.34, 39, "#ff9846")
    # Dressed stone lip and brass divider strips.
    stone = worn("cream", 182, 0.285, depth=0.00039)
    ramp = stone.node_tree.nodes["Color Ramp"].color_ramp
    ramp.elements[0].position = 0.39
    ramp.elements[0].color = k.col("ink")
    ramp.elements[1].position = 0.532
    solid(
        "Terrazzo",
        (0, 0, -0.016),
        [(-1.42, -0.6), (1.42, -0.6), (1.09, 0.065), (-1.09, 0.065)],
        0.043,
        stone,
        0.009,
    )
    for y in (-0.537, -0.48, -0.1):
        box("Inlaid strip", (0, y, 0.006), (2.09 - y, 0.012, 0.004), gold, 0.001)
    coir = worn("walnut", 420, 0.87, depth=0.004)
    box("Bound mat", (0, -0.725, -0.007), (1.58, 0.684, 0.028), rubber, 0.012)
    for j in range(40):
        box("Coir ribs", (0, -1.037 + j * 0.016, 0.009), (1.529, 0.014, 0.012), coir, 0.004)
    mat_fibres()
    braid = worn("brass", 398, 0.71)
    box("Runner", (0, -2.15, -0.018), (1.815, 3.15, 0.014), entrance_pile(True), 0.006)
    for s in SIDES:
        for x in (0.81, 0.844):
            box("Loom stripe", (s * x, -2.148, -0.0107), (0.012, 3.145, 0.001), braid)
        for j in range(3):
            stanchion(s * 1.01, -0.83 - 1.35 * j)
    velvet = entrance_pile(False)
    seam = paint("Cord piping", "#560718", 0.81)
    for s in SIDES:
        for i in range(2):
            x = s * 1.01
            y = -0.83 - 1.35 * i
            pts = []
            for j in range(81):
                t = 0.042 + 0.916 * j / 80
                pts.append((x, y - 1.35 * t, 0.886 - (0.279 + 0.031 * i) * 4 * t * (1 - t)))
            cord("Velvet cord", pts, 0.026, velvet).data.bevel_resolution = 5
            cord("Rolled seam", [(a + s * 0.024, b, z - 0.009) for a, b, z in pts], 0.00191, seam)
            cord("Welt", [(a - s * 0.025, b, z + 0.004) for a, b, z in pts], 0.00172, seam)
            for p, q in [(pts[0], y), (pts[-1], y - 1.35)]:
                step = (Vector((x, q, 0.884)) - Vector(p)).normalized()
                rod(Vector(p) - 0.047 * step, p, 0.029, gold)
                rod(p, (x, q, 0.884), 0.01, bronze)
                ring(
                    (x, q + (0.046 if p == pts[-1] else -0.046), 0.884), 0.017, 0.005, gold
                ).rotation_euler.y = pi / 2


def case(index, rival=False):
    metal = steel if rival else gold
    m = worn("cream", 456, 0.659, depth=0.000096)
    sh = Shader(m)
    b = sh.tree.nodes["Principled BSDF"]
    tex = sh.node("TexImage")
    tex.image = bpy.data.images.load(
        str(library.parent / f"litho{index + 4 if rival else index}.png"), check_existing=True
    )
    if not tex.image.packed_file:
        tex.image.pack()
    split = sh.node("SeparateXYZ")
    sh.set(split.inputs[0], sh.node("TexCoord").outputs["Generated"])
    vec = sh.node("CombineXYZ")
    sh.set(vec.inputs[0], split.outputs[0])
    sh.set(vec.inputs[1], split.outputs[2])
    sh.set(tex.inputs[0], vec.outputs[0])
    sh.set(b.inputs[0], tex.outputs[0])
    current(m, "upper" if rival else "steady", "#ffffff", 1.5 if rival else 0.84)
    sh.set(b.inputs["Emission Color"], tex.outputs[0])
    box("Poster back", (0, -0.029, 0), (0.887, 0.068, 1.295), noir, 0.015)
    box("Window card", (0, -0.065, 0), (0.76, 0.004, 1.14), m, 0.001)
    for w, h, d, breadth, mat in [
        (0.778, 1.158, -0.077, 0.019, porcelain),
        (0.805, 1.185, -0.09, 0.036, metal),
        (0.848, 1.228, -0.071, 0.053, bronze if not rival else noir),
        (0.89, 1.27, -0.058, 0.022, metal),
    ]:
        face_frame(0, d, 0, w, h, breadth, mat, 0.076)
    box(
        "Glazing",
        (0, -0.097, 0),
        (0.793, 0.005, 1.172),
        glass if rival else g.crystal(1.34, rough=0.063),
        0.001,
    )
    for s in SIDES:
        for t in SIDES:
            fastening(0.421 * s, -0.111, 0.613 * t, 0.006)
        roundel("Hinge", (-0.45, -0.086, 0.38 * s), 0.014, 0.123, metal, 0.002)
        for z in (-0.043, 0.043):
            ring((-0.45, -0.086, 0.38 * s + z), 0.014, 0.003, noir)
    rod((0.423, -0.106, -0.27), (0.423, -0.134, -0.27), 0.024, metal)
    box("Keyway", (0.423, -0.135, -0.27), (0.004, 0.002, 0.028), noir, 0.001)
    box("Picture lamp", (0, -0.108, 0.667), (0.654, 0.19, 0.071), metal, 0.023)
    strip = current(paint("Tube light", "ivory"), "upper" if rival else "steady", "#ffda8e", 4)
    rod((-0.285, -0.16, 0.634), (0.285, -0.16, 0.634), 0.019, strip)
    for s in SIDES:
        box("Cap", (s * 0.3, -0.159, 0.636), (0.033, 0.054, 0.052), noir, 0.011)


def posters():
    for i, y in enumerate((-7.8, -3.31, -2.06, -9.04)):
        g.place(component(f"Lobby card {i}", case, i), (7.465, y, 1.475), pi / 2)
        lamp((7.76, y, 2.075), (7.5, y, 1.48), (0.42, 0.08), 4, "#ffcf86")


def front():
    grout = worn("walnut", 164, 0.68)
    tiles = [worn("ink", 11 + i, 0.17 + i * 0.025, 0.19, 0.00036) for i in range(4)]
    ruby = worn("oxblood", 19, 0.205, 0.127)
    runs = g.Masonry()
    # Returns at the vestibule, a real 4 m opening to the dining room.
    for left, right, low, high in [
        (-10.1, -7, 0, 4.52),
        (-4.1, 0, 0, 4.52),
        (0, 4, 0, 0.85),
        (0, 4, 3.51, 4.52),
        (4, 6.5, 0, 4.52),
        (-7, -4.1, 2.6, 4.52),
    ]:
        box(
            "Tile bed",
            ((left + right) / 2, -0.247, (high + low) / 2),
            (right - left, 0.365, high - low),
            grout,
        )
        n = round((high - low) / 0.143)
        pitch = (high - low) / n
        for j in range(n):
            z = low + (j + 0.5) * pitch
            cursor = left
            while right - cursor > 0.005:
                w = min(right - cursor, 0.151 if cursor == left and j % 2 else 0.302)
                if right - cursor - w < 0.032:
                    w = right - cursor
                m = ruby if j in (1, 2, 17, 18) and low == 0 else rng.choice(tiles)
                depth = 0.033 + rng.uniform(-0.002, 0.002)
                runs.add(
                    (cursor + w / 2, -0.43 - depth / 2, z),
                    (w - 0.004, depth + 0.002, pitch - 0.004),
                    m,
                )
                if rng.random() < 0.061:
                    x = cursor + 0.004
                    a = z - pitch * 0.5 + 0.003
                    panel(
                        "Chipped corner",
                        [
                            (x, a),
                            (x + 0.018, a),
                            (x + 0.008, a + 0.005),
                            (x + 0.004, a + 0.013),
                            (x, a + 0.014),
                        ],
                        -0.432 - depth,
                        0.0006,
                        bronze if j % 3 else grout,
                        0,
                    )
                cursor += w
        for z in [low + 0.062, high - 0.054]:
            box("Scotia", ((left + right) / 2, -0.454, z), (right - left, 0.059, 0.091), noir, 0.014)
            box(
                "String course",
                ((left + right) / 2, -0.484, z + 0.044),
                (right - left, 0.016, 0.013),
                gold,
                0.005,
            )
    box("Foundation", (-1.8, -0.23, -0.049), (16.6, 0.458, 0.105), noir, 0.006)
    runs.build("Glazed stretcher", 0.004)
    for s in SIDES:
        for j in range(18):
            x = -5.55 + s * 1.265
            box(
                "Canted reveal",
                (x, -0.308, 0.072 + j * 0.144),
                (0.53, 0.106, 0.141),
                ruby if j % 4 else noir,
                0.004,
                -s * 0.72,
            )
        for x in (1.13, 1.45):
            roundel(
                "Corner bead",
                (-5.55 + s * x, -0.19 - (x - 1.13) * 0.89, 1.298),
                0.035,
                2.6,
                gold,
                0.005,
            )
    face_frame(2, -0.461, 2.181, 4.027, 2.692, 0.089, gold, 0.095)
    face_frame(2, -0.225, 2.181, 3.914, 2.629, 0.082, noir, 0.52)
    box("Stone sill", (2, -0.282, 0.827), (4.264, 0.793, 0.11), bronze, 0.022)
    for s in SIDES:
        box("Corbel", (2 + s * 1.694, -0.541, 0.648), (0.127, 0.211, 0.254), bronze, 0.024)
    for z, w, d, m in (
        (4.02, 0.083, 0.55, bronze),
        (4.17, 0.226, 0.597, lacquer),
        (4.34, 0.134, 0.64, noir),
        (4.433, 0.062, 0.672, gold),
        (4.527, 0.129, 0.741, bronze),
    ):
        box("Cornice", (2.004, -d / 2, z), (9.02, d, w), m, 0.018)


def rival_face():
    board(WING - 0.22, 2.974, 0.786, True)
    box("Fascia", (0, 0.127, 3.76), (WING, 0.24, 2.204), noir, 0.027)
    for s in SIDES:
        for j in range(2):
            z = 3.76 + s * (0.898 + j * 0.163)
            box("Mirror raceway", (0, -0.003, z), (WING, 0.048, 0.154), steel, 0.012)
            for i in range(43):
                globe(((i - 21) * 0.239, -0.028, z), i, True, True).scale = (1.66,) * 3
        for i in range(7):
            globe((s * 5.089, -0.041, 3.069 + i * 0.23), i, True, True).scale = (1.57,) * 3
        for j in range(2):
            z = 3.76 + s * (1.17 + 0.087 * j)
            box("Stainless lip", (0, 0.061, z), (WING, 0.215, 0.089), steel, 0.019)
            tube_run([(-5.19, z), (5.19, z)], 4, 0.092, detail=False)
            cord("Ruby strip", [(-5.19, -0.042, z), (5.19, -0.042, z)], 0.022, tubes[4])
    for i in range(-10, 11):
        box("Vertical joint", (i * 0.492, 0.268, 3.76), (0.042, 0.047, 2.443), wire, 0.009)


def blade():
    # A stainless double-sided fin with successive chevrons, no lettering.
    contour = rounded_path(
        [
            (-0.75, 4.91),
            (0.75, 4.91),
            (0.75, 9.16),
            (0.52, 9.16),
            (0.52, 9.53),
            (0, 9.91),
            (-0.52, 9.53),
            (-0.52, 9.16),
            (-0.75, 9.16),
        ],
        0.099,
        True,
    )
    panel("Blade", contour, 0, 0.323, steel, 0.02)
    for s in SIDES:
        panel(
            "Recess", [(x * 0.91, 5 + 0.962 * (z - 5)) for x, z in contour], s * 0.168, 0.025, enamel
        )
        for i in range(5):
            z = 5.25 + i * 0.761
            for dy in (0, 0.131):
                a = rounded_path(
                    [(-0.511, z + 0.363 + dy), (0, z + dy), (0.511, z + 0.363 + dy)], 0.091
                )
                cord(
                    "Chasing arrow",
                    [(x, s * 0.212, h) for x, h in a],
                    0.032,
                    tubes[4 if i % 2 else 5],
                )
        for j in SIDES:
            cord(
                "Blade edge",
                [(0.656 * j, s * 0.224, 5), (0.656 * j, s * 0.224, 9.053)],
                0.021,
                tubes[4],
            )
        vertical_ring(0, s * 0.184, 9.163, 0.332, 0.024, steel)
        vertical_ring(0, s * 0.184, 9.163, 0.205, 0.013, steel)
        for i in range(12):
            a = i * tau / 12
            point = (0.27 * cos(a), s * 0.181, 9.163 + 0.27 * sin(a))
            bulb_mount = globe(point, i, True, True)
            bulb_mount.rotation_euler.x = -s * pi / 2
            bulb_mount.scale = (1.48,) * 3
    for z in (5.56, 7.05, 8.82):
        box("Cantilever", (0.9, 0, z), (1.79, 0.16, 0.158), wire, 0.017)
        box("Anchor", (1.753, 0, z), (0.112, 0.48, 0.46), steel, 0.016)


def ticket_booth():
    # Splayed and rounded eaves over a curved glass enclosure.
    def line(r):
        return [(r * cos(i * pi / 72), -r * sin(i * pi / 72)) for i in range(72, -1, -1)]

    for z, r, h, m in [
        (0.452, 0.871, 0.946, lacquer),
        (0.071, 0.902, 0.14, steel),
        (0.896, 0.884, 0.064, steel),
        (0.982, 0.995, 0.119, noir),
        (2.374, 0.931, 0.239, enamel),
        (2.256, 1.001, 0.062, steel),
        (2.508, 0.992, 0.07, steel),
        (2.552, 0.931, 0.066, noir),
    ]:
        solid("Ticket office", (0, 0, z), line(r), h, m, 0.013)
    for i in range(61):
        a = i * pi / 60
        x, y = 0.868 * cos(a), -0.868 * sin(a)
        rod((x, y, 0.108), (x, y, 0.887), 0.014, steel)
    for i in range(7):
        if i == 3:
            continue
        a = i * pi / 6
        x, y = 0.813 * cos(a), -0.813 * sin(a)
        rod((x, y, 1), (x, y, 2.31), 0.023, steel)
    cashier = g.crystal(1.49, rough=0.024)
    cashier.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.14
    # Flat panes let the small objects on the counter read across the street.
    # Two side lights on each side of a single broad speaking panel.
    angles = [i * pi / 6 for i in (0, 1, 2, 4, 5, 6)]
    for a, b in zip(angles, angles[1:]):
        first = Vector((0.813 * cos(a), -0.813 * sin(a), 1.644))
        last = Vector((0.813 * cos(b), -0.813 * sin(b), 1.644))
        run = last - first
        box(
            "Cashier glass",
            (first + last) / 2,
            (run.length, 0.009, 1.228),
            cashier,
            0.002,
            atan2(run.y, run.x),
        )
    lamp((0, -0.36, 2.16), (0, -0.74, 1), (0.68, 0.32), 35, "#ffba57", "upper")
    for i in range(4):
        box(
            "Ticket stack",
            (0.238, -0.582, 1.058 + i * 0.012),
            (0.125, 0.086, 0.012),
            porcelain,
            0.002,
            i * 0.033,
        )
    box("Till", (-0.31, -0.423, 1.163), (0.274, 0.319, 0.272), bronze, 0.039)
    box("Drawer", (-0.31, -0.583, 1.107), (0.235, 0.022, 0.083), noir, 0.009)
    box("Cash tray", (0, -0.803, 1.051), (0.334, 0.362, 0.018), steel, 0.008)
    box("Curtain behind cashier", (0, -0.007, 1.667), (1.61, 0.078, 1.271), lacquer, 0.015)
    for i in range(-7, 8):
        rod((0.092 * i, -0.047, 1.045), (0.092 * i, -0.047, 2.241), 0.037, lacquer)
    for j in range(3):
        vertical_ring(0, -0.711, 1.644, 0.073 + 0.023 * j, 0.006, steel)
    for j in range(9):
        box("Grille", (0, -0.714, 1.59 + 0.013 * j), (0.122, 0.011, 0.007), wire, 0.003)
    for z in (2.34, 2.408):
        cord("Ticket ribbon", [(x, y, z) for x, y in line(0.944)], 0.012, tubes[4])


def foyer():
    """A short promenade seen in depth through the bank of glass doors."""
    box("Lobby", (24.27, 5.9, 2.64), (1.28, 23.6, 5.5), enamel, 0.041)
    box("Ceiling", (22.27, 5.92, 3.81), (2.89, 23.72, 2.861), noir, 0.02)
    box("Step", (22.2, 5.92, 0.039), (3.072, 23.71, 0.127), wire, 0.015)
    for y in (-5.64, 17.36):
        box("Return", (22.23, y, 1.26), (2.86, 0.36, 2.47), enamel, 0.018)
    plush = worn("oxblood", 115, 0.78)
    lamp_glass = current(paint("Lobby light", "ivory"), "upper", "#ffd181", 6)

    def pleats(u, v):
        y = 17.42 - 23.27 * u
        a = y * 27.5 + 0.53 * sin(y * 6.8) + v * 0.57 * cos(y * 4.8)
        x = 23.472 + (0.062 + 0.025 * sin(3.4 * y)) * (cos(a) + 0.15 * sin(a * 2))
        return x, y, 0.134 + v * 2.253

    surface("Velvet", plush, 1488, 7, pleats)
    for i in range(9):
        y = -4.98 + 2.74 * i
        box("Pilaster", (23.28, y, 1.267), (0.31, 0.423, 2.38), bronze, 0.014)
        box("Backplate", (23.117, y, 1.512), (0.066, 0.271, 0.88), noir, 0.057)
        roundel("Sconce", (23.045, y, 1.52), 0.105, 0.674, lamp_glass, 0.033)
        for z in (1.178, 1.277, 1.763, 1.862):
            roundel("Collar", (23.045, y, z), 0.116, 0.035, steel, 0.006)
    velour = worn("oxblood", 318, 0.81, depth=0.0016)
    wood = worn("walnut", 44, 0.39, grain=(6, 1, 1))
    for bay in (2, 4, 6, 7):
        y = -4.98 + 2.74 * (bay - 0.5)
        box("Carpet", (22.163, y, 0.111), (2.218, 1.944, 0.018), velour, 0.006)
        for i in range(2):
            x = 22.48 + i * 0.34
            z = 0.178 + i * 0.106
            box("Carpeted tread", (x, y, z), (0.349, 1.996, 0.118), velour, 0.009)
            box("Stair edge", (x - 0.166, y, z + 0.057), (0.034, 2, 0.015), bronze, 0.004)
        for sign in SIDES:
            u = y + 0.457 * sign
            box("Inner door", (23.097, u, 1.345), (0.124, 0.907, 2.014), wood, 0.012)
            for d, h, z, mat in (
                (0.696, 1.77, 1.329, bronze),
                (0.638, 1.694, 1.329, velour),
                (0.126, 1.023, 1.674, bronze),
                (0.071, 0.954, 1.674, lamp_glass),
            ):
                x = 23.02 - 0.049 * (0.7 - d)
                box("Inlaid stile", (x, u, z), (0.02, d, h), mat, 0.009)
            box("Threshold", (23.066, u, 0.342), (0.621, 0.922, 0.03), bronze, 0.006)
            v = y + 0.125 * sign
            for z in (0.998, 1.566):
                rod((23.052, v, z), (22.886, v, z), 0.017, bronze)
            rod((22.886, v, 0.931), (22.886, v, 1.633), 0.024, gold)
            v = y + sign * 0.91
            for x, z in ((22.176, 0.902), (22.973, 1.178)):
                rod((x, v, 0.114), (x, v, z), 0.023, steel)
            rod((22.176, v, 0.902), (22.973, v, 1.178), 0.034, gold)
            for d in (0.847, 0.886):
                box("Bound edge", (21.725, y + d * sign, 0.12), (1.146, 0.011, 0.002), bronze)
        lamp((22.18, y, 2.197), (22.89, y, 0.246), (0.77, 1.51), 68, "#ffb577", "upper")
    for y in (-2.1, 3.36, 8.84, 14.32):
        lamp((22.17, y, 2.256), (23.38, y, 0.741), (4.41, 0.31), 249, "#ffac59", "upper")


def rival():

    for s in SIDES:
        a = -pi / 2 - s * BEND
        centre = local((-s * WING / 2, 0, 0), a, APEX)
        g.place(component("Double bill", rival_face), centre, a)
        lamp(
            local((0, -0.42, 3.84), a, centre),
            local((0, -4, 0.5), a, centre),
            (7, 1),
            455,
            "#ffae81",
            "upper",
        )
        lamp(
            local((0, 0.45, 2.38), a, centre),
            local((0, 1, 0), a, centre),
            (6, 0.9),
            282,
            "#ffb462",
            "edge",
        )
    a, b = APEX[:2]
    end = b - WING * cos(BEND)
    for z, h, m in [(2.538, 0.189, wire), (2.432, 0.044, steel), (4.91, 0.117, noir)]:
        solid(
            "V canopy",
            (0, 0, z),
            [(a, b), (20.56, end), (21.11, end), (21.11, 2 * b - end), (20.56, 2 * b - end)],
            h,
            m,
            0.013,
        )
    for i in range(-9, 10):
        x = a + 0.32 + abs(i) * 0.31
        box("Soffit seam", ((x + 21) / 2, b + i, 2.412), (21 - x, 0.042, 0.018), steel, 0.004)
        for j in range(int((21 - x) / 0.465)):
            globe((x + 0.465 * j, b + i, 2.408), i - j, True)
    g.place(component("Fin", blade), (19.21, 5.96, 0))
    g.place(component("Kiosk", ticket_booth), (20.816, 1.428, 0), -pi / 2)
    foyer()
    lamp((18.94, 1.8, 2.07), (21, 1.5, 1), (6, 0.34), 199, "#ffbd7b", "edge")
    lamp((17.9, 6.85, 2.07), (21, 8, 1), (6, 0.34), 174, "#ffbd7b", "edge")
    for i in range(-5, 17):
        y = i + 0.428
        if i in (-5, -4, 1, 6, 7, 12, 13, 16):
            box("Poster pier", (21.154, y, 1.368), (0.696, 1, 2.604), enamel, 0.027)
            if i != 1:
                g.place(
                    component("Film card " + str((i + 5) % 4), case, (i + 5) % 4, True),
                    (20.81, y, 1.386),
                    -pi / 2,
                )
            continue
        for d, m in ((0, steel), (0.114, noir)):
            for s in SIDES:
                box(
                    "Storefront stile",
                    (20.964, y + s * (0.468 - d / 2), 1.219),
                    (0.065, 0.056, 2.23 - d),
                    m,
                    0.007,
                )
                box(
                    "Rail",
                    (20.964, y, 1.219 + s * (1.098 - d / 2)),
                    (0.066, 0.918 - d, 0.057),
                    m,
                    0.006,
                )
        hand = y + (0.312 if i % 2 else -0.312)
        for z in (1.199, 1.643):
            rod((20.972, hand, z), (20.829, hand, z), 0.018, bronze)
            rod((20.942, hand, z), (20.909, hand, z), 0.036, steel)
        rod((20.829, hand, 1.149), (20.829, hand, 1.702), 0.024, bronze)
        box("Tempered glass", (20.967, y, 1.23), (0.012, 0.854, 2.124), glass, 0.002)
        for z in (0.244, 1.09):
            box("Door crosspiece", (20.951, y, z), (0.082, 0.902, 0.138), steel, 0.009)
        for s in SIDES:
            rod((20.929, y + 0.277 * s, 1.09), (20.844, y + 0.277 * s, 1.09), 0.017, wire)
        rod((20.844, y - 0.315, 1.09), (20.844, y + 0.315, 1.09), 0.021, steel)
    for y in (-5.706, 17.034):
        for j in range(9):
            roundel("Fluted corner", (20.725, y + 0.068 * j, 2.499), 0.041, 5.083, steel, 0.009)


def wet(role, scale, sidewalk=False):
    """Standing water smooths the coarse aggregate, leaving a shallow wind ripple."""
    m = worn(role, scale, 0.26, 0.12, 0.0012)
    sh = Shader(m)
    b = sh.tree.nodes["Principled BSDF"]
    point = sh.node("NewGeometry").outputs["Position"]

    def texture(frequency, detail):
        node = sh.node("TexNoise")
        sh.set(node.inputs[0], point)
        sh.set(node.inputs["Scale"], frequency)
        sh.set(node.inputs["Detail"], detail)
        return node.outputs[0]

    if not sidewalk:
        return grit_and_water(m, sh, point, texture, role)
    edge = sh.node("ValToRGB")
    sh.set(edge.inputs[0], texture(0.97, 6))
    for e, pos, v in zip(
        edge.color_ramp.elements, (0.419, 0.488) if sidewalk else (0.489, 0.559), (0, 1)
    ):
        e.position = pos
        e.color = (v, v, v, 1)
    dry = edge.outputs[0]
    grit = sh.tree.nodes["Noise Texture"].outputs[0]
    wave = texture(24, 3)
    bump = sh.tree.nodes["Bump"]
    sh.set(bump.inputs["Distance"], 0.0036)
    sh.set(bump.inputs["Strength"], 0.35)
    sh.set(
        bump.inputs["Height"],
        sh.math(
            "ADD",
            sh.math("MULTIPLY", wave, 1.17),
            sh.math("MULTIPLY", dry, sh.math("MULTIPLY", grit, 0.8 if sidewalk else 1.42)),
        ),
    )
    sh.set(
        b.inputs["Roughness"], sh.math("MULTIPLY_ADD", dry, sh.math("MULTIPLY", grit, 0.431), 0.059)
    )
    sh.set(b.inputs["Metallic"], sh.math("MULTIPLY_ADD", dry, -0.28, 0.48))
    sh.set(b.inputs["Coat Weight"], 0.34)
    sh.set(b.inputs["Coat Roughness"], sh.math("MULTIPLY_ADD", dry, 0.176, 0.044))
    sh.set(b.inputs["Coat Normal"], bump.outputs[0])
    return m


def ramp_mask(sh, signal, lo, hi):
    ramp = sh.node("ValToRGB")
    ramp.color_ramp.elements[0].position = lo
    ramp.color_ramp.elements[1].position = hi
    sh.set(ramp.inputs[0], signal)
    return ramp.outputs[0]


def mix_colour(sh, factor, a, b):
    mix = sh.node("MixRGB")
    sh.set(mix.inputs[0], factor)
    for i, v in enumerate((a, b)):
        sh.set(mix.inputs[i + 1], k.lin(v) if isinstance(v, str) else v)
    return mix.outputs[0]


def grit_and_water(m, sh, point, texture, role):
    math = sh.math
    surface = sh.tree.nodes["Principled BSDF"]
    xyz = sh.node("SeparateXYZ")
    sh.set(xyz.inputs[0], point)
    x, y = xyz.outputs[:2]
    crown = math("ABSOLUTE", math("SUBTRACT", x, 14.2))
    outer = math("MULTIPLY_ADD", crown, 0.36, 0)
    verge = ramp_mask(sh, outer, 0.8, 0.952)
    wobble = math("MULTIPLY", math("SUBTRACT", texture(0.31, 3), 0.5), 0.51)
    track = math("ABSOLUTE", math("SUBTRACT", math("ADD", crown, wobble), 1.42))
    band = math("ABSOLUTE", math("SUBTRACT", track, 0.725))
    worn_path = math("SUBTRACT", 1, ramp_mask(sh, band, 0.062, 0.23))
    hollow = math("ADD", texture(0.811, 6), math("MULTIPLY", 0.096, verge))
    # Eroded low spots just off the drain.
    dist = sh.distance(point, (12.22, -8.73, -0.19))
    dip = sh.fade(math("MULTIPLY", dist, 0.572))
    hollow = math("ADD", hollow, math("MULTIPLY", 0.217, dip))
    # A shallow rut stretches down the near wheel path below the club.
    rut = sh.node("CombineXYZ")
    sh.set(rut.inputs[0], math("ADD", math("SUBTRACT", x, 12.54), wobble))
    sh.set(rut.inputs[1], math("MULTIPLY_ADD", y, 0.139, 0.93))
    pool = sh.fade(sh.distance(rut.outputs[0], (0, 0, 0)))
    hollow = math("ADD", hollow, math("MULTIPLY", pool, 0.258))
    water = ramp_mask(sh, hollow, 0.561, 0.589)
    dry = math("SUBTRACT", 1, water)
    grit = sh.tree.nodes["Noise Texture"].outputs[0]
    fleck = math("MULTIPLY", grit, texture(53, 2))
    aggregate = ramp_mask(sh, fleck, 0.184, 0.328)
    light = "#645b59" if role == "ink" else "#423d42"
    base = mix_colour(sh, aggregate, "#100e18", light)
    weight = math("MULTIPLY_ADD", worn_path, 0.59, math("MULTIPLY", texture(3.4, 3), 0.3))
    base = mix_colour(sh, weight, base, "#131324")
    sh.set(surface.inputs[0], mix_colour(sh, water, base, "#100e1a"))
    ripple = texture(17, 3)
    bump = sh.tree.nodes["Bump"]
    sh.set(bump.inputs["Strength"], 0.42)
    sh.set(bump.inputs["Distance"], 0.0032)
    grain = math(
        "MULTIPLY", math("MULTIPLY", grit, dry), math("MULTIPLY_ADD", worn_path, -1.28, 2.36)
    )
    sh.set(bump.inputs["Height"], math("ADD", grain, math("MULTIPLY", ripple, 1.66)))
    rough = math("MULTIPLY_ADD", aggregate, 0.235, math("MULTIPLY_ADD", worn_path, -0.105, 0.303))
    sh.set(surface.inputs["Roughness"], math("MULTIPLY_ADD", dry, rough, 0.064))
    sh.set(surface.inputs["Metallic"], math("MULTIPLY_ADD", water, 0.31, 0.088))
    sh.set(surface.inputs["Coat Weight"], math("MULTIPLY_ADD", water, 0.66, 0.096))
    sh.set(surface.inputs["Coat Roughness"], math("MULTIPLY_ADD", dry, 0.27, 0.041))
    sh.set(surface.inputs["Coat Normal"], bump.outputs[0])
    return m


def drain(x, y):
    box("Drain interior", (x, y, -0.184), (0.6, 1.042, 0.017), rubber, 0.006)
    for s in SIDES:
        box("Iron rim", (x + s * 0.28, y, -0.159), (0.041, 1.039, 0.049), iron, 0.006)
        box("Iron rim", (x, y + s * 0.5, -0.159), (0.531, 0.04, 0.049), iron, 0.005)
        for t in SIDES:
            roundel("Stud", (x + s * 0.28, y + t * 0.467, -0.134), 0.014, 0.005, steel, 0.001)
    for i in range(-7, 8):
        box("Grating", (x, y + i * 0.063, -0.16), (0.53, 0.028, 0.049), iron, 0.005)
    box("Spine", (x, y, -0.165), (0.036, 0.982, 0.048), iron, 0.005)


def kerbstone():
    m = worn("walnut", 131, 0.53, depth=0.0036)
    sh = Shader(m)
    point = sh.node("NewGeometry").outputs["Position"]
    z = sh.node("SeparateXYZ")
    sh.set(z.inputs[0], point)
    grit = sh.tree.nodes["Noise Texture"].outputs[0]
    dirt = streak_noise(sh, point, (11, 4, 14))
    scuff = streak_noise(sh, point, (13, 1, 58))
    dry = ramp_mask(
        sh,
        sh.math("MULTIPLY_ADD", z.outputs[2], 2.5, sh.math("MULTIPLY_ADD", dirt, 0.41, 0.38)),
        0.119,
        0.382,
    )
    grain = sh.math("MULTIPLY", grit, dirt)
    tint = mix_colour(sh, ramp_mask(sh, grain, 0.148, 0.327), "#453c3b", "#958475")
    tint = mix_colour(sh, ramp_mask(sh, scuff, 0.55, 0.68), tint, "#211b21")
    p = sh.tree.nodes["Principled BSDF"]
    sh.set(p.inputs[0], mix_colour(sh, dry, mix_colour(sh, grit, "#1d1620", "#534241"), tint))
    sh.set(p.inputs["Roughness"], sh.math("MULTIPLY_ADD", dry, 0.31, 0.19))
    sh.set(p.inputs["Coat Weight"], sh.math("MULTIPLY_ADD", dry, -0.36, 0.43))
    sh.set(p.inputs["Coat Normal"], sh.tree.nodes["Bump"].outputs[0])
    return m


def chipped_edge(x, y, sign, stone, r):
    # Each spall cuts a short bevel of variable depth through the arris.
    profile = [(-0.616, 0.004)]
    for _ in range(r.randint(1, 5)):
        t = r.uniform(-0.573, 0.55)
        profile.extend(
            [
                (t - 0.024, 0.005),
                (t - 0.008, r.uniform(0.01, 0.025)),
                (t, r.uniform(0.009, 0.034)),
                (t + 0.033, 0.005),
            ]
        )
    profile.append((0.616, 0.005))
    verts, faces = [], []
    for t, d in sorted(profile):
        i = len(verts)
        for u, z in ((0, -0.211), (0, -0.026 - d), (d, -0.026), (0.171, -0.026), (0.171, -0.211)):
            verts.append((x + u * sign, y + t, z))
        if i:
            for j in range(5):
                a, b = i + j, i + (j + 1) % 5
                faces.append([a - 5, a, b, b - 5][::sign])
    faces.extend((list(range(5))[::-sign], list(range(i, i + 5))[::sign]))
    g.mesh("Spalled kerb", (0, 0, 0), stone, verts, faces, 0.002)


def gutter_litter():
    rand = Random(g.seed)
    paper = paint("Rain soaked pulp", "#8e7e68", 0.35)
    filter_tip = worn("brass", 216, 0.88)
    ink = paint("Bleeding ink", "#3d3540", 0.43)
    for x, y, z in (
        (11.13, -8.804, -0.1725),
        (11.08, -8.86, -0.1725),
        (10.77, -7.49, -0.025),
        (11.52, -6.57, -0.1725),
        (11.09, -10.76, -0.1725),
    ):
        a = rand.random() * tau

        def p(t):
            return (x + t * cos(a), y + t * sin(a), z + 0.0042)

        rod(p(0), p(0.018), 0.0043, filter_tip)
        rod(p(0.018), p(0.025), 0.004, paper)
        rod(p(0.025), p(0.029), 0.004, rubber)
    box("Ticket stub", (11.145, -7.414, -0.171), (0.061, 0.118, 0.002), paper, 0.001, 0.62)
    for t in (-0.037, 0.031, 0.042):
        box(
            "Faded rule",
            (11.145 - t * sin(0.62), -7.414 + t * cos(0.62), -0.16991),
            (0.05, 0.004, 0.00015),
            lacquer,
            0,
            0.62,
        )

    def fold(u, v, d=0):
        return (
            11.054 + 0.23 * u + 0.127 * v,
            -9.432 - 0.081 * u + 0.31 * v,
            -0.1717
            + 0.0025 * abs(sin(13 * u + 6 * v))
            + 0.003 * sin(17 * v - 4 * u) ** 2
            + 0.034 * (u * v) ** 8
            + d,
        )

    surface("Waterlogged paper", paper, 36, 48, fold, thickness=0.0013)
    for i in range(4):
        for j in range(36):
            if i < 2 and 16 < j < 33:
                continue
            w = rand.uniform(0.129, 0.198)
            for offset in (0, 0.111):
                surface(
                    "Smeared column",
                    ink,
                    4,
                    1,
                    lambda u, v: fold(
                        0.04 + i * 0.235 + offset + w * 0.475 * u,
                        0.035 + j * 0.023 + 0.008 * v,
                        0.00064,
                    ),
                )
    surface(
        "Photogravure", ink, 18, 23, lambda u, v: fold(0.04 + 0.429 * u, 0.42 + 0.353 * v, 0.00054)
    )
    surface("Masthead", ink, 35, 6, lambda u, v: fold(0.04 + 0.907 * u, 0.879 + 0.063 * v, 0.00054))


def road():
    global iron
    iron = worn("chrome", 113, 0.345, 0.74, depth=0.0024)
    asphalt = wet("ink", 128)
    concrete = wet("brass", 192, True)
    for e in concrete.node_tree.nodes["Color Ramp"].color_ramp.elements:
        e.color = (*[c * 0.44 for c in k.lin("#968686")[:3]], 1)
    kerb = kerbstone()
    chisel = Random(g.seed)
    gutter_litter()
    box("Wet asphalt", (14.2, 0, -0.278), (7.15, 220, 0.18), asphalt)
    slabs = g.Masonry()
    for s in SIDES:
        edge = 14.2 + 3.2 * s
        box("Subgrade", (edge + s * 2, 0, -0.167), (3.97, 74.35, 0.18), rubber)
        for j in range(-30, 30):
            chipped_edge(edge, j * 1.24 + 0.62, s, kerb, chisel)
            for i in range(3):
                slabs.add(
                    (
                        edge + s * (0.773 + 1.2 * i),
                        1.24 * j + 0.62,
                        -0.068 + rng.uniform(-0.0013, 0.0013),
                    ),
                    (1.194, 1.231, 0.085),
                    concrete,
                )
        # Gutter, open under the grating.
        for a, b in [(-37.2, -8.63), (-7.57, 37.2)]:
            n = round((b - a) / 1.24)
            stride = (b - a) / n
            for i in range(n):
                slabs.add(
                    (edge - s * 0.31, a + (i + 0.5) * stride, -0.205),
                    (0.63, stride - 0.006, 0.065),
                    kerb,
                )
        start = len(g.current.objects)
        drain(edge - s * 0.31, -8.1)
        for part in list(g.current.objects)[start:]:
            part.location.z -= 0.034
    slabs.build("Flags and curb", 0.007)
    x, y = 12.78, -8.97
    # Lip, seat and plate are flush. Only the traction ribs break the plane.
    # Oxidised casting in the recesses, burnished metal on the tread.
    casting = worn("ink", 156, 0.396, 1.0, depth=0.0021)
    casting.name = "Wet cast iron"
    for key, colour in zip(
        casting.node_tree.nodes["Color Ramp"].color_ramp.elements, ("#100f15", "#282431")
    ):
        key.color = k.lin(colour)
    tread = worn("ink", 190, 0.317, 0.93, depth=0.0028)
    tread.name = "Scuffed ribs"
    for key, colour in zip(
        tread.node_tree.nodes["Color Ramp"].color_ramp.elements, ("#38313b", "#9492a0")
    ):
        key.color = k.lin(colour)
    pitch = paint("Bitumen", "#100e15", 0.33, 0.88)
    seal = []
    for i in range(256):
        a = i * tau / 256
        r = (
            0.45
            + 0.009 * sin(3 * a + 0.72)
            + 0.006 * sin(7 * a + 0.41)
            + 0.004 * sin(11 * a + 1.14)
            + 0.002 * sin(19 * a)
        )
        seal.append((x + r * cos(a), y + r * sin(a)))
    solid("Packed pitch", (0, 0, -0.191), seal, 0.0067, pitch)
    for r, z, m in ((0.415, -0.18744, casting), (0.368, -0.18716, pitch), (0.352, -0.18699, casting)):
        roundel(
            "Cast collar" if r > 0.4 else "Utility cover", (x, y, z - 0.004), r, 0.008, m, 0.00058
        )
    for r in (0.402, 0.377, 0.341):
        ring((x, y, -0.18707), r, 0.0015, casting)
    for i in range(-6, 7):
        for j in range(-6, 7):
            if i * i + j * j < 40:
                box(
                    "Raised tread",
                    (x + 0.049 * i, y + 0.049 * j, -0.18627),
                    (0.034, 0.016, 0.0028),
                    tread,
                    0.002,
                    0.65 * (-1) ** j,
                )
    for s in SIDES:
        roundel("Lift socket", (x + s * 0.322, y, -0.186), 0.017, 0.003, rubber, 0.001)
    # Crumbling tar and gravel washed up against the channels.
    gravel = Random(g.seed)
    chips = {rubber: ([], []), iron: ([], [])}
    for i in range(465):
        x, y = 11.623 + 0.132 * gravel.random() ** 3, gravel.uniform(-12, -3.1)
        size = gravel.uniform(0.001, 0.0085)
        vertices, faces = chips[iron if i % 7 == 0 else rubber]
        k0 = len(vertices)
        n = gravel.randint(4, 7)
        angle = gravel.random() * tau
        vertices.append((x + 0.26 * size, y, -0.188 + gravel.uniform(0.29, 0.81) * size))
        for j in range(n):
            a, r = angle + tau * j / n, gravel.uniform(0.64, 1.28) * size
            vertices.append((x + r * cos(a), y + r * sin(a), -0.188 - size * 0.19))
            faces.append((k0, k0 + 1 + j, k0 + 1 + (j + 1) % n))
    for m, (vertices, faces) in chips.items():
        g.mesh("Grit", (0, 0, 0), m, vertices, faces)
    tar = wet("shadow", 76)
    seal = paint("Pitch", "#0c0b11", 0.22, 0.11)
    for i in range(22):
        x, y = rng.uniform(12.17, 16.24), rng.uniform(-16, 25)
        if i == 0:
            x, y = 14.8, -6.95
        if abs(x - 12.78) < 1 and abs(y + 8.97) < 1.38:
            continue
        block = [
            (
                x + (0.47 + rng.uniform(-0.043, 0.043)) * cos(a),
                y + (0.824 + rng.uniform(-0.063, 0.063)) * sin(a),
            )
            for a in (j * tau / 32 for j in range(32))
        ]
        if i % 2 == 0:
            block = [(x + (u - x) * 1.13, y + (v - y) * 0.85) for u, v in block]
        solid("Repair", (0, 0, -0.1877), block, 0.0018, tar)
        sealant = cord("Tar seam", [(u, v, -0.187) for u, v in block], 0.013, seal, True)
        sealant.scale.z = 0.28
        sealant.location.z = -0.187 * 0.72
    for i in range(68):
        x, y = rng.uniform(11.3, 16.74), rng.uniform(-18, 26)
        a = rng.uniform(0, tau)
        points = []
        for j in range(rng.randint(12, 46)):
            points.append((x, y, -0.189))
            a += rng.uniform(-0.71, 0.71)
            x += 0.045 * cos(a)
            y += 0.063 * sin(a)
        width = rng.uniform(0.002, 0.004)
        if all((a - 12.78) ** 2 + (b + 8.97) ** 2 > 0.217 for a, b, z in points):
            cord("Fissure", points, width, rubber)


def steam():
    m = paint("Steam", "ivory")
    m["steam"] = 1
    sh = Shader(m)
    sh.tree.nodes.remove(sh.tree.nodes["Principled BSDF"])
    xyz = sh.node("TexCoord").outputs["Generated"]
    pos = sh.node("SeparateXYZ")
    sh.set(pos.inputs[0], xyz)
    x, y, z = pos.outputs
    clock = sh.node("Value", name="Updraft").outputs[0]
    shift = sh.node("CombineXYZ")
    sh.set(shift.inputs[2], sh.math("MULTIPLY", clock, -0.344))
    sh.set(shift.inputs[1], sh.math("MULTIPLY", clock, -0.093))
    flow = sh.node("VectorMath", operation="ADD")
    sh.set(flow.inputs[0], xyz)
    sh.set(flow.inputs[1], shift.outputs[0])
    noise = sh.node("TexNoise")
    sh.set(noise.inputs[0], flow.outputs[0])
    sh.set(noise.inputs["Scale"], 6.4)
    sh.set(noise.inputs["Detail"], 4)
    sh.set(noise.inputs["Distortion"], 0.37)
    billow = sh.math("MAXIMUM", 0, sh.math("MULTIPLY_ADD", noise.outputs[0], 3, -1.28))
    dx = sh.math("SUBTRACT", x, sh.math("MULTIPLY_ADD", z, 0.22, 0.392))
    dy = sh.math("SUBTRACT", y, sh.math("MULTIPLY_ADD", z, 0.29, 0.35))
    d2 = sh.math("ADD", sh.math("MULTIPLY", dx, dx), sh.math("MULTIPLY", dy, dy))
    shape = sh.fade(sh.math("DIVIDE", d2, sh.math("MULTIPLY_ADD", z, 0.086, 0.038)))
    volume = sh.node("VolumePrincipled")
    sh.set(volume.inputs["Density"], 0)
    sh.set(volume.inputs["Emission Color"], k.lin("#b29aff"))
    sh.set(
        volume.inputs["Emission Strength"],
        sh.math(
            "MULTIPLY", 3.28, sh.math("MULTIPLY", billow, sh.math("MULTIPLY", shape, sh.fade(z)))
        ),
    )
    sh.set(sh.tree.nodes["Material Output"].inputs["Volume"], volume.outputs[0])
    o = box("Steam", (11.46, -7.83, 0.69), (1.33, 1.79, 1.66), m)
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = False


def raindrops():
    """Water caps and thin gravity trails on the street face of the plate glass."""
    water = g.crystal(1.333, rough=0.009)
    r = Random(g.seed)
    verts, faces = [], []

    def drop(y, z, size, stretch):
        # Close each dome with a flat contact face just proud of the pane.
        n = 14
        start = len(verts)
        for i in range(6):
            a = i * pi / 10
            for j in range(n):
                b = tau * j / n
                u, v = cos(b) * cos(a), sin(b) * cos(a)
                verts.append(
                    (
                        6.92902 + size * 0.78 * sin(a),
                        y + size * u * (1 - 0.161 * v),
                        z + size * stretch * v,
                    )
                )
                if i:
                    k = start + i * n + j
                    k1 = start + i * n + (j + 1) % n
                    faces.append((k - n, k1 - n, k1, k))
        faces.append(tuple(range(start + n - 1, start - 1, -1)))

    for i in range(472):
        y = r.uniform(0.194, 3.806)
        z = r.uniform(0.977, 3.029)
        if 1.739 < z < 2.341 or abs(abs(y - 2) - 1.148) < 0.047:
            continue
        if 0.716 < y < 3.33 and 1.32 < z < 2.61 and r.random() < 0.81:
            continue
        # Four pixels across at the beginning of 26. Smaller caps resolve
        # as a point of light. Draw both values so the larger ones stay put.
        size = 0.0017 + 0.0059 * r.random() ** 2
        stretch = r.uniform(1.01, 1.61)
        if size >= 0.006:
            drop(y, z, size, stretch)
    for y, z, length in (
        (0.549, 2.443, 0.189),
        (0.775, 1.171, 0.21),
        (1.214, 2.598, 0.189),
        (2.729, 1.393, 0.108),
        (3.423, 2.63, 0.31),
        (3.51, 1.073, 0.161),
        (3.144, 2.442, 0.317),
    ):
        drop(y, z, 0.0078, 1.51)
        pts = []
        for i in range(40):
            t = i / 39
            u = y + 0.0033 * sin(13 * t) + 0.009 * t
            pts.append((6.92901, u, z + t * length))
        cord("Runlet", pts, 0.00135, water)
    g.mesh("Water beads", (0, 0, 0), water, verts, faces, smooth=True)


def sky(scene):
    world = scene.world
    world.use_nodes = True
    sh = Shader(world)
    xyz = sh.node("SeparateXYZ")
    normal = sh.node("TexCoord").outputs["Normal"]
    sh.set(xyz.inputs[0], normal)
    twilight = sh.node("ValToRGB")
    sh.set(twilight.inputs[0], sh.math("ABSOLUTE", xyz.outputs[2]))
    ramp = twilight.color_ramp
    ramp.elements[0].color = k.lin("#418eff")
    ramp.elements[1].color = k.lin("#080f4f")
    ramp.elements.new(0.34).color = k.lin("#1234bc")
    altitude = sh.math("ABSOLUTE", xyz.outputs[2])
    cloud = streak_noise(sh, normal, (5.3, 4.6, 32), 6)
    wisps = streak_noise(sh, normal, (13, 10, 117), 4)
    split = sh.math("MULTIPLY_ADD", wisps, 0.21, cloud)
    veil = ramp_mask(sh, split, 0.635, 0.77)
    limit = sh.math("SUBTRACT", 1, ramp_mask(sh, altitude, 0.156, 0.418))
    coverage = sh.math("MULTIPLY", limit, veil)
    underlit = mix_colour(sh, ramp_mask(sh, split, 0.652, 0.846), "#9b84b5", "#2c3081")
    sh.set(
        sh.tree.nodes["Background"].inputs[0],
        mix_colour(sh, sh.math("MULTIPLY", coverage, 0.51), twilight.outputs[0], underlit),
    )
    sh.set(sh.tree.nodes["Background"].inputs[1], 2.23)


def lamppost():
    iron = worn("shadow", 94, 0.34, 0.62)
    lathe(
        "Standard",
        (0, 0, 0),
        [
            (0, 0),
            (0.193, 0),
            (0.197, 0.033),
            (0.183, 0.054),
            (0.178, 0.083),
            (0.152, 0.092),
            (0.142, 0.12),
            (0.128, 0.53),
            (0.118, 0.594),
            (0.127, 0.609),
            (0.126, 0.631),
            (0.086, 0.674),
            (0.069, 0.739),
            (0.072, 0.787),
            (0.048, 3.715),
            (0.079, 3.767),
            (0.074, 3.84),
            (0.103, 3.95),
            (0.107, 4.031),
            (0.136, 4.063),
            (0.145, 4.099),
            (0.142, 4.139),
        ],
        iron,
        64,
    )
    for r, z in (
        (0.18, 0.062),
        (0.138, 0.132),
        (0.127, 0.579),
        (0.073, 0.766),
        (0.054, 3.684),
        (0.079, 3.768),
        (0.104, 3.957),
        (0.141, 4.101),
    ):
        ring((0, 0, z), r, 0.008, bronze)
    for i in range(18):
        a = tau * i / 18
        rod((0.14 * cos(a), 0.14 * sin(a), 0.122), (0.12 * cos(a), 0.12 * sin(a), 0.581), 0.009, iron)
    for i in range(8):
        a = tau * i / 8
        rod(
            (0.164 * cos(a), 0.164 * sin(a), 0.01),
            (0.164 * cos(a), 0.164 * sin(a), 0.079),
            0.012,
            bronze,
        )
    diffuser = current(paint("Milk glass", "ivory"), "steady", "#ffcd80", 9, "#fe992e")
    profile = [
        (0.109, 4.12),
        (0.162, 4.164),
        (0.196, 4.219),
        (0.218, 4.31),
        (0.202, 4.441),
        (0.172, 4.54),
        (0.11, 4.594),
        (0.101, 4.645),
        (0.058, 4.686),
        (0.008, 4.694),
    ]
    lathe("Acorn", (0, 0, 0), profile, diffuser, 80).modifiers.new(
        "Blown", "SUBSURF"
    ).render_levels = 2
    for i in range(6):
        a = i * tau / 6
        cord("Cage", [(r * cos(a), r * sin(a), z) for r, z in profile], 0.007, iron)
    for r, z in profile[2:8:3]:
        ring((0, 0, z), r, 0.009, iron)
    lathe(
        "Cap",
        (0, 0, 4.624),
        [
            (0.131, 0),
            (0.136, 0.018),
            (0.079, 0.056),
            (0.039, 0.116),
            (0.036, 0.15),
            (0.045, 0.172),
            (0.029, 0.21),
            (0, 0.249),
        ],
        iron,
        56,
    )
    lamp((0.08, 0, 4.01), None, 0.252, 278, "#ffbd6f", reflection=True)


def hydrant():
    red = worn("lipstick", 137, 0.354, 0.33, 0.00071)
    lathe(
        "Hydrant",
        (0, 0, 0),
        [
            (0.136, 0),
            (0.143, 0.047),
            (0.112, 0.073),
            (0.109, 0.181),
            (0.134, 0.189),
            (0.135, 0.222),
            (0.119, 0.239),
            (0.122, 0.568),
            (0.144, 0.581),
            (0.145, 0.614),
            (0.119, 0.627),
            (0.114, 0.661),
            (0.103, 0.691),
            (0.084, 0.712),
            (0.05, 0.724),
            (0.051, 0.746),
            (0, 0.746),
        ],
        red,
        64,
    )
    for z in (0.198, 0.591):
        ring((0, 0, z), 0.139, 0.005, noir)
        for i in range(9):
            a = i * tau / 9
            roundel("Nut", (0.13 * cos(a), 0.13 * sin(a), z + 0.024), 0.012, 0.038, bronze, 0.003)
    box("Stem", (0, 0, 0.756), (0.056, 0.056, 0.045), bronze, 0.007)
    for i in range(3):
        a = i * pi / 2
        v = Vector((cos(a), sin(a), 0))
        p = Vector((0, 0, 0.43))
        for d, r, m in [
            (0.1, 0.078, red),
            (0.162, 0.091, red),
            (0.206, 0.079, noir),
            (0.216, 0.068, red),
            (0.249, 0.041, bronze),
        ]:
            rod(p + d * v, p + (d + (0.017 if d == 0.206 else 0.063)) * v, r, m)
        box("Nut", p + 0.321 * v, (0.045, 0.051, 0.051), red, 0.005)
    for i in range(29):
        t = i / 28
        p = (0.227 * (1 - t) + 0.06 * t, 0.042 + 0.184 * t, 0.406 - 0.175 * sin(t * pi))
        ring(p, 0.013, 0.0026, noir).rotation_euler = (pi / 2, 0, 0.76 + pi / 2 * (i % 2))


def basket():
    for i in range(36):
        a = tau * i / 36
        rod((0.194 * cos(a), 0.194 * sin(a), 0), (0.276 * cos(a), 0.276 * sin(a), 0.76), 0.0065, noir)
    for i in range(13):
        ring((0, 0, i * 0.063), 0.194 + i * 0.0068, 0.006 if i not in (0, 1, 11, 12) else 0.012, wire)
    roundel("Base", (0, 0, 0.061), 0.203, 0.037, noir, 0.009)
    for i in range(4):
        a = tau * i / 4
        o = box("Strap", (0.233 * cos(a), 0.233 * sin(a), 0.38), (0.013, 0.043, 0.76), noir, 0.004, a)
        o.rotation_euler.y = 0.107


def furniture():
    for x, y in [
        (10.51, -12.87),
        (10.54, 6.18),
        (10.51, 17.16),
        (17.93, -6.69),
        (17.95, 14),
        (17.99, 32.67),
        (10.46, 24),
    ]:
        g.place(component("Acorn standard", lamppost), (x, y, -0.025))
    g.place(component("Standpipe", hydrant), (10.47, -9.33, -0.024), -0.358)
    g.place(component("Street bin", basket), (10.49, -1.43, -0.024))
    for i, y in enumerate((-11, 2, 12, 22)):
        for j in range(3):
            z = 9.41 + i * 0.381 + j * 0.177
            path = [
                (6.91 + 14.25 * t, j * 0.25 + sin(t * pi) * 0.35, -(1.55 + 0.22 * j) * sin(pi * t))
                for t in [n / 80 for n in range(81)]
            ]
            o = cord("Suspended wire", path, 0.012, wire)
            o.location = (0, y, z)
            o["swing"] = i + j * 0.49


def streak_noise(sh, point, scales, detail=5):
    mapping = sh.node("VectorMath", operation="MULTIPLY")
    sh.set(mapping.inputs[0], point)
    sh.set(mapping.inputs[1], scales)
    n = sh.node("TexNoise")
    sh.set(n.inputs[0], mapping.outputs[0])
    sh.set(n.inputs["Detail"], detail)
    sh.set(n.inputs["Scale"], 1)
    sh.set(n.inputs["Roughness"], 0.646)
    return n.outputs[0]


def limestone():
    m = worn("walnut", 71, 0.69, depth=0.0036)
    sh = Shader(m)
    b = sh.tree.nodes["Principled BSDF"]
    point = sh.node("TexCoord").outputs["Object"]
    rain = streak_noise(sh, point, (13, 14, 1.4))
    dirt = sh.math(
        "ADD",
        sh.math("MULTIPLY", rain, 0.78),
        sh.math("MULTIPLY", sh.tree.nodes["Noise Texture"].outputs[0], 0.22),
    )
    tint = mix_colour(sh, ramp_mask(sh, dirt, 0.336, 0.709), "#392c2c", "#b19983")
    edge = sh.node("SeparateXYZ")
    sh.set(edge.inputs[0], sh.node("TexCoord").outputs["Generated"])
    rim = ramp_mask(sh, edge.outputs[2], 0.89, 0.997)
    sh.set(b.inputs[0], mix_colour(sh, sh.math("MULTIPLY", rim, 0.39), tint, "#a5947d"))
    return m


def brickwork(tone, spacing=None, height=None):
    m = worn("walnut", 98, 0.716, depth=0.002)
    sh = Shader(m)
    p = sh.tree.nodes["Principled BSDF"]
    bricks = sh.node("TexBrick")
    xyz = sh.node("SeparateXYZ")
    sh.set(xyz.inputs[0], sh.node("TexCoord").outputs["Object"])
    plane = sh.node("CombineXYZ")
    for j, i in enumerate((0, 2, 1)):
        sh.set(plane.inputs[j], xyz.outputs[i])
    sh.set(bricks.inputs[0], plane.outputs[0])
    for j, c in enumerate([tone, "#5b3536", "#937768"]):
        sh.set(bricks.inputs[j + 1], k.lin(c))
    for key, v in [
        ("Scale", 1),
        ("Brick Width", 0.254),
        ("Row Height", 0.083),
        ("Mortar Size", 0.004),
        ("Mortar Smooth", 0.35),
    ]:
        sh.set(bricks.inputs[key], v)
    noise = sh.tree.nodes["Noise Texture"].outputs[0]
    ramp = sh.node("MixRGB", blend_type="MULTIPLY")
    sh.set(ramp.inputs[0], 0.64)
    sh.set(ramp.inputs[1], bricks.outputs[0])
    sh.set(ramp.inputs[2], noise)
    base = ramp.outputs[0]
    if spacing:
        # A wash below the coping and broken streaks under every sill.
        math = sh.math
        pos = sh.node("TexCoord").outputs["Generated"]
        axes = sh.node("SeparateXYZ")
        sh.set(axes.inputs[0], pos)
        rain = streak_noise(sh, sh.node("TexCoord").outputs["Object"], (14, 12, 1.67))
        x = math("MULTIPLY", axes.outputs[0], spacing)
        z = math("MULTIPLY", axes.outputs[2], height)
        offset = math("ABSOLUTE", math("SUBTRACT", math("FRACT", x), 0.5))
        sill = math("SUBTRACT", 1, ramp_mask(sh, offset, 0.251, 0.321))
        down = math("FLOORED_MODULO", math("SUBTRACT", 0.568, z), 3.072)
        under = sh.fade(math("MULTIPLY", down, 0.93))
        top = sh.fade(math("MULTIPLY", math("SUBTRACT", height, z), 0.56))
        run = math(
            "MULTIPLY",
            ramp_mask(sh, rain, 0.35, 0.631),
            math("MAXIMUM", top, math("MULTIPLY", sill, under)),
        )
        base = mix_colour(sh, run, base, "#1b1721")
    sh.set(p.inputs[0], base)
    bump = sh.tree.nodes["Bump"]
    sh.set(bump.inputs["Height"], sh.math("MULTIPLY_ADD", bricks.outputs[1], -1.13, noise))
    sh.set(bump.inputs["Distance"], 0.006)
    sh.set(bump.inputs["Strength"], 0.47)
    return m


def sash(kind):
    frame = worn("walnut", 37, 0.373, depth=0.00018)
    stone = limestone()
    pane = paint("Sky reflection", "#111227", 0.145, 0.436)
    if kind > 1:
        current(pane, "steady", "#ffaf57" if kind == 2 else "#ef8444", 1.4)
    else:
        current(pane, "steady", "#2a3c91", 0.273 if kind == 1 else 0.056)
    box("Lintel", (0, -0.102, 1.089), (1.416, 0.271, 0.239), stone, 0.012)
    box("Drip", (0, -0.126, 1.233), (1.483, 0.344, 0.069), stone, 0.013)
    for s in SIDES:
        box("Shoulder", (s * 0.528, -0.106, -1.118), (0.155, 0.259, 0.235), stone, 0.014)
        box("Reveal", (s * 0.602, -0.083, 0), (0.075, 0.175, 2.021), stone, 0.006)
    box("Sill", (0, -0.139, -0.997), (1.421, 0.386, 0.124), stone, 0.017)
    box("Sub sill", (0, -0.128, -1.065), (1.389, 0.271, 0.046), stone, 0.007)
    face_frame(0, -0.126, 0.019, 1.124, 1.887, 0.082, frame, 0.125)
    for j in SIDES:
        z = 0.019 + j * 0.446
        y = -0.106 - j * 0.027
        box("Sash pane", (0, y, z), (1.071, 0.014, 0.897), pane, 0.003)
        face_frame(0, y - 0.021, z, 1.023, 0.859, 0.049, noir, 0.056)
        box("Meeting rail", (0, y - 0.056, 0.022), (1.062, 0.062, 0.051), frame, 0.006)
        box("Muntin", (0, y - 0.03, z), (0.021, 0.041, 0.872), frame, 0.003)
    if kind in (1, 2):
        blind = paint("Slats", "#29233a", 0.438)
        if kind == 2:
            current(blind, "steady", "#ffba67", 0.335)
        for j in range(29 if kind == 2 else 16):
            y = -0.159 if j < 19 else -0.104
            slat = box(
                "Venetian blind", (0, y, 0.841 - 0.041 * j), (1.003, 0.017, 0.027), blind, 0.004
            )
            slat.rotation_euler.x = 0.34
    if kind == 3:
        drape = current(worn("oxblood", 19, 0.71), "steady", "#bf4123", 0.37)
        for s in SIDES:
            surface(
                "Drapery",
                drape,
                51,
                8,
                lambda u, v: (
                    s * (0.518 - u * (0.21 + 0.15 * v)),
                    -0.158 + 0.012 * sin(19 * u + 3 * v),
                    -0.875 + 1.788 * v,
                ),
                thickness=0.004,
            )


def escape():
    iron = worn("shadow", 72, 0.345, 0.64)
    blocks = g.Masonry()
    for j in range(3):
        z = 0.148 + 3.072 * j
        for d in (0, -1.22):
            blocks.add((0, d, z), (4.357, 0.067, 0.156), iron)
            rod((-2.18, d, z + 1.099), (2.18, d, z + 1.099), 0.022, iron)
        for x in (-2.126, -1.075, 0.01, 1.075, 2.126):
            blocks.add((x, -0.61, z), (0.061, 1.286, 0.128), iron)
            blocks.add((x, -1.22, z + 0.59), (0.039, 0.039, 1.056), iron)
            # Three brackets are rooted in the brick piers between windows.
            if 0.5 < abs(x) < 1.8:
                continue
            rod((x, -1.148, z), (x, 0.174, z - 1.046), 0.024, iron)
            box("Gusset", (x, 0.091, z - 0.972), (0.146, 0.19, 0.289), iron, 0.009)
            for t in (-1, 1):
                fastening(x, -0.006, z - 0.968 + t * 0.086, 0.016)
        for i in range(54):
            x = (i - 26.5) * 0.08
            blocks.add((x, -0.802, z + 0.08), (0.044, 0.846, 0.04), iron)
            if j == 0 or abs(x) > 1.6:
                blocks.add((x, -0.194, z + 0.08), (0.044, 0.378, 0.04), iron)
            if i % 2:
                blocks.add((x, -1.222, z + 0.59), (0.019, 0.019, 1.035), iron)
        for s in SIDES:
            rod((2.12 * s, 0, z + 1.09), (2.12 * s, -1.22, z + 1.09), 0.022, iron)
            for i in range(8):
                blocks.add((s * 2.12, -i * 0.15, z + 0.593), (0.021, 0.021, 1.043), iron)
        if j < 2:
            side = (-1) ** j
            for d in (-0.074, -0.708):
                o = box("Stringer", (0, d, z + 1.526), (4.28, 0.059, 0.148), iron, 0.007)
                o.rotation_euler.y = -side * 0.791
                rod((-side * 1.51, d, z + 0.981), (side * 1.51, d, z + 4.053), 0.024, iron)
            for i in range(16):
                x = side * (i - 7.5) * 0.189
                h = z + 0.12 + i * 0.192
                blocks.add((x, -0.39, h), (0.231, 0.684, 0.042), iron)
                if i % 2:
                    blocks.add((x, -0.707, h + 0.47), (0.022, 0.022, 0.989), iron)
    for x in (-1.94, -1.427):
        rod((x, -1.29, -0.48), (x, -1.29, 2.21), 0.021, iron)
        for z in (0.069, 1.083):
            box("Guide", (x, -1.241, z), (0.067, 0.17, 0.065), wire, 0.008)
    for i in range(9):
        rod((-1.94, -1.289, -0.435 + i * 0.301), (-1.427, -1.289, -0.435 + i * 0.301), 0.014, iron)
    blocks.build("Ironwork", 0.003, 1)


def tenement(width, base, rows, tone, escape_x=None):
    height = rows * 3.072 + 0.578
    box(
        "Masonry",
        (0, 3, base + height / 2),
        (width, 6, height),
        brickwork(tone, round(width / 2.4), height),
        0.016,
    )
    count = round(width / 2.4)
    for j in range(rows):
        for i in range(count):
            x = width * ((i + 0.5) / count - 0.5)
            z = base + 1.566 + j * 3.072
            kind = rng.choices([0, 1, 2, 3], weights=[6, 3, 1, 1])[0]
            unit = g.place(component("Sash " + str(kind), sash, kind), (x, 0, z))
            if base < 4.1:
                if rows == 2:
                    unit.scale = (1.09, 1, 0.89)
                    box(
                        "Belt course",
                        (x, -0.112, z - 1.01),
                        (width / count, 0.274, 0.104),
                        wire,
                        0.006,
                    )
                if rows == 3:
                    unit.scale = (0.84, 1, 0.99)
                    for offset in (-0.233, 0.233):
                        box(
                            "Light bar",
                            (x + offset, -0.187, z + 0.44),
                            (0.028, 0.04, 0.83),
                            wire,
                            0.005,
                        )
                if rows == 4 and i % 2 == 0:
                    box("Keystone", (x, -0.266, z + 1.112), (0.291, 0.147, 0.294), wire, 0.021)
    for s in SIDES:
        x = s * (width / 2 - 0.181)
        box("End pier", (x, -0.05, base + height / 2), (0.374, 0.147, height), brickwork(tone), 0.007)
        rod((x - s * 0.32, -0.067, base), (x - s * 0.32, -0.067, base + height), 0.059, wire)
        for i in range(2 * rows):
            roundel(
                "Drain collar",
                (x - s * 0.32, -0.067, base + 0.42 + 1.54 * i),
                0.072,
                0.098,
                noir,
                0.01,
            )
    top = base + height
    stone = limestone()
    for h, d, z, m in [
        (0.068, 0.176, -0.644, stone),
        (0.314, 0.151, -0.437, wire),
        (0.071, 0.267, -0.249, stone),
        (0.126, 0.351, -0.146, wire),
        (0.121, 0.47, -0.03, stone),
    ]:
        box("Crown", (0, -d / 2, top + z), (width, d, h), m, 0.008)
    divisions = count * (3 if rows == 2 else 6)
    for i in range(divisions):
        box(
            "Dentil",
            (width * ((i + 0.5) / divisions - 0.5), -0.182, top - 0.384),
            (0.39 if rows == 2 else 0.198, 0.135, 0.226),
            stone,
            0.009,
        )
    if escape_x is not None:
        g.place(component("Fire stairs", escape), (escape_x, -0.161, base + 0.244))


def upper():
    lamp((11.427, 6.01, 9.566), (7.16, 2.82, 7.23), (2, 4), 840, "#4674ff", reflection=True)
    g.place(component("Hotel", tenement, 16.66, 4.508, 4, "#86483b", 5.89), (7.19, -1.8, 0), pi / 2)
    g.place(
        component("Apartments", tenement, 23.68, 4.98, 4, "#75413e", -6.95), (20.98, 5.9, 0), -pi / 2
    )


# The street trades use the same bay datum as the theatres, glass on local Y=0.
def tailor():
    canvas = worn("cream", 181, 0.71)
    for j, x in enumerate((-0.561, 0.672)):
        for r, z, h, m in [
            (0.217, 0.461, 0.064, bronze),
            (0.108, 0.523, 0.072, gold),
            (0.024, 0.857, 0.68, wire),
        ]:
            roundel("Pedestal", (x, 0.58, z), r, h, m, 0.008)
        # Padded dressmaker forms with a separate neck cap, waist tape and panel seams.
        rings = [
            (0.175, 0.132, 1.043),
            (0.19, 0.14, 1.052),
            (0.197, 0.143, 1.129),
            (0.192, 0.133, 1.199),
            (0.126, 0.098, 1.343),
            (0.124, 0.094, 1.394),
            (0.167, 0.117, 1.525),
            (0.184, 0.142, 1.591),
            (0.19, 0.133, 1.644),
            (0.214, 0.096, 1.719),
            (0.198, 0.079, 1.747),
            (0.094, 0.069, 1.788),
            (0.06, 0.064, 1.812),
            (0.058, 0.062, 1.869),
        ]

        def shell(a, row):
            rx, ry, z = rings[row]
            return x + rx * cos(a), 0.58 + ry * sin(a), z + 0.057 * j

        surface(
            "Linen",
            canvas,
            56,
            len(rings) - 1,
            lambda u, v: shell(u * tau, round(v * (len(rings) - 1))),
            True,
        )
        for a in (-2.44, -1.57, -0.7):
            cord("Seam", [shell(a, i) for i in range(len(rings))], 0.0021, bronze)
        for z, r, h in [(1.045, 0.178, 0.025), (1.866, 0.066, 0.022), (1.895, 0.023, 0.049)]:
            cap = roundel("Cap", (x, 0.58, z + 0.057 * j), r, h, bronze, 0.005)
            if z < 1.1:
                cap.scale.y = 0.76
        ball("Finial", (x, 0.58, 1.927 + 0.057 * j), (0.036,) * 3, gold)
        roundel("Belt", (x, 0.58, 1.37 + 0.057 * j), 0.132, 0.042, lacquer, 0.004).scale.y = 0.8
        if j:
            cord(
                "Tape",
                [
                    (x - 0.144, 0.469, 1.217),
                    (x - 0.14, 0.445, 1.631),
                    (x - 0.104, 0.512, 1.833),
                    (x, 0.604, 1.891),
                    (x + 0.113, 0.506, 1.828),
                    (x + 0.081, 0.437, 1.641),
                    (x + 0.09, 0.444, 1.149),
                ],
                0.011,
                gold,
            )
    for i in range(8):
        x = (-1 if i % 2 else 1) * (1.178 + i * 0.068)
        rod(
            (x, 0.438, 0.454),
            (x - 0.198, 0.831, 1.144 + i * 0.067),
            0.108,
            [lacquer, bronze, enamel, porcelain][(i // 2) % 4],
        )
    for i in range(4):
        box(
            "Linen fold",
            (0.025, 0.35, 0.488 + 0.086 * i),
            (0.604, 0.37, 0.083),
            [wire, bronze, lacquer, porcelain][i],
            0.035,
        )
    lamp((0, 0.258, 2.507), (0, 0.69, 1.149), (2.14, 0.231), 82, "#ffb07a")


def street_door(x, metal):
    for side in SIDES:
        box("Entry reveal", (x + side * 0.64, 0.322, 1.399), (0.116, 0.91, 2.851), metal, 0.018)
    box("Step", (x, 0.379, 0.032), (1.255, 0.9, 0.127), wire, 0.012)
    box("Street door", (x, 0.697, 1.33), (1.233, 0.106, 2.466), enamel, 0.014)
    face_frame(x, 0.624, 1.351, 1.172, 2.461, 0.111, metal)
    for z, h in [(0.408, 0.391), (1.547, 1.68)]:
        box("Obscure glass", (x, 0.621, z), (0.982, 0.019, h), noir, 0.012)
        face_frame(x, 0.609, z, 0.979, h, 0.041, metal)
    box("Latch plate", (x + 0.435, 0.571, 1.152), (0.111, 0.056, 0.302), bronze, 0.009)
    rod((x + 0.44, 0.555, 1.16), (x + 0.44, 0.484, 1.16), 0.022, steel)
    ball("Pull", (x + 0.44, 0.476, 1.16), (0.051,) * 3, gold)
    lamp((x, 0.146, 2.506), (x, 0.69, 1), (0.42, 0.164), 19, "#ff9959")
    for z in (2.591, 2.87):
        box("Transom", (x, 0.004, z), (1.291, 0.17, 0.055), metal, 0.008)
    box("Overlight", (x, 0.03, 2.736), (1.238, 0.069, 0.236), enamel, 0.008)


def store(kind, width):
    half = width / 2
    side = 1 if kind in (1, 3) else -1
    centre = -side * 0.69
    span = width - 1.752
    metal = [
        paint("Port", "#552838", 0.35, 0.24),
        steel,
        wire,
        paint("Eggplant", "#432039", 0.46, 0.14),
    ][kind]
    facing = [enamel, lacquer, paint("Garnet", "#94242c", 0.4), noir][kind]
    brick = brickwork("#653435")
    box("Shop wall", (0, 1.891, 1.982), (width, 0.18, 4), brick)
    box("Floor", (0, 0.953, -0.035), (width, 1.905, 0.106), wire)
    box("Pelmet", (0, 0.97, 3.478), (width, 2.03, 1.167), facing, 0.009)
    for sign in SIDES:
        box("Party wall", (sign * (half - 0.086), 0.85, 1.992), (0.169, 2.024, 4.02), brick, 0.008)
        box("Quoin", (sign * (half - 0.087), -0.184, 1.541), (0.16, 0.129, 3.114), wire, 0.008)
    street_door(side * (half - 0.854), metal)
    box("Display plinth", (centre, 0.769, 0.194), (span, 1.775, 0.465), facing, 0.017)
    box("Ledge", (centre, 0.756, 0.413), (span, 1.881, 0.049), metal, 0.011)
    face_frame(centre, -0.047, 1.635, span, 2.434, 0.084, metal)
    pane = g.crystal(1.42, rough=0.021)
    pane.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.14
    box("Plate glass", (centre, -0.018, 1.634), (span, 0.008, 2.41), pane, 0.002)
    for z in (0.16, 0.241, 2.467):
        box("Bead", (centre, -0.126, z), (span, 0.055, 0.034), metal, 0.006)
    for j in range(-2, 3):
        box("Mullion", (centre + j * span * 0.2, -0.092, 2.681), (0.036, 0.075, 0.404), metal, 0.006)
    for j in SIDES:
        box(
            "Astragal",
            (centre + j * span * 0.314, -0.062, 1.481),
            (0.035, 0.055, 2.071),
            metal,
            0.004,
        )
    box("Blank fascia", (0, -0.132, 3.41), (width - 0.168, 0.304, 0.793), facing, 0.021)
    face_frame(0, -0.291, 3.425, width - 0.297, 0.639, 0.038, metal)
    for z, d, h, m in [(3.88, 0.44, 0.119, metal), (3.967, 0.54, 0.082, wire)]:
        box("Cornice", (0, -d / 2, z), (width - 0.008, d, h), m, 0.01)
    if kind != 1:
        cloth = worn("oxblood" if kind == 0 else "midnight", 148, 0.75)
        rod((-half + 0.131, -0.26, 2.983), (half - 0.131, -0.26, 2.983), 0.113, cloth)
        for sign in SIDES:
            rod(
                (sign * (half - 0.112), -0.04, 2.761),
                (sign * (half - 0.112), -0.26, 2.98),
                0.033,
                wire,
            )
        for i in range(23):
            x = (width - 0.33) * ((i + 0.5) / 23 - 0.5)
            box(
                "Valance",
                (x, -0.32, 2.843),
                ((width - 0.33) / 23, 0.044, 0.21 + 0.017 * sin(i)),
                cloth if i % 2 else porcelain,
                0.014,
            )
    g.place(component("Trade " + str(kind), [tailor, lunch, pawn, florist][kind]), (centre, 0, 0))


def lunch():
    box("Counter", (0, 1, 0.64), (6.28, 1, 0.65), enamel, 0.037)
    for h, w, d, m in [
        (0.699, 0.116, 0.44, lacquer),
        (0.778, 0.03, 0.42, steel),
        (0.935, 0.08, 0.35, steel),
        (0.991, 0.067, 0.326, porcelain),
    ]:
        box("Diner trim", (0, d + 0.485, h), (6.29, 0.971, w), m, 0.021)
    for i in range(7):
        x = (i - 3) * 0.864
        for z, r, h, m in [
            (1.078, 0.217, 0.113, lacquer),
            (1.146, 0.211, 0.042, steel),
            (1.184, 0.166, 0.04, noir),
        ]:
            roundel("Seat upside down", (x, 0.846, z), r, h, m, 0.014)
        for j in range(4):
            a = (j + 0.5) * pi / 2
            p, q = [
                (x + r * cos(a), 0.846 + r * sin(a), z) for r, z in ((0.137, 1.18), (0.208, 1.865))
            ]
            rod(p, q, 0.019, steel)
            rod(q, Vector(q) + (Vector(q) - Vector(p)) * 0.041, 0.024, rubber)
        ring((x, 0.846, 1.574), 0.183, 0.016, steel)
        if i % 2 == 1:
            box("Dispenser", (x - 0.39, 0.63, 1.154), (0.167, 0.144, 0.271), steel, 0.026)
            box("Fold", (x - 0.39, 0.557, 1.154), (0.106, 0.008, 0.175), porcelain, 0.006)
    for i in range(13):
        z = 2.854 - 0.069 * i
        box("Rolling shutter", (0, 0.085, z), (6.59, 0.036, 0.072), wire, 0.009)
    box("Shutter rail", (0, 0.08, 1.993), (6.59, 0.068, 0.09), steel, 0.012)
    lamp((0.24, 0.332, 1.949), (0, 1.28, 1.33), (4.871, 0.112), 61, "#ff9354")


def pawn():
    wood = worn("walnut", 39, 0.34)
    box("Shelf", (0, 0.75, 0.658), (4.52, 0.849, 0.413), wood, 0.019)
    # Hollow-body guitar with a rounded waist.
    profile = [
        (0.008, 0.005),
        (0.103, 0.021),
        (0.18, 0.073),
        (0.205, 0.155),
        (0.184, 0.218),
        (0.128, 0.291),
        (0.145, 0.382),
        (0.154, 0.428),
        (0.121, 0.489),
        (0.067, 0.524),
        (0.003, 0.533),
    ]
    outline = [(r, z) for r, z in profile] + [(-r, z) for r, z in reversed(profile)]
    for x in (-1.127, -0.59):
        path = [(x + 0.179 * h + dx, 0.865 + h) for dx, h in outline]
        panel("Guitar", rounded_path(path, 0.036, True), 0.628, 0.126, wood, 0.007)
        panel(
            "Spruce",
            rounded_path(path, 0.036, True),
            0.563,
            0.011,
            paint("Spruce", "#bf582c", 0.47) if x < -1 else lacquer,
            0.002,
        )
        rod((x + 0.053, 0.548, 1.195), (x + 0.053, 0.56, 1.195), 0.059, noir)
        vertical_ring(x + 0.053, 0.546, 1.195, 0.067, 0.005, porcelain)
        box("Bridge", (x + 0.031, 0.539, 1.035), (0.16, 0.028, 0.031), wood, 0.004)
        rod((x + 0.07, 0.543, 1.24), (x + 0.184, 0.543, 1.891), 0.033, wood)
        box(
            "Head", (x + 0.177, 0.54, 1.857), (0.081, 0.06, 0.156), wood, 0.012
        ).rotation_euler.y = 0.174
        for j in range(6):
            d = (j - 2.5) * 0.008
            rod((x + 0.031 + d, 0.506, 1.039), (x + 0.187 + d, 0.506, 1.912), 0.0014, steel)
            if j < 3:
                rod(
                    (x + 0.112, 0.535, 1.819 + 0.037 * j),
                    (x + 0.252, 0.535, 1.819 + 0.037 * j),
                    0.009,
                    porcelain,
                )
        for j in range(16):
            w = j * 0.032
            rod(
                (x + 0.042 + 0.18 * w, 0.514, 1.273 + w),
                (x + 0.109 + 0.18 * w, 0.514, 1.273 + w),
                0.0025,
                steel,
            )
    for j in range(3):
        x = 0.411 + 0.587 * j
        r = 0.213 + 0.033 * (j % 2)
        z = 1.54 + 0.148 * (j % 2)
        box("Mantle clock", (x, 0.887, 1.283), (0.412, 0.266, 0.851), wood, 0.029)
        face_frame(x, 0.73, 1.123, 0.284, 0.413, 0.024, gold)
        rod((x, 0.679, 1.413), (x, 0.679, 1.084), 0.009, bronze)
        rod((x, 0.648, 1.084), (x, 0.702, 1.084), 0.083, gold)
        rod((x, 0.691, z), (x, 0.975, z), r + 0.064, wood)
        rod((x, 0.675, z), (x, 0.711, z), r, porcelain)
        vertical_ring(x, 0.669, z, r, 0.024, bronze)
        for i in range(12):
            a = i * tau / 12
            rod(*[(x + v * r * cos(a), 0.658, z + v * r * sin(a)) for v in (0.75, 0.92)], 0.006, noir)
        for a in (0.69 + j, 3.54 - 0.44 * j):
            rod((x, 0.639, z), (x + r * 0.79 * cos(a), 0.639, z + r * 0.79 * sin(a)), 0.011, noir)
    box("Camera", (-0.142, 0.548, 1.003), (0.35, 0.212, 0.274), noir, 0.029)
    for z in (0.892, 1.116):
        box("Binding", (-0.142, 0.546, z), (0.355, 0.218, 0.036), steel, 0.009)
    for j, m in enumerate([wire, noir, steel, enamel]):
        rod(
            (-0.142, 0.449 - 0.044 * j, 1.007),
            (-0.142, 0.398 - 0.044 * j, 1.007),
            0.117 - j * 0.015,
            m,
        )
    box("Finder", (-0.167, 0.547, 1.161), (0.076, 0.134, 0.056), steel, 0.009)
    vertical_ring(-0.141, 0.261, 1.006, 0.063, 0.007, steel)
    lamp((0, 0.12, 2.276), (0, 0.758, 1.245), (3, 0.15), 101, "#ffb164")


def florist():
    blind = worn("walnut", 57, 0.53, 0.19)
    for i in range(58):
        o = box("Closed blind", (0, 0.159, 2.827 - 0.041 * i), (5.186, 0.092, 0.012), blind, 0.003)
        o.rotation_euler.x = 0.572 + 0.045 * sin(i * 0.48)
    for x in (-2.19, -0.598, 0.598, 2.19):
        box("Tape", (x, 0.094, 1.657), (0.023, 0.005, 2.4), noir)
    lamp((0, 0.882, 1.049), (0, 0, 0.812), (2.4, 0.229), 21, "#fc623a")


def stairwell():
    walls = worn("plum", 45, 0.59)
    for side in SIDES:
        box("Party wall", (side * 0.883, 1.624, 1.981), (0.154, 3.71, 4.05), walls, 0.021)
        rod((side * 0.712, 0.2, 1.108), (side * 0.712, 3.096, 3.496), 0.036, bronze)
        for j in range(0, 13, 3):
            rod(
                (side * 0.712, 0.201 + j * 0.24, 0.22 + j * 0.198),
                (side * 0.712, 0.201 + j * 0.24, 1.12 + j * 0.198),
                0.02,
                wire,
            )
    for j in range(14):
        box("Stairs", (0, 0.178 + j * 0.24, 0.1 + j * 0.198), (1.67, 0.245, 0.208), wire, 0.006)
        box("Nosings", (0, 0.08 + j * 0.24, 0.191 + j * 0.198), (1.62, 0.067, 0.029), bronze, 0.005)
    box("Back wall", (0, 3.503, 2), (1.86, 0.15, 4), walls)
    box("Hood", (0, 1.58, 3.552), (1.76, 3.86, 0.924), enamel, 0.009)
    face_frame(0, -0.176, 1.586, 1.644, 3.149, 0.099, wire)
    box("Door", (0, -0.166, 1.536), (1.593, 0.013, 3.117), g.crystal(1.45), 0.003)
    box("Push bar", (0, -0.234, 1.147), (1.587, 0.041, 0.087), steel, 0.012)
    box("Transom", (0, -0.22, 2.536), (1.588, 0.072, 0.07), bronze, 0.009)
    ball(
        "Light",
        (0, 0.66, 2.858),
        (0.148, 0.148, 0.236),
        current(paint("Milk glass", "cream"), "steady", "#ffb365", 5),
    )
    rod((0, 0.66, 2.959), (0, 0.66, 3.189), 0.04, wire)
    lamp((0, 0.655, 2.754), None, 0.316, 121, "#ff9644")


def block():
    # Different arrangements on each side of the street.
    widths = (6.7, 8.4, 6.32, 7.01, 1.92)
    for i, w in enumerate(widths[:4]):
        component("Shop " + str(i), store, i, w)
    component("Shop 4", stairwell)
    for x, y, side, groups in [
        (7.08, 6.511, 1, [(3, (0, 4)), (2, (1,)), (4, (2, 3))]),
        (7.08, -10.1, -1, [(2, (3,)), (4, (2, 4, 0)), (2, (1,))]),
        (20.98, 17.72, 1, [(3, (2, 4)), (2, (3, 4))]),
        (20.98, -5.908, -1, [(3, (1,)), (2, (4, 3)), (4, (2, 0))]),
    ]:
        direction = pi / 2 if x < 10 else -pi / 2
        for rows, trades in groups:
            width = sum(widths[i] for i in trades)
            first = trades[0]
            tone = ("#794036", "#774e47", "#674754", "#644234", "#965044")[first]
            at = (x, y + side * width * 0.5, 0)
            count = round(width / 2.4)
            pier = width / count * (0.5 if count % 2 else 0)
            upper_name = f"Flats {rows} {first} {width:.2f}"
            g.place(
                component(upper_name, tenement, width, 3.988, rows, tone, pier if rows > 2 else None),
                at,
                direction,
            )
            for i in trades:
                w = widths[i]
                g.place("Shop " + str(i), (x, y + side * w / 2, 0), direction)
                y += side * w


def tank():
    metal = paint("Ironwork", "#1f1523", 0.47, 0.66)
    wood = worn("walnut", 29, 0.79, grain=(2, 2, 0.04))
    for sign in SIDES:
        for side in SIDES:
            rod((sign * 1.17, side * 1.17, -0.14), (sign * 0.919, side * 0.919, 3.07), 0.086, metal)
            rod((sign * 1.17, side * 1.17, 0.1), (-sign * 0.919, side * 0.919, 2.979), 0.033, metal)
    roundel("Deck", (0, 0, 3.019), 2.11, 0.148, metal, 0.017)
    roundel("Cedar", (0, 0, 4.887), 1.753, 3.56, wood, 0.013)
    for j in range(68):
        a = j * tau / 68
        box("Stave", (1.748 * cos(a), 1.748 * sin(a), 4.887), (0.057, 0.148, 3.545), wood, 0.004, a)
    for i in range(8):
        ring((0, 0, 3.266 + i * 0.452), 1.776, 0.035, metal)
    roundel("Roof", (0, 0, 7.098), 2, 1, metal, 0.016, 0.12)
    roundel("Vent", (0, 0, 7.64), 0.136, 0.337, metal, 0.019)
    for x in (0.247, -0.247):
        rod((x, -1.855, 0), (x, -1.855, 6.64), 0.037, metal)
    for i in range(21):
        rod((-0.247, -1.855, 0.245 + i * 0.304), (0.247, -1.855, 0.245 + i * 0.304), 0.018, metal)
    rod((0.61, -1.74, 0), (0.61, -1.74, 3.293), 0.107, metal)


def distance():
    # Long sight line, open intersections, then progressively cooler silhouettes.
    pavement = paint("Flags", "#53495a", 0.56)
    cross = wet("shadow", 114)
    upper_blue = current(paint("Twilight", "#15182a", 0.73), "steady", "#3847b2", 0.23)
    for d in SIDES:
        box("Cross street", (14, 42 * d, -0.281), (98, 11, 0.179), cross)
        for side in SIDES:
            x = 14.2 + side * 5.2
            box("Sidewalk", (x, d * 77.172, -0.154), (4, 60, 0.258), pavement, 0.012)
            box(
                "Crosswalk curb",
                (x + side * 19, d * 49.08, -0.158),
                (36, 3.8, 0.264),
                pavement,
                0.015,
            )
            box(
                "Return sidewalk",
                (x + side * 19, d * 35.316, -0.158),
                (36, 3.762, 0.264),
                pavement,
                0.015,
            )
            for i in range(6):
                g.place(
                    component("Acorn standard", lamppost),
                    (
                        x - side * 1.39,
                        d * (35.926 + 12.8 * i + (2.7 if side > 0 and i not in (0, 1) else 0)),
                        -0.025,
                    ),
                )
            for i in range(6):
                h = [8.71, 6.51, 10.71, 6.82, 8.05, 5.27][i]
                w = 9.965
                y = d * (50.84 + w * (0.5 + i))
                mat = current(
                    paint("Distant brick", "#392839", 0.71), "steady", "#586dd8", 0.09 + 0.108 * i
                )
                windows = current(
                    paint("Dark sash", "#140f1e"), "steady", "#5662ba", 0.063 + i * 0.102
                )
                glow = current(paint("Room", "walnut"), "steady", "#ff9560", 1.81 - 0.216 * i)
                box("Next block", (x + 7.9 * side, y, h / 2 - 0.16), (11.826, w, h + 0.32), mat)
                box("Parapet", (x + 7.9 * side, y, h), (12.2, w + 0.11, 0.337), upper_blue)
                batch = g.Masonry()
                for z in [1.59, 4.777, 7.472]:
                    if z > h - 0.76:
                        continue
                    for j in range(4):
                        batch.add(
                            (x + side * 1.971, y - 3.76 + 2.51 * j, z),
                            (0.09, 1.2, 1.971),
                            glow if rng.random() < 0.207 else windows,
                        )
                    if i == 0:
                        for j in range(5):
                            batch.add(
                                (x + side * (3.449 + j * 2.183), d * 50.831, z),
                                (1.017, 0.072, 1.768),
                                glow if rng.random() < 0.22 else windows,
                            )
                for z in [1.59, 4.777, 7.472]:
                    if z > h - 0.76:
                        continue
                    for p in (-0.91, 0.17):
                        batch.add((x + side * 1.924, y, z + p), (0.11, w, 0.112), upper_blue)
                        if i == 0:
                            batch.add(
                                (x + 7.9 * side, d * 50.763, z + p), (11.99, 0.1, 0.103), upper_blue
                            )
                    if i == 0:
                        for j in range(5):
                            batch.add(
                                (x + side * (3.449 + j * 2.183), d * 50.758, z),
                                (0.081, 0.11, 1.826),
                                upper_blue,
                            )
                batch.build("Sashes", 0.004, 1)
                if i < 3:
                    for j in range(3):
                        box(
                            "Chimney", (x + side * (5 + j), y + j, h + 0.55), (0.62, 0.66, 1.493), mat
                        )
            for j in range(8):
                h = rng.uniform(6.5, 14)
                box(
                    "Skyline",
                    (x + side * (3.44 + 5.13 * j), d * 111, h / 2),
                    (5.27, 5, h),
                    upper_blue,
                )
        # Distant haze is a series of thin, graduated veils across the street.
        for i in range(4):
            mist = paint("Haze", "#384ac6")
            sh = Shader(mist)
            haze = sh.node("Emission")
            sh.set(haze.inputs[0], k.lin("#7379e9" if i < 3 else "#d286b3"))
            sh.set(haze.inputs[1], 1.64)
            mix = sh.node("MixShader")
            height = sh.node("SeparateXYZ")
            sh.set(height.inputs[0], sh.node("NewGeometry").outputs["Position"])
            fall = sh.fade(sh.math("MULTIPLY", height.outputs[2], 0.042))
            sh.set(mix.inputs[0], sh.math("MULTIPLY", fall, (0.159, 0.25, 0.398, 0.666)[i]))
            sh.set(mix.inputs[1], sh.node("BsdfTransparent").outputs[0])
            sh.set(mix.inputs[2], haze.outputs[0])
            sh.set(sh.tree.nodes["Material Output"].inputs[0], mix.outputs[0])
            mist.cycles.emission_sampling = "NONE"
            veil = g.mesh(
                "Atmosphere",
                (14, d * (39 + i * 19), 0),
                mist,
                [(-72, 0, -1), (72, 0, -1), (72, 0, 30), (-72, 0, 30)],
                [(0, 1, 2, 3)],
            )
            veil.visible_shadow = veil.visible_diffuse = False
        g.place(component("Tank", tank), (5.15, 67.44 * d, 6.664))
        lamp((15, 38 * d, 7), (14, 48 * d, 0), (9, 8), 1153, "#473cff")
